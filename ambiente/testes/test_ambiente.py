import csv, importlib.util
from pathlib import Path
R = Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location("rev", R/"src/01_revisao.py"); rev = importlib.util.module_from_spec(s); s.loader.exec_module(rev)
def le(n): return list(csv.DictReader(open(R/"data"/n, encoding="utf8")))
def test_faixas():
    assert rev.faixa("<0.041–15,687.90") == ("<0.041", 15687.9, "detectado")
    assert rev.faixa("<20.50")[1:] == (None, "não detectado")
    assert rev.faixa("<0.20–372.632.00")[1:] == (None, "ilegível na fonte")
    assert rev.faixa("-")[2] == "sem dado"
def test_tabela_completa():
    d = le("concentracoes_brasil.csv"); assert len(d) == 88 and len({(x["substancia"], x["matriz"]) for x in d}) == 88
def test_valores_conferidos_na_fonte():
    d = {(x["substancia"], x["matriz"]): x["maximo_ng_l"] for x in le("concentracoes_brasil.csv")}
    for s, a, b in [("Paracetamol", 2147, 453.6), ("Metformina", 203, 111.2), ("Trimetoprima", 1573.9, 4381.2), ("Etinilestradiol", 4390, 623), ("Prednisona", 8105, 6323)]:
        assert float(d[s, "manancial"]) == a and float(d[s, "água tratada"]) == b
def test_massa_fecha_com_o_esgoto():
    m = le("massa_comprada.csv")
    for e in le("esgoto_estimado.csv"):
        kg = sum(float(x["kg"]) for x in m if x["ano"] == "2025" and x["substancia"] == e["substancia"])
        assert abs(kg - float(e["kg_2025"])) < 1
        assert abs(kg*1e12*float(e["fracao_central"])/213e6/365/144 - float(e["central_ng_l"])) < .1
        assert float(e["p5_ng_l"]) < float(e["central_ng_l"]) < float(e["p95_ng_l"])
def test_outros_tem_fonte():
    assert all(x["fonte"].startswith("https://") and x["como_li"] for x in le("outros_estudos.csv"))
