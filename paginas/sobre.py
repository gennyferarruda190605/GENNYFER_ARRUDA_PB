import streamlit as st


st.header('**Problema de Négocio📌🔍**')
st.markdown('##### A gravidez na adolescência é um problema de saúde pública com forte desigualdade regional no Brasil.  \
Ela está associada a riscos obstétrico, abandono escolar e a prolongação de ciclos de vulnerabilidade socioeconômica.  \
Gestores de saúde e educação carecem de uma visão consolidada, por UF, da quantidade de nascidos vivos de mães adolescentes para priorizar investimentos em saúde reprodutiva e educação sexual.')

st.subheader('Pergunta Chave🔖')
st.markdown('##### Quais estados do Brasil, apresentam maior número (absoluto e relativo) de nascidos vivos de mães adolescentes (10 a 19 anos) em 2023, e devem ser priorizadas em políticas de saúde reprodutiva e educação sexual?')

st.divider()

st.header('**Objetivo principal🎯**')
st.markdown('#### Disponibilizar painel com valores absolutos de nascidos vivos por mães adolescentes na faixa étaria, com o primeiro grupo sendo 10 a 14 anos e segundo grupo sendo 15 a 19 anos, por UF.')

st.subheader('Metas: ')
st.write(' * Com a separação dos grupos de faixas étarias, podemos ter uma atenção prioritária no grupo de 10 a 14 anos, que são faixas étarias consideradas mais "perigosas e precárias" para natalidade.')
st.write(' * Visualizar as UF com maiores casos, para priorizar os investimentos em saúde e educação sexual.')
st.write(' * Comparar os estados em quantidade e em proporção de mães de 10 a 14 anos entre as mães adolescentes.')
st.write(' * Permitir perguntas em linguagem simples sobre os dados, com um assistente que mantém o contexto da conversa.')
st.write(' * Classificar textos sobre o tema com um modelo de linguagem que roda no computador local.')
st.write(' * Oferecer os dados e os serviços para outros sistemas por meio de uma API.')
st.caption('Neste painel, o número relativo é uma proporção (participação em um total), e não uma taxa por habitante.')

st.divider()

st.header('**Do dado ao insight🔄**')
st.markdown(
    '1. **Coleta:** API do IBGE, web scraping (SCP e UNFPA), envio de CSV e observações pela API.\n'
    '2. **Processamento:** conversão dos números, região e total por estado, e cópia local caso a fonte falhe.\n'
    '3. **Análise:** totais, rankings e proporções calculados em Python.\n'
    '4. **Inteligência artificial:** conversa com memória e classificação de textos.\n'
    '5. **Apresentação:** painel em Streamlit e API em FastAPI.'
)
st.page_link('paginas/insights.py', label='Ver os resultados do ciclo', icon='🔄')

st.divider()

st.header('**Fontes dos dados📚**')
st.table([
    {'Fonte': 'IBGE (SIDRA, tabela 8174)', 'Coleta': 'API',
     'Como é usada': 'Nascidos vivos por UF em 2023: gráficos, API e assistente.'},
    {'Fonte': 'Sociedade Catarinense de Pediatria (SCP)', 'Coleta': 'Web scraping',
     'Como é usada': 'Estatísticas do texto; o assistente lê os trechos sobre causas, riscos, consequências '
                     'e prevenção.'},
    {'Fonte': 'UNFPA', 'Coleta': 'Web scraping',
     'Como é usada': 'Panorama em texto e imagens; totais de 2024 comparados com 2023.'},
    {'Fonte': 'Arquivo CSV', 'Coleta': 'Envio pelo usuário',
     'Como é usada': 'Complementa os dados exibidos durante a sessão.'},
    {'Fonte': 'Observações', 'Coleta': 'POST na API',
     'Como é usada': 'Relatos por UF, que podem ser enviados ao classificador.'},
])

st.divider()

st.header('**Inteligência artificial no projeto 🤖**')

st.subheader('Conversa com memória')
st.markdown(
    'O painel calcula os números e o modelo de linguagem apenas conversa sobre eles. Os modelos são gratuitos, '
    'acessados pelo OpenRouter. Ao iniciar uma conversa, escolhe-se o que o modelo vai lembrar:\n'
    '- **Notas** (padrão): as 4 últimas mensagens e os estados, regiões e faixas etárias já perguntados.\n'
    '- **Janela:** somente as 4 últimas mensagens.\n'
    '- **Inteira:** toda a conversa, até 20 mensagens.'
)
st.page_link('paginas/conversa.py', label='Conversar com os dados', icon='💬')

st.subheader('Classificador de textos')
st.markdown(
    'O modelo **mDeBERTa** roda no computador local e sugere o tema de um texto: educação, saúde, assistência '
    'social, violência, política pública ou outro. No teste com 30 frases fictícias, acertou 21.'
)
st.page_link('paginas/analisador.py', label='Classificar um texto', icon='🏷️')

st.divider()

st.header('**Cuidados e limites⚠️**')
st.warning(
    '- A conversa é enviada a um serviço externo (OpenRouter): não escreva dados pessoais.\n'
    '- Os modelos podem errar. Confira os números no painel; as decisões são de pessoas.\n'
    '- O classificador erra principalmente em violência e em outros assuntos, e não serve para triagem de casos.\n'
    '- A comparação entre 2023 e 2024 usa fontes diferentes, portanto é aproximada.'
)

st.divider()

st.header('**ODS e ESG🌱💚**')
st.markdown(
    '- **ODS 3 (Saúde e Bem-Estar), meta 3.7:** acesso universal aos serviços de saúde sexual e reprodutiva.\n'
    '- **ODS relacionados:** 1 (Erradicação da Pobreza), 4 (Educação de Qualidade) e 8 (Trabalho Decente e '
    'Crescimento Econômico).\n'
    '- **ESG, dimensão Social:** saúde, educação e proteção de adolescentes.\n'
    '- **ESG, Governança:** fontes citadas, aviso sobre dados pessoais e revisão humana das respostas.'
)

st.divider()

st.header('Links para mais informações da ODS 03 - Brasil 🔗🌐')
st.markdown(
    '- [Conecta Brasil — ODS](https://conectabrasil.org/ods)\n'
    '- [Tabela SIDRA 8174 — indicador 3.7.2](https://sidra.ibge.gov.br/tabela/8174)\n'
    '- [Documentação da API de Agregados do IBGE](https://servicodados.ibge.gov.br/api/docs/agregados?versao=3)'
)

st.caption('Fonte dos indicadores: API de Dados Agregados do IBGE (SIDRA), 2023. Textos: Sociedade Catarinense '
           'de Pediatria (SCP) e UNFPA, com dados de 2024 do Ministério da Saúde (SINASC).')