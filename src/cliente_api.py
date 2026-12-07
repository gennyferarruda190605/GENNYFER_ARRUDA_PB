import os
import requests

url_api = 'http://127.0.0.1:8000'

_MENSAGENS = {
    ('texto', 'string_too_short'): 'O texto precisa ter pelo menos {min_length} caracteres.',
    ('texto', 'string_too_long'): 'O texto pode ter no máximo {max_length} caracteres.',
    ('texto', 'missing'): 'Escreva o texto.',
    ('uf', 'literal_error'): 'Escolha uma UF da lista.',
    ('pergunta', 'string_too_short'): 'A pergunta precisa ter pelo menos {min_length} caracteres.',
    ('pergunta', 'string_too_long'): 'A pergunta pode ter no máximo {max_length} caracteres.'
}


class FalhaDaAPI(Exception):

    def __init__(self, status: int | None, mensagens: list[str]):
        super().__init__(' '.join(mensagens))
        self.status = status
        self.mensagens = mensagens


def endereco_api() -> str:
    return os.environ.get('url_apli', url_api).rstrip('/')


def api_no_ar(url: str, timeout: float = 2.0):

    try:
        return requests.get(f'{url}/', timeout=timeout).ok
    except requests.exceptions.RequestException:
        return False


def traduzir_erro(erro: dict) -> str:

    campo = erro['loc'][-1]
    if erro['type'] == 'extra_forbidden':
        return f"O campo '{campo}' não é aceito: a API não guarda dados pessoais."
    
    modelo = _MENSAGENS.get((campo, erro['type']))
    if modelo is None:
        return f"{campo}: {erro['msg']}"

    return modelo.format(**erro.get('ctx', {}))


def _falha(resposta: requests.Response) -> FalhaDaAPI:

    if resposta.status_code == 422:
        return FalhaDaAPI(422, [traduzir_erro(e) for e in resposta.json()['detail']])
    
    try:
        frase = resposta.json()['detail']

    except (ValueError, KeyError, TypeError):
        frase = f'A API respondeu {resposta.status_code} sem explicar o motivo.'

    return FalhaDaAPI(resposta.status_code, [frase])


def _pedir(metodo: str, url: str, **opcoes) -> requests.Response:

    try:
        resposta = requests.request(metodo, url, **opcoes)

    except requests.exceptions.ReadTimeout:      
        raise FalhaDaAPI(None, [f"A API demorou mais de {opcoes['timeout']} s para responder. Tente de novo."])
    
    except requests.exceptions.ConnectionError:  
        raise FalhaDaAPI(None, ['A API não está no ar. Ela roda à parte: uvicorn api.main:app.'])
    
    if not resposta.ok:                          
        raise _falha(resposta)
    
    return resposta


# ---------------------------------------------------------------- GET
def consultar_natalidade(url: str, uf: str | None = None, limite: int = 27) -> dict:
    '''GET /natalidade (todas as UFs) ou GET /natalidade/{uf}. Devolve o JSON inteiro da resposta.'''
    if uf:
        return _pedir('GET', f'{url}/natalidade/{uf}', timeout=10).json()
    return _pedir('GET', f'{url}/natalidade', params={'limite': limite}, timeout=10).json()


def listar_observacoes(url: str, uf: str | None = None, limite: int = 20) -> dict:
    '''GET /observacoes. Devolve o JSON inteiro (fonte, linhas, dados).'''
    params = {'limite': limite}
    if uf:
        params['uf'] = uf
    return _pedir('GET', f'{url}/observacoes', params=params, timeout=10).json()


# ---------------------------------------------------------------- POST
def enviar_observacao(url: str, uf: str, texto: str) -> dict:
    '''POST /observacoes. Devolve a observação gravada (201). Quem valida é a API.'''
    return _pedir('POST', f'{url}/observacoes', json={'uf': uf, 'texto': texto}, timeout=10).json()


def analisar_texto(url: str, texto: str) -> dict:
    '''POST /processar_texto. Devolve a categoria sugerida pelo modelo local.'''
    # Tempo maior: na CPU o modelo pode levar alguns segundos.
    return _pedir('POST', f'{url}/processar_texto', json={'texto': texto}, timeout=60).json()





# ---------------------------------------------------------------- conversa
def abrir_conversa(url: str, memoria: str = 'notas') -> dict:
    '''POST /conversas. Devolve a conversa vazia (201), com o id.'''
    return _pedir('POST', f'{url}/conversas', json={'memoria': memoria}, timeout=10).json()


def ler_conversa(url: str, id_conversa: str) -> dict:
    '''GET /conversas/{id}. A conversa inteira, como a pessoa vê.'''
    return _pedir('GET', f'{url}/conversas/{id_conversa}', timeout=10).json()


def perguntar(url: str, id_conversa: str, pergunta: str) -> dict:
    '''POST /conversas/{id}/mensagens. Vai só a pergunta nova: a API guarda o resto.'''
    return _pedir('POST', f'{url}/conversas/{id_conversa}/mensagens', json={'pergunta': pergunta},
                  timeout=150).json()


def apagar_conversa(url: str, id_conversa: str) -> None:
    '''DELETE /conversas/{id} (204).'''
    _pedir('DELETE', f'{url}/conversas/{id_conversa}', timeout=10)