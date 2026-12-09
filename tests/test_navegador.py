import pytest

from artigos import ErroLinkArtigo
from artigos.navegador import _caminho_da_api


def test_endereco_da_newsletter_pede_o_post_pelo_slug():
    url = "https://x.substack.com/p/como-construir?utm=1"
    assert _caminho_da_api(url) == "posts/como-construir"


def test_endereco_do_leitor_pede_o_post_pelo_id():
    url = "https://substack.com/home/post/p-220715451"
    assert _caminho_da_api(url) == "posts/by-id/220715451"


def test_endereco_sem_post_levanta_erro_de_link():
    with pytest.raises(ErroLinkArtigo):
        _caminho_da_api("https://substack.com/home")
