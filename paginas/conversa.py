import streamlit as st
from comum import carregar_df
from src.cliente_api import FalhaDaAPI, abrir_conversa, apagar_conversa, api_no_ar, endereco_api, ler_conversa, perguntar
from src.conversa import fatos_natalidade

MEMORIAS = {
    'Notas: as 4 últimas mensagens e os estados, regiões e faixas já perguntados': 'notas',
    'Janela: só as 4 últimas mensagens': 'janela',
    'Inteira: tudo, até 20 mensagens': 'inteira',
}


def esquecer_conversa() -> None:

    st.session_state['conversa_id'] = None
    if 'conversa' in st.query_params:
        del st.query_params['conversa']


st.header('Conversa com os dados 💬🤖')
st.caption('Pergunte sobre os nascidos vivos de mães adolescentes e continue a conversa. O painel faz as contas, o modelo de linguagem só conversa.')

url = endereco_api()

if not api_no_ar(url):
    st.info(f'A API não está no ar em `{url}`. Rode em outro terminal: `python -m uvicorn api.main:app`')
    st.stop()


# ---------------------------------------------------------------- a conversa: pelo id da sessão ou do endereço
id_conversa = st.session_state.get('conversa_id') or st.query_params.get('conversa')
conversa = None

if id_conversa:
    try:
        conversa = ler_conversa(url, id_conversa)
    except FalhaDaAPI as falha:
        if falha.status not in (404, 422):
            for mensagem in falha.mensagens:
                st.error(mensagem)
            st.stop()
        st.info('A conversa anterior não existe mais. A próxima pergunta abre outra.')

if conversa:
    st.session_state['conversa_id'] = conversa['id']
    st.query_params['conversa'] = conversa['id'] 
else:
    esquecer_conversa()


coluna_nova, coluna_apagar = st.columns(2)

if coluna_nova.button('➕ Nova conversa', width='stretch'):
    esquecer_conversa()
    st.rerun()

if coluna_apagar.button('🗑️ Apagar esta conversa', width='stretch', disabled=conversa is None):
    try:
        apagar_conversa(url, conversa['id'])
    except FalhaDaAPI as falha:
        st.error(' '.join(falha.mensagens))
        st.stop()
    esquecer_conversa()
    st.rerun()

escolha = st.radio('O que o modelo lembra', list(MEMORIAS), key='conversa_memoria',
                   disabled=conversa is not None,
                   help='Escolhida quando a conversa começa. Para trocar, abra uma nova conversa.')

if conversa:
    st.caption(f"Esta conversa usa a memória **{conversa['memoria']}** e tem "
               f"{len(conversa['mensagens'])} mensagens. Quem tiver o endereço desta página lê a conversa.")

st.warning('A conversa é enviada a um serviço externo (OpenRouter): não escreva dados pessoais. '
           'O modelo pode errar; confira os números no painel.')


# ---------------------------------------------------------------- as mensagens
mensagens = conversa['mensagens'] if conversa else []

for posicao, fala in enumerate(mensagens):
    with st.chat_message(fala['role']):
        st.markdown(fala['content'])
        if fala.get('modelo'):
            # posicao é quantas mensagens a conversa tinha quando a resposta foi escrita
            st.caption(f"{fala['modelo']} · {fala['segundos']:.1f} s · o modelo leu "
                       f"{fala['mensagens_lidas']} de {posicao} mensagens · "
                       f"{fala['tokens_entrada']} tokens de entrada")

pergunta = st.chat_input('Ex.: Qual estado teve mais casos em 2023?', max_chars=1000)

if pergunta:
    with st.chat_message('user'):
        st.markdown(pergunta)

    try:
        if conversa is None:                          
            conversa = abrir_conversa(url, MEMORIAS[escolha])
            st.session_state['conversa_id'] = conversa['id']
            st.query_params['conversa'] = conversa['id']

        with st.spinner('O modelo está respondendo...'):
            perguntar(url, conversa['id'], pergunta)

    except FalhaDaAPI as falha:
        for mensagem in falha.mensagens:
            if falha.status in (409, 503):
                st.warning(mensagem)
            else:
                st.error(mensagem)
        st.stop()

    st.rerun()                                        


# ---------------------------------------------------------------- o que o modelo lê além das mensagens
if conversa and conversa.get('notas'):
    with st.expander('O que o painel anotou para o modelo'):
        for linha in conversa['notas']:
            st.write(linha)
