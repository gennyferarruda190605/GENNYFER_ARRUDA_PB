import sys
from huggingface_hub import HfApi
from src.bancada import CANDIDATOS

BYTES_POR_PARAMETRO = 4   # Em float32, cada parâmetro ocupa 4 bytes


def ficha(nome: str) -> dict:

    info = HfApi().model_info(nome, files_metadata=True)
    cartao = info.card_data or {}

    linguas = cartao.get('language')
    if isinstance(linguas, str):
        linguas = [linguas]


    pesos = [a.size for a in info.siblings if a.rfilename.endswith('.safetensors') and '/' not in a.rfilename]
    parametros = info.safetensors.total if info.safetensors else None

    return {
        'tarefa': info.pipeline_tag,
        'biblioteca': info.library_name,
        'licenca': cartao.get('license'),
        'restrito': bool(info.gated),
        'linguas': linguas or [],
        'parametros_milhoes': round(parametros / 1e6) if parametros else None,
        'download_gb': round(sum(pesos) / 1e9, 2) if pesos else None,
        'memoria_gb': round(parametros * BYTES_POR_PARAMETRO / 1e9, 1) if parametros else None,
    }


def alertas(ficha: dict) -> list[str]:

    avisos = []

    if ficha['restrito']:
        avisos.append('restrito: exige conta, aceite da licença e token')
    if ficha['biblioteca'] not in ('transformers', 'sentence-transformers'):
        avisos.append(f"biblioteca {ficha['biblioteca']}: confira se carrega com o Transformers")
    if ficha['tarefa'] not in ('zero-shot-classification', 'text-generation'):
        avisos.append(f"tarefa {ficha['tarefa']}: o projeto não usa este tipo de modelo")
    if not {'pt', 'multilingual'} & set(ficha['linguas']):
        avisos.append('o cartão não declara português: confirme na bancada')
    if ficha['memoria_gb'] and ficha['memoria_gb'] > 8:
        avisos.append(f"cerca de {ficha['memoria_gb']} GB de memória: pesado para este computador")

    return avisos


if __name__ == '__main__':
    for nome in sys.argv[1:] or CANDIDATOS:
        try:
            dados = ficha(nome)
        except Exception as erro:       
            print(f'{nome}\n   não consegui ler a ficha: {type(erro).__name__}\n')
            continue

        print(nome)
        print(f"   tarefa: {dados['tarefa']} · licença: {dados['licenca']} · restrito: {dados['restrito']}")
        print(f"   línguas: {dados['linguas'][:10] or 'não declara'}")
        print(f"   parâmetros: {dados['parametros_milhoes']} milhões · download: {dados['download_gb']} GB · "
              f"memória: {dados['memoria_gb']} GB")
        for aviso in alertas(dados):
            print(f'   ATENÇÃO: {aviso}')
        print()
