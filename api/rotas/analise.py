import logging
from fastapi import APIRouter, HTTPException, status
from api.erros import erro
from api.modelos import PedidoAnalise
from api.respostas import ResultadoAnalise
from src.classificador import MODELO, carregar_motor, modelo_classificador

router = APIRouter(tags=['Análise de texto'])
log = logging.getLogger('uvicorn.error')


MOTORES: dict = {}

AVISO = ('Sugestão feita por um modelo de linguagem, que pode errar mesmo com confiança alta. Confira antes de usar.')


def carregar_subida() -> None:

    try:
        motor = carregar_motor()
    except Exception as falha:
        log.error('Modelo %s NÃO carregado (%s: %s). POST /processar_texto retornará 503. '
                  'Confira se o modelo foi baixado. python -m src.baixar_modelo', MODELO, type(falha).__name__, falha)
        return

    MOTORES['analise'] = motor
    log.info('Modelo %s carregado em %.1f s', motor.nome, motor.segundos_para_carregar)


def liberar_descida() -> None:

    MOTORES.clear()



@router.post(
    '/processar_texto',
    response_model=ResultadoAnalise,
    responses={503: erro('O modelo de linguagem não está carregado.')},
    summary='Classificar um texto por tema (modelo local)',
)
def processar_texto(pedido: PedidoAnalise):
    '''Recebe um texto sobre gravidez na adolescência e sugere o **tema**:
    educacao, saude, assistencia_social, violencia, politica_publica ou outro.
    '''

    motor = MOTORES.get('analise')

    if motor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail='A classificação está indisponível: O modelo não foi carregado quando a API subiu. '
                   'Baixe-o com "python -m src.baixar_modelo" e reinicie a API. '
                   'As outras rotas funcionam normalmente.',
        )

    resultado = modelo_classificador(pedido.texto, motor)

    return {
        'tipo_analise': pedido.tipo_analise,
        'texto': pedido.texto,
        'motor': motor.nome,
        'aviso': AVISO,
        **resultado,
    }
