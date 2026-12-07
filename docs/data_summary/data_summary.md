# Data Summary Report  - Painel de Natalidade entre Mães Adolescentes no Brasil

## Fonte de Dados - API

| FONTE | TIPO | ENDPOINT | OBJETIVO | 
| --- | --- | --- | --- |
| Agregados do IBGE (SIDRA) | JSON via API | https://servicodados.ibge.gov.br/api/v3/agregados/8174/periodos/2023/variaveis/9433?localidades=N3[all]&classificacao=58[1142,1143] | 27 UFs, grupos de idades, quantidade de casos |

* **PARÂMETROS** : 
* agregados/8174: Tabela 8174 (Número de nascidos vivos de mães adolescentes por 1.000 mulheres).
* periodos/2023: Dados referente ao ano de 2023
* variaveis/9433: Número de nascidos vivos de mães adolescentes (unidade: pessoas).
* localidades=N3[all] (todas as UFs)
* classificacao=58: O parâmetro 58 isola a dimensão 'Grupos de Idade':
  * 1142: Mães de 10 a 14 anos.
  * 1143: Mães de 15 a 19 anos.


## Fonte de Dados -  Web Scpraing da SCP

| ITEM | VALOR |
| ---  | --- |
| Fonte | Portal SCP - https://www.scp.org.br/gravidez-na-adolescencia-um-desafio-de-saude-publica-que-exige-o-olhar-atento-da-pediatria/ |
| Seções | Home - Noticias 2026 |
| Tipo | Página HTML (Não estruturado - Legível para humanos) |
| Coleta | Localizado em `src/coleta_web_scp.py`, usando Requests e BeautifulSoup |
| Saída | Localizado em  `data/processed/noticias_gravidez_adolescente.txt` |
| Uso no TP5 | `src/trechos_scp.py` escolhe 11 frases sobre causas, riscos, consequências e prevenção, que vão ao assistente. Os números da notícia ficam de fora |

### **Observações - Robots.TXT** 

Não fiz inserção de leitura do robots.txt com urllib.robotparser, na página não havia qualquer impedimento, para web scraping.

Resposta do ROBOTS.TXT:

START YOAST BLOCK
User-agent: *

Disallow:


### **Observações - Licença** 

Procurei a página sobre a licença e termos, porém, não encontrei, então entrei em contato com os responsavéis, para pedir a permissão do uso dos dados da notícia.
Foi retornado que estava apta para usar os dados no projeto, porém, com a condição de citação da fonte.

## Fonte de Dados — Web scraping da UNFPA

| ITEM | VALOR |
| --- | --- |
| Fonte | [Portal UNFPA — Prevenção da gravidez na adolescência](https://brazil.unfpa.org/pt-br/preven%C3%A7%C3%A3o-da-gravidez-na-adolesc%C3%AAncia) |
| Tipo | Página HTML (Não estruturado - Legível para humanos)  |
| Permissão | `robots.txt` permite a seção (verificado com `urllib.robotparser`)
| Coleta | Localizado em `src/coleta_web2_unfpa.py`, usando Requests e BeautifulSoup |
| Saída | Localizado em `data/processed/texto_unfpa.txt` |
| Imagens coletadas | `data/processed/imagens/` |
| Uso no TP5 | Os totais de 2024 são lidos do texto (`src/natalidade.py`) e comparados com 2023 no assistente e no painel |

### **Observações — Licença e Termos de Uso**

Consultei no portal, a sessão com os termos de uso dos dados, informa que, para um trabalho acadêmico sem finalidade comercial, pode usar pequenos trechos, desde que identifique a UNFPA como fonte e inclua o link do artigo.



## Fonte de Dados - CSV (Via uploader do Streamlit)

Para leitura dos dados csv, é chamada a função na pasta src/analise_csv_uploader. 
No app do Streamlit, temos a função de mesclar os dados (também na pasta src/analise_csv_uploader).
Como não tenho a informação de qual dado será acrescentado na página, para dados textuais temos a opção de visualizar e mesclar os dados, e para dados númericos, inclui a opção de gráfico para visualização.

| ITEM | VALOR |
| ---  | --- |
| Origem | CSV enviado pelo próprio usuário via st.file_uploader |
| Tipo | Estruturado (CSV), entrada NÃO CONFIÁVEL |
| Validação | `src/analise_csv_uploader.py`, função `ler_csv()` — devolve (DataFrame, erro) |
| Codificações aceitas | utf-8-sig - utf-8 - latin-1 (dentro da função `ler_csv()`) |
| Procedência | As frases mescladas recebem a origem 'coleta' ou 'enviado' |


## API do Projeto - JSON (Com FASTAPI)

A API oferece a mesma informação para outros programas, em JSON. Um programa que quisesse os dados que alimentam o programa, sem raspar o painel consegue chamar a API diretamente.

| Item | Valor |
| --- | --- |
| Código | `api/main.py` (FastAPI), com as rotas em `api/rotas/` (`natalidade`, `observacoes`, `analise`, `conversas`) |
| Como roda | À parte, na máquina de quem a usa: `python -m uvicorn api.main:app` (sem `--reload`, para não recarregar o modelo a cada arquivo salvo) |
| De onde lê | `/natalidade` usa a função `obter_dados` (`src/coleta_api_ibge.py`), que consulta o IBGE e usa a cópia local se falhar. `/observacoes` lê `data/observacoes/observacoes.json`; `/processar_texto` usa o modelo local; `/conversas` lê e grava `data/conversas/` e consulta o OpenRouter |
| Formato | JSON. `/natalidade` e `/observacoes` devolvem um envelope com `fonte`, `linhas` e `dados`. `/processar_texto` e `/conversas` devolvem o resultado direto. O `DELETE` responde 204, sem conteúdo |
| Documentação | Gerada pelo próprio código: `/docs` (interativa) e `/redoc`, com o esquema em `/openapi.json` |
| Fonte nos dados | Cada resposta de `/natalidade` e `/observacoes` traz o campo `fonte`. A licença dos dados do IBGE não foi conferida neste resumo |

### As rotas da API (GET)

| Rota | Parâmetros | Responde |
| --- | --- | --- |
| `GET /` | — | Mensagem, endereço da documentação, `/natalidade` e `/processar_texto` (200) |
| `GET /natalidade` | Consulta: `limite` (1 a 27, padrão 27) | As UFs com nascidos vivos de mães de 10 a 14 e de 15 a 19 anos, 2023 (200, 503) |
| `GET /natalidade/{uf}` | Caminho: `uf` (nome de uma das 27 UFs) | A linha de uma UF (200, 404, 422, 503) |
| `GET /observacoes` | Consulta: `uf` (uma UF ou `Todas`), `limite` (1 a 100, padrão 20) | As observações, da mais recente para a mais antiga (200, 422) |

### As rotas da API (POST)

| Rota | Corpo enviado | Responde |
| --- | --- | --- |
| `POST /observacoes` | `uf` (uma das 27 UFs) e `texto` (5 a 500 caracteres); nenhum campo a mais | A observação gravada, com `id` e `recebido_em` (201, 409, 422) |
| `POST /processar_texto` | `texto` (5 a 2000 caracteres) e `tipo_analise` opcional, que só aceita `classificacao` | O tema sugerido, a confiança, as notas de cada categoria, o modelo e um aviso (200, 422, 503) |

As rotas POST da conversa estão na tabela "As rotas da conversa".

**Decisões registradas**

* O nome da UF vai no caminho (`/natalidade/{uf}`), porque identifica o recurso. O limite e o filtro por UF ficam na consulta.
* Um nome de UF que não existe é recusado com 422, pois o campo aceita só as 27 UFs. O 404 aparece só quando a UF é válida, mas não tem dado na coleta atual.
* Erros seguem o mesmo formato, `{"detail": "..."}`. Um erro inesperado responde 500 com um código, que também aparece no terminal da API para facilitar a busca.

### As rotas da conversa na API (GET, POST E DELETE)

| Rota | Entrada | Responde |
| --- | --- | --- |
| `POST /conversas` | `memoria`: notas (padrão), janela ou inteira | A conversa vazia, com o `id` (201, 422) |
| `POST /conversas/{id_conversa}/mensagens` | `pergunta`, de 2 a 1000 caracteres | A resposta, o modelo, o tempo, os tokens e quantas mensagens o modelo leu (200, 404, 409, 422, 503) |
| `GET /conversas/{id_conversa}` | `id` de 32 caracteres | A conversa e, na memória de notas, o que foi anotado (200, 404, 422) |
| `DELETE /conversas/{id_conversa}` | `id` de 32 caracteres | Apaga a conversa (204, 404, 422) |

## Fonte de Dados - Observações (POST da API)

Esta é a primeira fonte que chega ao projeto em vez de ser coletada por ele, pessoas enviam observações pelo painel ou diretamente pela API, em `POST /observacoes`. Como o conteúdo vem de fora, a API confere tudo antes de gravar, e o painel não escreve no arquivo.

| ITEM | VALOR |
| --- | --- |
| Origem | Usuários enviam uma observação por `POST /observacoes` (API ou painel) |
| Tipo | JSON, entrada NÃO CONFIÁVEL |
| Validação | UF entre as 27; texto de 5 a 500 caracteres; nenhum campo a mais (422) |
| Repetição | Mesma UF e mesmo texto em menos de 10 minutos é recusada (409) |
| Gravação | `src/observacoes.py`, em `data/observacoes/observacoes.json` |
| Privacidade | A pasta está no `.gitignore`; o painel avisa para não escrever dados pessoais |
| Campos gravados | `id` (sequencial), `recebido_em` (data e hora do servidor), `uf`, `texto` |
| Quem grava | Só a API (`src/observacoes.py`), depois de validar. O painel envia o pedido e não escreve no arquivo |
| Consulta | `GET /observacoes?uf=&limite=`, da mais recente para a mais antiga; `limite` de 1 a 100 (padrão 20) |
| Minimização (LGPD) | O modelo aceita só `uf` e `texto`. Um envio com `nome` ou `telefone` é recusado com 422 (`extra="forbid"`). Sem essa configuração, o Pydantic descartaria o campo em silêncio e responderia 200, e quem enviou acreditaria que foi gravado |
| Sem identificação de quem envia | A API não grava IP nem usuário no arquivo |
| Licença / Termos | Conteúdo de quem envia, não verificado pelo projeto |

## Fonte de Dados - Banco de provas do classificador

| ITEM | VALOR |
| --- | --- |
| Origem | 30 frases fictícias, escritas com auxílio de IA, cada uma com a categoria anotada |
| Tipo | Estruturado (CSV) |
| Arquivo | `data/analisador/banco_de_provas.csv` |
| Distribuição | 5 frases por categoria (6 categorias) |
| Uso | Comparar os modelos candidatos (`src/bancada.py`) |
| Saída | `data/analisador/avaliacao.json` |
| Limitação | Amostra pequena, sem textos reais |

## Fonte de Dados - Conversas com o assistente

| ITEM | VALOR |
| --- | --- |
| Origem | Perguntas da pessoa e respostas do modelo, pela página de conversa ou pela API |
| Tipo | JSON, um arquivo por conversa; as perguntas são entrada NÃO CONFIÁVEL |
| Gravação | `src/memoria.py`, em `data/conversas/{id}.json`; nada é gravado quando o modelo não responde |
| Privacidade | Pasta no `.gitignore`; aviso para não escrever dados pessoais; o texto não é filtrado |
| Para onde vai | Os fatos, as mensagens que a memória escolher e a pergunta vão ao OpenRouter e ao provedor do modelo |
| Quem lê e apaga | Quem tiver o `id`; a conversa pode ser apagada pela página ou por `DELETE`; não há exclusão automática |
| Recomendação do painel | A página "Do dado ao insight" abre uma conversa só para o pedido e a apaga em seguida |

## Fonte de Dados - Teste das memórias

| ITEM | VALOR |
| --- | --- |
| Origem | 10 perguntas em sequência com a resposta esperada tirada dos dados; a última volta à primeira |
| Código | `src/teste_conversa.py` |
| Saída | `data/analisador/avaliacao_conversa.json` |
| Campos | memória, data, número, pergunta, esperado, resposta, acerto, modelo, segundos, tokens de entrada e mensagens lidas |
| Conferência | Automática: verifica se o valor ou a palavra esperada aparece na resposta |

| Rodada | Memória | Acertos | Tokens de entrada (1ª e 10ª) | Tempo mediano |
| --- | --- | --- | --- | --- |
| Antes da notícia da SCP | notas | 10/10 | 3.122 e 3.302 | 3,6 s |
| Antes da notícia da SCP | janela | 9/10 | 3.108 e 3.243 | 3,75 s |
| Antes da notícia da SCP | inteira | 10/10 | 3.108 e 3.688 | 2,85 s |
| Com perguntas da SCP | notas | 10/10 | 3.714 e 3.894 | 2,8 s |
| Com perguntas da SCP | janela | 9/10 | 3.700 e 3.856 | 5,0 s |
| Com perguntas da SCP | inteira | 10/10 | 3.700 e 4.530 | 3,5 s |

Nas duas rodadas, a memória de janela respondeu a 10ª pergunta, que volta ao primeiro estado, com outro estado (o Amazonas, em vez do Acre). Com a memória inteira, os tokens lidos cresceram 830 em dez perguntas, contra 180 nas notas e 156 na janela. As diferenças de tempo entre as memórias não são conclusivas, porque o serviço gratuito varia de uma resposta para outra.

## Classificador de textos (POST /processar_texto)

O classificador recebe um texto sobre gravidez na adolescência e sugere o tema (educação, saúde, assistência social, violência, política pública ou outro), como apoio à leitura. O modelo roda no computador local, e o texto não sai para a internet. A sugestão deve ser conferida por uma pessoa antes de ser usada.

| ITEM | VALOR |
| --- | --- |
| Entrada | `texto`, de 5 a 2000 caracteres; `tipo_analise` opcional, que só aceita `classificacao`; nenhum outro campo (422) |
| Saída | `tipo_analise`, `texto`, `categoria_sugerida` (educacao, saude, assistencia_social, violencia, politica_publica ou outro), `confianca` (0 a 1, nota da categoria sugerida), `probabilidades` (nota de cada categoria), `motor` e `aviso` |
| Erros | 200; 422 (pedido fora do formato); 503 (modelo não carregado). Se o modelo não carregar, a API sobe mesmo assim e só esta rota responde 503 |
| Motor | Modelo `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` (licença MIT), no computador local|
| Execução | CPU, sem GPU, `float32`, com a API lendo o modelo só do computador (`local_files_only`). Pesos de cerca de 1,1 GB; carga de cerca de 8,5 s |
| Desempenho medido | 21 acertos em 30 frases do banco de provas (70%). Por categoria: educação 5/5, saúde 5/5, política pública 4/5, assistência social 3/5, violência 2/5 e outro 2/5. Tempo mediano de 0,28 s por texto, na CPU |
| Limitação de uso | A sugestão pode estar errada, principalmente em `violencia` e `outro`. A `confianca` é a nota do modelo, não a chance de acerto |

# Estrutura Inicial - Dados API

A função de coletar dados da API do IBGE (`obter_dados`, em `src/coleta_api_ibge.py`) recebe os dados na estrutura JSON (semiestruturados) e salva a cópia bruta em `data/raw/natalidade_bruto.json`.

Variável (nome)| Tipo | Objetivo
--- | --- | --- |
classificacoes.nome|String|Nome da categoria analisada (Grupo de idade)
classificacoes.categoria|Dicionário|Código numérico que indica o grupo da faixa étaria
series|Lista (Array)|Lista que armazena os dados estatísticos detalhados de cada localidade.
localidade.id|String|Número oficial de identificação da UF (Fornecido pelo IBGE)
localidade.nivel.id|String|Código interno que define o nível territorial do dado
localidade.nivel.nome|String|Descrição por extenso do nível geográfico (Unidade da Federação)
localidade.nome|String|Nome  da UF 
serie|Dicionário|Estrutura chave-valor que armazena o ano e o seu respectivo dado.
serie.'2023'|String|Quantidade de casos daquela categoria no ano referenciado.

# Estrutura final - Dados API

Após a coleta pela função de coleta, os dados passam pela função processar dados, onde é retornado em uma lista de dicionários, as variáveis principais a serem usadas, em seguinda transformando as variáveis, o id das UF , e a responsável pela quantidade de nascidos, de string para inteiro.
No arquivo `comum.py`, os dados retornados pela função `obter_dados` são transformados em DataFrame, para aplicação no Streamlit, com as colunas calculadas `regiao` e `total_nascidos`.

| Variável (nome) | Tipo | Objetivo |
| --- | --- | --- |
| id | Inteiro | Número oficial de identificação da UF (Fornecido pelo IBGE) |
| uf | String | Nome da UF |
| faixa_10_a_14 | Inteiro | Quantidade de casos da faixa étaria (10 a 14 anos) |
| faixa_15_a_19 | Inteiro| Quantidade de casos da faixa étaria (15 a 19 anos)  |
| Região | String | Região da UF |
| Total de Nascidos | Inteiro | Soma total dos dois grupos de faixa étaria (Por UF) |

**Totais de 2023 na coleta:** 27 UFs; 13.939 nascidos vivos de mães de 10 a 14 anos e 289.340 de mães de 15 a 19 anos.


# Estrutura final - Dados WebScraping SCP

| Coluna | Tipo | Objetivo |
| --- | --- | --- |
|  0 | String | Frases da notícia |

**Qualidade e observações:**
* Conteúdo jornalístico e público, usado com autorização dos responsáveis e citação da fonte. Cita o nome de uma pessoa em declaração pública, não há dado pessoal sensível.
* A estrutura da página é escolha do dono do site e pode mudar sem aviso — (esse é o motivo da coleta estar separada do app do streamlit).
* Caso a estrutura mude e o seletor quebrar, o painel continua no ar com os dados salvos da última coleta.
* Os totais de 2023 citados na notícia (289.093 e 13.932) são um pouco diferentes dos obtidos na coleta do IBGE (289.340 e 13.939).
* Por essa diferença, os números da notícia não são enviados ao assistente.

# Estrutura final - Dados WebScraping UNFPA

| Caminho | Tipo | Objetivo | 
| --- | --- | --- |
|  `data/processed/texto_unfpa.txt`  | String | Frases da notícia |
| `data/processed/imagens/*.png` | PNG | Imagens de panorama e de impactos |

 **Qualidade e observações:**
* A UNFPA cita, para 2024, 261.206 nascimentos (15 a 19 anos) e 12.004 (10 a 14 anos), com dados do Ministério da Saúde (SINASC).
* A comparação com 2023 usa fontes diferentes (SINASC/UNFPA e IBGE/SIDRA), então a variação percentual é aproximada.


# Estrutura final - CSV (Via uploader)

Não há como definir especifícamente, mas será devolvido um DataFrame.

**Observações:**
* Fontes enviadas por terceiros, não são confiáveis.

# Estrutura final - Observações (POST da API)

| Variável (nome) | Tipo | Objetivo |
| --- | --- | --- |
| id | Inteiro | Número da observação, dado pela API |
| recebido_em | String | Data e hora do recebimento (dd/mm/aaaa hh:mm) |
| uf | String | UF informada |
| texto | String | Texto da observação (5 a 500 caracteres) |

# Estrutura final - Resultado da classificação

| Variável (nome) | Tipo | Objetivo |
| --- | --- | --- |
| tipo_analise | String | Sempre "classificacao" |
| texto | String | Texto analisado |
| categoria_sugerida | String | educacao, saude, assistencia_social, violencia, politica_publica ou outro |
| confianca | Decimal (0 a 1) | Nota da categoria sugerida; não é a chance de acerto |
| probabilidades | Dicionário | Nota de cada categoria |
| motor | String | Modelo que fez a análise |
| aviso | String | Cuidado ao usar o resultado |

# Estrutura final - Conversas

| Variável (nome) | Tipo | Objetivo |
| --- | --- | --- |
| id | String | Identificador da conversa (32 caracteres) |
| memoria | String | notas, janela ou inteira |
| criada_em | String | Data e hora de criação (UTC) |
| mensagens.role | String | user (pessoa) ou assistant (modelo) |
| mensagens.content | String | Texto da pergunta ou da resposta |
| mensagens.modelo | String | Modelo que respondeu (nas respostas) |
| mensagens.segundos | Decimal | Tempo da resposta (nas respostas) |
| mensagens.tokens_entrada | Inteiro | Quanto o modelo leu (nas respostas) |
| mensagens.mensagens_lidas | Inteiro | Mensagens da conversa enviadas ao modelo (nas respostas) |

# Integração dos dados de API e web scraping

| Fonte | Processamento | Onde é usado |
| --- | --- | --- |
| IBGE (API) | Conversão para inteiros, região pelo código da UF, totais, proporções e rankings (`src/natalidade.py`) | Gráficos, API, download, assistente e página de insights |
| UNFPA (web scraping) | Extração dos totais de 2024 do texto | Página de panorama, assistente e comparação 2023 x 2024 |
| SCP (web scraping) | Divisão em frases; escolha das 11 frases por assunto (`src/trechos_scp.py`) | Estatísticas, nuvem de palavras, upload, assistente e página de insights |

**Caminho até o modelo:** os dados viram frases em `src/conversa.py`, junto com as instruções (cerca de 8,6 mil caracteres, ou 3,7 mil tokens na primeira pergunta). A memória (`src/memoria.py`) acrescenta o histórico escolhido e `src/motores_conversa.py` envia tudo ao OpenRouter.

# Objetivo 

Neste projeto, optei por limitar os dados ao ano de 2023, o mais recente disponível na tabela do IBGE, para analisar e visualizar a distribuição atual dos casos. Escolhi apenas quatro variáveis para a análise no Streamlit (identificação da UF, nome da UF e as duas faixas etárias), pois concluí que as demais não traziam informações úteis para a pesquisa.

Cada fonte contribui de uma forma:

- API do IBGE: Fornece os dados concretos para a análise exploratória dos casos.
- Web scraping do portal SCP: Apresenta as principais pautas do problema e amplia a visão sobre o assunto.
- Web scraping do portal UNFPA: Mostra os desafios e os impactos da gravidez precoce, além dos números de 2024, que permitem uma comparação percentual aproximada com 2023, já que as fontes são diferentes.
- Arquivos enviados pelo usuário: Complementam os dados textuais ou numéricos do painel.
- Observações enviadas à API: Registram relatos por UF. O classificador pode sugerir o tema desses e de outros textos, como apoio à leitura, sempre com conferência humana.

Os dados do IBGE, o texto da UNFPA e trechos da notícia da SCP passaram a alimentar o assistente, que responde a perguntas mantendo o contexto da conversa. As conversas salvas e o teste das memórias são os novos dados gerados pelo projeto.


## Auxílio de IA

Utilizei o Claude como apoio na escrita do código do TP5 e na redação das novas seções deste documento.