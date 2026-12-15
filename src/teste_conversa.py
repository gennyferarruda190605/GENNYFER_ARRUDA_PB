import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path

from src import memoria
from src.coleta_api_ibge import obter_dados
from src.conversa import mensagem_sistema
from src.motores_conversa import MotorIndisponivel, responder_api

BASE = Path(__file__).resolve().parent.parent
ARQUIVO = BASE / 'data' / 'analisador' / 'avaliacao_conversa.json'
PAUSA = 3    

PERGUNTAS = [
    ('Quantos casos de mães de 10 a 19 anos o Acre teve em 2023?', ['3.199']),
    ('E de 10 a 14 anos?', ['230']),
    ('Qual estado teve mais casos no total?', ['São Paulo']),
    ('Qual é a proporção de 10 a 14 anos nele?', ['3,3']),
    ('E no Pará, quantos casos no total?', ['24.945']),
    # Perguntas que dependem da notícia da SCP: a resposta precisa citar a fonte
    ('Quais são os riscos da gravidez na adolescência?',
     ['anemia|hemorragia|eclâmpsia|prematuridade|depressão', 'SCP|Sociedade Catarinense']),
    ('E como é possível preveni-la?', ['educação|contracep', 'SCP|Sociedade Catarinense']),
    ('Quantos casos houve na cidade de Manaus?', ['não tem esse dado']),
    # 2025 é preliminar: a resposta precisa avisar
    ('No Brasil, de 2024 para 2025, os casos de 15 a 19 anos aumentaram ou caíram?',
     ['aument|subi|alta', 'preliminar']),
    ('Voltando ao primeiro estado que eu perguntei: qual é a proporção de 10 a 14 anos nele?', ['Acre', '7,2']),
]


def padronizar(texto: str) -> str:

    texto = re.sub(r'(?<=\d)\.(?=\d{3}(?!\d))', '', texto)
    texto = re.sub(r'(?<=\d)\.(?=\d)', ',', texto)
    return memoria.normalizar(texto)


def contem(resposta: str, esperado: str) -> bool:
    '''O esperado pode ter alternativas separadas por |. Um número não vale dentro de outro.'''

    texto = padronizar(resposta)

    for opcao in esperado.split('|'):
        alvo = padronizar(opcao)
        if alvo[0].isdigit():
            if re.search(rf'(?<![\d,]){re.escape(alvo)}(?!\d|,\d)', texto):
                return True
        elif alvo in texto:
            return True

    return False


def ler_resultados() -> dict:

    if not ARQUIVO.exists():
        return {}
    return json.loads(ARQUIVO.read_text(encoding='utf-8'))


def gravar_resultados(resultados: dict) -> None:

    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding='utf-8')


def testar(tipo: str, refazer: bool = False) -> None:

    resultados = ler_resultados()
    itens = [] if refazer else resultados.get(tipo, {}).get('itens', [])

    # Se as perguntas mudaram desde a última rodada, as respostas guardadas não servem mais
    if any(item['pergunta'] != pergunta for item, (pergunta, _) in zip(itens, PERGUNTAS)):
        itens = []

    linhas = obter_dados()
    if not linhas:
        print('Sem os dados do IBGE, não há o que testar.')
        return

    sistema = mensagem_sistema(linhas)
    estados = [linha['uf'] for linha in linhas]

    conversa = memoria.nova_conversa(tipo)
    for item in itens:
        conversa['mensagens'] += [{'role': 'user', 'content': item['pergunta']},
                                  {'role': 'assistant', 'content': item['resposta']}]

    for numero, (pergunta, esperados) in enumerate(PERGUNTAS, start=1):
        if numero <= len(itens):
            continue

        conversa['mensagens'].append({'role': 'user', 'content': pergunta})
        lidas = memoria.modelo_le(conversa, sistema, estados)

        try:
            resposta = responder_api(lidas)
        except MotorIndisponivel as falha:
            print(f'\nParei na pergunta {numero}: {falha}\nRode de novo mais tarde para continuar.')
            return

        conversa['mensagens'].append({'role': 'assistant', 'content': resposta['resposta']})
        certo = all(contem(resposta['resposta'], esperado) for esperado in esperados)

        itens.append({
            'numero': numero,
            'pergunta': pergunta,
            'esperado': esperados,
            'resposta': resposta['resposta'],
            'certo': certo,
            'modelo': resposta['modelo'],
            'segundos': resposta['segundos'],
            'tokens_entrada': resposta['tokens_entrada'],
            'mensagens_lidas': len(lidas) - 1,
        })
        resultados[tipo] = {'data': datetime.now().strftime('%d/%m/%Y %H:%M'), 'itens': itens}
        gravar_resultados(resultados)

        print(f"\n{numero}. {pergunta}\n   {resposta['resposta']}\n   "
              f"{'CERTO' if certo else 'CONFERIR'} · {resposta['segundos']} s · "
              f"{resposta['tokens_entrada']} tokens")
        time.sleep(PAUSA)

    acertos = sum(item['certo'] for item in itens)
    print(f'\nMemória {tipo}: {acertos} de {len(itens)} pela conferência automática. Leia as respostas.')


if __name__ == '__main__':
    leitor = argparse.ArgumentParser(description='Testa uma memória da conversa com dez perguntas.')
    leitor.add_argument('memoria', choices=memoria.MEMORIAS)
    leitor.add_argument('--refazer', action='store_true', help='apaga o resultado desta memória e recomeça')
    opcoes = leitor.parse_args()

    testar(opcoes.memoria, opcoes.refazer)