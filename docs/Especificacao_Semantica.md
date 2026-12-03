# Trabalho de Compiladores — Parte 3: Especificação dos Aspectos Semânticos (C-Hurras)

**Equipe:** João Leonardo Lívero Lavaqui, João Vitor da Silva, Matheus Barros

---

## 1. Visão Geral

Este documento especifica as regras semânticas da linguagem **C-Hurras**, complementando as especificações léxica e sintática definidas nas etapas anteriores. A análise semântica opera sobre a Árvore Sintática Abstrata (AST) gerada pelo analisador sintático SLR(1), com o auxílio de uma **Tabela de Símbolos** para o controle de declarações, escopos e tipos.

---

## 2. Sistema de Tipos

A linguagem C-Hurras possui três tipos primitivos atribuíveis a variáveis e um tipo literal restrito à saída:

| Tipo em C-Hurras | Equivalente | Valores / Literais | Pode ser variável? |
|---|---|---|---|
| `vaca` | `int` (inteiro) | Literais inteiros (ex.: `0`, `42`, `-10`) | Sim |
| `frango` | `char` (caractere) | Literais de caractere (ex.: `'a'`, `'z'`) e `servido` (`\n`) | Sim |
| `porco` | `bool` (booleano) | `ponto_certo` (verdadeiro) e `queimado` (falso) | Sim |
| `string` | cadeia de caracteres | Literais entre aspas duplas (ex.: `"Olá"`) | **Não** (uso restrito ao comando `servir`) |

---

## 3. Regras de Declaração e Escopo

- **RS-01 (Declaração prévia obrigatória):** Toda variável utilizada em atribuições, expressões, comandos de entrada (`espetar`), comandos de saída (`servir`) ou condições deve ter sido previamente declarada no escopo atual ou em um escopo envolvente.
- **RS-02 (Proibição de redeclaração no mesmo escopo):** Não é permitido declarar duas variáveis com o mesmo identificador dentro de um mesmo escopo.
- **RS-03 (Escopo de bloco e sombreamento):** Blocos delimitados por `{ ... }` (presentes em `ta_no_ponto?`, `queimou`, `rodizio` e `grelhar`) abrem um novo escopo aninhado. Variáveis declaradas em um bloco interno não são visíveis após o fechamento do bloco, podendo referenciar variáveis de escopos externos.
- **RS-04 (Variável de iteração do `grelhar`):** No laço `grelhar <id> <limite> { ... }`, a variável de iteração `<id>` é implicitamente do tipo `vaca` (inteiro) e pertence ao escopo do laço, sendo inicializada com `0` e incrementada de `1` em `1` até `<limite> - 1`. Caso `<id>` já exista no escopo atual, não deve conflitar com um tipo diferente de `vaca`.

---

## 4. Regras de Atribuição e Compatibilidade de Tipos

- **RS-05 (Compatibilidade na atribuição):** Em uma atribuição `<id> = <expr>;`, o tipo da expressão à direita deve ser compatível com o tipo declarado da variável à esquerda:
  - `vaca` aceita expressões do tipo `vaca`.
  - `frango` aceita expressões do tipo `frango` (incluindo o literal `servido`).
  - `porco` aceita expressões do tipo `porco` (`ponto_certo`, `queimado`, resultados de operadores relacionais e lógicos).
- **RS-06 (Restrição de `string`):** Literais `string` não podem ser atribuídos a variáveis nem utilizados em expressões aritméticas, relacionais ou lógicas; seu uso é permitido exclusivamente como argumento do comando `servir`.

---

## 5. Regras de Expressões e Operadores

- **RS-07 (Operadores aritméticos binários `+`, `-`, `*`, `/`, `%`):** Ambos os operandos devem ser do tipo `vaca` (`int`), e o resultado da expressão é do tipo `vaca`.
- **RS-08 (Negação aritmética unária `-`):** O operando deve ser do tipo `vaca`, e o resultado é do tipo `vaca`.
- **RS-09 (Operadores relacionais de ordem `<`, `>`, `<=`, `>=`):** Os operandos devem ser do tipo `vaca` (ou ambos do mesmo tipo ordenável, como `frango`), produzindo resultado do tipo `porco` (`bool`).
- **RS-10 (Operadores relacionais de igualdade `==`, `!=`):** Ambos os operandos devem possuir o mesmo tipo (`vaca` com `vaca`, `frango` com `frango` ou `porco` com `porco`), produzindo resultado do tipo `porco` (`bool`).
- **RS-11 (Operadores lógicos binários `&&`, `||` e unário `!`):** Os operandos devem ser do tipo `porco` (`bool`), e o resultado da expressão é do tipo `porco`.
- **RS-12 (Divisão ou módulo por constante zero):** Quando o divisor literal em `/` ou `%` for `0`, caracteriza-se erro semântico de divisão por zero.

---

## 6. Regras das Estruturas de Controle

- **RS-13 (Condição do `ta_no_ponto?`):** A expressão condicional do `ta_no_ponto? <cond> { ... }` deve resultar no tipo `porco` (`bool`).
- **RS-14 (Condição do `rodizio`):** A expressão condicional do laço `rodizio <cond> { ... }` deve resultar no tipo `porco` (`bool`).
- **RS-15 (Limite do `grelhar`):** A expressão de limite em `grelhar <id> <limite> { ... }` deve resultar no tipo `vaca` (`int`).

---

## 7. Regras de Entrada e Saída (I/O)

- **RS-16 (Comando `espetar`):** Em `espetar <id>;`, o argumento deve ser um identificador de variável previamente declarada (tipos `vaca`, `frango` ou `porco`).
- **RS-17 (Comando `servir`):** Em `servir <item1>, <item2>, ...;`, cada item pode ser um literal `string`, o literal `servido`, uma variável previamente declarada ou qualquer expressão semanticamente válida dos tipos `vaca`, `frango` ou `porco`.

---

## 8. Resumo de Erros Semânticos Previstos

| Código | Erro Semântico | Exemplo Inválido em C-Hurras |
|---|---|---|
| `ES-01` | Uso de variável não declarada | `x = 10;` (sem `vaca x;` antes) |
| `ES-02` | Redeclaração de variável no mesmo escopo | `vaca a; vaca a;` |
| `ES-03` | Incompatibilidade de tipos na atribuição | `vaca a; a = ponto_certo;` ou `porco f; f = servido;` |
| `ES-04` | Operação aritmética com tipo não inteiro | `vaca a; porco p; a = a + p;` |
| `ES-05` | Operação lógica com tipo não booleano | `vaca a; porco p; p = !a;` |
| `ES-06` | Comparação entre tipos incompatíveis | `vaca a; frango c; ta_no_ponto? a == c {}` |
| `ES-07` | Condição não booleana em `ta_no_ponto?` ou `rodizio` | `vaca a; rodizio a {}` |
| `ES-08` | Limite não inteiro em `grelhar` | `porco p; grelhar i p {}` |
| `ES-09` | Uso de `espetar` com variável não declarada | `espetar nao_existe;` |
| `ES-10` | Divisão ou resto por zero literal | `vaca a; a = 10 / 0;` |
