import streamlit as st
from src.cliente_api import FalhaDaAPI, api_no_ar, consultar_natalidade, endereco_api, enviar_observacao, listar_observacoes
from src.observacoes import UFS

st.header('API do projeto 🔌')


url = endereco_api()

if not api_no_ar(url):
    st.info(f'A API não está no ar em `{url}`')
    st.stop()

st.success(f'API no ar em `{url}` · [documentação interativa]({url}/docs)')


def mostrar_falha(falha: FalhaDaAPI):

    for mensagem in falha.mensagens:

        if falha.status in (409, 503):
            st.warning(mensagem)

        else:
            st.error(mensagem)


# ---------------------------------------------------------------- GET /natalidade
st.divider()
st.subheader('GET · Consultar natalidade')
st.code('GET /natalidade        ·        GET /natalidade/{uf}', language='text')
escolha = st.selectbox('UF (deixe em "Todas" para listar todas)', ['Todas'] + list(UFS), key='api_uf_natalidade')

if st.button('Consultar', key='api_consultar'):
    try:
        resposta = consultar_natalidade(url, None if escolha == 'Todas' else escolha)
    except FalhaDaAPI as falha:
        mostrar_falha(falha)
    else:
        st.json(resposta)


# ---------------------------------------------------------------- POST /observacoes
st.divider()
st.subheader('POST · Enviar observação')
st.code('POST /observacoes', language='text')
st.caption('**Não escreva nomes, telefones nem e-mails**: a API recusa campos além de UF e texto.')

with st.form('api_nova_observacao'):
    uf = st.selectbox('UF', list(UFS))
    texto = st.text_area('Observação', height=120, max_chars=500)
    enviar = st.form_submit_button('Enviar', type='primary')

if enviar:
    try:
        gravada = enviar_observacao(url, uf, texto)
        st.success(f"Observação nº {gravada['id']} recebida em {gravada['recebido_em']}.")
    except FalhaDaAPI as falha:
        mostrar_falha(falha)


# ---------------------------------------------------------------- GET /observacoes
st.divider()
st.subheader('GET · Observações recebidas')
st.code('GET /observacoes', language='text')
filtro = st.selectbox('Filtrar por UF', ['Todas'] + list(UFS), key='api_uf_observacoes')

if st.button('Atualizar lista', key='api_atualizar'):
    try:
        resposta = listar_observacoes(url, None if filtro == 'Todas' else filtro)
    except FalhaDaAPI as falha:
        mostrar_falha(falha)
    else:
        st.caption(f"Fonte: {resposta['fonte']} · {resposta['linhas']} observação(ões)")
        if resposta['dados']:
            st.dataframe(resposta['dados'], hide_index=True)
        else:
            st.info('Nenhuma observação recebida ainda.')
