"""Séries mensais do DataJud e séries interrompidas. Unidade: processo em 1º grau ou juizado, por mês de ajuizamento."""
from c3 import *; import pandas as pd, numpy as np, glob, statsmodels.api as sm
L = []
for f in glob.glob(str(BR / "datajud" / "m2_*.json")):
    t = f.rsplit("_", 1)[1][:-5]
    for k, b in json.load(open(f))["aggregations"]["mes"]["buckets"].items(): L.append(dict(trib=t, mes=k, n=b["doc_count"], **{q: v["doc_count"] for q, v in b.items() if isinstance(v, dict)}))
d = pd.DataFrame(L); d["data"] = pd.to_datetime(d.mes + "-01"); d["ramo"] = np.where(d.trib.str.startswith("trf"), "Federal", "Estadual"); d = d[d.data < "2026-12-01"]; d.to_csv(D3 / "datajud_mensal.csv", index=False)
p = d.pivot_table(index=d.data.dt.year, columns="trib", values="n", aggfunc="sum"); p.to_csv(D3 / "datajud_ano_tribunal.csv"); print("tribunais", d.trib.nunique()); print(p.to_string())
if __name__ == "__main__":
    # cobertura: tribunal entra na análise se tem ≥24 meses antes e ≥12 depois com volume >0 e sem salto >5x entre anos consecutivos desde 2020
    ok = []
    for t, g in d.groupby("trib"):
        y = g[g.data >= "2020-01-01"].groupby(g.data.dt.year).n.sum(); r = (y / y.shift()).dropna(); 
        if len(y) == 7 and y.min() >= 50 and r.between(.2, 5).all(): ok.append(t)
    print("com série estável", ok); q = d[d.trib.isin(ok)]; R = {"tribunais": sorted(d.trib.unique()), "estaveis": ok, "processos_total": int(d.n.sum())}
    def its(s, corte, nome):
        s = s[(s.index >= corte - pd.DateOffset(months=44)) & (s.index <= "2026-11-01")]; t = np.arange(len(s)); D = (s.index >= corte).astype(float); X = pd.DataFrame({"tend": t, "nivel": D, "tend_pos": D * (t - t[D.argmax()])}, index=s.index); M = pd.get_dummies(s.index.month, drop_first=True).astype(float); M.index = s.index; X = sm.add_constant(pd.concat([X, M], axis=1)); X.columns = X.columns.astype(str); m = sm.GLM(s.values, X.values, family=sm.families.NegativeBinomial(alpha=.02)).fit(cov_type="HAC", cov_kwds={"maxlags": 3}); f = lambda i: [round(float(np.exp(m.params[i])), 3), *[round(float(np.exp(v)), 3) for v in m.conf_int()[i]]]; R[nome] = dict(n_meses=len(s), media_12m_antes=float(s[s.index < corte].iloc[-12:].mean()), media_12m_depois=float(s[s.index >= corte].iloc[:12].mean()), nivel=f(2), tendencia_pos=f(3), tendencia_pre=f(1)); print(nome, R[nome])
    for ramo in ("Federal", "Estadual"): its(q[q.ramo == ramo].groupby("data").n.sum(), pd.Timestamp("2024-10-01"), f"ITS Tema 1234 {ramo}")
    for ramo in ("Federal", "Estadual"): its(q[q.ramo == ramo].groupby("data").n.sum(), pd.Timestamp("2023-10-01"), f"placebo out/2023 {ramo}")
    m = q.groupby(["ramo", "data"])[["n", "procedente", "proc_parcial", "improcedente", "tutela_sim", "tutela_nao", "sem_merito", "incompetencia", "nao_padronizado", "padronizado", "sem_registro", "oncologico"]].sum().reset_index(); m["sem"] = m.data.dt.year.astype(str) + "S" + ((m.data.dt.month - 1) // 6 + 1).astype(str); g = m.groupby(["ramo", "sem"]).sum(numeric_only=True); g["procedencia"] = (g.procedente + g.proc_parcial) / (g.procedente + g.proc_parcial + g.improcedente); g["tutela_concedida"] = g.tutela_sim / (g.tutela_sim + g.tutela_nao); g["incomp"] = g.incompetencia / g.n; g["share_nao_padronizado"] = g.nao_padronizado / (g.nao_padronizado + g.padronizado); g.round(3).to_csv(D3 / "datajud_semestre.csv"); print(g[["n", "procedencia", "tutela_concedida", "incomp", "share_nao_padronizado"]].round(3).to_string())
    json.dump(R, open(D3 / "res_datajud.json", "w"), ensure_ascii=False, indent=1)
