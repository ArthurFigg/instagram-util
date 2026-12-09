from collections.abc import Callable
from datetime import date
from pathlib import Path

from artigos.excecoes import ErroLogin, ErroTextoParcial
from artigos.formatadores import contar_palavras, html_para_markdown
from artigos.modelos import Artigo, PostBruto
from artigos.navegador import buscar_post

# Texto cortado traz só o começo; abaixo disso do total declarado, está incompleto.
_FRACAO_MINIMA_DO_TEXTO = 0.8


def _montar_artigo(dados: dict) -> Artigo:
    texto = html_para_markdown(dados.get("body_html") or "")
    autores = [autor["name"] for autor in dados.get("publishedBylines") or []]
    publicado = dados.get("post_date")
    return Artigo(
        titulo=dados["title"],
        subtitulo=dados.get("subtitle") or None,
        autor=", ".join(autores) or "autor desconhecido",
        url=dados["canonical_url"],
        data_publicacao=date.fromisoformat(publicado[:10]) if publicado else None,
        texto=texto,
        palavras=contar_palavras(texto),
    )


def _conferir_texto_completo(artigo: Artigo, post: PostBruto) -> None:
    declaradas = post.dados.get("wordcount") or 0
    if artigo.palavras >= declaradas * _FRACAO_MINIMA_DO_TEXTO:
        return
    if not post.logado:
        raise ErroLogin("Sem login do Substack no perfil do bot.")
    raise ErroTextoParcial(
        f"O texto veio parcial ({artigo.palavras} de {declaradas} palavras). "
        "O login pode ter vencido ou o post é só para assinantes pagos."
    )


def baixar_artigo(
    link: str,
    pasta_perfil: Path,
    buscar: Callable[[str, Path], PostBruto] = buscar_post,
) -> Artigo:
    """Baixa o artigo inteiro; recusa texto cortado em vez de gravá-lo como completo."""
    post = buscar(link, pasta_perfil)
    artigo = _montar_artigo(post.dados)
    _conferir_texto_completo(artigo, post)
    return artigo
