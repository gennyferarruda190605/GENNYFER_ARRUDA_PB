'''
Coleta do SINASC (Ministério da Saúde) via TabNet do DataSUS

Busca os nascidos vivos por UF e idade da mãe, contados pela residência da mãe,
para os anos de 2023, 2024 e 2025. Usar a mesma fonte e o mesmo recorte nos
três anos permite comparar a evolução sem distorções. '''

import html
import json
import re
from pathlib import Path
import requests

BASE = Path(__file__).resolve().parent.parent
PASTA_RAW = BASE / 'data' / 'raw' / 'sinasc'
ARQUIVO_PROCESSED = BASE / 'data' / 'processed' / 'natalidade_anos.json'
ARQUIVO_SAMPLE = BASE / 'data' / 'sample' / 'natalidade_anos_cache.json'

UA = {'User-Agent': 'INFNET_GENNYFER_PB'}

URL = 'http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sinasc/cnv/nvuf.def'
ANOS = [2023, 2024, 2025]


def _montar_formulario(ano: int) -> bytes:
    # O TabNet espera o formulário em latin-1, com os mesmos campos da página
    campos = [
        ('Linha', 'Unidade_da_Federação'),
        ('Coluna', 'Idade_da_mãe'),
        ('Incremento', 'Nascim_p/resid.mãe'),
        ('Arquivos', f'nvuf{str(ano)[2:]}.dbf'),
        ('SRegião', 'TODAS_AS_CATEGORIAS__'),
        ('SUnidade_da_Federação', 'TODAS_AS_CATEGORIAS__'),
        ('SLocal_ocorrência', 'TODAS_AS_CATEGORIAS__'),
        ('SIdade_da_mãe', 'TODAS_AS_CATEGORIAS__'),
        ('formato', 'prn'),
        ('mostre', 'Mostra'),
    ]
    return '&'.join(
        f'{requests.utils.quote(k, encoding="latin-1")}={requests.utils.quote(v, encoding="latin-1")}'
        for k, v in campos
    ).encode('ascii')


def _coletar_ano(ano: int, timeout: int = 120) -> str:
    resposta = requests.post(
        URL,
        data=_montar_formulario(ano),
        headers={**UA, 'Content-Type': 'application/x-www-form-urlencoded'},
        timeout=timeout,
    )
    resposta.raise_for_status()
    pagina = resposta.content.decode('latin-1')

    tabela = re.search(r'<PRE>(.*?)</PRE>', pagina, re.S | re.I)
    if not tabela:
        raise ValueError(f'TabNet não devolveu a tabela de {ano}')

    # Guarda a nota de situação do dado (finais x preliminares) junto do CSV
    texto = html.unescape(re.sub(r'<[^>]+>', ' ', pagina))
    notas = re.findall(r'Dados [^\n]*?extra[çc][ãa]o \d{2}/\d{2}/\d{4}', texto)
    return html.unescape(tabela.group(1)).strip() + '\n\n' + '\n'.join(notas)


def _numero(valor: str) -> int:
    # No TabNet, '-' significa zero
    valor = valor.strip().strip('"')
    return int(valor) if valor.isdigit() else 0


def _processar_ano(ano: int, texto: str) -> list[dict]:
    final_ate = re.search(r'Dados finais dispon[ií]veis at[ée] (\d{4})', texto)
    situacao = 'final' if final_ate and ano <= int(final_ate.group(1)) else 'preliminar'

    linhas = [l.split(';') for l in texto.splitlines() if ';' in l]
    cabecalho = [c.strip('"') for c in linhas[0]]
    col_10_14 = cabecalho.index('10 a 14 anos')
    col_15_19 = cabecalho.index('15 a 19 anos')
    col_total = cabecalho.index('Total')

    registros = []
    for linha in linhas[1:]:
        nome = linha[0].strip('"')
        codigo = nome[:2]
        if not codigo.isdigit():  # ignora a linha "Total" e o rodapé
            continue
        registros.append({
            'ano': ano,
            'id': int(codigo),
            'uf': nome[3:].strip(),
            'faixa_10_a_14': _numero(linha[col_10_14]),
            'faixa_15_a_19': _numero(linha[col_15_19]),
            'total_nascidos': _numero(linha[col_total]),
            'situacao': situacao,
        })
    return registros


def obter_dados() -> list[dict]:
    try:
        dados_limpos = []
        PASTA_RAW.mkdir(parents=True, exist_ok=True)

        for ano in ANOS:
            # Copia do CSV bruto de cada ano na pasta data/raw/sinasc
            texto = _coletar_ano(ano)
            (PASTA_RAW / f'sinasc_resid_mae_{ano}.csv').write_text(texto, encoding='utf-8')
            dados_limpos += _processar_ano(ano, texto)

        ARQUIVO_PROCESSED.parent.mkdir(parents=True, exist_ok=True)
        ARQUIVO_PROCESSED.write_text(json.dumps(dados_limpos, ensure_ascii=False, indent=2), encoding='utf-8')

        # Cópia para cache, caso o TabNet esteja fora do ar
        ARQUIVO_SAMPLE.parent.mkdir(parents=True, exist_ok=True)
        ARQUIVO_SAMPLE.write_text(json.dumps(dados_limpos, ensure_ascii=False, indent=2), encoding='utf-8')

        return dados_limpos

    except Exception as erro:
        print(f'Erro no TabNet ({erro}). Carregando cache local...')

        if ARQUIVO_SAMPLE.exists():
            return json.loads(ARQUIVO_SAMPLE.read_text(encoding='utf-8'))

        print('Nenhum arquivo cache encontrado para uso.')
        return []


if __name__ == '__main__':
    dados = obter_dados()
    if dados:
        print(f'Sucesso! {len(dados)} registros processados e salvos.')
