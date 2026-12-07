import time
from huggingface_hub import snapshot_download
from src.bancada import ESCOLHA  

MODELO = ESCOLHA['modelo']

NECESSARIO = ['*.json', '*.safetensors', '*.txt', '*.model']


if __name__ == '__main__':
    print(f'Baixando {MODELO} ...')
    tempo = time.perf_counter()
    pasta = snapshot_download(MODELO, allow_patterns=NECESSARIO)

    print(f'Pronto em {time.perf_counter() - tempo:.0f}')
    print(f'Localizado em: {pasta}')
