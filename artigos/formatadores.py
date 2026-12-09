from bs4 import BeautifulSoup
from markdownify import markdownify

# Blocos que o Substack mistura ao texto e que não são o artigo.
_CLASSES_DE_PROPAGANDA = (
    "subscription-widget-wrap",
    "subscription-widget-wrap-editor",
    "button-wrapper",
    "captioned-button-wrap",
    "install-substack-app-embed",
)


def html_para_markdown(html: str) -> str:
    sopa = BeautifulSoup(html, "html.parser")
    for classe in _CLASSES_DE_PROPAGANDA:
        for bloco in sopa.find_all(class_=classe):
            bloco.decompose()
    # Imagem do Substack vem dentro de <picture>/<source> com dezenas de
    # tamanhos; o markdown só precisa da <img> principal.
    for fonte in sopa.find_all("source"):
        fonte.decompose()
    texto = markdownify(str(sopa), heading_style="ATX")
    linhas = [linha.rstrip() for linha in texto.splitlines()]
    return "\n".join(linhas).strip() + "\n"


def contar_palavras(texto: str) -> int:
    return len(texto.split())
