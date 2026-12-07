import argparse
import csv
import json
import os
import platform
import statistics
import time
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ARQ_BANCO = BASE / 'data' / 'analisador' / 'banco_de_provas.csv'
ARQ_AVALIACAO = BASE / 'data' / 'analisador' / 'avaliacao.json'

ESCOLHA = {
    'modelo': 'MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7',
    'tarefa': 'zero-shot',
    'dtype': 'float32',
}

CANDIDATOS = {
    'MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7': 'zero-shot',
    'Qwen/Qwen2.5-0.5B-Instruct': 'pontuar',
    'Qwen/Qwen2.5-1.5B-Instruct': 'pontuar',
}

DEFINICOES = {
    'educacao': 'escola, educação sexual, aulas, professores, abandono escolar, informação para jovens',
    'saude': 'posto de saúde, contraceptivos, pré-natal, consultas, planejamento familiar, parto',
    'assistencia_social': 'renda, pobreza, auxílio, moradia, creche, apoio psicológico e familiar às mães adolescentes',
    'violencia': 'abuso ou violência sexual, estupro, meninas muito jovens, coação, exploração, denúncia',
    'politica_publica': 'orçamento, investimento, programas e leis do governo, dados, monitoramento, gestão',
    'outro': 'qualquer assunto que não tenha relação com gravidez na adolescência',
}

CATEGORIAS = list(DEFINICOES)

INSTRUCOES = (
    'Você classifica textos em português sobre gravidez na adolescência no Brasil.\n'
    'Categorias:\n'
    + ''.join(f'- {categoria}: {definicao}\n' for categoria, definicao in DEFINICOES.items())
    + 'Responda apenas com o nome de UMA categoria, exatamente como escrito acima.'
)

ROTULOS_ZERO_SHOT = {
    'educacao': 'educação e escola',
    'saude': 'saúde e atendimento médico',
    'assistencia_social': 'assistência social e renda',
    'violencia': 'violência e abuso',
    'politica_publica': 'políticas públicas e governo',
    'outro': 'outro assunto',
}


def carregar_banco(caminho: Path = ARQ_BANCO) -> list[dict]:

    with open(caminho, encoding='utf-8', newline='') as arquivo:
        return list(csv.DictReader(arquivo))


def _preparar_zero_shot(modelo: str, dtype: str):

    from src.classificador import carregar_motor, modelo_classificador

    motor = carregar_motor(modelo, dtype, so_local=False)       

    def prever(texto):
        resultado = modelo_classificador(texto, motor)
        return resultado['categoria_sugerida'], resultado['confianca']

    return prever, motor.modelo


def _preparar_pontuando(modelo: str, dtype: str):

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tipo = 'auto' if dtype == 'auto' else getattr(torch, dtype)
    tokenizador = AutoTokenizer.from_pretrained(modelo)
    rede = AutoModelForCausalLM.from_pretrained(modelo, dtype=tipo)
    rede.eval()

    tokens = [tokenizador.encode(categoria, add_special_tokens=False)[0] for categoria in CATEGORIAS]
    if len(set(tokens)) != len(tokens):
        raise ValueError(f'Duas categorias começam com o mesmo token no modelo {modelo}.')

    def prever(texto):
        mensagens = [{'role': 'system', 'content': INSTRUCOES},
                     {'role': 'user', 'content': f'Texto: {texto}\nCategoria:'}]
        entrada = tokenizador.apply_chat_template(mensagens, add_generation_prompt=True,
                                                  return_tensors='pt', return_dict=True)
        with torch.no_grad():
            saida = rede(**entrada)
        probabilidades = torch.softmax(saida.logits[0, -1, tokens].float(), dim=0).tolist()
        melhor = max(range(len(CATEGORIAS)), key=lambda i: probabilidades[i])
        return CATEGORIAS[melhor], round(probabilidades[melhor], 3)

    return prever, rede


def medir(modelo: str, tarefa: str, dtype: str = 'float32') -> dict:

    preparar = _preparar_zero_shot if tarefa == 'zero-shot' else _preparar_pontuando
    banco = carregar_banco()

    relogio = time.perf_counter()
    prever, rede = preparar(modelo, dtype)
    carga = time.perf_counter() - relogio
    pesos = sum(p.numel() * p.element_size() for p in rede.parameters())

    prever(banco[0]['texto'])                       

    tempos, erros = [], []
    for item in banco:
        relogio = time.perf_counter()
        categoria, confianca = prever(item['texto'])
        tempos.append(time.perf_counter() - relogio)

        if categoria != item['categoria']:
            erros.append({'id': int(item['id']), 'esperada': item['categoria'], 'sugerida': categoria,
                          'confianca': confianca, 'texto': item['texto']})

    return {
        'modelo': modelo,
        'tarefa': tarefa,
        'dtype': str(next(rede.parameters()).dtype).replace('torch.', ''),
        'arquitetura': 'encoder' if tarefa == 'zero-shot' else 'decoder',
        'acertos': len(banco) - len(erros),
        'total': len(banco),
        's_por_texto': round(statistics.median(tempos), 2),
        's_max': round(max(tempos), 2),
        's_carga': round(carga, 1),
        'pesos_mb': round(pesos / 1e6),
        'maquina': f'{platform.system()} {platform.release()} · {os.cpu_count()} núcleos lógicos · CPU',
        'medido_em': datetime.now().strftime('%d/%m/%Y %H:%M'),
        'erros': erros,
    }


def registrar(resultado: dict, caminho: Path = ARQ_AVALIACAO) -> None:

    def chave(medida):
        return medida['modelo'], medida['tarefa'], medida['dtype']

    anteriores = json.loads(caminho.read_text(encoding='utf-8')) if caminho.exists() else []
    novas = [m for m in anteriores if chave(m) != chave(resultado)] + [resultado]
    caminho.write_text(json.dumps(novas, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description='Mede modelos no banco de provas.')
    args.add_argument('--modelo', help='nome no Hugging Face (sem esta opção: todos os candidatos)')
    args.add_argument('--tarefa', choices=['zero-shot', 'pontuar'], help='padrão: a anotada em CANDIDATOS')
    args.add_argument('--dtype', choices=['float32', 'bfloat16', 'float16', 'auto'], default='float32',
                      help='tipo dos números do modelo: muda a memória e o tempo')
    a = args.parse_args()

    if a.modelo and not (a.tarefa or a.modelo in CANDIDATOS):
        args.error('modelo fora de CANDIDATOS: informe --tarefa zero-shot ou --tarefa pontuar')

    for nome in [a.modelo] if a.modelo else CANDIDATOS:
        print(f'\n===== {nome}')
        try:
            r = medir(nome, a.tarefa or CANDIDATOS[nome], a.dtype)
        except Exception as erro:           
            print(f'NÃO MEDIDO: {type(erro).__name__}: {erro}')
            continue

        registrar(r)
        print(f"{r['tarefa']} · {r['dtype']} · {r['acertos']} de {r['total']} certos · "
              f"{r['s_por_texto']} s por texto (máx. {r['s_max']}) · carga {r['s_carga']} s · pesos {r['pesos_mb']} MB")
        for e in r['erros']:
            print(f"  nº {e['id']:>2}: esperada {e['esperada']:<18} sugerida {e['sugerida']:<18} ({e['confianca']})")
