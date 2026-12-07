# sql-agent

Agente que responde perguntas em português sobre um banco de dados: recebe a
pergunta em linguagem natural, escreve o SQL, executa (somente leitura) e
responde com base nos números que vieram do banco.

Usa a **API da Anthropic (Claude)** com *tool use*: o modelo não devolve só um
texto com SQL dentro; ele **chama uma ferramenta** `rodar_sql`, e eu executo a
query passando pela minha própria validação antes de tocar o banco. Ou seja, a
query gerada pelo modelo é tratada como entrada não confiável.

## Como funciona

```
pergunta (PT)  ->  Claude escreve SQL  ->  ferramenta rodar_sql
                                                   |
                                          agente/banco.py valida
                                          (só SELECT/WITH) e executa
                                                   |
                        resultado <- linhas do sqlite -> Claude responde (PT)
```

- **`agente/agente.py`**: o loop do agente (Messages API + tool use).
- **`agente/banco.py`**: introspecção do schema e execução **somente leitura**
  (bloqueia INSERT/UPDATE/DELETE/DROP etc.).
- **`agente/config.py`**: modelo, banco e leitura da chave via variável de
  ambiente (nenhuma chave no código).
- **`criar_banco.py`**: monta um `loja.db` de exemplo para testar.

## Como rodar

```bash
pip install -r requirements.txt

# chave da Anthropic (não fica no código)
export ANTHROPIC_API_KEY="sk-ant-..."     # bash
# $env:ANTHROPIC_API_KEY = "sk-ant-..."   # PowerShell

python criar_banco.py                     # cria loja.db de exemplo
python main.py "quanto cada UF faturou em pedidos entregues?"
```

Sem argumento, `python main.py` entra em modo interativo.

## Testes

```bash
pip install pytest
pytest
```

Os testes cobrem a parte crítica: o guarda-corpo de leitura. Como o SQL vem de
um LLM, ele é tratado como entrada não confiável, e os testes garantem que
INSERT/UPDATE/DELETE/DROP (e até `SELECT; DROP` encadeado) sejam barrados antes
de tocar o banco.

## Exemplos de pergunta

- "quantos clientes tem por UF?"
- "qual o produto mais vendido em quantidade?"
- "qual o faturamento total de pedidos entregues, ignorando os cancelados?"
- "quem são os 3 clientes que mais gastaram?"

## Decisões de projeto

- **sqlite** de propósito: qualquer um roda sem instalar servidor de banco.
- **Schema lido do banco em tempo de execução** (`PRAGMA table_info`), nao
  escrito à mão. Se o banco mudar, o agente acompanha.
- **Guarda-corpo de leitura**: a validação rejeita qualquer comando que não seja
  `SELECT`/`WITH`. O modelo pode escrever a query, mas não consegue alterar dados.
- **Resultado truncado** em 50 linhas antes de voltar para o modelo, para não
  estourar o contexto em perguntas do tipo "lista tudo".

## Limitações

- Banco de exemplo pequeno e fictício: o foco é o agente, não os dados.
- Só leitura: não serve para pipelines de escrita.
- Uma pergunta ambigua pode gerar uma query que responde algo diferente do que
  se queria; o agente mostra o SQL que rodou para dar para conferir.
