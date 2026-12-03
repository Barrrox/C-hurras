import os
from arvore_ast import noAST


_MAPA_TIPOS: dict[str, str] = {
    "vaca": "int",
    "int": "int",
    "frango": "char",
    "char": "char",
    "porco": "bool",
    "bool": "bool",
}

_LITERAIS_ESPECIAIS: dict[str, str] = {
    "ponto_certo": "1",
    "queimado": "0",
    "servido": '" "',
}

_OPERADORES_RELACIONAIS = {"==", "!=", "<", ">", "<=", ">="}
_OPERADORES_ARITMETICOS = {"+", "-", "*", "/", "%"}
_PRECEDENCIA_TIPO: dict[str, int] = {"bool": 0, "char": 1, "int": 2}


class GeradorTAC:
    """Gera Código de Três Endereços (Three-Address Code - TAC) a partir da AST."""

    def __init__(self) -> None:
        self._contador_temp: int = 0
        self._contador_rotulo: int = 0
        self._instrucoes: list[str] = []

    def _novo_temporario(self) -> str:
        self._contador_temp += 1
        return f"t{self._contador_temp}"

    def _novo_rotulo(self) -> str:
        self._contador_rotulo += 1
        return f"L{self._contador_rotulo}"

    def _emitir(self, instrucao: str) -> None:
        self._instrucoes.append(instrucao)

    @staticmethod
    def _normalizar_tipo(tipo_dado: str | None) -> str | None:
        if tipo_dado is None:
            return None
        return _MAPA_TIPOS.get(tipo_dado, tipo_dado)

    def _converter_se_necessario(
        self,
        operando: str,
        tipo_origem: str | None,
        tipo_destino: str | None,
    ) -> str:
        origem = self._normalizar_tipo(tipo_origem)
        destino = self._normalizar_tipo(tipo_destino)
        if origem is None or destino is None or origem == destino:
            return operando
        temp = self._novo_temporario()
        self._emitir(f"{temp} = {origem}to{destino}({operando})")
        return temp

    @staticmethod
    def _tipo_comum(tipo_a: str | None, tipo_b: str | None) -> str | None:
        norm_a = GeradorTAC._normalizar_tipo(tipo_a)
        norm_b = GeradorTAC._normalizar_tipo(tipo_b)
        if norm_a is None or norm_b is None or norm_a == norm_b:
            return norm_a or norm_b
        rank_a = _PRECEDENCIA_TIPO.get(norm_a, -1)
        rank_b = _PRECEDENCIA_TIPO.get(norm_b, -1)
        return norm_a if rank_a >= rank_b else norm_b

    def gerar(self, arvore_ast: noAST | None) -> list[str]:
        """Percorre a AST e retorna a lista de instruções TAC geradas."""
        self._contador_temp = 0
        self._contador_rotulo = 0
        self._instrucoes = []

        if arvore_ast is None:
            return []

        self._visitar(arvore_ast)
        return list(self._instrucoes)

    def _visitar(self, no: noAST | None) -> None:
        if no is None:
            return

        if no.tipo in {"churras", "programa"}:
            for filho in no.filhos:
                self._visitar(filho)
        elif no.tipo == "declaracao":
            # Declarações apenas registram tipos na tabela de símbolos; não emitem TAC.
            return
        elif no.tipo == "operacao":
            if no.valor == "=":
                self._gerar_atribuicao(no)
            else:
                self._gerar_expressao(no)
        elif no.tipo == "if":
            self._gerar_if(no)
        elif no.tipo == "while":
            self._gerar_while(no)
        elif no.tipo == "for":
            self._gerar_for(no)
        elif no.tipo == "entrada":
            self._gerar_entrada(no)
        elif no.tipo == "saida":
            self._gerar_saida(no)
        else:
            raise ValueError(f"Tipo de nó AST não suportado no GeradorTAC: {no.tipo!r} (linha {no.linha})")

    def _gerar_atribuicao(self, no: noAST) -> None:
        destino = no.filhos[0]
        expr = no.filhos[1]
        valor_dir = self._gerar_expressao(expr)
        valor_dir = self._converter_se_necessario(valor_dir, expr.tipo_dado, destino.tipo_dado)
        self._emitir(f"{destino.valor} = {valor_dir}")

    def _gerar_operandos_binarios(self, no: noAST) -> tuple[str, str]:
        esq, dir_ = no.filhos[0], no.filhos[1]
        op_esq = self._gerar_expressao(esq)
        op_dir = self._gerar_expressao(dir_)

        if no.valor in _OPERADORES_ARITMETICOS:
            tipo_alvo = no.tipo_dado or self._tipo_comum(esq.tipo_dado, dir_.tipo_dado)
        elif no.valor in _OPERADORES_RELACIONAIS:
            tipo_alvo = self._tipo_comum(esq.tipo_dado, dir_.tipo_dado)
        else:
            tipo_alvo = None

        if tipo_alvo is not None:
            op_esq = self._converter_se_necessario(op_esq, esq.tipo_dado, tipo_alvo)
            op_dir = self._converter_se_necessario(op_dir, dir_.tipo_dado, tipo_alvo)

        return op_esq, op_dir

    def _gerar_condicao_desvio(self, condicao: noAST, rotulo_falso: str) -> None:
        """Emite desvio condicional falso, preservando 'ifFalse x relop y goto L' quando aplicável."""
        rotulo_verdadeiro = self._novo_rotulo()
        if (
            condicao.tipo == "operacao"
            and condicao.valor in _OPERADORES_RELACIONAIS
            and len(condicao.filhos) == 2
        ):
            op_esq, op_dir = self._gerar_operandos_binarios(condicao)
            self._emitir(f"if {op_esq} {condicao.valor} {op_dir} goto {rotulo_verdadeiro}")
        else:
            res_cond = self._gerar_expressao(condicao)
            self._emitir(f"if {res_cond} goto {rotulo_verdadeiro}")
        self._emitir(f"goto {rotulo_falso}")
        self._emitir(f"{rotulo_verdadeiro}:")

    def _gerar_if(self, no: noAST) -> None:
        condicao = no.filhos[0]
        bloco_if = next((f for f in no.filhos[1:] if f.tipo == "churras"), None)
        no_else = next((f for f in no.filhos[1:] if f.tipo == "else"), None)

        if no_else is not None:
            rotulo_else = self._novo_rotulo()
            rotulo_fim = self._novo_rotulo()
            self._gerar_condicao_desvio(condicao, rotulo_else)
            self._visitar(bloco_if)
            self._emitir(f"goto {rotulo_fim}")
            self._emitir(f"{rotulo_else}:")
            bloco_else = next((f for f in no_else.filhos if f.tipo == "churras"), None)
            self._visitar(bloco_else)
            self._emitir(f"{rotulo_fim}:")
        else:
            rotulo_fim = self._novo_rotulo()
            self._gerar_condicao_desvio(condicao, rotulo_fim)
            self._visitar(bloco_if)
            self._emitir(f"{rotulo_fim}:")

    def _gerar_while(self, no: noAST) -> None:
        condicao = no.filhos[0]
        bloco = next((f for f in no.filhos[1:] if f.tipo == "churras"), None)

        rotulo_inicio = self._novo_rotulo()
        rotulo_fim = self._novo_rotulo()

        self._emitir(f"{rotulo_inicio}:")
        self._gerar_condicao_desvio(condicao, rotulo_fim)
        self._visitar(bloco)
        self._emitir(f"goto {rotulo_inicio}")
        self._emitir(f"{rotulo_fim}:")

    def _gerar_for(self, no: noAST) -> None:
        var_iter = no.filhos[0]
        limite_exp = no.filhos[1]
        bloco = next((f for f in no.filhos[2:] if f.tipo == "churras"), None)

        self._emitir(f"{var_iter.valor} = 0")
        limite = self._gerar_expressao(limite_exp)

        rotulo_inicio = self._novo_rotulo()
        rotulo_corpo = self._novo_rotulo()
        rotulo_fim = self._novo_rotulo()

        self._emitir(f"{rotulo_inicio}:")
        self._emitir(f"if {var_iter.valor} < {limite} goto {rotulo_corpo}")
        self._emitir(f"goto {rotulo_fim}")
        self._emitir(f"{rotulo_corpo}:")
        self._visitar(bloco)
        temp_inc = self._novo_temporario()
        self._emitir(f"{temp_inc} = {var_iter.valor} + 1")
        self._emitir(f"{var_iter.valor} = {temp_inc}")
        self._emitir(f"goto {rotulo_inicio}")
        self._emitir(f"{rotulo_fim}:")

    def _gerar_entrada(self, no: noAST) -> None:
        alvo = no.filhos[0]
        self._emitir(f"read {alvo.valor}")

    def _gerar_saida(self, no: noAST) -> None:
        argumentos = [self._gerar_expressao(item) for item in no.filhos]
        for arg in argumentos:
            self._emitir(f"print {arg}")

    def _gerar_expressao(self, no: noAST) -> str:
        if no.tipo in _LITERAIS_ESPECIAIS:
            return _LITERAIS_ESPECIAIS[no.tipo]

        if no.tipo == "char":
            valor = str(no.valor)
            if len(valor) >= 2 and valor.startswith("'") and valor.endswith("'"):
                return f'"{valor[1:-1]}"'
            return valor

        if no.tipo in {"id", "int", "string"}:
            return str(no.valor)

        if no.tipo == "operacao":
            # Operação unária (- ou !)
            if len(no.filhos) == 1:
                operando = self._gerar_expressao(no.filhos[0])
                temp = self._novo_temporario()
                self._emitir(f"{temp} = {no.valor}{operando}")
                return temp

            # Operação binária
            op_esq, op_dir = self._gerar_operandos_binarios(no)
            temp = self._novo_temporario()
            self._emitir(f"{temp} = {op_esq} {no.valor} {op_dir}")
            return temp

        raise ValueError(f"Expressão não suportada no GeradorTAC: {no.tipo!r} (linha {no.linha})")

    def imprimir(self, codigo_tac: list[str]) -> None:
        for instrucao in codigo_tac:
            print(instrucao)

    def salvar(self, codigo_tac: list[str], caminho_saida: str = "output/codigo_tac.txt") -> None:
        diretorio = os.path.dirname(caminho_saida)
        if diretorio:
            os.makedirs(diretorio, exist_ok=True)
        with open(caminho_saida, "w", encoding="utf-8") as arquivo:
            for instrucao in codigo_tac:
                arquivo.write(f"{instrucao}\n")
