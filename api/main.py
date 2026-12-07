from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.erros import erro, erro_inesperado
from api.respostas import Apresentacao
from api.rotas import analise, conversas, natalidade, observacoes


@asynccontextmanager
async def lifespan(app: FastAPI):

    analise.carregar_subida()        
    yield
    analise.liberar_descida()


app = FastAPI(
    title='API do Painel ODS 03 - Nascidos Vivos de Mães Adolescentes',
    description=(
        'Dados de nascidos vivos de mães de 10 a 14 e de 15 a 19 anos, por UF (IBGE/SIDRA, 2023), '
        'uma porta de entrada para **observações** (POST) e um **classificador de textos** com modelo '
        'de linguagem que roda no computador local (sem ir para a internet).\n\n'
        '**Erros:** 404 (não existe) · 409 (repetido) · 422 (pedido fora do formato) · '
        '503 (dados ou modelo indisponíveis) · 500 (erro interno, com um código).'
    ),
    lifespan=lifespan,
    responses={500: erro('Erro interno com código')},
)

app.add_exception_handler(Exception, erro_inesperado)



@app.get('/', response_model=Apresentacao, tags=['Sobre'], summary='O que esta API oferece')
def apresentacao():
    '''Localização (endpoints) da documentação e dos dados do projeto'''
    return {
        'mensagem': 'API do Painel ODS 03 - Gravidez na adolescência',
        'documentacao': '/docs',
        'dados': '/natalidade',
        'analise': '/processar_texto',
    }


app.include_router(natalidade.router)
app.include_router(observacoes.router)
app.include_router(analise.router)
app.include_router(conversas.router)