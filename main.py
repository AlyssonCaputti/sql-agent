"""CLI do agente texto->SQL.

Uso:
    python main.py "quanto cada UF faturou em pedidos entregues?"

Sem argumento, entra num modo interativo (pergunta atras de pergunta).
"""
import sys

from agente import agente


def uma_pergunta(texto):
    resposta = agente.pergunta(texto)
    print("\n" + "=" * 60)
    print(resposta)


def interativo():
    print("Agente SQL - digite sua pergunta (ou 'sair').")
    while True:
        try:
            texto = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if texto.lower() in ("sair", "exit", "quit", ""):
            break
        uma_pergunta(texto)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        uma_pergunta(" ".join(sys.argv[1:]))
    else:
        interativo()
