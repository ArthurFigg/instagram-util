class ErroArtigo(Exception):
    """Base dos erros ao baixar um artigo."""


class ErroLinkArtigo(ErroArtigo):
    pass


class ErroLogin(ErroArtigo):
    """Sem login do Substack no perfil do navegador (nunca entrou ou venceu)."""


class ErroBusca(ErroArtigo):
    pass


class ErroTextoParcial(ErroArtigo):
    pass
