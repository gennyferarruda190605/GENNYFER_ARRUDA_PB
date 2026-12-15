import json

from src.coleta_api_ibge import obter_dados
from src.coleta_sinasc_tabnet import ARQUIVO_PROCESSED, ARQUIVO_SAMPLE
from src.natalidade import REGIOES, numero, por_regiao, porcento, proporcao_10_a_14, ranking, somar_faixas, total
from src.trechos_scp import fatos_scp

INSTRUCOES = (
    'Você é o assistente do Painel ODS 3, sobre nascidos vivos de mães adolescentes no Brasil. '
    'Responda em português, em no máximo três frases, usando SÓ os fatos abaixo. '
    'Não faça contas: os números já estão calculados. '
    'Os percentuais são participações em um total, e não taxas por habitante. '
    'Se a pergunta se referir a algo dito antes, use a conversa. '
    'Os fatos têm vários anos: diga sempre de que ano é o número. '
    'Se a pergunta não disser o ano, use o mesmo ano de que a conversa vinha falando; '
    'se a conversa ainda não citou ano, use {ano_padrao}, o último com dados finais. '
    'Ao citar {preliminares}, avise que os dados são preliminares. '
    'Se perguntarem o que priorizar, cite o ranking e diga qual critério e qual ano usou. '
    'Sobre causas, riscos, consequências e prevenção, use os trechos da notícia e diga que a fonte é a SCP. '
    'Se a resposta não estiver nos fatos, diga: "O painel não tem esse dado."'
)

FAIXAS = (('faixa_10_a_14', '10 a 14'), ('faixa_15_a_19', '15 a 19'))


# ---------------------------------------------------------------- os dados
def dados_por_ano(linhas_2023: list[dict] | None = None) -> tuple[dict[int, list[dict]], set[int]]:
    '''Os estados de cada ano (SINASC, 2023 a 2025) e os anos preliminares.

    Lê o arquivo gerado por src/coleta_sinasc_tabnet.py. Sem ele, usa só 2023 do IBGE,
    que tem os mesmos números do SINASC para esse ano.'''

    for arquivo in (ARQUIVO_PROCESSED, ARQUIVO_SAMPLE):
        if arquivo.exists():
            registros = json.loads(arquivo.read_text(encoding='utf-8'))
            anos = {}
            for registro in registros:
                anos.setdefault(registro['ano'], []).append(registro)
            preliminares = {r['ano'] for r in registros if r['situacao'] == 'preliminar'}
            return dict(sorted(anos.items())), preliminares

    linhas_2023 = obter_dados() if linhas_2023 is None else linhas_2023
    return ({2023: linhas_2023} if linhas_2023 else {}), set()


def rotulo(ano: int, preliminares: set[int]) -> str:
    return f'{ano} (preliminar)' if ano in preliminares else str(ano)


def variacao(antes: int, depois: int) -> str:
    sentido = 'queda' if depois < antes else 'aumento'
    return f'{sentido} de {porcento(abs(depois - antes), antes)}'


# ---------------------------------------------------------------- os fatos de um ano
def fatos_brasil(linhas: list[dict], ano: str) -> list[str]:

    brasil = somar_faixas(linhas)
    menores, maiores = brasil['faixa_10_a_14'], brasil['faixa_15_a_19']
    todo = total(brasil)

    return [
        f'- Brasil em {ano}: {numero(todo)} nascidos vivos de mães de 10 a 19 anos. '
        f'De 10 a 14 anos: {numero(menores)} ({porcento(menores, todo)}). '
        f'De 15 a 19 anos: {numero(maiores)} ({porcento(maiores, todo)}).'
    ]


def fatos_regioes(linhas: list[dict], ano: str) -> list[str]:

    soma_brasil = total(somar_faixas(linhas))

    return [
        f'- {ano}, {posicao}ª região em total: {nome}, com {numero(total(r))} '
        f'({porcento(total(r), soma_brasil)} do Brasil). '
        f'De 10 a 14 anos: {numero(r["faixa_10_a_14"])} '
        f'({porcento(r["faixa_10_a_14"], total(r))} das mães adolescentes da região). '
        f'De 15 a 19 anos: {numero(r["faixa_15_a_19"])}.'
        for posicao, (nome, r) in enumerate(por_regiao(linhas), start=1)
    ]


def fatos_rankings(linhas: list[dict], ano: str) -> list[str]:

    def lista(escolhidas, valor) -> str:
        return '; '.join(f'{posicao}º {l["uf"]} ({valor(l)})' for posicao, l in enumerate(escolhidas, start=1))

    return [
        f'- {ano}, estados com MAIS casos de 10 a 19 anos: '
        + lista(ranking(linhas, total), lambda l: numero(total(l))) + '.',

        f'- {ano}, estados com MENOS casos de 10 a 19 anos (do menor para o maior): '
        + lista(ranking(linhas, total, maiores=False), lambda l: numero(total(l))) + '.',

        f'- {ano}, estados com MAIS casos de 10 a 14 anos: '
        + lista(ranking(linhas, lambda l: l['faixa_10_a_14']), lambda l: numero(l['faixa_10_a_14'])) + '.',

        f'- {ano}, estados com MAIOR PROPORÇÃO de mães de 10 a 14 anos entre as mães adolescentes: '
        + lista(ranking(linhas, proporcao_10_a_14),
                lambda l: porcento(l['faixa_10_a_14'], total(l))) + '.',
    ]


# ---------------------------------------------------------------- os fatos de todos os anos
def fatos_estados(anos: dict[int, list[dict]], preliminares: set[int]) -> list[str]:
    '''Uma linha por estado, com todos os anos: mais curto que repetir os 27 estados a cada ano.'''

    posicoes = {ano: {l['uf']: p for p, l in enumerate(ranking(linhas, total, len(linhas)), start=1)}
                for ano, linhas in anos.items()}
    por_estado = {}
    for ano, linhas in anos.items():
        for l in linhas:
            por_estado.setdefault((l['uf'], l['id']), {})[ano] = l

    fatos = []
    for (uf, codigo), por_ano in sorted(por_estado.items()):
        partes = [
            f'{rotulo(ano, preliminares)}: {numero(total(l))} casos, {posicoes[ano][uf]}º lugar em total; '
            f'10 a 14 anos: {numero(l["faixa_10_a_14"])} ({porcento(l["faixa_10_a_14"], total(l))} do estado); '
            f'15 a 19 anos: {numero(l["faixa_15_a_19"])}'
            for ano, l in por_ano.items()
        ]
        fatos.append(f'- {uf} (região {REGIOES[codigo // 10]}). ' + '. '.join(partes) + '.')

    return fatos


def fatos_evolucao(anos: dict[int, list[dict]], preliminares: set[int]) -> list[str]:
    '''Como o Brasil e os estados mudaram de um ano para o outro, já calculado.'''

    lista_anos = list(anos)
    if len(lista_anos) < 2:
        return ['- O painel só tem dados de 2023: não há comparação entre anos.']

    brasil = {ano: somar_faixas(linhas) for ano, linhas in anos.items()}
    fatos = []

    for chave, nome in FAIXAS:
        trechos = [
            f'de {rotulo(antes, preliminares)} para {rotulo(depois, preliminares)}, '
            f'foi de {numero(brasil[antes][chave])} para {numero(brasil[depois][chave])} '
            f'({variacao(brasil[antes][chave], brasil[depois][chave])})'
            for antes, depois in zip(lista_anos, lista_anos[1:])
        ]
        primeiro, ultimo = lista_anos[0], lista_anos[-1]
        trechos.append(f'no período todo, {variacao(brasil[primeiro][chave], brasil[ultimo][chave])}')
        fatos.append(f'- Brasil, {nome} anos: ' + '; '.join(trechos) + '.')

    penultimo, ultimo = lista_anos[-2], lista_anos[-1]
    valores = {ano: {l['uf']: l for l in linhas} for ano, linhas in anos.items()}
    for chave, nome in FAIXAS:
        subiram = [uf for uf in sorted(valores[ultimo])
                   if valores[ultimo][uf][chave] > valores[penultimo][uf][chave]]
        fatos.append(
            f'- Estados em que os casos de {nome} anos SUBIRAM de {rotulo(penultimo, preliminares)} para '
            f'{rotulo(ultimo, preliminares)}: {len(subiram)} de {len(valores[ultimo])}: '
            f'{", ".join(subiram) or "nenhum"}.')

    fatos.append('- Fonte dos números: Ministério da Saúde (SINASC), por residência da mãe. '
                 'Não há dados por município.')

    return fatos


def ano_padrao(anos: dict[int, list[dict]], preliminares: set[int]) -> int:
    finais = [ano for ano in anos if ano not in preliminares]
    return max(finais) if finais else max(anos)


def fatos_natalidade(linhas: list[dict] | None = None) -> str:
    '''Os fatos que o modelo lê. "linhas" (2023, IBGE) só é usado se faltar o arquivo do SINASC.'''

    anos, preliminares = dados_por_ano(linhas)
    if not anos:
        return ''

    fatos = []
    for ano, linhas_ano in anos.items():
        texto_ano = rotulo(ano, preliminares)
        fatos += [f'Fatos de {texto_ano}:']
        fatos += fatos_brasil(linhas_ano, texto_ano) + fatos_regioes(linhas_ano, texto_ano)
        fatos += fatos_rankings(linhas_ano, texto_ano)

    fatos += ['Fatos de cada estado, ano a ano:'] + fatos_estados(anos, preliminares)
    fatos += ['Evolução entre os anos:'] + fatos_evolucao(anos, preliminares)

    return '\n'.join(fatos + fatos_scp())


def mensagem_sistema(linhas: list[dict] | None = None) -> dict:
    '''A primeira mensagem de toda conversa: instruções e fatos.'''

    anos, preliminares = dados_por_ano(linhas)
    instrucoes = INSTRUCOES.format(
        ano_padrao=ano_padrao(anos, preliminares) if anos else 2023,
        preliminares=', '.join(map(str, sorted(preliminares))) or 'anos preliminares')

    return {'role': 'system', 'content': f'{instrucoes}\n{fatos_natalidade(linhas)}'}


if __name__ == '__main__':
    print(mensagem_sistema()['content'])
