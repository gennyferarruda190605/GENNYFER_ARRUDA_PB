import json
import threading
from datetime import datetime, timedelta
from pathlib import Path


ARQUIVO = Path(__file__).resolve().parent.parent / 'data' / 'observacoes' / 'observacoes.json'

FORMATO_DATA = '%d/%m/%Y %H:%M'
PRAZO_REPETIDA = timedelta(minutes=10)


_TRAVA = threading.Lock()

UFS = (
    'Acre', 'Alagoas', 'Amapá', 'Amazonas', 'Bahia', 'Ceará', 'Distrito Federal', 'Espírito Santo',
    'Goiás', 'Maranhão', 'Mato Grosso', 'Mato Grosso do Sul', 'Minas Gerais', 'Pará', 'Paraíba',
    'Paraná', 'Pernambuco', 'Piauí', 'Rio de Janeiro', 'Rio Grande do Norte', 'Rio Grande do Sul',
    'Rondônia', 'Roraima', 'Santa Catarina', 'São Paulo', 'Sergipe', 'Tocantins',
)

class ObservacaoRepetida(Exception):

    def __init__(self, anterior: dict):
        super().__init__('observação repetida')
        self.anterior = anterior



def carregar_observacoes() -> list[dict]:

    if not ARQUIVO.exists():
        return []

    # Um arquivo vazio vale como "nenhuma observação" (sem isso, json.loads dá erro)
    conteudo = ARQUIVO.read_text(encoding='utf-8').strip()
    return json.loads(conteudo) if conteudo else []



def repetida(observacoes: list[dict], uf: str, texto: str, agora: datetime) -> dict | None:

    for observacao in observacoes:
        enviada_em = datetime.strptime(observacao['recebido_em'], FORMATO_DATA)

        if observacao['uf'] == uf and observacao['texto'] == texto and agora - enviada_em < PRAZO_REPETIDA:
            return observacao
        
    return None


def gravar_observacao(uf: str, texto: str) -> dict:

    with _TRAVA:
        observacoes = carregar_observacoes()
        agora = datetime.now()

        anterior = repetida(observacoes, uf, texto, agora)
        if anterior:
            raise ObservacaoRepetida(anterior)

        nova = {
            'id': len(observacoes) + 1,
            'recebido_em': agora.strftime(FORMATO_DATA),
            'uf': uf,
            'texto': texto
        }
        observacoes.append(nova)

        ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
        ARQUIVO.write_text(json.dumps(observacoes, ensure_ascii=False, indent=2), encoding='utf-8')

    return nova


if __name__ == '__main__':
    print(f'{len(carregar_observacoes())} observação gravada')