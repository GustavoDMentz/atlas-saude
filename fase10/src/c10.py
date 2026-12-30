"""Fase X: caminhos e funções comuns. Fases anteriores são só lidas; tudo é gravado em fase10/."""
import re, unicodedata, pathlib, hashlib, json, os
import pandas as pd, duckdb
F10 = pathlib.Path(__file__).resolve().parents[1]; RA = F10.parent; D10 = F10/"data"
AC = pathlib.Path("/mnt/dados_linux/datasets/atlas"); BR = AC/"fase10/bruto"; TMP = pathlib.Path("/mnt/dados_linux/tmp/atlas10"); TMP.mkdir(exist_ok=True)
def sa(s): return "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c))
def con(db=":memory:", ro=False):
    c = duckdb.connect(str(db), read_only=ro); c.execute(f"SET memory_limit='1300MB'; SET threads=3; SET temp_directory='{TMP}'; SET preserve_insertion_order=false"); return c
def dig(x): return re.sub(r"\D", "", str(x)) if x is not None and str(x) not in ("nan","None","<NA>") else ""
def hid(p, s): return p + hashlib.sha1(s.encode()).hexdigest()[:10]
