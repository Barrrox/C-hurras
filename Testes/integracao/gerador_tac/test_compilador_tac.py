import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../src")))

from compilador import Compilador


def test_compilador_gera_tac_testatudo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    caminho_testa_tudo = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../CodigosChurras/TestaTudo.churras")
    )
    with open(caminho_testa_tudo, "r", encoding="utf-8") as f:
        codigo = f.read()

    compilador = Compilador()
    tac = compilador.compilar(codigo)

    assert tac is not None
    assert len(tac) > 0
    assert "call espetar, 1" in tac
    assert any(inst.startswith("call servir, ") for inst in tac)
    assert any(inst.startswith("ifFalse ") for inst in tac)
    assert (tmp_path / "output" / "codigo_tac.txt").exists()


def test_compilador_retorna_none_em_erro_sintatico(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    compilador = Compilador()
    tac = compilador.compilar("vaca a; a = ;")
    assert tac is None
    assert not (tmp_path / "output" / "codigo_tac.txt").exists()
