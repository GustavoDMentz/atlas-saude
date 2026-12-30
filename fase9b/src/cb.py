"""Fase IX-B: caminhos. Reaproveita c9 (fase9a), com manifesto próprio."""
import sys, pathlib; sys.dont_write_bytecode = True
_F = pathlib.Path(__file__).resolve().parents[1]; sys.path.append(str(_F.parent/"fase9a/src"))
import c9; from c9 import *
FB = _F; DB = FB/"data"; ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase9b"); BR = ACV/"bruto"; MAN = DB/"manifesto_fase9b.csv"
c9.ACV, c9.BR, c9.MAN = ACV, BR, MAN      # baixar() grava no acervo e no manifesto desta fase
D9A = RA/"fase9a/data"
