"""Cria um banco sqlite de exemplo (loja.db) com dados ficticios pra testar o
agente. Roda com:  python criar_banco.py

Coloquei de proposito alguns casos que exigem JOIN e agregacao, pra dar o que
o agente traduzir.
"""
import sqlite3
from pathlib import Path

DB = "loja.db"

SCHEMA = """
DROP TABLE IF EXISTS itens_pedido;
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS produtos;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
    cliente_id   INTEGER PRIMARY KEY,
    nome         TEXT,
    uf           TEXT,
    data_cadastro TEXT
);
CREATE TABLE produtos (
    produto_id INTEGER PRIMARY KEY,
    nome       TEXT,
    categoria  TEXT,
    preco      REAL
);
CREATE TABLE pedidos (
    pedido_id   INTEGER PRIMARY KEY,
    cliente_id  INTEGER REFERENCES clientes(cliente_id),
    data_pedido TEXT,
    status      TEXT
);
CREATE TABLE itens_pedido (
    item_id        INTEGER PRIMARY KEY,
    pedido_id      INTEGER REFERENCES pedidos(pedido_id),
    produto_id     INTEGER REFERENCES produtos(produto_id),
    quantidade     INTEGER,
    preco_unitario REAL
);
"""

CLIENTES = [
    (1, "Ana Souza", "PR", "2025-01-10"),
    (2, "Bruno Lima", "SP", "2025-02-03"),
    (3, "Carla Dias", "PR", "2025-02-20"),
    (4, "Diego Alves", "RJ", "2025-03-15"),
    (5, "Elaine Rocha", "SP", "2025-04-01"),
]

PRODUTOS = [
    (1, "Teclado Mecanico", "Perifericos", 250.0),
    (2, "Mouse Gamer", "Perifericos", 150.0),
    (3, "Monitor 27pol", "Monitores", 1200.0),
    (4, "Headset", "Audio", 300.0),
    (5, "Webcam HD", "Perifericos", 200.0),
]

PEDIDOS = [
    (1, 1, "2025-03-01", "entregue"),
    (2, 2, "2025-03-05", "entregue"),
    (3, 1, "2025-04-10", "entregue"),
    (4, 3, "2025-04-12", "cancelado"),
    (5, 4, "2025-05-02", "entregue"),
    (6, 5, "2025-05-20", "entregue"),
]

ITENS = [
    (1, 1, 1, 1, 250.0),
    (2, 1, 2, 2, 150.0),
    (3, 2, 3, 1, 1200.0),
    (4, 3, 4, 1, 300.0),
    (5, 3, 2, 1, 150.0),
    (6, 4, 5, 3, 200.0),
    (7, 5, 3, 2, 1200.0),
    (8, 6, 1, 1, 250.0),
    (9, 6, 4, 2, 300.0),
]


def main():
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO clientes VALUES (?,?,?,?)", CLIENTES)
    con.executemany("INSERT INTO produtos VALUES (?,?,?,?)", PRODUTOS)
    con.executemany("INSERT INTO pedidos VALUES (?,?,?,?)", PEDIDOS)
    con.executemany("INSERT INTO itens_pedido VALUES (?,?,?,?,?)", ITENS)
    con.commit()
    con.close()
    print(f"banco criado: {Path(DB).resolve()}")


if __name__ == "__main__":
    main()
