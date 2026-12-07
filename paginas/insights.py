import json
from collections import Counter

import plotly.express as px
import streamlit as st

from comum import carregar_df
from src.bancada import ESCOLHA, carregar_banco
from src.cliente_api import FalhaDaAPI, abrir_conversa, apagar_conversa, api_no_ar, endereco_api, perguntar
from src.natalidade import BASE, numero, por_regiao, porcento, proporcao_10_a_14, ranking, total, valores_2024
from src.trechos_scp import trechos_scp

PASTA = BASE / 'data' / 'analisador'


ESCURO = st.context.theme.type == 'dark'
CORES = ['#3987e5', '#d95926', '#199e70'] if ESCURO else ['#2a78d6', '#eb6834', '#1baf7a']
COR_DA_MEMORIA = {'notas': CORES[0], 'janela': CORES[1], 'inteira': CORES[2]}

CRITERIOS = {
    'Casos de 10 a 14 anos': lambda l: l['faixa_10_a_14'],
    'Proporção de 10 a 14 anos (%)': lambda l: round(proporcao_10_a_14(l) * 100, 1),
    'Total de casos de 10 a 19 anos': total,
}

CATEGORIAS = {
    'educacao': 'Educação',
    'saude': 'Saúde',
    'assistencia_social': 'Assistência social',
    'violencia': 'Violência e proteção',
    'politica_publica': 'Política pública',
    'outro': 'Outro assunto',
}


def ler_json(nome: str, vazio):

    arquivo = PASTA / nome
    if not arquivo.exists():
        return vazio
    return json.loads(arquivo.read_text(encoding='utf-8'))


def barras(nomes: list[str], valores: list, textos: list[str], titulo: str):
    '''Barras deitadas de uma série só, com o valor escrito na ponta.'''

    figura = px.bar(x=valores, y=nomes, orientation='h', text=textos, labels={'x': titulo, 'y': ''})
    figura.update_traces(marker_color=CORES[0], textposition='outside', cliponaxis=False,
                         hovertemplate='%{y}: %{text}<extra></extra>')
    figura.update_yaxes(autorange='reversed')
    figura.update_layout(height=max(260, 30 * len(nomes) + 90), margin={'l': 0, 'r': 70, 't': 10, 'b': 0},
                         bargap=0.35, barcornerradius=4)

    return figura


st.header('Do dado ao insight 🔄')
st.caption('O ciclo do projeto, o que os dados mostram e como os modelos de IA se saíram.')

dados = carregar_df()

if len(dados) == 0:
    st.error('Não há dados carregados.')
    st.stop()

linhas = dados.to_dict('records')

aba_ciclo, aba_dados, aba_ia, aba_conclusao = st.tabs(
    ['1. Ciclo do projeto', '2. O que os dados mostram', '3. Resultados da IA', '4. Conclusão'])


# ---------------------------------------------------------------- 1. o ciclo
with aba_ciclo:
    st.table([
        {'Etapa': '1. Coleta', 'O que foi feito': 'API do IBGE, web scraping (SCP e UNFPA), CSV enviado e '
         'observações recebidas pela API', 'Onde': 'src/ e api/'},
        {'Etapa': '2. Processamento', 'O que foi feito': 'Números convertidos, região e total por estado, cópia '
         'local para quando a fonte falha', 'Onde': 'src/coleta_api_ibge.py e comum.py'},
        {'Etapa': '3. Análise', 'O que foi feito': 'Totais, rankings e proporções calculados em Python',
         'Onde': 'src/natalidade.py'},
        {'Etapa': '4. IA', 'O que foi feito': 'Classificação de textos (modelo local) e conversa com memória '
         '(API gratuita)', 'Onde': 'src/classificador.py, src/trechos_scp.py, src/memoria.py e '
         'src/motores_conversa.py'},
        {'Etapa': '5. Avaliação', 'O que foi feito': '30 frases para o classificador e 10 perguntas por memória',
         'Onde': 'data/analisador/'},
        {'Etapa': '6. Apresentação', 'O que foi feito': 'Painel em Streamlit e API em FastAPI',
         'Onde': 'paginas/ e api/'},
    ])


# ---------------------------------------------------------------- 2. os dados
with aba_dados:
    menores = sum(l['faixa_10_a_14'] for l in linhas)
    maiores = sum(l['faixa_15_a_19'] for l in linhas)

    coluna_total, coluna_menores, coluna_maiores = st.columns(3)
    coluna_total.metric('Mães de 10 a 19 anos (2023)', numero(menores + maiores))
    coluna_menores.metric('De 10 a 14 anos (2023)', numero(menores))
    coluna_maiores.metric('De 15 a 19 anos (2023)', numero(maiores))

    ano_seguinte = valores_2024()

    if ano_seguinte:
        _, coluna_menores, coluna_maiores = st.columns(3)
        for coluna, chave, antes, rotulo in ((coluna_menores, 'faixa_10_a_14', menores, '10 a 14'),
                                             (coluna_maiores, 'faixa_15_a_19', maiores, '15 a 19')):
            agora = ano_seguinte[chave]
            sinal = '-' if agora < antes else '+'
            coluna.metric(f'De {rotulo} anos (2024)', numero(agora),
                          delta=f'{sinal}{porcento(abs(agora - antes), antes)}', delta_color='inverse')
        st.caption('2024: Ministério da Saúde (SINASC), citado pela UNFPA. 2023: IBGE. Como as fontes são '
                   'diferentes, a variação é aproximada.')

    st.subheader('Onde priorizar?')
    criterio = st.radio('Critério', list(CRITERIOS), horizontal=True, key='criterio_prioridade')

    st.session_state.setdefault('quantidade_prioridade', 10)
    quantidade = st.slider('Quantos estados mostrar', 5, 27, key='quantidade_prioridade')

    valor = CRITERIOS[criterio]
    escolhidos = ranking(linhas, valor, quantidade)
    textos = [f'{valor(l)}%'.replace('.', ',') if '%' in criterio else numero(valor(l)) for l in escolhidos]

    st.plotly_chart(barras([l['uf'] for l in escolhidos], [valor(l) for l in escolhidos], textos, criterio),
                    width='stretch')

    por_quantidade = ranking(linhas, CRITERIOS['Casos de 10 a 14 anos'])
    por_proporcao = ranking(linhas, proporcao_10_a_14)
    nos_dois = [l['uf'] for l in por_quantidade if l in por_proporcao]
    primeiro_q, primeiro_p = por_quantidade[0], por_proporcao[0]

    st.success(
        f"Na faixa de **10 a 14 anos**, **{primeiro_q['uf']}** lidera em quantidade "
        f"({numero(primeiro_q['faixa_10_a_14'])} casos) e **{primeiro_p['uf']}** lidera em proporção "
        f"({porcento(primeiro_p['faixa_10_a_14'], total(primeiro_p))} das mães adolescentes do estado). "
        f"Entre os cinco primeiros nos **dois** critérios: **{', '.join(nos_dois) or 'nenhum estado'}**."
    )
    st.caption('Calculado pelo painel em Python, sem IA. A proporção não é uma taxa por habitante.')

    st.subheader('E por região?')
    regioes = por_regiao(linhas)
    maior_total = regioes[0]
    maior_proporcao = max(regioes, key=lambda regiao: proporcao_10_a_14(regiao[1]))

    st.plotly_chart(barras([nome for nome, _ in regioes], [total(soma) for _, soma in regioes],
                           [numero(total(soma)) for _, soma in regioes], 'Total de casos de 10 a 19 anos'),
                    width='stretch')
    st.success(
        f"**{maior_total[0]}** tem mais casos ({numero(total(maior_total[1]))}; "
        f"{porcento(total(maior_total[1]), menores + maiores)} do Brasil). **{maior_proporcao[0]}** tem a maior "
        f"proporção de mães de 10 a 14 anos "
        f"({porcento(maior_proporcao[1]['faixa_10_a_14'], total(maior_proporcao[1]))} das mães adolescentes da região)."
    )
    st.dataframe(
        [{'Região': nome, '10 a 14': soma['faixa_10_a_14'], '15 a 19': soma['faixa_15_a_19'], 'Total': total(soma),
          '% de 10 a 14': round(proporcao_10_a_14(soma) * 100, 1)} for nome, soma in regioes],
        width='stretch', hide_index=True)

    st.subheader('O que a notícia acrescenta aos números')
    trechos = trechos_scp()

    if not trechos:
        st.info('Os trechos da notícia não foram encontrados. Rode a coleta: `python -m src.coleta_web_scp`')

    else:
        st.write('Os números mostram **onde** estão os casos. A notícia coletada ajuda a explicar causas, riscos, '
                 'consequências e prevenção, e é o que o assistente lê sobre esses assuntos.')
        with st.expander(f'Ver os {len(trechos)} trechos usados pelo assistente'):
            st.table([{'Assunto': assunto.capitalize(), 'Trecho': f'{frase}.'} for assunto, frase in trechos])
        st.caption('Fonte: Sociedade Catarinense de Pediatria (SCP), coletada por web scraping.')

    st.subheader('Recomendação do assistente 🤖')
    url = endereco_api()

    if not api_no_ar(url):
        st.info(f'Para pedir uma recomendação, rode a API em outro terminal: `python -m uvicorn api.main:app` '
                f'(endereço esperado: `{url}`).')

    elif st.button('Pedir recomendação ao modelo', type='primary', help='Gasta um pedido da API gratuita.'):
        pergunta = (f'Pelo ranking do critério "{criterio}", quais estados priorizar em saúde reprodutiva e educação sexual, e por quê?')
        conversa = None
        try:
            conversa = abrir_conversa(url, 'janela')
            with st.spinner('O modelo está lendo os fatos...'):
                resposta = perguntar(url, conversa['id'], pergunta)
            st.session_state['recomendacao'] = {'criterio': criterio, **resposta}
        except FalhaDaAPI as falha:
            st.session_state.pop('recomendacao', None)
            st.warning(' '.join(falha.mensagens))
        finally:
            # A conversa só serviu para este pedido: não precisa ficar guardada
            if conversa:
                try:
                    apagar_conversa(url, conversa['id'])
                except FalhaDaAPI:
                    pass

    recomendacao = st.session_state.get('recomendacao')

    if recomendacao:
        st.markdown(recomendacao['resposta'])
        st.caption(f"Critério: {recomendacao['criterio']} · {recomendacao['modelo']} · "
                   f"{recomendacao['segundos']:.1f} s")
        st.warning('Sugestão de um modelo de linguagem, a partir dos fatos do painel. Confira os números; '
                   'a decisão é de pessoas.')

    st.page_link('paginas/conversa.py', label='Fazer outras perguntas na conversa', icon='💬')


# ---------------------------------------------------------------- 3. os modelos
with aba_ia:
    st.subheader('Conversa: qual memória usar?')
    resultados = ler_json('avaliacao_conversa.json', {})

    if not resultados:
        st.info('Ainda não há medidas. Rode: `python -m src.teste_conversa notas`')

    else:
        resumo = []
        for tipo, medida in resultados.items():
            itens = medida['itens']
            tempos = sorted(item['segundos'] for item in itens)
            meio = len(tempos) // 2
            mediana = tempos[meio] if len(tempos) % 2 else (tempos[meio - 1] + tempos[meio]) / 2
            resumo.append({'Memória': tipo,
                           'Acertos': f"{sum(item['certo'] for item in itens)} de {len(itens)}",
                           'Tokens na 1ª pergunta': itens[0]['tokens_entrada'],
                           'Tokens na última': itens[-1]['tokens_entrada'],
                           'Tempo mediano (s)': round(mediana, 1)})
        st.dataframe(resumo, width='stretch', hide_index=True)

        pontos = [{'Pergunta': item['numero'], 'Tokens de entrada': item['tokens_entrada'], 'Memória': tipo}
                  for tipo, medida in resultados.items() for item in medida['itens']]
        figura = px.line(pontos, x='Pergunta', y='Tokens de entrada', color='Memória', markers=True,
                         color_discrete_map=COR_DA_MEMORIA, title='Quanto o modelo lê a cada pergunta')
        figura.update_traces(line={'width': 2}, marker={'size': 8})
        figura.update_xaxes(dtick=1)
        figura.update_layout(hovermode='x unified', legend={'orientation': 'h', 'y': -0.25})
        st.plotly_chart(figura, width='stretch')

        st.caption('A memória padrão é a de notas: o Python anota os estados, as regiões e as faixas já '
                   'perguntados, sem pedido extra ao modelo. Resultado de uma rodada, com conferência '
                   'automática.')

        with st.expander('Respostas que não passaram na conferência'):
            erros = [(tipo, item) for tipo, medida in resultados.items() for item in medida['itens']
                     if not item['certo']]
            for tipo, item in erros:
                st.markdown(f"**{tipo}, pergunta {item['numero']}:** {item['pergunta']}")
                st.markdown(f"> {item['resposta']}")
                st.caption(f"Esperado na resposta: {', '.join(item['esperado'])}")
            if not erros:
                st.write('Nenhuma.')

        with st.expander('Todas as perguntas e respostas do teste'):
            st.dataframe(
                [{'Memória': tipo, 'Nº': item['numero'], 'Pergunta': item['pergunta'],
                  'Resposta': item['resposta'], 'Passou': 'sim' if item['certo'] else 'não'}
                 for tipo, medida in resultados.items() for item in medida['itens']],
                width='stretch', hide_index=True)

    st.subheader('Classificador de textos: qual modelo local?')
    avaliacoes = ler_json('avaliacao.json', [])

    if not avaliacoes:
        st.info('Ainda não há medidas. Rode: `python -m src.bancada`')

    else:
        nomes = [a['modelo'].split('/')[-1] + (' (escolhido)' if a['modelo'] == ESCOLHA['modelo'] else '')
                 for a in avaliacoes]
        st.plotly_chart(
            barras(nomes, [a['acertos'] for a in avaliacoes],
                   [f"{a['acertos']} de {a['total']}" for a in avaliacoes], 'Acertos'),
            width='stretch')

        st.markdown('**Custo de cada modelo, no computador local**')
        st.dataframe(
            [{'Modelo': nome, 'Acertos': f"{a['acertos']} de {a['total']}", 'Tempo por texto (s)': a['s_por_texto'],
              'Memória dos pesos (MB)': a['pesos_mb']} for nome, a in zip(nomes, avaliacoes)],
            width='stretch', hide_index=True)
        st.page_link('paginas/analisador.py', label='Classificar um texto', icon='🏷️')

        escolhido = next((a for a in avaliacoes if a['modelo'] == ESCOLHA['modelo']), None)

        if escolhido:
            frases = Counter(item['categoria'] for item in carregar_banco())
            errados = Counter(erro['esperada'] for erro in escolhido['erros'])
            categorias = sorted(frases, key=lambda c: frases[c] - errados[c], reverse=True)

            st.markdown('**Modelo escolhido, desempenho por categoria**')
            st.plotly_chart(
                barras([CATEGORIAS.get(c, c) for c in categorias],
                       [frases[c] - errados[c] for c in categorias],
                       [f'{frases[c] - errados[c]} de {frases[c]}' for c in categorias], 'Acertos'),
                width='stretch')
            st.warning('O classificador erra principalmente em violência e em outros assuntos: '
                       'não serve para triagem de casos.')


# ---------------------------------------------------------------- 4. a conclusão
with aba_conclusao:
    brasil = menores + maiores
    lider = ranking(linhas, total, 1)[0]

    st.subheader('Resposta à pergunta do projeto')
    st.markdown(
        f"- **Maior número de casos (10 a 19 anos):** {lider['uf']}, com {numero(total(lider))} "
        f"({porcento(total(lider), brasil)} do Brasil).\n"
        f"- **Maior número de 10 a 14 anos:** {primeiro_q['uf']}, com {numero(primeiro_q['faixa_10_a_14'])} casos.\n"
        f"- **Maior proporção de 10 a 14 anos:** {primeiro_p['uf']}, com "
        f"{porcento(primeiro_p['faixa_10_a_14'], total(primeiro_p))} das mães adolescentes do estado.\n"
        f"- **Por região:** {maior_total[0]} em número de casos e {maior_proporcao[0]} em proporção de 10 a 14 anos."
    )

    st.subheader('Recomendação')
    destaque = (f"**{', '.join(nos_dois)}**, entre os cinco primeiros em quantidade e em proporção"
                if nos_dois else f"**{primeiro_q['uf']}** e **{primeiro_p['uf']}**")
    st.info(
        f"Para a faixa de 10 a 14 anos, dar atenção prioritária a {destaque}. "
        f"Considerar também **{primeiro_q['uf']}** pela quantidade e **{primeiro_p['uf']}** pela proporção. "
        "Como ações, a notícia da SCP aponta educação em saúde, acesso a métodos contraceptivos e trabalho "
        "conjunto entre saúde, educação e assistência social."
    )
    st.caption('Recomendação montada pelo painel a partir dos rankings. Serve de apoio: a decisão é de pessoas.')

    st.subheader('Como a IA contribui')
    notas = ler_json('avaliacao_conversa.json', {}).get('notas')
    medida = (f" No último teste da memória de notas, {sum(item['certo'] for item in notas['itens'])} de "
              f"{len(notas['itens'])} respostas passaram na conferência." if notas else '')
    st.markdown(
        "- A **conversa com memória** permite perguntar sobre os dados em linguagem comum e continuar o assunto, "
        f"sem que a pessoa precise procurar nos gráficos.{medida}\n"
        "- O **classificador local** sugere o tema de um texto, como apoio à leitura."
    )

    st.subheader('ODS e ESG 💚🌱')
    st.markdown(
        '- **ODS 3, meta 3.7:** os rankings apontam onde ampliar o acesso à saúde sexual e reprodutiva.\n'
        '- **ODS 1, 4 e 8:** a gravidez na adolescência se relaciona com pobreza, interrupção dos estudos e '
        'dificuldade de entrar no mercado de trabalho.\n'
        '- **ESG, dimensão Social:** saúde, educação e proteção de adolescentes.\n'
        '- **ESG, Governança:** fontes citadas, aviso sobre dados pessoais e revisão humana.'
    )

    st.subheader('Limites')
    st.warning(
        '- Os números são contagens e proporções, não taxas por habitante.\n'
        '- Os dados por estado são de 2023; a comparação com 2024 usa outra fonte.\n'
        '- Os modelos podem errar, e os testes são pequenos.\n'
        '- A conversa depende de internet, de um serviço externo e de um limite diário de pedidos.'
    )
