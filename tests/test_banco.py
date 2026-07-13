"""Testes do banco. O foco e o guarda-corpo de leitura: como o SQL vem de um
LLM, ele e entrada nao-confiavel, entao a validacao e a parte que mais precisa
de cobertura.
"""
import sqlite3

import pytest

from agente import banco, config


@pytest.fixture
def banco_temp(tmp_path, monkeypatch):
    """Cria um sqlite descartavel e aponta o config pra ele."""
    db = tmp_path / "teste.db"
    con = sqlite3.connect(db)
    con.executescript(
        """
        CREATE TABLE clientes (cliente_id INTEGER, nome TEXT, uf TEXT);
        CREATE TABLE pedidos (pedido_id INTEGER, cliente_id INTEGER, total REAL);
        INSERT INTO clientes VALUES (1, 'Ana', 'PR'), (2, 'Bruno', 'SP'), (3, 'Carla', 'PR');
        INSERT INTO pedidos VALUES (1, 1, 100.0), (2, 2, 250.0), (3, 1, 50.0);
        """
    )
    con.commit()
    con.close()
    monkeypatch.setattr(config, "DB", str(db))
    return db


# --- guarda-corpo de leitura -------------------------------------------------

@pytest.mark.parametrize("sql", [
    "SELECT * FROM clientes",
    "select nome from clientes where uf = 'PR'",
    "  SELECT 1  ",
    "WITH x AS (SELECT 1 AS n) SELECT n FROM x",
    "(SELECT * FROM clientes)",
])
def test_aceita_leitura(sql):
    assert banco.eh_somente_leitura(sql) is True


@pytest.mark.parametrize("sql", [
    "INSERT INTO clientes VALUES (9, 'X', 'RJ')",
    "UPDATE clientes SET uf = 'RJ'",
    "DELETE FROM pedidos",
    "DROP TABLE clientes",
    "ALTER TABLE clientes ADD COLUMN x TEXT",
    "CREATE TABLE t (a INT)",
    "TRUNCATE clientes",
    "ATTACH DATABASE 'outro.db' AS o",
    "PRAGMA table_info(clientes)",
])
def test_bloqueia_escrita(sql):
    assert banco.eh_somente_leitura(sql) is False


def test_bloqueia_sql_injection_encadeado():
    # SELECT valido seguido de um comando destrutivo: tem que barrar.
    sql = "SELECT cliente_id FROM pedidos; DROP TABLE pedidos"
    assert banco.eh_somente_leitura(sql) is False


# --- introspeccao de schema --------------------------------------------------

def test_schema_lista_tabelas(banco_temp):
    schema = banco.schema_texto()
    assert "TABELA clientes" in schema
    assert "TABELA pedidos" in schema
    assert "cliente_id" in schema
    assert "total" in schema


# --- execucao ----------------------------------------------------------------

def test_executa_select(banco_temp):
    cols, linhas = banco.executa(
        "SELECT uf, COUNT(*) FROM clientes GROUP BY uf ORDER BY uf"
    )
    assert cols == ["uf", "COUNT(*)"]
    assert linhas == [("PR", 2), ("SP", 1)]


def test_executa_recusa_escrita(banco_temp):
    with pytest.raises(ValueError):
        banco.executa("DELETE FROM pedidos")


def test_executa_respeita_max_linhas(banco_temp, monkeypatch):
    monkeypatch.setattr(config, "MAX_LINHAS", 2)
    cols, linhas = banco.executa("SELECT * FROM clientes")
    assert len(linhas) == 2
