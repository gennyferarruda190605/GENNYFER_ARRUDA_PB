import os
import time
from pathlib import Path
import requests


BASE = Path(__file__).resolve().parent.parent
URL_OPENROUTER = 'https://openrouter.ai/api/v1/chat/completions'


MODELOS_GRATUITOS = [
    'nvidia/nemotron-3.5-super-vl:free',
    'nvidia/nemotron-3.5-lightning:free',
    'nvidia/nemotron-3-ultra-550b-a55b:free',
    'google/gemma-4-31b-it:free',
]


class MotorIndisponivel(Exception):
    '''O motor não pode responder agora. Na rota da API, devolve o erro 503.'''


def chave_openrouter() -> str | None:

    if os.environ.get('OPENROUTER_API_KEY'):
        return os.environ['OPENROUTER_API_KEY'].strip()

    arquivo = BASE / '.env'
    if arquivo.exists():
        for linha in arquivo.read_text(encoding='utf-8-sig').splitlines():
            nome, _, valor = linha.partition('=')
            if nome.strip() == 'OPENROUTER_API_KEY' and valor.strip():
                return valor.strip().strip('"').strip("'")

    return None


def responder_api(mensagens: list[dict], modelos: list[str] = MODELOS_GRATUITOS,
                  tentativas: int = 2, timeout: int = 25) -> dict:
    '''Pergunta ao OpenRouter. Se um modelo estiver ocupado ou falhar, passa para o próximo.'''

    chave = chave_openrouter()

    if not chave:
        raise MotorIndisponivel('A API gratuita não está configurada: falta a chave OPENROUTER_API_KEY no servidor da API.')

    falhas = []

    for modelo in modelos:
        espera = 2

        for tentativa in range(1, tentativas + 1):
            relogio = time.perf_counter()

            try:
                resposta = requests.post(
                    URL_OPENROUTER,
                    headers={'Authorization': f'Bearer {chave}'},
                    json={'model': modelo, 'messages': mensagens, 'temperature': 0, 'max_tokens': 1500},
                    timeout=timeout,
                )

            except requests.exceptions.Timeout:
                falhas.append(f'{modelo}: sem resposta em {timeout} s')
                break

            except requests.exceptions.RequestException as erro:
                raise MotorIndisponivel('Não consegui conectar à API gratuita. Confira a internet.') from erro

            if resposta.status_code == 429:
                falhas.append(f'{modelo}: 429')
                if tentativa < tentativas:
                    time.sleep(espera)
                    espera *= 2
                continue

            if resposta.status_code == 401:
                raise MotorIndisponivel('A API gratuita recusou a chave (401). Confira a OPENROUTER_API_KEY.')

            if not resposta.ok:
                falhas.append(f'{modelo}: {resposta.status_code}')
                break


            try:
                dados = resposta.json()
                escolha = dados['choices'][0]
                texto = (escolha['message'].get('content') or '').strip()
            except (ValueError, KeyError, IndexError, TypeError, AttributeError):
                falhas.append(f'{modelo}: resposta em formato inesperado')
                break

            if not texto:
                falhas.append(f'{modelo}: resposta vazia')
                break

            if escolha.get('finish_reason') == 'length':
                falhas.append(f'{modelo}: resposta cortada')
                break

            uso = dados.get('usage') or {}

            return {
                'resposta': texto,
                'modelo': dados.get('model', modelo),
                'segundos': round(time.perf_counter() - relogio, 1),
                'tokens_entrada': uso.get('prompt_tokens'),
                'tokens_saida': uso.get('completion_tokens'),
                'falhas': falhas,
            }

    raise MotorIndisponivel('Os modelos gratuitos não responderam agora (' + '; '.join(falhas) + '). Tente de novo em instantes.')


if __name__ == '__main__':
    from src.conversa import mensagem_sistema

    pergunta = {'role': 'user', 'content': 'Qual estado teve mais casos em 2023?'}

    try:
        resultado = responder_api([mensagem_sistema(), pergunta])
    except MotorIndisponivel as falha:
        print(falha)
    else:
        print(resultado['resposta'])
        print(f"{resultado['modelo']} · {resultado['segundos']} s · "
              f"{resultado['tokens_entrada']} tokens de entrada")
        if resultado['falhas']:
            print('Antes disso:', '; '.join(resultado['falhas']))