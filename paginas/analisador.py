import streamlit as st
from src.cliente_api import FalhaDaAPI, analisar_texto, api_no_ar, endereco_api, listar_observacoes


NOMES = {
    'educacao': 'Educação',
    'saude': 'Saúde',
    'assistencia_social': 'Assistência social',
    'violencia': 'Violência e proteção',
    'politica_publica': 'Política pública',
    'outro': 'Outro assunto',
}

st.header('Classificador de textos 🏷️')
st.caption('Escreva um texto sobre gravidez na adolescência e a API sugere o **tema**. '
           'O modelo de linguagem roda no computador da API, sem enviar o texto para a internet.')

url = endereco_api()

if not api_no_ar(url):
    st.info(f'A API não está no ar em `{url}`. Rode em outro terminal: `python -m uvicorn api.main:app`')
    st.stop()


try:
    observacoes = listar_observacoes(url)['dados']
except FalhaDaAPI:
    observacoes = []

opcoes = {'(escrever um texto)': ''}
for o in observacoes:
    opcoes[f"nº {o['id']} · {o['uf']}: {o['texto'][:60]}"] = o['texto']

escolha = st.selectbox('Usar uma observação recebida', list(opcoes), key='analise_origem')

with st.form('classificar'):
    texto = st.text_area('Texto', value=opcoes[escolha], height=140, max_chars=2000)
    enviar = st.form_submit_button('Classificar', type='primary')

if enviar:
    try:
        with st.spinner('O modelo está analisando o texto...'):
            resposta = analisar_texto(url, texto)

    except FalhaDaAPI as falha:
        for mensagem in falha.mensagens:
            if falha.status == 503:
                st.warning(mensagem)
            else:
                st.error(mensagem)

    else:
        coluna_tema, coluna_nota = st.columns(2)
        coluna_tema.metric('Tema sugerido', NOMES[resposta['categoria_sugerida']])
        coluna_nota.metric('Confiança', f"{resposta['confianca']:.0%}")

        notas = [{'tema': NOMES[c], 'nota': nota} for c, nota in resposta['probabilidades'].items()]
        st.bar_chart(notas, x='tema', y='nota', horizontal=True)

        st.warning(resposta['aviso'])
        st.caption(f"Análise: {resposta['tipo_analise']} · motor: {resposta['motor']}")
