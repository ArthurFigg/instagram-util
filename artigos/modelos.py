from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class PostBruto:
    """Resposta da API do Substack, mais o estado do login no momento da busca."""

    dados: dict
    logado: bool


@dataclass(frozen=True)
class Artigo:
    titulo: str
    subtitulo: str | None
    autor: str
    url: str
    data_publicacao: date | None
    texto: str
    palavras: int
