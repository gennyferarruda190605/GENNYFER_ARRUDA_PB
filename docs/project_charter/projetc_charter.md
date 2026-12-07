# Project Charter - Painel de Natalidade entre Mães Adolescentes no Brasil

## 1. Contexto e problema de Négocio

#### A gravidez na adolescência é um problema de saúde pública com forte desigualdade regional no Brasil. Ela está associada a riscos obstétrico, abandono escolar e a prolongação de ciclos de vulnerabilidade socioeconômica. Gestores de saúde e educação carecem de uma visão consolidada, por UF, da quantidade de nascidos vivos de mães adolescentes para priorizar investimentos em saúde reprodutiva e educação sexual.

#### Atualmente, o painel passa a responder perguntas sobre esses dados em linguagem comum e a manter o contexto da conversa, para que gestores consultem os números e continuem o assunto sem precisar procurar em cada gráfico.


#### ***Pergunta afiada:***

Quais estados do Brasil, apresentam maior número (absoluto e relativo) de nascidos vivos de mães adolescentes (10 a 19 anos) em 2023, e devem ser priorizadas em políticas de saúde reprodutiva e educação sexual?


## 2. Objetivos e Metas

* **OBJETIVO GERAL** - Disponibilizar painel com valores absolutos de nascidos vivos por mães adolescentes na faixa de dois grupos, sendo 10 a 14 anos e 15 a 19 anos, por UF. A separação do grupo, é com intuito de dar atenção prioritária no grupo de 10 a 14 anos, que são faixas étarias consideradas mais 'perigosas e precárias', para natalidade. Integrar ao painel uma memória conversacional com modelo de linguagem, que use os dados coletados para responder perguntas e apoiar a escolha de prioridades.


* **METAS**:
   1. Mapear a distribuição do problema no país
   2. Localizar regiões e estados com mais casos
   3. Comparar quantidade de casos nos grupos de faixas étarias
   4. Visualizar quais são os impactos desse problema
   5. Contextualizar os dados numéricos com conteúdo textual sobre o tema, extraído de fonte jornalística especializada (SCP)
   6. Permitir que o próprio usuário complemente o painel com novos dados (texto ou numéricos), ampliando a análise sem depender de nova coleta
   7. Oferecer os dados para outros sistemas por meio de uma API, com métodos, GET E POST
   8. Apresentar texto, imagens e indicadores complementares do portal UNFPA
   9. Comparar os números dos casos de 2024 citados pela UNFPA com os totais de 2023 do IBGE
   10. Organizar o painel em páginas, cada uma respondendo a uma pergunta, com um menu de navegação
   11. Classificar textos sobre o tema (educação, saúde, assistência social, violência, política pública ou outro) com um modelo de linguagem executado localmente, pela rota `POST /processar_texto`
   12. Padronizar as respostas da API com modelos de resposta (response models) validados
   13. Tratar os erros da API com códigos HTTP adequados e mensagens úteis, mantendo a documentação atualizada
   14. Conversar sobre os dados do projeto mantendo o contexto, com três opções de memória: notas, janela e inteira
   15. Entregar ao modelo os números já calculados em Python e os trechos da notícia da SCP sobre causas, riscos, consequências e prevenção
   16. Mostrar em uma página o ciclo de ciência de dados, os insights, os resultados dos modelos e a conclusão


## 3. Indicadores de sucesso (KPIs)

| KPI | Como medimos | Meta |
| --- | --- | --- |
| Cobertura de dados | nº de UFs com dado carregado | 27/27 |
| Cobertura etária | nº de faixas etárias exibidas (10–14 e 15–19 anos) | 2/2 |
| Disponibilidade da fonte textual | Notícia coletada e processada em frases | 1/1 |
| Complementação dos Dados | Usuário consegue enviar CSV e ver os dados refletidos no painel (nuvem, estatísticas ou gráfico) | Sim |
| Rotas da API documentadas | Nº de rotas visíveis e descritas na página /docs | 10/10 |
| Consistência painel/API | Painel e API leem a mesma fonte, pela mesma função (`obter_dados`) | Sim |
| Navegação do painel	| Todas as páginas do menu abrem sem erro | Sim |
| Respostas padronizadas | Nº de rotas com response model (o `DELETE` responde 204, sem conteúdo) | 9/10 |
| Execução local do modelo | A classificação funciona sem enviar o texto para a internet | Sim |
| Tratamento de erros | Respostas 404, 409, 422, 503 e 500 com mensagem | Sim |
| Memória conversacional | Acertos no teste de 10 perguntas com a memória padrão (notas) | 10/10 |
| Citação da fonte | Respostas sobre causas, riscos, consequências e prevenção citam a SCP | Sim |
| Tempo de resposta | Mediana por pergunta no teste das memórias | Até 10 s |


## 4. ODS atendido e justificativa

* **ODS 3 — Saúde e Bem-Estar, meta 3.7 - garantir o acesso universal aos serviços de saúde sexual e reprodutiva.**

* Justificativa: O número de nascidos vivos de mães adolescentes é um indicador relevante de saúde sexual e reprodutiva. A gravidez na adolescência pode estar associada a desigualdades de gênero e a impactos na continuidade dos estudos, relacionando-se também aos ODS 4 (Educação de Qualidade), 8 (Trabalho Decente e Crescimento Econômico) e 1 (Erradicação da Pobreza). Por isso, analisar esse tema ajuda a compreender vulnerabilidades sociais e a orientar políticas públicas de saúde, educação e proteção social.
* **ESG:** Na dimensão Social, o painel trata de saúde, educação e proteção de adolescentes; na Governança, cita as fontes, avisa sobre dados pessoais e deixa as decisões com pessoas.

## 5. Público-alvo (stakeholders)

* Gestores públicos de saúde (secretarias estaduais/municipais de saúde, Ministério da Saúde).
* Gestores e formuladores de política educacional (educação sexual em escolas).
* Pesquisadores e ONGs que atuam em saúde reprodutiva e juventude.
* Sistemas e programas de terceiros que precisam consumir os dados diretamente, sem copiar planilhas ou raspar o painel.

## 6. Escopo

* **Dentro**: 
  * Coleta de dados via API de Agregados do IBGE (TABELA 8174), tratamento, visualização por UF.
  * Coleta de conteúdo textual via web scraping (Beautiful Soup) de notícia da Sociedade Catarinense de Pediatria (SCP) sobre gravidez na adolescência, com estatísticas básicas (contagem de palavras, vocabulário) e nuvem de palavras.
  * Serviço de upload de arquivos CSV para o usuário complementar os dados textuais ou numéricos exibidos.
  * Cache (`st.cache_data`) e estado de sessão (`st.session_state`) para performance e persistência das interações; filtros interativos (faixa etária, região, ordenação) via `st.form`.
  * Painel em múltiplas páginas, com roteador (st.navigation) e menu lateral em seções.
  * API em FastAPI, com rotas de consulta (GET) /natalidade e /natalidade/{uf}, documentadas na página /docs.
  * Rotas de observações: `POST /observacoes` e `GET /observacoes`.
  * Download dos dados em tabelas em CSV pelo painel.
  * Coleta de texto e imagens do portal UNFPA e comparação dos números de 2024 com os de 2023.
  * Classificação de textos por tema com modelo de linguagem local (`MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`), pela rota `POST /processar_texto`, com a justificativa em `docs/escolha_do_modelo.md`.
  * Modelos de resposta (response models), tratamento de erros HTTP e documentação (README).
  * Memória conversacional: rotas `POST /conversas`, `POST /conversas/{id_conversa}/mensagens`, `GET /conversas/{id_conversa}` e `DELETE /conversas/{id_conversa}`, e a página "Conversa com os dados".
  * Modelos de linguagem gratuitos acessados pelo OpenRouter, com a chave em um arquivo `.env`.
  * Página "Do dado ao insight", com o ciclo do projeto, rankings por estado e região, recomendação do modelo, resultados dos testes e conclusão.

* **Fora**: Triagem de casos, priorização de atendimento ou qualquer decisão automática a partir da classificação ou das respostas do modelo. Conversa funcionando só com o painel publicado, sem a API. A recomendação mostrada no painel é apenas um apoio à decisão de pessoas.

## 7. Fontes de dados previstas

* API de Agregados do IBGE (tabela 8174, variável 9433) — nascidos vivos de mães adolescentes por UF.
* Notícia do portal da Sociedade Catarinense de Pediatria (SCP), coletada via web scraping.
* Portal UNFPA — texto e imagens sobre gravidez na adolescência no Brasil, coletado via web scraping.
* Arquivos CSV enviado pelo usuário via upload na interface, como fonte complementar opcional.
* Observações enviadas por pessoas à API (`POST /observacoes`).
* Banco de provas com frases fictícias, usado para avaliar o classificador.
* Conversas feitas com o assistente, guardadas pela API em `data/conversas/`.
* Resultados do teste das memórias, em `data/analisador/avaliacao_conversa.json`.
* Detalhamento completo disponível em `docs/data_summary/data_summary.md`

## 8. Riscos e mitigação

| Risco | Mitigação |
| --- | --- |
| API do IBGE fora do ar ou instável | fallback para amostra em cache (data/sample/) |
| Mudança de formato/URL da API (versão v3 do SIDRA) | função de acesso isolada em `src/coleta_api_ibge.py` |
| Site da SCP fora do ar, lento ou com mudança de layout | requisição com timeout; o arquivo `.txt` da última coleta bem-sucedida é mantido e reutilizado pelo app |
| Arquivo CSV enviado pelo usuário malformado, vazio ou com codificação diferente | leitura nunca levanta exceção — tenta `utf-8-sig`, `utf-8` e `latin-1`, e devolve mensagem de erro amigável em vez de quebrar o app |
| Cache compartilhado exibir dado de um usuário para outro | dado do upload nunca é cacheado com `st.cache_data` e fica guardado apenas por sessão em `st.session_state` |
| API fora do ar enquanto o painel está aberto | as páginas que dependem da API mostram um aviso; as demais leem os dados direto pela função `obter_dados()`, que usa a cópia em `data/sample/` se a API do IBGE falhar |
| Filtros voltarem ao padrão quando o usuário troca de página	| `comum.py : preservar_filtros()` , executada pelo roteador antes de cada página
| Portal UNFPA fora do ar | o texto e as imagens já coletados ficam em `data/processed/` |
| Modelo não baixado ou falta de memória | a API sobe assim mesmo, só `POST /processar_texto` responde 503 |
| Classificação errada, sobretudo em violência (2 de 5) e "outro" (2 de 5) | Aviso na resposta e na tela, proibido o uso |
| Avaliação do modelo com poucos exemplos | Revisar as categorias anotadas e ampliar o banco de provas com textos reais |
| Dados pessoais em textos livres | Campos extras recusados, aviso na tela e `data/observacoes/` fora do Git, o conteúdo do texto não é filtrado |
| Erro inesperado na API | Resposta 500 com um código, o erro completo fica no terminal |
| O modelo inventar um número ou um estado | Os fatos vão calculados; as instruções mandam dizer quando o painel não tem o dado; o painel avisa para conferir |
| A memória esquecer o começo da conversa | Memória de notas como padrão (a de janela errou a pergunta que voltava à primeira) |
| Modelos gratuitos ocupados ou limite diário (429) | Lista de modelos em ordem e nova tentativa; erro 503 com mensagem; nada é guardado quando não há resposta |
| Resposta vazia ou cortada | O código recusa a resposta e tenta o próximo modelo |
| Dado pessoal enviado a um serviço externo | Aviso na tela para não escrever dados pessoais; o texto digitado não é filtrado |
| Conversa longa ficar pesada | A memória inteira para em 20 mensagens (409); notas e janela enviam só as últimas |


## 9. Alinhamento entre dados, IA e engenharia de prompts

O problema é saber onde estão os casos e quais estados priorizar. Os dados respondem "onde", a notícia ajuda a explicar "por quê" e "como prevenir", e o assistente torna essa consulta uma conversa.

| Peça | O que faz | Relação com o problema |
| --- | --- | --- |
| Dados do IBGE | Casos por estado e faixa etária em 2023 | Base dos rankings usados para priorizar |
| Texto da UNFPA | Totais de 2024 | Mostra a direção da mudança, com a ressalva de fontes diferentes |
| Notícia da SCP | Causas, riscos, consequências e prevenção | Liga os números a ações de saúde e educação |
| Cálculos em Python | Totais, proporções e rankings | O modelo não precisa fazer contas |
| Instruções ao modelo (prompt) | Responder em português, em até três frases, usando só os fatos; sem contas; citar o critério do ranking e a SCP; dizer quando não houver o dado | Limita a resposta ao que o projeto coletou |
| Memória de notas | Envia as últimas mensagens e os estados, regiões e faixas já perguntados | Permite continuar o assunto sem enviar toda a conversa |
| Modelo por API gratuita | Escreve a resposta | O modelo local do projeto só classifica |
| Classificador local | Sugere o tema de um texto | Apoia a leitura sem enviar o texto para a internet |

## 10. Resultados e insights

* São Paulo tem o maior número de casos de 10 a 19 anos: 41.561 (13,7% do Brasil).
* Na faixa de 10 a 14 anos, o Pará lidera em quantidade (1.440), Roraima em proporção (7,5%) e o Amazonas é o único entre os cinco primeiros nos dois critérios.
* O Nordeste tem mais casos (101.117; 33,3%) e o Norte a maior proporção de 10 a 14 anos (6,1%).
* De 2023 para 2024, os totais citados pela UNFPA caíram de forma aproximada: 13,9% na faixa de 10 a 14 anos e 9,7% na de 15 a 19. As fontes são diferentes (IBGE e SINASC), então a comparação indica uma direção, não um valor exato.
* No teste das memórias, com perguntas sobre a notícia da SCP, a memória de notas acertou 10 de 10, a de janela 9 de 10 e a inteira 10 de 10. Os resultados estão em `data/analisador/avaliacao_conversa.json` e na página "Do dado ao insight".
* A memória de janela esqueceu o primeiro estado perguntado: respondeu Amazonas no lugar do Acre, nas duas rodadas de teste. Por isso a memória de notas é a padrão.


## Auxílio de IA

Utilizei o Claude como apoio na escrita do código do TP5 e na redação das novas seções deste documento.
