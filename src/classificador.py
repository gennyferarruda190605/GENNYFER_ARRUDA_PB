import time
from dataclasses import dataclass
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline
from src.bancada import CATEGORIAS, ESCOLHA, ROTULOS_ZERO_SHOT, carregar_banco


MODELO = ESCOLHA['modelo']
HIPOTESE = 'Este texto é sobre {}.'


@dataclass
class Motor:
    nome: str
    tokenizador: object
    modelo: object
    pipeline: object
    segundos_para_carregar: float


def carregar_motor(nome: str = MODELO, dtype: str = ESCOLHA['dtype'], so_local: bool = True) -> Motor:

    relogio = time.perf_counter()
    tipo = 'auto' if dtype == 'auto' else getattr(torch, dtype)

    tokenizador = AutoTokenizer.from_pretrained(nome, local_files_only=so_local)
    modelo = AutoModelForSequenceClassification.from_pretrained(nome, local_files_only=so_local, dtype=tipo)
    modelo.eval()                      
    classificador = pipeline('zero-shot-classification', model=modelo, tokenizer=tokenizador)

    return Motor(nome, tokenizador, modelo, classificador, round(time.perf_counter() - relogio, 1))


def modelo_classificador(texto: str, motor: Motor) -> dict:

    rotulos = [ROTULOS_ZERO_SHOT[categoria] for categoria in CATEGORIAS]

    saida = motor.pipeline(texto, candidate_labels=rotulos, hypothesis_template=HIPOTESE)
    notas = dict(zip(saida['labels'], saida['scores']))
    probabilidades = {c: round(notas[ROTULOS_ZERO_SHOT[c]], 3) for c in CATEGORIAS}
    melhor = max(CATEGORIAS, key=probabilidades.get)

    return {
        'categoria_sugerida': melhor,
        'confianca': probabilidades[melhor],
        'probabilidades': probabilidades,
    }


if __name__ == '__main__':
    motor = carregar_motor()
    print(f'{motor.nome} · carregado em {motor.segundos_para_carregar} s\n')

    for item in carregar_banco()[:6]:
        relogio = time.perf_counter()
        resultado = modelo_classificador(item['texto'], motor)
        print(f"nº {item['id']} anotada: {item['categoria']:<18} sugerida: {resultado['categoria_sugerida']:<18} "
              f"confiança {resultado['confianca']:.2f}  ({time.perf_counter() - relogio:.1f} s)")
