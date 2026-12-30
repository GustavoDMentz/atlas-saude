"""Etapas 5b e 6: gasto antes e depois de set/2024 (União mensal; estados anual) x concessões; painel de deslocamento na saúde estadual; QALY."""
from c7 import *; import pandas as pd, numpy as np, statsmodels.formula.api as smf
R = {}; f = pd.read_csv(D2/"ipca_fator_2009.csv", parse_dates=["data"]); fm = f.set_index(f.data.dt.strftime("%Y%m")).fator; fa = f.groupby(f.data.dt.year).fator.mean()
# União: mês a mês
L = []; V = {"Valor Liquidado (R$)":"liq","Valor Pago (R$)":"pago","Valor Restos a Pagar Pagos (R$)":"rap","Valor Empenhado (R$)":"emp"}
for g in sorted(list((B2/"transparencia_ms").glob("*.gz"))+list(pathlib.Path("/mnt/dados_linux/datasets/atlas/fase5/bruto/transparencia_ms").glob("*.gz"))):
    if g.name[:4] < "2023": continue
    d = pd.read_csv(g, dtype=str); d = d[d["Código Ação"].eq("4705") & d["Plano Orçamentário"].map(sa).str.contains("judicia")]; L.append(dict(mes=g.name[:6], **{b: d[a].str.replace(".","",regex=False).str.replace(",",".").astype(float).sum() for a, b in V.items()}))
m = pd.DataFrame(L).sort_values("mes"); m["desembolso"] = m.pago+m.rap; k = m.mes.map(fm); m["real26"] = m.desembolso*k.fillna(1); m.to_csv(D7/"uniao_mensal.csv", index=False)
w = lambda a, b: float(m[(m.mes >= a)&(m.mes <= b)].real26.sum()/1e6); R["uniao_12m_real_mi"] = {"out23-set24": w("202310","202409"), "out24-set25": w("202410","202509"), "jan-abr24": w("202401","202404"), "jan-abr25": w("202501","202504"), "jan-abr26": w("202601","202604")}
s = pd.read_csv(D7/"serie_planos.csv", dtype={"poc":str}); s = s[s.poc.eq("0004")].set_index("ano"); R["uniao_pago_exercicio_real"] = {int(y): round(float(s.pago[y]/1e9*fa.get(y, 1)), 3) for y in s.index}
# estados: variação do gasto x variação da concessão
e = pd.read_csv(D5/"sentencas_estados.csv"); p = e.pivot(index="uf", columns="ano", values="sentencas_custeio"); r = pd.DataFrame({"g24": p[2024]/1e6, "g25": p[2025]/1e6}); r["var_real"] = (p[2025]*fa[2025])/(p[2024]*fa[2024])-1; r = r[r.g24 > 20]
a = pd.read_csv(D4b/"antes_depois.csv"); a.to_csv("/dev/null"); R["_col"] = list(a.columns)
R["estados_total_real_var"] = float(p[2025].sum()*fa[2025]/(p[2024].sum()*fa[2024])-1); r.to_csv(D7/"estados_var_gasto.csv")
# defasagem mecânica: queda x nas entradas, saída h
R["defasagem"] = {f"entradas -{int(x*100)}%, saída {int(h*100)}%": [round(((1-x)+(x)*(1-h)**t-1)*100, 1) for t in (1, 2, 3, 5)] for x in (.3, .5) for h in (.1, .2, .3)}
# painel de deslocamento: gasto não judicial da saúde estadual
F = []; UF = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(), "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split()))
for z in pathlib.Path("/mnt/dados_linux/datasets/atlas/fase5/bruto/msc").glob("*.gz"):
    _, u, y = z.name.split(".")[0].split("_"); X = [x for x in json.loads(gzip.open(z).read()) if str(x["conta_contabil"]).startswith("6221304")]
    if not X: continue
    c = dict(uf=UF[u], ano=int(y), jud=0, resto=0, proprio=0, invest=0, vig=0, ab=0, af=0)
    for x in X:
        n, v = str(x["natureza_despesa"]), x["valor"]*(1 if x["natureza_conta"]=="C" else -1); sf = str(x["subfuncao"])
        if n[4:6] == "91": c["jud"] += v; continue
        c["resto"] += v; c["proprio"] += v if str(x["fonte_recursos"])[-3:]=="500" else 0; c["invest"] += v if n[0]=="4" else 0; c["vig"] += v if sf in ("304","305") else 0; c["ab"] += v if sf=="301" else 0; c["af"] += v if sf=="303" else 0
    F.append(c)
q = pd.DataFrame(F); q = q[q.ano.ge(2023)]; pop = e.drop_duplicates(["uf","ano"]).set_index(["uf","ano"])["pop"]; q = q.join(pop, on=["uf","ano"]); 
for c in ("jud","resto","proprio","invest","vig","ab","af"): q[c] = q[c]*q.ano.map(fa)/q["pop"]
q.to_csv(D7/"painel_estados.csv", index=False); R["painel"] = {}; z = q[q.uf.isin(q.groupby("uf").jud.mean().loc[lambda x: x > 5].index)]
for c in ("proprio","resto","invest","vig","ab","af"):
    b = smf.ols(f"{c} ~ jud + C(uf) + C(ano)", z).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(z.uf)[0]}); R["painel"][c] = dict(coef=round(b.params["jud"], 2), ic=[round(v, 2) for v in b.conf_int().loc["jud"]], n=len(z), ufs=z.uf.nunique())
# QALY
j = pd.read_csv(D6/"qaly_condicional_judicial.csv"); O = []
for x in j.itertuples():
    for lam in (40000, 120000, 500000, 1000000):
        for pr in (.7, 1, 1.3): dc = x.qaly_modelados*x.rcei_ms+(pr-1)*x.contratado_mi*1e6; O.append(dict(medicamento=x.medicamento, limiar=lam, preco=pr, qaly=x.qaly_modelados, custo_incremental_mi=dc/1e6, rcei=dc/x.qaly_modelados, bml_mi=(lam*x.qaly_modelados-dc)/1e6, bls_qaly=x.qaly_modelados-dc/lam))
o = pd.DataFrame(O); o.to_csv(D7/"qaly_beneficio.csv", index=False); c = o[o.preco.eq(1)]; print(c.pivot(index="medicamento", columns="limiar", values="bml_mi").round(0).to_string()); R["qaly"] = {str(l): dict(bml_mi=float(g.bml_mi.sum()), bls=float(g.bls_qaly.sum()), qaly=float(g.qaly.sum()), positivos=int((g.bml_mi > 0).sum())) for l, g in c.groupby("limiar")}; R["qaly_contratado_mi"] = float(j.contratado_mi.sum())
json.dump(R, open(D7/"res_integracao.json","w"), ensure_ascii=False, indent=1, default=float); print(json.dumps(R, ensure_ascii=False, default=float)); print(r.round(2).to_string())
