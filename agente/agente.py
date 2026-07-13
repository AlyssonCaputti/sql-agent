"""Agente texto->SQL usando a Anthropic API.

Fluxo:
  1. a pessoa faz uma pergunta em portugues;
  2. dou pro Claude o schema do banco + uma ferramenta 'rodar_sql';
  3. o Claude escreve a query, chama a ferramenta, eu executo (so leitura) e
     devolvo o resultado;
  4. o Claude olha o resultado e responde em portugues.

Uso 'tool use' de proposito: assim a query passa pela minha validacao
(agente/banco.py) antes de tocar o banco, em vez de eu confiar cegamente no
texto que o modelo gerou.
"""
import anthropic

from . import banco, config

# Ferramenta que o modelo pode chamar. O schema deixa explicito que o input
# e uma unica query SELECT.
FERRAMENTA_SQL = {
    "name": "rodar_sql",
    "description": (
        "Executa uma consulta SQL de LEITURA (SELECT/WITH) no banco sqlite e "
        "devolve as linhas. Use para responder perguntas sobre os dados. "
        "Nunca use INSERT/UPDATE/DELETE - o banco e somente leitura."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {
                "type": "string",
                "description": "A consulta SELECT a executar.",
            }
        },
        "required": ["sql"],
    },
}


def _system_prompt():
    return (
        "Voce e um analista de dados que traduz perguntas em portugues para SQL "
        "(dialeto sqlite) e responde com base nos dados.\n\n"
        "Schema do banco:\n\n"
        f"{banco.schema_texto()}\n\n"
        "Regras:\n"
        "- Sempre use a ferramenta rodar_sql para obter os dados antes de "
        "responder; nao invente numeros.\n"
        "- Uma pergunta pode exigir mais de uma consulta.\n"
        "- No fim, responda em portugues, de forma direta, citando os numeros "
        "que vieram do banco."
    )


def _formata_resultado(colunas, linhas):
    """Vira as linhas do sqlite em texto tabular pro modelo ler."""
    if not linhas:
        return "(nenhuma linha)"
    cab = " | ".join(colunas)
    corpo = "\n".join(" | ".join(str(v) for v in linha) for linha in linhas)
    aviso = ""
    if len(linhas) >= config.MAX_LINHAS:
        aviso = f"\n(resultado truncado em {config.MAX_LINHAS} linhas)"
    return f"{cab}\n{corpo}{aviso}"


def pergunta(texto, verbose=True):
    """Roda o loop do agente para uma pergunta e devolve a resposta final."""
    config.checa_chave()
    cliente = anthropic.Anthropic()

    mensagens = [{"role": "user", "content": texto}]

    while True:
        resposta = cliente.messages.create(
            model=config.MODELO,
            max_tokens=4096,
            thinking={"type": "adaptive"},
            system=_system_prompt(),
            tools=[FERRAMENTA_SQL],
            messages=mensagens,
        )

        # Guarda o turno do assistente inteiro (inclui os blocos de tool_use).
        mensagens.append({"role": "assistant", "content": resposta.content})

        if resposta.stop_reason != "tool_use":
            # Nao pediu ferramenta -> e a resposta final em texto.
            texto_final = "".join(
                b.text for b in resposta.content if b.type == "text"
            )
            return texto_final

        # Executa cada chamada de ferramenta e junta os resultados.
        resultados = []
        for bloco in resposta.content:
            if bloco.type != "tool_use":
                continue
            sql = bloco.input["sql"]
            if verbose:
                print(f"\n[SQL]\n{sql}\n")
            try:
                colunas, linhas = banco.executa(sql)
                conteudo = _formata_resultado(colunas, linhas)
                erro = False
            except Exception as e:  # devolve o erro pro modelo se corrigir
                conteudo = f"Erro ao executar: {e}"
                erro = True
            resultados.append({
                "type": "tool_result",
                "tool_use_id": bloco.id,
                "content": conteudo,
                "is_error": erro,
            })

        mensagens.append({"role": "user", "content": resultados})
