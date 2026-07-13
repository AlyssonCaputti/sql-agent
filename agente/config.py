"""Configuracoes do agente. A chave da API vem de variavel de ambiente -
nunca deixo chave no codigo.
"""
import os

# Modelo da Anthropic. Opus 4.8 e o mais capaz; da pra trocar por
# claude-haiku-4-5 se quiser algo mais barato/rapido pra perguntas simples.
MODELO = os.environ.get("SQL_AGENT_MODEL", "claude-opus-4-8")

# Banco sqlite de exemplo (mesma escolha dos meus outros projetos: qualquer
# um roda sem instalar servidor de banco).
DB = os.environ.get("SQL_AGENT_DB", "loja.db")

# Teto de linhas que a gente devolve pro modelo depois de rodar a query.
# Evita estourar contexto se a pessoa pedir "me mostra todos os pedidos".
MAX_LINHAS = 50


def checa_chave():
    """Falha cedo e com mensagem clara se a chave nao estiver setada."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit(
            "ANTHROPIC_API_KEY nao definida.\n"
            "  PowerShell:  $env:ANTHROPIC_API_KEY = 'sk-ant-...'\n"
            "  bash:        export ANTHROPIC_API_KEY='sk-ant-...'"
        )
