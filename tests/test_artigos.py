from datetime import date

import pytest

from artigos import (
    ErroLogin,
    ErroTextoParcial,
    PostBruto,
    baixar_artigo,
)
from artigos.formatadores import contar_palavras, html_para_markdown

_CORPO = "<p>" + " ".join(["palavra"] * 100) + "</p>"


def _post(corpo: str = _CORPO, palavras: int = 100, logado: bool = True) -> PostBruto:
    dados = {
        "title": "Título",
        "subtitle": "Subtítulo",
        "body_html": corpo,
        "wordcount": palavras,
        "canonical_url": "https://x.substack.com/p/titulo",
        "post_date": "2026-10-16T16:30:50.510Z",
        "publishedBylines": [{"name": "Autora"}],
    }
    return PostBruto(dados=dados, logado=logado)


def _baixar(post: PostBruto, tmp_path):
    return baixar_artigo("link", tmp_path, buscar=lambda link, pasta: post)


def test_titulo_vira_cabecalho_markdown():
    assert html_para_markdown("<h2>Fase 1</h2><p>x</p>").startswith("## Fase 1")


def test_link_vira_link_markdown():
    assert "[aqui](https://a.com)" in html_para_markdown(
        '<a href="https://a.com">aqui</a>'
    )


def test_bloco_de_assinatura_e_removido():
    html = '<p>texto</p><div class="subscription-widget-wrap">Assine</div>'
    assert "Assine" not in html_para_markdown(html)


def test_contar_palavras_ignora_espacos_extras():
    assert contar_palavras("a  b\n\nc") == 3


def test_artigo_completo_traz_o_titulo(tmp_path):
    assert _baixar(_post(), tmp_path).titulo == "Título"


def test_artigo_completo_traz_o_autor(tmp_path):
    assert _baixar(_post(), tmp_path).autor == "Autora"


def test_artigo_completo_traz_a_data(tmp_path):
    assert _baixar(_post(), tmp_path).data_publicacao == date(2026, 10, 16)


def test_artigo_completo_conta_as_palavras(tmp_path):
    assert _baixar(_post(), tmp_path).palavras == 100


def test_texto_cortado_com_login_levanta_texto_parcial(tmp_path):
    with pytest.raises(ErroTextoParcial):
        _baixar(_post(palavras=1000, logado=True), tmp_path)


def test_texto_cortado_sem_login_levanta_erro_de_login(tmp_path):
    with pytest.raises(ErroLogin):
        _baixar(_post(palavras=1000, logado=False), tmp_path)


def test_post_aberto_sem_login_e_aceito(tmp_path):
    assert _baixar(_post(logado=False), tmp_path).palavras == 100


def test_post_sem_wordcount_nao_e_tratado_como_cortado(tmp_path):
    assert _baixar(_post(palavras=0), tmp_path).palavras == 100
