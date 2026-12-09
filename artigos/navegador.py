import re
from pathlib import Path

from playwright.sync_api import Error as ErroPlaywright
from playwright.sync_api import sync_playwright

from artigos.excecoes import ErroBusca, ErroLinkArtigo
from artigos.modelos import PostBruto

_LIMITE_MS = 45_000
_ESPERA_LOGIN_SEGUNDOS = 300
_FOLGA_GRAVAR_MS = 5_000
_PADRAO_SLUG = re.compile(r"/p/([^/?#]+)")

# Roda dentro da página para que o pedido saia do próprio navegador (mesmo
# login e mesma "cara" para o Cloudflare); de fora, o pedido costuma ser barrado.
_BUSCAR_POST = """async (caminho) => {
    const resposta = await fetch(`/api/v1/${caminho}`, {credentials: 'include'});
    if (!resposta.ok) return {erro: resposta.status};
    return await resposta.json();
}"""

_CHECAR_LOGIN = """async () => {
    const resposta = await fetch('/api/v1/subscriptions', {credentials: 'include'});
    return resposta.status;
}"""

# Quem está logado cai direto no leitor (/home/post/p-<id>) sem redirecionar
# para a newsletter; por isso o artigo também pode ser pedido pelo id.
_PADRAO_ID = re.compile(r"/home/post/p-(\d+)")
# Sem login esse endereço responde 401; logado, 200 ou 400 (pede parâmetro).
_SEM_LOGIN = (401, 403)


def _abrir_contexto(playwright, pasta_perfil: Path, visivel: bool):
    # Edge já vem no Windows: dispensa baixar um navegador de ~150 MB.
    # O perfil é só do bot, separado do Edge de uso diário.
    return playwright.chromium.launch_persistent_context(
        str(pasta_perfil),
        channel="msedge",
        headless=not visivel,
        ignore_default_args=["--enable-automation"],
        args=["--disable-blink-features=AutomationControlled"],
    )


def _tem_login(pagina) -> bool:
    """Pergunta ao Substack se a sessão vale (só a lista de assinaturas exige login).

    Olhar o cookie não serve: ele nasce quando você digita o e-mail, antes do código.
    """
    return pagina.evaluate(_CHECAR_LOGIN) not in _SEM_LOGIN


def _caminho_da_api(url: str) -> str:
    por_slug = _PADRAO_SLUG.search(url)
    if por_slug:
        return f"posts/{por_slug.group(1)}"
    por_id = _PADRAO_ID.search(url)
    if por_id:
        return f"posts/by-id/{por_id.group(1)}"
    raise ErroLinkArtigo("O link não leva a um artigo do Substack.")


def buscar_post(link: str, pasta_perfil: Path) -> PostBruto:
    """Abre o link no navegador do bot e devolve o JSON do post."""
    try:
        with sync_playwright() as playwright:
            contexto = _abrir_contexto(playwright, pasta_perfil, visivel=False)
            try:
                pagina = contexto.new_page()
                pagina.goto(link, wait_until="domcontentloaded", timeout=_LIMITE_MS)
                logado = _tem_login(pagina)
                dados = pagina.evaluate(_BUSCAR_POST, _caminho_da_api(pagina.url))
            finally:
                contexto.close()
    except ErroPlaywright as erro:
        raise ErroBusca(f"O navegador falhou: {str(erro)[:200]}") from erro

    if "erro" in dados:
        raise ErroBusca(f"O Substack recusou o pedido (código {dados['erro']}).")
    # Pelo id, o post vem embrulhado em {"post": {...}}.
    return PostBruto(dados=dados.get("post", dados), logado=logado)


def _login_confirmado(pagina) -> bool:
    try:
        return _tem_login(pagina)
    except ErroPlaywright:
        # A página está trocando de endereço (passo do login); tenta de novo.
        if pagina.is_closed():
            raise
        return False


def entrar_na_conta(pasta_perfil: Path) -> None:
    """Abre uma janela visível para você entrar; o login fica no perfil do bot."""
    with sync_playwright() as playwright:
        contexto = _abrir_contexto(playwright, pasta_perfil, visivel=True)
        try:
            pagina = contexto.new_page()
            pagina.goto("https://substack.com/sign-in", timeout=_LIMITE_MS)
            print("Entre na sua conta na janela aberta. Fecho sozinho ao detectar.")
            # Sem input(): rodando por "!" ou tarefa agendada não há teclado.
            for _ in range(_ESPERA_LOGIN_SEGUNDOS):
                if _login_confirmado(pagina):
                    # Dá tempo de o navegador gravar o login no perfil.
                    pagina.wait_for_timeout(_FOLGA_GRAVAR_MS)
                    print("Login confirmado e salvo.")
                    return
                pagina.wait_for_timeout(1000)
            print("Não detectei o login a tempo. Rode de novo.")
        except ErroPlaywright:
            print("A janela foi fechada antes de o login ser detectado.")
        finally:
            contexto.close()
