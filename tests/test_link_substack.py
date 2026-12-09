import pytest

from canal_telegram import extrair_link_substack


@pytest.mark.parametrize(
    "link",
    [
        "https://inteligenciaabrasileira.substack.com/p/como-construir-um-produto",
        "https://substack.com/home/post/p-220715451",
        "https://open.substack.com/pub/inteligenciaabrasileira/p/como-construir",
    ],
)
def test_link_de_post_do_substack_e_devolvido(link):
    assert extrair_link_substack(link) == link


def test_link_no_meio_do_texto_e_achado():
    texto = "olha https://x.substack.com/p/abc?utm=1 muito bom"
    assert extrair_link_substack(texto) == "https://x.substack.com/p/abc?utm=1"


@pytest.mark.parametrize(
    "texto",
    [
        "",
        "sem link",
        "https://www.instagram.com/reel/ABC123/",
        "https://x.substack.com/",
        "https://x.substack.com/archive",
    ],
)
def test_texto_sem_link_de_post_devolve_none(texto):
    assert extrair_link_substack(texto) is None
