from fastapi import APIRouter, HTTPException, Path, Query, status
from api.erros import erro
from api.modelos import NovaObservacao, filtro_uf
from api.respostas import ListaObservacoes, RespostaObservacao
from src.observacoes import ObservacaoRepetida, carregar_observacoes, gravar_observacao


router = APIRouter(prefix='/observacoes', tags=['Observações'])


@router.post(
    '',
    response_model=RespostaObservacao,
    status_code=status.HTTP_201_CREATED,
    responses={409: erro('A mesma observação já foi enviada há pouco tempo.')},
    summary='Enviar uma observação',
)

def criar_observacao(nova_observacao: NovaObservacao):
    '''Recebe uma observação associada a uma UF, valida e grava.

    O corpo é conferido antes: UF entre as 27, texto de 5 a 500 caracteres e
    **nenhum campo a mais** (por exemplo, "nome" ou "email").
    '''

    try:
        return gravar_observacao(nova_observacao.uf, nova_observacao.texto)

    except ObservacaoRepetida as repetida:
        anterior = repetida.anterior

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Esta observação já foi recebida: nº {anterior['id']}, em {anterior['recebido_em']}.",
        )



@router.get(
        '', 
        response_model=ListaObservacoes, 
        summary='Listar observações'
        )

def listar_observacoes(
    uf: filtro_uf = Query('Todas', description='Escolha uma UF, ou "Todas".'),
    limite: int = Query(20, ge=1, le=100, description='Quantas, no máximo (as mais recentes).'),
):
    '''Devolve as observações recebidas, da mais recente para a mais antiga.'''
    
    escolhidas = [o for o in carregar_observacoes() if uf == 'Todas' or o['uf'] == uf]
    recentes = sorted(escolhidas, key=lambda o: o['id'], reverse=True)[:limite]

    return {
        'fonte': 'Observações enviadas à API do Painel ODS 03',
        'linhas': len(recentes),
        'dados': recentes,
    }
