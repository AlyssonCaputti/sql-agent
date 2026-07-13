"""Acesso ao banco sqlite: introspeccao do schema e execucao segura de queries.

Duas responsabilidades:
  - schema_texto(): monta uma descricao do schema pra dar de contexto pro modelo.
  - executa(): roda a query que o modelo gerou, mas SO leitura.
"""
import sqlite3

from . import config


def conecta():
    return sqlite3.connect(config.DB)


def schema_texto():
    """Le o schema real do banco e devolve como CREATE TABLE + amostra de colunas.

    Dou isso pro modelo em vez de escrever o schema na mao: se o banco mudar,
    o agente acompanha sozinho.
    """
    con = conecta()
    linhas = []
    tabelas = con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    for (tabela,) in tabelas:
        cols = con.execute(f"PRAGMA table_info({tabela})").fetchall()
        desc_cols = [f"  {c[1]} {c[2]}" for c in cols]  # nome + tipo
        linhas.append(f"TABELA {tabela} (\n" + ",\n".join(desc_cols) + "\n)")
    con.close()
    return "\n\n".join(linhas)


def eh_somente_leitura(sql):
    """Bloqueia qualquer coisa que nao seja SELECT/WITH.

    O modelo gera a query, entao trato ela como nao-confiavel: nao deixo
    INSERT/UPDATE/DELETE/DROP chegarem no banco.
    """
    limpo = sql.strip().lstrip("(").lstrip().lower()
    if not (limpo.startswith("select") or limpo.startswith("with")):
        return False
    proibidos = (
        "insert ", "update ", "delete ", "drop ", "alter ",
        "create ", "replace ", "truncate ", "attach ", "pragma ",
    )
    return not any(p in limpo for p in proibidos)


def executa(sql):
    """Roda a query e devolve (colunas, linhas). Levanta erro se nao for leitura."""
    if not eh_somente_leitura(sql):
        raise ValueError("So aceito consultas de leitura (SELECT/WITH).")
    con = conecta()
    try:
        cur = con.execute(sql)
        colunas = [d[0] for d in cur.description] if cur.description else []
        linhas = cur.fetchmany(config.MAX_LINHAS)
    finally:
        con.close()
    return colunas, linhas
