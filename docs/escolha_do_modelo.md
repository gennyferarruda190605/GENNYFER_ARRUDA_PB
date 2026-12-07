# Escolha do modelo de linguagem


## 1. A tarefa

Classificar um texto curto sobre gravidez na adolescência, em português do Brasil, em um tema:

| Categoria | Do que trata |
|---|---|
| `educacao` | escola, educação sexual, abandono escolar, informação para jovens |
| `saude` | posto de saúde, contraceptivos, pré-natal, planejamento familiar, parto |
| `assistencia_social` | renda, pobreza, auxílio, moradia, creche, apoio às mães adolescentes |
| `violencia` | abuso, violência sexual, coação, exploração, denúncia |
| `politica_publica` | orçamento, programas, leis, dados e gestão |
| `outro` | assunto sem relação com o tema |

## 2. Requisitos "adequados" neste projeto

| Requisito | Por quê |
|---|---|
| Entende português do Brasil | Os textos são escritos por pessoas, em linguagem comum |
| Roda na CPU, sem nuvem | Roda na execução local, para quem não possui placa de vídeo, conseguirá executar |
| Responde em poucos segundos  |Quem solicita, espera na tela |
| Licença que permite o uso | Projeto acadêmico, pode ser compartilhado |

## 3. Candidatos e descartados

Fichas consultadas no Hugging Face, antes de baixar, em `src.ficha_modelo`.

| Modelo | Arquitetura | Treinado para | Forma de classificar | Licença | Restrito | Parâmetros | Download dos pesos |
|---|---|---|---|---|---|---|---|
| `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` | encoder (DeBERTa) | inferência textual (NLI), em várias línguas | zero-shot | MIT | não | 279 milhões | 0,56 GB |
| `Qwen/Qwen2.5-0.5B-Instruct` | decoder | gerar texto e seguir instruções | pontuar | Apache 2.0 | não | 494 milhões | 0,99 GB |
| `Qwen/Qwen2.5-1.5B-Instruct` | decoder | gerar texto e seguir instruções | pontuar | Apache 2.0 | não | 1.544 milhões | 3,09 GB |


**Famílias:** o mDeBERTa é um **encoder**, da família do **BERT**, lê o texto inteiro e dá notas. Ele foi treinado para dizer se uma frase é confirmada por um texto (inferência textual), e por isso consegue classificar em categorias novas. Os Qwen são **decoders**, da família do **GPT**, escrevem a próxima palavra.

O cartão dos modelos Qwen declara apenas inglês. A ficha é só uma pista, por isso eles foram medidos.

- **zero-shot:** O modelo avalia, para cada categoria, o quanto o texto confirma a frase "Este texto é sobre ...". Não foi treinado nas nossas categorias.
- **pontuar:** O modelo de conversa recebe as categorias com suas definições e comparamos a nota que ele dá ao início de cada nome. Ele não escreve a resposta, então não inventa categorias.

## 4. As medidas

Banco de provas: `data/analisador/banco_de_provas.csv`, com **30 frases fictícias**, 5 por categoria.
Resultado completo (com cada erro): `data/analisador/avaliacao.json`.

Computador: Intel Core Ultra 9 275HX, 31 GB de RAM, Windows 11, Python 3.14, na **CPU**, com `float32`.
**Nenhuma GPU foi usada.** A memória da tabela é a dos pesos, o programa inteiro usa um pouco mais.

| Modelo | Acertos (de 30) | Tempo por texto (mediana) | Carregar | Memória dos pesos |
|---|---|---|---|---|
| **mDeBERTa** (zero-shot) | **21** | **0,28 s** | 9,5 s | **1,1 GB** |
| Qwen 0.5B (pontuar) | 6 | 0,67 s | 3,1 s | 2,0 GB |
| Qwen 1.5B (pontuar) | 19 | 1,38 s | 8,6 s | 6,2 GB |


## 5. A decisão

**Escolhido: `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`, zero-shot, `float32`, na CPU.**
A decisão fica registrada em `ESCOLHA`, em `src/bancada.py`.

| Critério do TP4 | O que pesou |
|---|---|
| Desempenho | Mais acertos (21 de 30), treinado para inferência textual em várias línguas, incluindo português |
| Custo computacional local | Cerca de 5 vezes mais rápido e usa 5,5 vezes menos memória que o Qwen 1.5B, não precisa de GPU |
| Acessibilidade local | Licença MIT, sem conta ou token, download de cerca de 0,6 GB, funciona sem internet |

## 6. O que pesou contra, e o plano B

- **É um modelo encoder:** Classifica, mas não conversa nem escreve. Uma etapa com conversa precisará
  de um modelo gerador (decoder).
- **Plano B, medido:** `Qwen/Qwen2.5-1.5B-Instruct`, com 19 de 30, mais lento e com 6,2 GB de memória.
  Usá-lo na API exige trocar a técnica em `src/classificador.py`.
- **Violência é o ponto fraco:** Só 2 de 5. Um exemplo de abuso contra uma menina de 12 anos foi
  classificado como `assistencia_social`. O classificador não serve para triagem de casos ou para qualquer uso em tomada de decisões.
- **`outro` também erra muito** (2 de 5): Textos de outros assuntos tendem a cair em `politica_publica`.
- A confiança **não é a chance de acerto**: Há erros com confiança acima de 0,8.

## 7. Limites desta avaliação

- Amostra pequena: A diferença entre 21 e 19 acertos são só duas frases.
- As instruções e os rótulos não foram ajustados depois das medidas, ajustes poderiam mudar o resultado.
- Uma máquina só: Tempo e memória valem para ela.


## 8. Auxílio de IA

Usei o Claude (Sonnet 5.5, esforço médio) como apoio em duas partes: A comparação dos modelos candidatos, em `src/bancada.py`, e a integração do modelo escolhido, em `src/classificador.py`. Supervisionei e analisei cada trecho antes de aceitá-lo.