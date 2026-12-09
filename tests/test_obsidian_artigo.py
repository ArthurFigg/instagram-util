from datetime import date

from artigos import Artigo
from documentos import gravar_nota_artigo
from documentos.obsidian_artigo import nome_do_arquivo

_HOJE = date(2026, 11, 16)


def _artigo(titulo: str = "Como construir: um produto?") -> Artigo:
    return Artigo(
        titulo=titulo,
        subtitulo="As 3 fases",
        autor="Autora",
        url="https://x.substack.com/p/a",
        data_publicacao=date(2026, 10, 16),
        texto="Corpo do artigo.\n",
        palavras=3,
    )


def test_nome_do_arquivo_remove_caracteres_proibidos():
    assert nome_do_arquivo('A/B: "C"?') == "AB C"


def test_nome_do_arquivo_limita_o_tamanho():
    assert len(nome_do_arquivo("a" * 300)) == 100


def test_nota_e_criada_com_o_titulo_limpo(tmp_path):
    caminho = gravar_nota_artigo(tmp_path, _artigo(), _HOJE)
    assert caminho == tmp_path / "Como construir um produto.md"


def test_nota_traz_o_texto_do_artigo(tmp_path):
    caminho = gravar_nota_artigo(tmp_path, _artigo(), _HOJE)
    assert caminho and "Corpo do artigo." in caminho.read_text(encoding="utf-8")


def test_nota_traz_a_fonte_no_cabecalho(tmp_path):
    caminho = gravar_nota_artigo(tmp_path, _artigo(), _HOJE)
    assert caminho and "fonte: https://x.substack.com/p/a" in caminho.read_text(
        encoding="utf-8"
    )


def test_nota_traz_o_status_quando_pedido(tmp_path):
    caminho = gravar_nota_artigo(tmp_path, _artigo(), _HOJE, "novo")
    assert caminho and "status: novo" in caminho.read_text(encoding="utf-8")


def test_nota_nao_traz_status_por_padrao(tmp_path):
    caminho = gravar_nota_artigo(tmp_path, _artigo(), _HOJE)
    assert caminho and "status:" not in caminho.read_text(encoding="utf-8")


def test_nota_existente_nao_e_sobrescrita(tmp_path):
    gravar_nota_artigo(tmp_path, _artigo(), _HOJE)
    assert gravar_nota_artigo(tmp_path, _artigo(), _HOJE) is None
