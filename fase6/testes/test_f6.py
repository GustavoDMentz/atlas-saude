import sys, pathlib, importlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"src")); from c6 import *; import pandas as pd, numpy as np
def test_numeros():
    for t, v in {"1.234,56": 1234.56, "40.000": 40000, "0,125": .125, "1,234,567.8": 1234567.8, "0.44": .44, "12": 12}.items(): assert abs(numero(t)[0]-v) < 1e-9, t
def test_percentual_ignorado(): assert not any(x["v"] == 95 for x in tokens("IC 95% de 1,2"))
def test_trio_simples():
    s = trios("Incremental R$ 4.377,00 0,13 R$ 33.669,23"); assert any(abs(x["dq"]-.13) < 1e-9 and x["dc"] == 4377 for x in s)
def test_trio_incoerente(): assert not trios("Incremental R$ 4.377,00 0,50 R$ 33.669,23")
def test_coerencia_aritmetica():
    z = pd.read_csv(D6/"avaliacoes.csv"); q = z[z.dc.notna() & z.rcei.notna() & ~z.revisao.str.contains("corrigido")]; q = q[q.dq.abs() >= .005]; e = (q.rcei_calc.abs()/q.rcei.abs()-1).abs(); assert e.max() < .055, q[e >= .055][["id","tecnologia"]]
def test_quadrantes():
    z = pd.read_csv(D6/"avaliacoes.csv"); q = z[z.quadrante.eq("SE dominante")]; assert (q.dc <= 0).all() and (q.dq > 0).all()
def test_recalculo_reproduz_original():
    t = pd.read_csv(D6/"limiares_precos.csv"); r = pd.read_csv(D6/"rcei_recalculadas.csv"); o = r[r.preco_tipo.eq("proposto à CONITEC")].set_index("medicamento").rcei; assert np.allclose(o[t.medicamento].values, t.rcei_original.values, rtol=.01)
def test_preco_maximo():
    t = pd.read_csv(D6/"limiares_precos.csv").dropna(subset=["preco_max_120k"]); D = t.dc_original-t.custo_nao_farmaceutico; assert np.allclose((t.custo_nao_farmaceutico+D*t.preco_max_120k/t.preco_modelo)/t.dq, 120000, rtol=.02)
def test_predicao_fora_da_amostra():      # nivolumabe: reta de dois preços prevê o terceiro publicado (R$ 225.200)
    b = (287197.32-284329.71)/(2574.63-2548.88); assert abs(287197.32+b*(5045/2.5-2574.63)-225200)/225200 < .005
def test_sem_preco_nao_negativo():
    t = pd.read_csv(D6/"limiares_precos.csv"); m = t.custo_nao_farmaceutico > 120e3*t.dq; assert t[m].preco_max_120k.isna().all()
if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); n += 1; print("ok", k)
    print(n, "testes")
