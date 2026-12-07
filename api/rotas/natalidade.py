from fastapi import APIRouter, HTTPException, Query, status
from api.erros import erro
from api.modelos import ufs
from api.respostas import RespostaNatalidade
from src.coleta_api_ibge import obter_dados

router = APIRouter(
    prefix="/natalidade",
    tags=["Natalidade"]
    )

fonte = 'Agregados do IBGE (SIDRA)'

SEM_DADOS = 'Os dados do IBGE não estão disponíveis: a coleta falhou e não há cópia local.'


def dados_ou_503() -> list[dict]:
    dados = obter_dados()
    if not dados:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=SEM_DADOS)
    return dados



@router.get('', response_model=RespostaNatalidade, summary='Lista todos os estados',
            responses={503: erro(SEM_DADOS)})
def listar_estados(limite: int = Query(27, ge=1, le=27, description='Quantas Ufs, no máximo.')):
    '''
    Devolve os dados de todos os estados: id, nome (uf) e nascidos vivos
    de mães de 10 a 14 anos e de 15 a 19 anos (2023).
    '''
    lista = dados_ou_503()[:limite]

    return {'fonte': fonte, 'linhas': len(lista), 'dados': lista}


@router.get('/{uf}', response_model=RespostaNatalidade, summary='Consultar um estado',
            responses={404: erro('A UF não está nos dados coletados.'), 503: erro(SEM_DADOS)})
def consultar_estado(uf: ufs):
    '''
    Devolve os dados de um único estado escolhido pelo nome, o id e nascidos vivos
    de mães de 10 a 14 anos e de 15 a 19 anos (2023).

    Exemplos de uso: `/natalidade/Amazonas` · `/natalidade/São Paulo`
    '''
    lista = [linha for linha in dados_ou_503() if linha['uf'] == uf]
    if not lista:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'Não há dados de {uf} na coleta atual.')

    return {'fonte': fonte, 'linhas': len(lista), 'dados': lista}