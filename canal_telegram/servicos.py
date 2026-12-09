import re

_PADRAO_LINK = re.compile(
    r"https?://(?:www\.)?instagram\.com/(?:reel|reels|p|tv)/[\w-]+/?[^\s]*"
)
# Post do Substack: no endereço da newsletter (/p/), no link de compartilhar do
# app (/home/post/p-) e no link aberto (open.substack.com/pub/<nome>/p/).
_PADRAO_LINK_SUBSTACK = re.compile(
    r"https?://(?:[\w-]+\.)?substack\.com/(?:p/|home/post/p-|pub/[\w-]+/p/)[^\s]*"
)


def extrair_link_instagram(texto: str) -> str | None:
    """Devolve o primeiro link de reel/post do Instagram no texto, ou None."""
    achado = _PADRAO_LINK.search(texto)
    return achado.group(0) if achado else None


def extrair_link_substack(texto: str) -> str | None:
    """Devolve o primeiro link de post do Substack no texto, ou None."""
    achado = _PADRAO_LINK_SUBSTACK.search(texto)
    return achado.group(0) if achado else None
