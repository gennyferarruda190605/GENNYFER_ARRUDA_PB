# Painel ODS 03: Nascidos Vivos de Mães Adolescentes no Brasil

Projeto de Bloco: Inteligência Artificial Aplicada (INFNET)

Painel em Streamlit, com uma API própria em FastAPI, que mostra o ciclo de ciência de dados sobre a gravidez na
adolescência no Brasil: coleta, processamento, análise, uso de modelos de linguagem e apresentação dos resultados.


## Problema de negócio

> Quais estados do Brasil apresentam maior número (absoluto e relativo) de nascidos vivos de mães adolescentes
> (10 a 19 anos) em 2023, e devem ser priorizados em políticas de saúde reprodutiva e educação sexual?

Neste projeto, o número **relativo** é uma proporção (participação em um total), e **não** uma taxa por habitante.

## Principais resultados (2023)

| Indicador | Valor |
|---|---|
| Nascidos vivos de mães de 10 a 19 anos | 303.279 |
| De 10 a 14 anos | 13.939 (4,6%) |
| De 15 a 19 anos | 289.340 (95,4%) |
| Estado com mais casos | São Paulo: 41.561 |
| Mais casos de 10 a 14 anos | Pará: 1.440 |
| Maior proporção de 10 a 14 anos | Roraima: 7,5% |
| Entre os cinco primeiros em quantidade **e** em proporção (10 a 14 anos) | Amazonas |
| Região com mais casos | Nordeste: 101.117 (33,3%) |
| Região com maior proporção de 10 a 14 anos | Norte: 6,1% |

Para 2024, a UNFPA cita 261.206 nascimentos (15 a 19 anos) e 12.004 (10 a 14 anos), com dados do Ministério da Saúde
(SINASC). Como a fonte é diferente da usada em 2023, a comparação é aproximada.

## ODS e ESG

- **ODS 3 (Saúde e Bem-Estar), meta 3.7:** Acesso universal aos serviços de saúde sexual e reprodutiva.
- **ODS Relacionados:** 1 (Erradicação da Pobreza), 4 (Educação de Qualidade) e 8 (Trabalho Decente e Crescimento
  Econômico).
- **ESG, Dimensão Social:** Saúde, educação e proteção de adolescentes.
- **ESG, Governança:** Fontes citadas, aviso sobre dados pessoais e revisão humana das respostas dos modelos.

## O ciclo de ciência de dados

| Etapa | O que é feito | Onde |
|---|---|---|
| Coleta | API do IBGE, web scraping (SCP e UNFPA), envio de CSV e observações pela API | `src/`, `api/` |
| Processamento | Conversão dos números, região por estado e cópia local caso a fonte falhe | `src/coleta_api_ibge.py`, `comum.py` |
| Análise | Totais, rankings e proporções | `src/natalidade.py` |
| Modelos | Classificação de textos (local) e conversa com memória (API gratuita) | `src/classificador.py`, `src/memoria.py`, `src/motores_conversa.py` |
| Avaliação | 30 frases para o classificador e 10 perguntas por memória | `data/analisador/` |
| Apresentação | Painel e API | `paginas/`, `api/` |

## Como rodar

Desenvolvido no Windows, com **Python 3.14**. Os comandos abaixo são para o PowerShell, na pasta do projeto.

### 1. Ambiente

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
pip install -r requirements-api.txt
```

O `requirements-api.txt` instala o painel e a API. Para usar **somente o painel**, basta o `requirements.txt`.

### 2. Chave do OpenRouter (conversa)

1. Crie uma conta em [openrouter.ai](https://openrouter.ai) e, em **Keys**, gere uma chave. O projeto usa apenas
   modelos gratuitos (terminados em `:free`); não é preciso comprar créditos.
2. Copie o arquivo de exemplo:

```powershell
Copy-Item .env.example .env
```

3. Abra o `.env` e cole a chave depois de `OPENROUTER_API_KEY=`.


### 3. Modelo local (classificador)

Baixe uma vez, com internet (cerca de 0,6 GB):

```powershell
python -m src.baixar_modelo
```

Sem esse passo, a API funciona, mas a rota `POST /processar_texto` responde 503.

### 4. Subir a API e o painel

Use **dois terminais**, ambos com o ambiente ativado.

Terminal 1, a API (documentação em <http://127.0.0.1:8000/docs>):

```powershell
python -m uvicorn api.main:app
```

Terminal 2, o painel (<http://localhost:8501>):

```powershell
streamlit run app.py
```


Se a API estiver em outro endereço, informe-o na variável de ambiente `url_apli` antes de abrir o painel.

## Páginas do painel

| Seção | Página | O que mostra | Precisa da API |
|---|---|---|---|
| Painel | Início | apresentação e atalhos | não |
| Painel | Análise por UFs | distribuição por estado | não |
| Painel | Análise por Regiões | filtros por região e faixa etária | não |
| Painel | Do dado ao insight | ciclo, prioridades, resultados da IA e conclusão | só para a recomendação do modelo |
| Notícias | Estatísticas | contagem de palavras e nuvem da notícia | não |
| Notícias | Panorama e impactos | texto e imagens da UNFPA | não |
| Notícias | Upload de CSV | envio de dados complementares | não |
| API e LLM | API do projeto | consultas e envio de observações | sim |
| API e LLM | Classificador de textos | tema sugerido para um texto | sim |
| API e LLM | Conversa com os dados | perguntas com memória | sim |
| Sobre o projeto | Objetivos, dados e métodos | problema, metas, fontes e cuidados | não |
| Sobre o projeto | Download de Dados | dados em CSV | não |

## API

| Método e rota | Função |
|---|---|
| `GET /` | apresentação da API |
| `GET /natalidade` | dados de todos os estados |
| `GET /natalidade/{uf}` | dados de um estado |
| `POST /observacoes` | enviar uma observação |
| `GET /observacoes` | listar observações |
| `POST /processar_texto` | classificar um texto |
| `POST /conversas` | abrir uma conversa e escolher a memória |
| `POST /conversas/{id_conversa}/mensagens` | perguntar |
| `GET /conversas/{id_conversa}` | ler a conversa |
| `DELETE /conversas/{id_conversa}` | apagar a conversa |

Erros: **404** (não existe), **409** (observação repetida ou conversa cheia), **422** (pedido fora do formato),
**503** (dados ou modelo indisponíveis) e **500** (erro interno, com um código).

## A conversa com memória

```
página de conversa → API → memória (escolhe o histórico) → modelo gratuito do OpenRouter
                            + fatos calculados em Python
```

- **O painel calcula; o modelo conversa.** Os números vão prontos na mensagem de sistema, junto com trechos da notícia
  da SCP sobre causas, riscos, consequências e prevenção.
- **Respostas limitadas aos dados:** Quando a informação não está nos fatos, o assistente é instruído a dizer que o
  painel não tem esse dado.
- **Modelos:** Há uma lista em `src/motores_conversa.py`; se um estiver ocupado, o próximo é tentado.
- **Armazenamento:** Cada conversa é um arquivo em `data/conversas/`, fora do Git, e pode ser apagada.

| Memória | O que o modelo lê |
|---|---|
| **notas** (padrão) | as 4 últimas mensagens e os estados, regiões e faixas etárias já perguntados |
| **janela** | as 4 últimas mensagens |
| **inteira** | toda a conversa, até 20 mensagens |

### Por que uma API gratuita

O modelo local do projeto (mDeBERTa) apenas classifica. Carregar também um modelo gerador exigiria cerca de 6 GB a
mais de memória e aumentaria o tempo de resposta. Em contrapartida, a conversa **sai do computador** e depende de
internet e de um limite diário de pedidos.

## Testes dos modelos

### Memórias

Dez perguntas em sequência; a última volta à primeira. Cada memória gasta 10 pedidos.

```powershell
python -m src.teste_conversa notas
```

```powershell
python -m src.teste_conversa janela
```

```powershell
python -m src.teste_conversa inteira
```

Se a API falhar no meio, rode de novo para continuar. Para recomeçar, acrescente `--refazer`. Os resultados ficam em
`data/analisador/avaliacao_conversa.json` e aparecem na página **Do dado ao insight**.

Resultado da rodada com duas perguntas sobre a notícia da SCP (modelo `nvidia/nemotron-3.5-super-vl:free`):

| Memória | Acertos | Tokens de entrada (1ª → 10ª) | Aumento | Tempo mediano |
|---|---|---|---|---|
| **notas** (padrão) | 10 de 10 | 3.714 → 3.894 | +180 | 2,8 s |
| **janela** | 9 de 10 | 3.700 → 3.856 | +156 | 5,0 s |
| **inteira** | 10 de 10 | 3.700 → 4.530 | +830 | 3,5 s |

A janela errou a 10ª pergunta, que volta ao primeiro estado: respondeu Amazonas em vez de Acre. A memória inteira acertou
tudo, mas lê cada vez mais. A de notas acertou tudo com o menor crescimento. As diferenças de tempo vêm em grande parte
da fila do serviço gratuito e não são conclusivas. Em uma rodada anterior, antes de a notícia entrar no assistente, os
acertos foram os mesmos: notas 10 de 10, janela 9 de 10 e inteira 10 de 10.

### Classificador

```powershell
python -m src.bancada
```

| Modelo | Acertos (de 30) | Tempo por texto | Memória dos pesos |
|---|---|---|---|
| **mDeBERTa** (escolhido) | 21 | 0,3 s | 1.115 MB |
| Qwen 0.5B | 6 | 0,64 s | 1.976 MB |
| Qwen 1.5B | 19 | 1,15 s | 6.175 MB |

Detalhes em [docs/escolha_do_modelo.md](docs/escolha_do_modelo.md).

## Fontes dos dados

| Fonte | Coleta | Comando | Uso registrado |
|---|---|---|---|
| [IBGE/SIDRA, tabela 8174](https://sidra.ibge.gov.br/tabela/8174) | API | `python -m src.coleta_api_ibge` | dados de 2023 |
| [Sociedade Catarinense de Pediatria (SCP)](https://www.scp.org.br/gravidez-na-adolescencia-um-desafio-de-saude-publica-que-exige-o-olhar-atento-da-pediatria/) | Web scraping | `python -m src.coleta_web_scp` | autorizado, com citação da fonte |
| [UNFPA Brasil](https://brazil.unfpa.org/pt-br/preven%C3%A7%C3%A3o-da-gravidez-na-adolesc%C3%AAncia) | Web scraping | `python -m src.coleta_web2_unfpa` (texto) | trechos em trabalho acadêmico, com citação e link |
| Arquivo CSV | envio no painel | | conteúdo de quem envia |
| Observações | `POST /observacoes` | | conteúdo de quem envia |

Os dados já coletados estão em `data/`, então o painel funciona sem repetir a coleta.

## Estrutura

```
painel_tp5/
├── app.py                  menu e páginas
├── comum.py                dados em cache e estado da sessão
├── paginas/                páginas do painel
├── api/                    API: rotas, modelos de entrada e de resposta, erros
├── src/
│   ├── coleta_*.py         coleta do IBGE, da SCP e da UNFPA
│   ├── natalidade.py       cálculos
│   ├── trechos_scp.py      trechos da notícia usados pelo assistente
│   ├── conversa.py         instruções e fatos enviados ao modelo
│   ├── memoria.py          conversas salvas e o que o modelo lê
│   ├── motores_conversa.py chamada aos modelos do OpenRouter
│   ├── teste_conversa.py   teste das memórias
│   ├── classificador.py    classificador local
│   └── cliente_api.py      chamadas do painel à API
├── data/                   dados coletados, cópia local e avaliações
└── docs/                   artefatos do TDSP
```

## Documentação (TDSP)

- [Project Charter](docs/project_charter/projetc_charter.md)
- [Data Summary Report](docs/data_summary/data_summary.md)
- [Escolha do modelo de linguagem](docs/escolha_do_modelo.md)

## Cuidados e limites

- A conversa é enviada a um serviço externo (OpenRouter): **não escreva dados pessoais**.
- Quem tem o endereço (ID) de uma conversa pode lê-la.
- Os modelos podem errar. Confira os números no painel; as decisões são de pessoas.
- Os testes são pequenos: dez perguntas por memória, duas rodadas e conferência automática simples.
- O classificador erra principalmente em violência e em outros assuntos, e **não serve para triagem de casos**.
- Publicado apenas como painel (por exemplo, no Streamlit Community Cloud), as funções que dependem da API não
  funcionam.



## Uso de inteligência artificial no desenvolvimento

No TP5, usei o Claude como apoio na escrita do código da conversa com memória, das páginas de Conversa e Insights do painel (Apoio também na proposta dessa página) e dos testes. Também no apoio para revisão ortográfica e para complementar possíveis lacunas na atualização dos documentos `docs/data_summary` e `docs/project_charter` e este documento.