import logging
from datetime import date

from artigos import ErroArtigo, ErroLogin, baixar_artigo
from canal_telegram import ClienteTelegram
from config import Configuracoes
from documentos import gravar_nota_artigo
from documentos.obsidian_artigo import nome_do_arquivo

registro = logging.getLogger("instagram-util")

_COMO_ENTRAR = (
    "O login do Substack não está ativo. No PC, rode na pasta do bot:\n"
    "uv run python -m artigos.entrar"
)


def processar_artigo(
    telegram: ClienteTelegram,
    configuracoes: Configuracoes,
    id_conversa: int,
    link: str,
) -> None:
    telegram.enviar_mensagem(id_conversa, "Baixando o artigo...")
    try:
        artigo = baixar_artigo(link, configuracoes.pasta_perfil_navegador)
    except ErroLogin:
        telegram.enviar_mensagem(id_conversa, _COMO_ENTRAR)
        return
    except (ErroArtigo, OSError) as erro:
        registro.warning("Falha ao baixar %s: %s", link, erro)
        telegram.enviar_mensagem(id_conversa, f"Não consegui: {erro}")
        return

    pasta = configuracoes.obsidian_pasta_artigos
    if pasta is None:
        nome = f"{nome_do_arquivo(artigo.titulo)}.md"
        telegram.enviar_arquivo(id_conversa, nome, artigo.texto)
        return
    nota = gravar_nota_artigo(
        pasta, artigo, date.today(), configuracoes.obsidian_status_inicial
    )
    aviso = "Nota criada" if nota else "Já existia nota"
    telegram.enviar_mensagem(
        id_conversa,
        f"{aviso} no Obsidian: {artigo.titulo} ({artigo.palavras} palavras)",
    )
