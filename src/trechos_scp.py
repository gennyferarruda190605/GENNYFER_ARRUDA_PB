from src.coleta_web_scp import obter_frases

# Cada frase é achada pelo começo
TRECHOS = (
    ('causas', 'Trata-se de um fenômeno multifatorial'),
    ('riscos', 'A gestação precoce, especialmente'),
    ('riscos', 'Os impactos não se limitam ao corpo'),
    ('consequências', 'A gravidez precoce impacta diretamente'),
    ('consequências', 'A gravidez precoce frequentemente interrompe'),
    ('prevenção', 'A prevenção passa, necessariamente'),
    ('prevenção', 'Ações contínuas, com linguagem'),
    ('prevenção', 'O acesso facilitado a métodos contraceptivos'),
    ('prevenção', 'A prevenção da gravidez na adolescência exige'),
    ('prevenção', 'Saúde, educação, assistência social'),
    ('prevenção', 'Programas como o Saúde na Escola'),
)


def trechos_scp(frases: list[str] | None = None) -> list[tuple[str, str]]:

    if frases is None:
        try:
            frases = obter_frases()
        except FileNotFoundError:
            return []

    return [(assunto, frase) for assunto, comeco in TRECHOS for frase in frases if frase.startswith(comeco)]


def fatos_scp(frases: list[str] | None = None) -> list[str]:

    achados = trechos_scp(frases)
    if not achados:
        return []

    return (['- Trechos de uma notícia da SCP (Sociedade Catarinense de Pediatria):']
            + [f'- SCP, {assunto}: {frase}.' for assunto, frase in achados])


if __name__ == '__main__':
    achados = trechos_scp()
    print(f'{len(achados)} de {len(TRECHOS)} trechos encontrados')
    for linha in fatos_scp():
        print(linha)