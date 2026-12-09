"""Entrada manual no Substack: rode uma vez (e de novo se o login vencer).

uv run python -m artigos.entrar
"""

from artigos.navegador import entrar_na_conta
from config import Configuracoes


def main() -> None:
    # O pydantic-settings lê o .env; o pyright não enxerga isso.
    configuracoes = Configuracoes()  # pyright: ignore[reportCallIssue]
    entrar_na_conta(configuracoes.pasta_perfil_navegador)


if __name__ == "__main__":
    main()
