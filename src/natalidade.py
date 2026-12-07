import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ARQUIVO_UNFPA = BASE / 'data' / 'processed' / 'texto_unfpa.txt'

# O primeiro número do código da UF no IBGE indica a região
REGIOES = {1: 'Norte', 2: 'Nordeste', 3: 'Sudeste', 4: 'Sul', 5: 'Centro-Oeste'}



def numero(valor: int) -> str:
    return f'{valor:,}'.replace(',', '.')


def porcento(parte: int, total) -> str:
    return f'{parte / total * 100 if total else 0:.1f}%'.replace('.', ',')


def total(linha: dict) -> int:
    return linha['faixa_10_a_14'] + linha['faixa_15_a_19']


def proporcao_10_a_14(linha: dict) -> float:
    return linha['faixa_10_a_14'] / total(linha) if total(linha) else 0


def ranking(linhas: list[dict], criterio, quantidade: int = 5, maiores: bool = True) -> list[dict]:
    return sorted(linhas, key=criterio, reverse=maiores)[:quantidade]


def somar_faixas(linhas: list[dict]) -> dict:

    return {
        'faixa_10_a_14': sum(l['faixa_10_a_14'] for l in linhas),
        'faixa_15_a_19': sum(l['faixa_15_a_19'] for l in linhas),
    }


def por_regiao(linhas: list[dict]) -> list[tuple[str, dict]]:
    '''A soma de cada região, da que tem mais casos para a que tem menos.'''

    grupos = {}
    for linha in linhas:
        grupos.setdefault(REGIOES[linha['id'] // 10], []).append(linha)

    somas = {nome: somar_faixas(estados) for nome, estados in grupos.items()}

    return sorted(somas.items(), key=lambda item: total(item[1]), reverse=True)


# ---------------------------------------------------------------- segunda fonte: UNFPA
def valores_2024() -> dict:
    '''Os totais de 2024 citados no texto coletado da UNFPA, ou um dicionário vazio.'''

    if not ARQUIVO_UNFPA.exists():
        return {}

    achado = re.search(
        r'registrou ([\d.]+) nascimentos entre adolescentes de 15 a 19 anos e ([\d.]+) nascimentos',
        ARQUIVO_UNFPA.read_text(encoding='utf-8'),
    )
    if not achado:
        return {}

    return {
        'faixa_15_a_19': int(achado.group(1).replace('.', '')),
        'faixa_10_a_14': int(achado.group(2).replace('.', '')),
    }


if __name__ == '__main__':
    from src.coleta_api_ibge import obter_dados

    linhas = obter_dados()

    print('Brasil 2023:', somar_faixas(linhas))
    for nome, soma in por_regiao(linhas):
        print(f'  {nome}: {numero(total(soma))}')
    print('Brasil 2024:', valores_2024())