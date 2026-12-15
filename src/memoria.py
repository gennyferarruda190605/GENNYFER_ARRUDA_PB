'''
A memória da conversa: onde ela é guardada e o que o modelo lê dela.

A pessoa vê a conversa toda. O modelo lê o que a memória escolhida mandar:
  notas    as 4 últimas mensagens e o que o painel anotou: estados, regiões, faixas e anos já perguntados
  janela   só as 4 últimas mensagens
  inteira  tudo, até 20 mensagens

Cada conversa é um arquivo em data/conversas/, que não vai para o Git.
Este arquivo não chama nenhum modelo.

Para testar: python -m src.memoria
'''

import json
import re
import threading
import unicodedata
import uuid
from datetime import datetime, timezone
from pathlib import Path

from src.natalidade import REGIOES

BASE = Path(__file__).resolve().parent.parent
PASTA = BASE / 'data' / 'conversas'

MEMORIAS = ('notas', 'janela', 'inteira')
LIMITE_INTEIRA = 20     
JANELA = 4              
FAIXAS = ('10 a 14', '15 a 19')
ANOS = ('2023', '2024', '2025')

ID_VALIDO = re.compile(r'[0-9a-f]{32}')
TRAVAS: dict = {}
TRAVA_DAS_TRAVAS = threading.Lock()


# ---------------------------------------------------------------- guardar
def nova_conversa(memoria: str = 'notas') -> dict:

    return {
        'id': uuid.uuid4().hex,
        'memoria': memoria,
        'criada_em': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'mensagens': [],
    }


def arquivo_conversa(id_conversa: str) -> Path | None:
    return PASTA / f"{id_conversa}.json" if ID_VALIDO.match(id_conversa) else None


def salvar(conversa: dict) -> None:

    PASTA.mkdir(parents=True, exist_ok=True)
    arquivo_conversa(conversa['id']).write_text(json.dumps(conversa, ensure_ascii=False, indent=2), encoding='utf-8')


def carregar(id_conversa: str) -> dict | None:

    arquivo = arquivo_conversa(id_conversa)
    if arquivo is None or not arquivo.exists():
        return None
    return json.loads(arquivo.read_text(encoding='utf-8'))


def apagar(id_conversa: str) -> bool:

    arquivo = arquivo_conversa(id_conversa)
    if arquivo is None or not arquivo.exists():
        return False
    arquivo.unlink()
    return True


def trava(id_conversa: str) -> threading.Lock:

    with TRAVA_DAS_TRAVAS:
        return TRAVAS.setdefault(id_conversa, threading.Lock())


# ---------------------------------------------------------------- notas
def normalizar(texto: str) -> str:
    '''Minúsculas e sem acentos, para achar "ceara" e "Ceará" do mesmo jeito.'''

    texto = unicodedata.normalize('NFC', texto).lower()
    texto = re.sub(r'\bpará\b', 'estado_para', texto)
    separado = unicodedata.normalize('NFD', texto)
    sem_acentos = ''.join(letra for letra in separado if not unicodedata.combining(letra))

    return sem_acentos.replace('-', ' ')


def citados(mensagens: list[dict], nomes: list[str]) -> list[str]:
    '''Os nomes que a pessoa escreveu nas perguntas, na ordem em que apareceram.'''

    por_forma = {normalizar(nome): nome for nome in nomes}
    opcoes = '|'.join(re.escape(forma) for forma in sorted(por_forma, key=len, reverse=True))
    padrao = re.compile(rf'\b(?:{opcoes})\b')
    vistos = []

    for mensagem in mensagens:
        if mensagem['role'] != 'user':
            continue
        for achado in padrao.findall(normalizar(mensagem['content'])):
            if por_forma[achado] not in vistos:
                vistos.append(por_forma[achado])

    return vistos


def notas(mensagens: list[dict], estados: list[str]) -> list[str]:
    '''O que o painel anota para o modelo, sem chamar modelo nenhum.'''

    regioes = list(REGIOES.values())
    vistos = citados(mensagens, [*estados, *regioes, *FAIXAS, *ANOS])
    grupos = (('Estados', estados), ('Regiões', regioes), ('Faixas etárias', FAIXAS), ('Anos', ANOS))
    linhas = []

    for titulo, grupo in grupos:
        achados = [nome for nome in vistos if nome in grupo]
        if achados:
            linhas.append(f'{titulo} que a pessoa já perguntou, na ordem: {", ".join(achados)}.')

    return linhas


# ---------------------------------------------------------------- o que o modelo lê
def modelo_le(conversa: dict, sistema: dict, estados: list[str]) -> list[dict]:
    '''A lista que vai ao modelo. A última mensagem da conversa é a pergunta nova.'''

    mensagens = [{'role': m['role'], 'content': m['content']} for m in conversa['mensagens']]

    if conversa['memoria'] == 'inteira':
        return [sistema, *mensagens]

    if conversa['memoria'] == 'notas':
        anotadas = notas(mensagens, estados)
        if anotadas:
            sistema = {'role': 'system', 'content': '\n'.join([sistema['content'], *anotadas])}

    return [sistema, *mensagens[-(JANELA + 1):]]


if __name__ == '__main__':
    estados = ['Acre', 'Pará', 'Mato Grosso', 'Mato Grosso do Sul']
    conversa = nova_conversa('notas')

    for pergunta, resposta in [('Quantos casos no Acre?', '3.199.'), ('E no Pará?', '24.945.'),
                               ('E na região Sul?', '31.445.'), ('E de 10 a 14 anos?', '1.015.')]:
        conversa['mensagens'] += [{'role': 'user', 'content': pergunta},
                                  {'role': 'assistant', 'content': resposta}]

    conversa['mensagens'].append({'role': 'user', 'content': 'Voltando ao primeiro estado que perguntei?'})
    lidas = modelo_le(conversa, {'role': 'system', 'content': '(instruções e fatos)'}, estados)

    print(f"A pessoa vê {len(conversa['mensagens'])} mensagens; o modelo lê {len(lidas)}:")
    for m in lidas:
        print(f"  {m['role']:<9} {m['content']}")