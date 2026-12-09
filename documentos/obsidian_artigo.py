import re
from datetime import date
from pathlib import Path

from artigos import Artigo

_CARACTERES_PROIBIDOS = re.compile(r'[\\/:*?"<>|#^\[\]]')
_MAXIMO_NOME = 100


def nome_do_arquivo(titulo: str) -> str:
    """Título sem os caracteres que o Windows ou o Obsidian não aceitam no nome."""
    limpo = _CARACTERES_PROIBIDOS.sub("", titulo)
    return " ".join(limpo.split())[:_MAXIMO_NOME].strip(" .")


def _montar_nota(artigo: Artigo, hoje: date, status_inicial: str | None) -> str:
    linhas = ["---", "tags:", "  - artigo"]
    if status_inicial:
        linhas.append(f"status: {status_inicial}")
    linhas += [
        f"autor: {artigo.autor}",
        f"fonte: {artigo.url}",
        f"salvo_em: {hoje:%Y-%m-%d}",
    ]
    if artigo.data_publicacao:
        linhas.append(f"publicado_em: {artigo.data_publicacao:%Y-%m-%d}")
    linhas += ["---", "", f"# {artigo.titulo}", ""]
    if artigo.subtitulo:
        linhas += [f"*{artigo.subtitulo}*", ""]
    linhas += [artigo.texto]
    return "\n".join(linhas)


def gravar_nota_artigo(
    pasta: Path, artigo: Artigo, hoje: date, status_inicial: str | None = None
) -> Path | None:
    """Cria a nota do artigo; devolve None se ela já existia (não sobrescreve)."""
    caminho = pasta / f"{nome_do_arquivo(artigo.titulo)}.md"
    if caminho.exists():
        return None
    caminho.write_text(_montar_nota(artigo, hoje, status_inicial), encoding="utf-8")
    return caminho
