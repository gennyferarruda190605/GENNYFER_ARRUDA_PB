import logging
from typing import get_args
from fastapi import APIRouter, HTTPException, Path, Response, status
from api.erros import erro
from api.modelos import NovaConversa, PerguntaNaConversa, ufs
from api.respostas import ConversaGuardada, RespostaPergunta
from api.rotas.natalidade import dados_ou_503
from src import memoria
from src.conversa import mensagem_sistema
from src.motores_conversa import MotorIndisponivel, responder_api

router = APIRouter(prefix='/conversas', tags=['Conversa'])
log = logging.getLogger('uvicorn.error')

ESTADOS = get_args(ufs)
CHEIA = f'Esta conversa chegou a {memoria.LIMITE_INTEIRA} mensagens, o limite da memória inteira. Abra outra conversa ou use a memória de notas.'
NAO_EXISTE = 'Não há conversa com esse id. Ela nunca existiu ou foi apagada.'

IdConversa = Path(pattern=r'^[0-9a-f]{32}$', description='O id devolvido por POST /conversas.')


def carregar_ou_404(id_conversa: str) -> dict:

    conversa = memoria.carregar(id_conversa)
    if conversa is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_EXISTE)
    return conversa


def com_notas(conversa: dict) -> dict:

    if conversa['memoria'] != 'notas':
        return conversa
    return {**conversa, 'notas': memoria.notas(conversa['mensagens'], ESTADOS)}




@router.post('', response_model=ConversaGuardada, status_code=status.HTTP_201_CREATED,
             summary='Iniciar uma conversa')
def abrir_conversa(pedido: NovaConversa):
    '''Iniciar uma conversa e escolhe o que o modelo vai lembrar. Guarde o **id**.'''

    conversa = memoria.nova_conversa(pedido.memoria)
    memoria.salvar(conversa)

    return conversa


@router.post(
    '/{id_conversa}/mensagens',
    response_model=RespostaPergunta,
    responses={404: erro(NAO_EXISTE),
               409: erro(CHEIA),
               503: erro('Os dados ou o modelo de conversa estão indisponíveis.')},
    summary='Fazer uma pergunta na conversa',
)

def perguntar(pedido: PerguntaNaConversa, id_conversa: str = IdConversa):
    '''Recebe apenas a **nova pergunta**. A API reúne os dados do painel com o histórico escolhido pela memória, consulta o modelo e salva a resposta.

    O conteúdo é enviado a um serviço externo (OpenRouter), portanto não informe dados pessoais.
    Caso o modelo não responda (erro **503**), nada será salvo.
    '''
    sistema = mensagem_sistema(dados_ou_503())

    with memoria.trava(id_conversa):
        conversa = carregar_ou_404(id_conversa)

        if conversa['memoria'] == 'inteira' and len(conversa['mensagens']) >= memoria.LIMITE_INTEIRA:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=CHEIA)

        conversa['mensagens'].append({'role': 'user', 'content': pedido.pergunta})
        lidas = memoria.modelo_le(conversa, sistema, ESTADOS)

        try:
            resposta = responder_api(lidas)
        except MotorIndisponivel as falha:
            log.warning('Conversa sem resposta: %s', falha)
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(falha))

        mensagens_lidas = len(lidas) - 1       
        conversa['mensagens'].append({
            'role': 'assistant',
            'content': resposta['resposta'],
            'modelo': resposta['modelo'],
            'segundos': resposta['segundos'],
            'tokens_entrada': resposta['tokens_entrada'],
            'mensagens_lidas': mensagens_lidas,
        })
        memoria.salvar(conversa)                

    if resposta['falhas']:
        log.warning('Conversa: antes de responder, %s', '; '.join(resposta['falhas']))

    return {**resposta, 'mensagens_na_conversa': len(conversa['mensagens']), 'mensagens_lidas': mensagens_lidas}


@router.get('/{id_conversa}', response_model=ConversaGuardada, responses={404: erro(NAO_EXISTE)},
            summary='Ler uma conversa')
def ler_conversa(id_conversa: str = IdConversa):
    '''A conversa inteira, como o usúario vê, e as notas que o painel anotou para o modelo.'''

    return com_notas(carregar_ou_404(id_conversa))




@router.delete('/{id_conversa}', status_code=status.HTTP_204_NO_CONTENT, responses={404: erro(NAO_EXISTE)},
               summary='Apagar uma conversa')
def apagar_conversa(id_conversa: str = IdConversa):
    '''Apaga o arquivo da conversa no servidor.'''

    with memoria.trava(id_conversa):
        if not memoria.apagar(id_conversa):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_EXISTE)

    return Response(status_code=status.HTTP_204_NO_CONTENT)