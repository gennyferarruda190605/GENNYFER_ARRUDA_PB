from src.coleta_api_ibge import obter_dados
from src.natalidade import REGIOES, numero, por_regiao, porcento, proporcao_10_a_14, ranking, somar_faixas, total, valores_2024
from src.trechos_scp import fatos_scp

INSTRUCOES = (
    'Você é o assistente do Painel ODS 3, sobre nascidos vivos de mães adolescentes no Brasil. '
    'Responda em português, em no máximo três frases, usando SÓ os fatos abaixo. '
    'Não faça contas: os números já estão calculados. '
    'Os percentuais são participações em um total, e não taxas por habitante. '
    'Se a pergunta se referir a algo dito antes, use a conversa. '
    'Se perguntarem o que priorizar, cite o ranking e diga qual critério usou. '
    'Sobre causas, riscos, consequências e prevenção, use os trechos da notícia e diga que a fonte é a SCP. '
    'Se a resposta não estiver nos fatos, diga: "O painel não tem esse dado."'
)


def fatos_brasil(linhas: list[dict]) -> list[str]:

    brasil = somar_faixas(linhas)
    menores, maiores = brasil['faixa_10_a_14'], brasil['faixa_15_a_19']
    todo = total(brasil)

    return [
        f'- Brasil em 2023 (IBGE): {numero(todo)} nascidos vivos de mães de 10 a 19 anos. '
        f'De 10 a 14 anos: {numero(menores)} ({porcento(menores, todo)}). '
        f'De 15 a 19 anos: {numero(maiores)} ({porcento(maiores, todo)}).'
    ]


def fatos_regioes(linhas: list[dict]) -> list[str]:

    soma_brasil = total(somar_faixas(linhas))

    return [
        f'- {posicao}ª região em total: {nome}, com {numero(total(r))} '
        f'({porcento(total(r), soma_brasil)} do Brasil). '
        f'De 10 a 14 anos: {numero(r["faixa_10_a_14"])} '
        f'({porcento(r["faixa_10_a_14"], total(r))} das mães adolescentes da região). '
        f'De 15 a 19 anos: {numero(r["faixa_15_a_19"])}.'
        for posicao, (nome, r) in enumerate(por_regiao(linhas), start=1)
    ]


def fatos_rankings(linhas: list[dict]) -> list[str]:

    def lista(escolhidas, valor) -> str:
        return '; '.join(f'{posicao}º {l["uf"]} ({valor(l)})' for posicao, l in enumerate(escolhidas, start=1))

    return [
        '- Estados com MAIS casos de 10 a 19 anos: '
        + lista(ranking(linhas, total), lambda l: numero(total(l))) + '.',

        '- Estados com MENOS casos de 10 a 19 anos (do menor para o maior): '
        + lista(ranking(linhas, total, maiores=False), lambda l: numero(total(l))) + '.',

        '- Estados com MAIS casos de 10 a 14 anos: '
        + lista(ranking(linhas, lambda l: l['faixa_10_a_14']), lambda l: numero(l['faixa_10_a_14'])) + '.',

        '- Estados com MAIOR PROPORÇÃO de mães de 10 a 14 anos entre as mães adolescentes: '
        + lista(ranking(linhas, proporcao_10_a_14),
                lambda l: porcento(l['faixa_10_a_14'], total(l))) + '.',
    ]


def fatos_estados(linhas: list[dict]) -> list[str]:

    soma_brasil = total(somar_faixas(linhas))
    ordem = ranking(linhas, total, len(linhas))

    return [
        f'- {l["uf"]} (região {REGIOES[l["id"] // 10]}): {numero(total(l))} casos, '
        f'{posicao}º lugar em total, {porcento(total(l), soma_brasil)} do Brasil. '
        f'De 10 a 14 anos: {numero(l["faixa_10_a_14"])} '
        f'({porcento(l["faixa_10_a_14"], total(l))} do estado). '
        f'De 15 a 19 anos: {numero(l["faixa_15_a_19"])}.'
        for posicao, l in enumerate(ordem, start=1)
    ]


#------------------------------------------------------------------------------------------------------------------------------

def fatos_2024(linhas: list[dict]) -> list[str]:
    '''Compara o total de 2023 (IBGE) com os números de 2024 do texto coletado da UNFPA.'''

    valores = valores_2024()
    if not valores:
        return []

    brasil = somar_faixas(linhas)
    fatos = []

    for chave, rotulo in (('faixa_10_a_14', '10 a 14'), ('faixa_15_a_19', '15 a 19')):
        antes, agora = brasil[chave], valores[chave]
        sentido = 'queda' if agora < antes else 'aumento'
        fatos.append(
            f'- Brasil, {rotulo} anos: {numero(antes)} em 2023 (IBGE) e {numero(agora)} em 2024 '
            f'(Ministério da Saúde/SINASC, citado pela UNFPA): {sentido} aproximada de '
            f'{numero(abs(agora - antes))} ({porcento(abs(agora - antes), antes)}). As fontes são diferentes.'
        )

    fatos.append('- Não há dados de 2024 por estado nem por região.')

    return fatos


def fatos_natalidade(linhas: list[dict] | None = None) -> str:

    linhas = obter_dados() if linhas is None else linhas
    if not linhas:
        return ''

    return '\n'.join(
        fatos_brasil(linhas)
        + fatos_regioes(linhas)
        + fatos_rankings(linhas)
        + fatos_estados(linhas)
        + fatos_2024(linhas)
        + fatos_scp()
    )


def mensagem_sistema(linhas: list[dict] | None = None) -> dict:
    '''A primeira mensagem de toda conversa: instruções e fatos.'''

    return {'role': 'system', 'content': f'{INSTRUCOES}\n{fatos_natalidade(linhas)}'}


if __name__ == '__main__':
    print(mensagem_sistema()['content'])
