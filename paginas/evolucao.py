import pandas as pd
import streamlit as st
import plotly.express as px
from comum import carregar_df_anos, regioes_map

df = carregar_df_anos()

ANOS = sorted(df['ano'].unique())
ANOS_PRELIMINARES = sorted(df.loc[df['situacao'] == 'preliminar', 'ano'].unique())

# Cores fixas por entidade: a cor acompanha a região, mesmo quando o filtro muda
CORES_REGIOES = {
    'Norte': '#257de0',
    'Nordeste': '#f47230',
    'Sudeste': '#00b894',
    'Sul': '#f2a600',
    'Centro-Oeste': '#ee7fac',
    'Brasil': '#8a8a8a'}  # cinza neutro, visível no tema claro e no escuro
COR_QUEDA = '#257de0'
COR_ALTA = '#f47230'

# As duas faixas são analisadas lado a lado, cada uma com seus próprios números
FAIXAS = {
    'faixa_10_a_14': '10 a 14 anos',
    'faixa_15_a_19': '15 a 19 anos'}

METRICAS = ['Número de nascidos vivos', '% do total de nascimentos']


def rotulo_ano(ano: int) -> str:
    return f'{ano}*' if ano in ANOS_PRELIMINARES else str(ano)


def formatar(valor: float, percentual: bool) -> str:
    if percentual:
        return f'{valor:.2f}%'.replace('.', ',')
    return f'{valor:,.0f}'.replace(',', '.')


def formatar_variacao(valor: float, percentual: bool) -> str:
    numero = f'{valor:+.1f}'.replace('.', ',')
    return f'{numero} p.p.' if percentual else f'{numero}%'


def agrupar(dados, chave: list[str]):
    # Soma antes de dividir: o % de uma região é o total dela, não a média das UFs
    soma = dados.groupby(chave, as_index=False)[['adolescentes', 'total_nascidos']].sum()
    soma['percentual'] = soma['adolescentes'] / soma['total_nascidos'] * 100
    return soma


st.header('Evolução 2023–2025 📈')
st.markdown(
    'Nascidos vivos de mães adolescentes por ano, segundo a **residência da mãe**, '
    'com as faixas de **10 a 14 anos** e **15 a 19 anos** analisadas separadamente. '
    'Os três anos vêm da mesma fonte (SINASC/Ministério da Saúde), o que permite comparar a evolução.')

if ANOS_PRELIMINARES:
    st.warning(
        f'**\\* {", ".join(map(str, ANOS_PRELIMINARES))}: dados preliminares.** '
        'Os números ainda podem mudar quando o Ministério da Saúde fechar a base.', icon='⚠️')


# Filtros em uma linha, acima dos gráficos
st.session_state.setdefault('evo_metrica', METRICAS[0])
st.session_state.setdefault('evo_regioes', list(regioes_map.values()))

col_metrica, col_regioes = st.columns([1, 2])
with col_metrica:
    metrica = st.radio(
        'Medida', options=METRICAS, key='evo_metrica',
        help='O % do total mostra o peso de cada faixa entre todos os nascimentos do local. '
             'É a melhor medida para comparar estados de tamanhos diferentes.')
with col_regioes:
    regioes_sel = st.multiselect(
        'Regiões', options=list(regioes_map.values()), key='evo_regioes',
        help='Deixe vazio para incluir todas as regiões.')

percentual = metrica == METRICAS[1]
coluna_valor = 'percentual' if percentual else 'adolescentes'
regioes_final = regioes_sel if regioes_sel else list(regioes_map.values())

# Formato longo: uma linha por ano, UF e faixa
dados = df[df['regiao'].isin(regioes_final)].melt(
    id_vars=['ano', 'id', 'uf', 'regiao', 'total_nascidos'],
    value_vars=list(FAIXAS), var_name='faixa', value_name='adolescentes')

st.divider()


# Cartões por ano, uma linha por faixa
st.subheader('Total das regiões selecionadas')

por_ano = agrupar(dados, ['faixa', 'ano']).set_index(['faixa', 'ano'])
for faixa, nome_faixa in FAIXAS.items():
    st.markdown(f'**{nome_faixa}**')
    colunas = st.columns(len(ANOS))
    for i, ano in enumerate(ANOS):
        valor = por_ano.loc[(faixa, ano), coluna_valor]
        delta = None
        if i > 0:
            anterior = por_ano.loc[(faixa, ANOS[i - 1]), coluna_valor]
            variacao = valor - anterior if percentual else (valor / anterior - 1) * 100
            delta = f'{formatar_variacao(variacao, percentual)} vs {ANOS[i - 1]}'
        with colunas[i]:
            # Queda é o resultado desejado, então aparece em verde (delta_color='inverse')
            st.metric(rotulo_ano(ano), formatar(valor, percentual), delta, delta_color='inverse')

st.divider()


# Linha do tempo por região, um gráfico por faixa
st.subheader('Evolução por região')
if percentual and len(regioes_final) > 1:
    st.caption('A linha "Brasil" mostra o % do conjunto de regiões selecionadas.')
if not percentual:
    st.caption('Cada faixa tem sua própria escala: a de 10 a 14 anos é cerca de 20 vezes menor.')

linhas = agrupar(dados, ['faixa', 'ano', 'regiao'])
if percentual and len(regioes_final) > 1:
    # Em números absolutos, o Brasil esmagaria as regiões no mesmo eixo; fica só nos cartões acima
    brasil = agrupar(dados, ['faixa', 'ano'])
    brasil['regiao'] = 'Brasil'
    linhas = pd.concat([linhas, brasil], ignore_index=True)
linhas['ano_rotulo'] = linhas['ano'].map(rotulo_ano)
linhas['valor_texto'] = linhas[coluna_valor].apply(lambda v: formatar(v, percentual))

colunas_graficos = st.columns(len(FAIXAS))
for coluna, (faixa, nome_faixa) in zip(colunas_graficos, FAIXAS.items()):
    grafico_linhas = px.line(
        linhas[linhas['faixa'] == faixa], x='ano_rotulo', y=coluna_valor, color='regiao', markers=True,
        color_discrete_map=CORES_REGIOES, custom_data=['valor_texto'], title=nome_faixa,
        labels={'ano_rotulo': 'Ano', 'regiao': 'Região',
                coluna_valor: '% do total de nascimentos' if percentual else 'Nascidos vivos'})
    grafico_linhas.update_traces(
        line_width=2, marker_size=9,
        hovertemplate='%{x}: <b>%{customdata[0]}</b><extra>%{fullData.name}</extra>')
    # Anos como categorias: sem isso o Plotly lê '2023' como número e descarta o '2025*'
    grafico_linhas.update_xaxes(type='category', categoryorder='array', categoryarray=[rotulo_ano(a) for a in ANOS])
    grafico_linhas.update_layout(hovermode='x unified', height=420, legend_title_text='')
    with coluna:
        st.plotly_chart(grafico_linhas, use_container_width=True)

st.divider()


# Ranking de variação por UF, um por faixa
st.subheader('Quem melhorou e quem piorou')

comparacoes = [(a, b) for i, a in enumerate(ANOS) for b in ANOS[i + 1:]]
opcoes_comparacao = [f'{rotulo_ano(a)} → {rotulo_ano(b)}' for a, b in comparacoes]
# Padrão: primeiro ano → último ano
padrao = opcoes_comparacao[comparacoes.index((ANOS[0], ANOS[-1]))]
if st.session_state.get('evo_comparacao') not in opcoes_comparacao:
    st.session_state.evo_comparacao = padrao

comparacao = st.radio('Comparar', options=opcoes_comparacao, key='evo_comparacao', horizontal=True)
ano_inicio, ano_fim = comparacoes[opcoes_comparacao.index(comparacao)]
unidade = 'p.p.' if percentual else '%'

st.caption(
    'Variação em pontos percentuais (p.p.) do peso de cada faixa no total de nascimentos.' if percentual
    else 'Variação percentual do número de nascidos vivos em cada faixa.')

por_uf = agrupar(dados, ['faixa', 'ano', 'uf'])
tabelas_faixa = {}

colunas_ranking = st.columns(len(FAIXAS))
for coluna, (faixa, nome_faixa) in zip(colunas_ranking, FAIXAS.items()):
    tabela_uf = por_uf[por_uf['faixa'] == faixa].pivot(index='uf', columns='ano', values=coluna_valor)
    if percentual:
        tabela_uf['variacao'] = tabela_uf[ano_fim] - tabela_uf[ano_inicio]
    else:
        tabela_uf['variacao'] = (tabela_uf[ano_fim] / tabela_uf[ano_inicio] - 1) * 100
    tabelas_faixa[faixa] = tabela_uf

    ranking = tabela_uf.reset_index().sort_values('variacao')
    ranking['sentido'] = ranking['variacao'].apply(lambda v: 'Queda' if v < 0 else 'Alta')
    ranking['variacao_texto'] = ranking['variacao'].apply(lambda v: formatar_variacao(v, percentual))
    ranking['inicio_texto'] = ranking[ano_inicio].apply(lambda v: formatar(v, percentual))
    ranking['fim_texto'] = ranking[ano_fim].apply(lambda v: formatar(v, percentual))

    grafico_ranking = px.bar(
        ranking, x='variacao', y='uf', orientation='h', color='sentido',
        color_discrete_map={'Queda': COR_QUEDA, 'Alta': COR_ALTA}, title=nome_faixa,
        text='variacao_texto', custom_data=['inicio_texto', 'fim_texto', 'variacao_texto'],
        labels={'variacao': f'Variação ({unidade})', 'uf': '', 'sentido': ''})
    grafico_ranking.update_traces(
        textposition='outside', cliponaxis=False, marker_line_width=0,
        hovertemplate=(
            f'<b>%{{y}}</b><br>{rotulo_ano(ano_inicio)}: %{{customdata[0]}}'
            f'<br>{rotulo_ano(ano_fim)}: %{{customdata[1]}}'
            '<br>Variação: %{customdata[2]}<extra></extra>'))
    grafico_ranking.update_layout(
        height=max(350, 28 * len(ranking)), bargap=0.25, legend_title_text='',
        # O Plotly desenha a lista de baixo para cima: invertida, a maior queda fica no topo
        yaxis={'categoryorder': 'array', 'categoryarray': ranking['uf'].tolist()[::-1]})
    # Folga nas pontas do eixo para os rótulos não encostarem no nome das UFs
    minimo, maximo = min(ranking['variacao'].min(), 0), max(ranking['variacao'].max(), 0)
    folga = (maximo - minimo) * 0.25
    grafico_ranking.update_xaxes(range=[minimo - folga if minimo < 0 else 0, maximo + folga if maximo > 0 else 0])
    grafico_ranking.add_vline(x=0, line_width=1, line_color='#c2c2c2')

    maior_queda = ranking.iloc[0]
    maior_alta = ranking.iloc[-1]
    with coluna:
        st.plotly_chart(grafico_ranking, use_container_width=True)
        st.info(
            f'**Maior queda:** {maior_queda["uf"]} ({maior_queda["variacao_texto"]})  \n'
            f'**{"Maior alta" if maior_alta["variacao"] > 0 else "Menor queda"}:** '
            f'{maior_alta["uf"]} ({maior_alta["variacao_texto"]})')

st.divider()


# Tabela completa e download
st.subheader('Tabela de dados 📋')

partes = []
for faixa, nome_faixa in FAIXAS.items():
    parte = tabelas_faixa[faixa].copy()
    parte.columns = [f'{nome_faixa} · {rotulo_ano(a)}' for a in ANOS] + [f'{nome_faixa} · Variação {comparacao} ({unidade})']
    partes.append(parte)
tabela = pd.concat(partes, axis=1).reset_index().rename(columns={'uf': 'UF'}).sort_values('UF')

formato_valor = st.column_config.NumberColumn(format='%.2f%%' if percentual else '%d')
formato_variacao = st.column_config.NumberColumn(format='%+.1f')
st.dataframe(
    tabela, hide_index=True, use_container_width=True,
    column_config={c: (formato_variacao if 'Variação' in c else formato_valor) for c in tabela.columns[1:]})

st.download_button(
    'Baixar tabela (CSV) ⬇️',
    data=tabela.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig'),
    file_name=f'evolucao_maes_adolescentes_{ano_inicio}_{ano_fim}.csv',
    mime='text/csv')

st.caption(
    'Fonte: MS/SVSA/CGIAE — Sistema de Informações sobre Nascidos Vivos (SINASC), '
    'consultado via TabNet/DataSUS. Contagem por residência da mãe.')
