"""Entradas na judicialização: ações novas x fração concedida. O cenário 'intermediário' (75-105% do nível de reposição) é o central?"""
import sys; sys.path.insert(0, "artigo_judicializacao/src")
from cj import *
d = pr.base(); m = pd.read_csv("fase3/data/datajud_mensal.csv", parse_dates=["data"]); print("tribunais no mensal", m.trib.nunique()); W = lambda y, p: float(np.average(np.asarray(y, float), weights=p)); R = []
for ini in ("2021-10-01", "2022-10-01", "2023-10-01", "2024-10-01", "2025-07-01"):
    a = pd.Timestamp(ini); b = a+pd.DateOffset(months=12)
    for ramo in ("Estadual", "Federal"):
        n = m[(m.data >= a)&(m.data < b)&m.ramo.eq(ramo)]; g = d[(d.aj >= a)&(d.aj < b)&(d.ramo == ramo)]; R.append(dict(ini=ini, ramo=ramo, meses=n.data.nunique(), novas=int(n.n.sum()), lim90=round(100*W(g.tut_ok&g.dias_tut.between(0, 90), g.peso), 1), dec90=round(100*W(g.dias_tut.between(0, 90), g.peso), 1)))
r = pd.DataFrame(R); r["concedidas"] = (r.novas*r.lim90/100).round(); print(r.to_string(index=False)); t = r.groupby("ini")[["novas", "concedidas"]].sum(); print(t); print("índice de concessões (2023/24=100)", (100*t.concedidas/t.concedidas["2023-10-01"]).round().to_dict())
