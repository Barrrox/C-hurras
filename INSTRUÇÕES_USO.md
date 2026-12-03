# C-hurras

**Bah, o C-hurras é uma linguagem barril dobrado, pensada praquela gurizada tri bagual que gosta de assar uma costela e tomar um tchopssinho enquanto paleia com os códigos**

## Instruções de uso do Compilador:

Rode o comando `python main.py <arquivo_codigo>`, em que `arquivo_codigo` é um arquivo de texto formatado em UTF-8.

Exemplo:

```terminal
python main.py CodigosChurras/TestaTudo.churras
```

A pasta `CodigosChurras` contém códigos implementados na linguagem, incluindo `TestaTudo.churras`, que exercita todas as primitivas definidas no C-hurras.

### Pipeline executado

Ao executar `python main.py <arquivo_codigo>`, o compilador executa em sequência:

1. **Análise Léxica** (`src/analisador_lexico.py`): tokenização do código-fonte.
2. **Análise Sintática SLR(1) e construção da AST** (`src/analisador_sintatico.py` e `src/arvore_ast.py`): validação sintática e geração da Árvore Sintática Abstrata.
3. **Geração de Código Intermediário (TAC)** (`src/gerador_tac.py`): tradução da AST para Código de Três Endereços.

### Saída esperada

Em caso de compilação bem-sucedida:
- A Árvore Sintática Abstrata (AST) e o Código de Três Endereços (TAC) são exibidos no terminal.
- O código TAC gerado também é salvo automaticamente em `output/codigo_tac.txt` (compatível com a **Berti VM** para execução).

Em caso de erro léxico ou sintático, a mensagem de erro com a respectiva linha é exibida no terminal e a geração de código é interrompida.
