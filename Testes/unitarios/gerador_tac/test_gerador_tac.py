import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../src")))

from analisador_lexico import Lexer
from analisador_sintatico import ParserSLR
from arvore_ast import noAST
from gerador_tac import GeradorTAC


_PARSER = ParserSLR()
_TABELA_SLR = _PARSER.criar_tabelaSLR()


def gerar_tac(codigo: str) -> list[str]:
    lexer = Lexer()
    tokens = lexer.analisar_lexico(codigo)
    ast = _PARSER.analisar_sintaxeAUX(tokens, _TABELA_SLR)
    assert ast is not None, f"Falha sintática inesperada em: {codigo}"
    return GeradorTAC().gerar(ast)


def test_tac_ast_nula_e_apenas_declaracoes():
    gerador = GeradorTAC()
    assert gerador.gerar(None) == []
    assert gerar_tac("vaca a; frango c; porco flag;") == []


def test_tac_atribuicoes_simples_e_literais():
    tac = gerar_tac(
        """
        vaca a;
        frango c;
        porco p;
        a = 10;
        a = b;
        c = 'z';
        p = ponto_certo;
        p = queimado;
        p = servido;
        """
    )
    assert tac == [
        "a = 10",
        "a = b",
        "c = 'z'",
        "p = 1",
        "p = 0",
        "p = '\\n'",
    ]


def test_tac_precedencia_expressao_pdf():
    tac = gerar_tac("a = b + c * d;")
    assert tac == [
        "t1 = c * d",
        "t2 = b + t1",
        "a = t2",
    ]


def test_tac_operacoes_unarias():
    tac = gerar_tac("a = -b; p = !flag;")
    assert tac == [
        "t1 = -b",
        "a = t1",
        "t2 = !flag",
        "p = t2",
    ]


def test_tac_operacoes_logicas_e_relacionais_pdf():
    tac = gerar_tac("x = (a > b) || (c > d);")
    assert tac == [
        "t1 = a > b",
        "t2 = c > d",
        "t3 = t1 || t2",
        "x = t3",
    ]


def test_tac_if_sem_else():
    tac = gerar_tac("ta_no_ponto? a < b { x = 1; }")
    assert tac == [
        "ifFalse a < b goto L1",
        "x = 1",
        "L1:",
    ]


def test_tac_if_com_else_estilo_pdf():
    tac = gerar_tac(
        """
        ta_no_ponto? a > 5 {
            c = a + b;
        } queimou {
            c = b * 2;
        }
        """
    )
    assert tac == [
        "ifFalse a > 5 goto L1",
        "t1 = a + b",
        "c = t1",
        "goto L2",
        "L1:",
        "t2 = b * 2",
        "c = t2",
        "L2:",
    ]


def test_tac_if_condicao_composta():
    tac = gerar_tac("ta_no_ponto? a > 0 && flag { x = 1; }")
    assert tac == [
        "t1 = a > 0",
        "t2 = t1 && flag",
        "ifFalse t2 goto L1",
        "x = 1",
        "L1:",
    ]


def test_tac_while():
    tac = gerar_tac(
        """
        rodizio a < b + 1 {
            a = a + 1;
        }
        """
    )
    assert tac == [
        "L1:",
        "t1 = b + 1",
        "ifFalse a < t1 goto L2",
        "t2 = a + 1",
        "a = t2",
        "goto L1",
        "L2:",
    ]


def test_tac_for_grelhar():
    tac = gerar_tac(
        """
        grelhar i 10 {
            s = s + i;
        }
        """
    )
    assert tac == [
        "i = 0",
        "L1:",
        "ifFalse i < 10 goto L2",
        "t1 = s + i",
        "s = t1",
        "t2 = i + 1",
        "i = t2",
        "goto L1",
        "L2:",
    ]


def test_tac_for_com_expressao_no_limite():
    tac = gerar_tac(
        """
        grelhar i a + b {
            x = i;
        }
        """
    )
    assert tac == [
        "i = 0",
        "t1 = a + b",
        "L1:",
        "ifFalse i < t1 goto L2",
        "x = i",
        "t2 = i + 1",
        "i = t2",
        "goto L1",
        "L2:",
    ]


def test_tac_blocos_vazios():
    tac = gerar_tac(
        """
        ta_no_ponto? flag { } queimou { x = 1; }
        rodizio flag { }
        grelhar j 0 { }
        """
    )
    assert tac == [
        "ifFalse flag goto L1",
        "goto L2",
        "L1:",
        "x = 1",
        "L2:",
        "L3:",
        "ifFalse flag goto L4",
        "goto L3",
        "L4:",
        "j = 0",
        "L5:",
        "ifFalse j < 0 goto L6",
        "t1 = j + 1",
        "j = t1",
        "goto L5",
        "L6:",
    ]


def test_tac_entrada_e_saida_param_call():
    tac = gerar_tac('espetar a; servir "Soma=", a + b, servido;')
    assert tac == [
        "param a",
        "call espetar, 1",
        "t1 = a + b",
        'param "Soma="',
        "param t1",
        "param '\\n'",
        "call servir, 3",
    ]


def test_tac_conversao_implicita_com_tipo_dado_anotado():
    # Simula AST anotada pelo analisador semântico: vaca x; frango c; x = x + c;
    no_id_x_soma = noAST("id", "x", tipo_dado="vaca")
    no_id_c_soma = noAST("id", "c", tipo_dado="frango")
    no_soma = noAST("operacao", "+", filhos=[no_id_x_soma, no_id_c_soma], tipo_dado="vaca")
    no_id_destino = noAST("id", "x", tipo_dado="vaca")
    no_atrib = noAST("operacao", "=", filhos=[no_id_destino, no_soma], tipo_dado="vaca")
    raiz = noAST("churras", filhos=[no_atrib])

    tac = GeradorTAC().gerar(raiz)
    assert tac == [
        "t1 = chartoint(c)",
        "t2 = x + t1",
        "x = t2",
    ]


def test_tac_conversao_implicita_em_atribuicao_e_relacional():
    # c (frango) = a (vaca); e ta_no_ponto? a < c { }
    atrib = noAST(
        "operacao",
        "=",
        filhos=[noAST("id", "c", tipo_dado="frango"), noAST("id", "a", tipo_dado="vaca")],
    )
    cond = noAST(
        "operacao",
        "<",
        filhos=[noAST("id", "a", tipo_dado="vaca"), noAST("id", "c", tipo_dado="frango")],
        tipo_dado="porco",
    )
    no_if = noAST("if", filhos=[cond])
    raiz = noAST("churras", filhos=[atrib, no_if])

    tac = GeradorTAC().gerar(raiz)
    assert tac == [
        "t1 = inttochar(a)",
        "c = t1",
        "t2 = chartoint(c)",
        "ifFalse a < t2 goto L1",
        "L1:",
    ]


def test_tac_reutilizacao_e_salvar(tmp_path):
    gerador = GeradorTAC()
    tac1 = gerador.gerar(noAST("churras", filhos=[
        noAST("operacao", "=", filhos=[noAST("id", "a"), noAST("operacao", "+", filhos=[noAST("int", "1"), noAST("int", "2")])])
    ]))
    tac2 = gerador.gerar(noAST("churras", filhos=[
        noAST("operacao", "=", filhos=[noAST("id", "b"), noAST("operacao", "+", filhos=[noAST("int", "3"), noAST("int", "4")])])
    ]))
    assert tac1 == ["t1 = 1 + 2", "a = t1"]
    assert tac2 == ["t1 = 3 + 4", "b = t1"]

    destino = tmp_path / "out" / "codigo_tac.txt"
    gerador.salvar(tac2, str(destino))
    assert destino.read_text(encoding="utf-8") == "t1 = 3 + 4\nb = t1\n"
