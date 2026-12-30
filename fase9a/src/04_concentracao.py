"""Quem recebe (compras registradas) e concentração por várias definições de mercado."""
from c9 import *; from g9 import PR; import pandas as pd, numpy as np
C0 = ["ano","valor_real","extremo","tipo_valor","g_fab","g_forn","fornecedor","med","substancia","nome_pdm","catmat","regiao","comprador","modalidade","judicial"]
d = pd.read_parquet(D9/"compras_limpa.parquet", columns=C0).rename(columns={"valor_real":"v"}); R = {}
cl = pd.read_parquet(D2/"cmed_precos.parquet", columns=["substancia","classe"]).drop_duplicates("substancia").set_index("substancia").classe; d["classe_t"] = d.substancia.map(cl); d["pdm"] = d.nome_pdm.str.upper(); d = d.drop(columns=["substancia","nome_pdm"])
for c in C0 + ["classe_t","pdm"]:
    if c in d and c not in ("ano","v","extremo","judicial"): d[c] = d[c].astype(object).astype("category")
base = d[~d.extremo].copy(); rec = base[base.ano >= 2022]
def curva(x, k, nome):
    s = x[x[k].notna()].groupby(k, observed=True).v.sum().sort_values(ascending=False); T = x.v.sum(); p = s/s.sum()
    return {"entidades": len(s), "valor_total_bi": T/1e9, "coberto": s.sum()/T, **{f"cr{n}": p.head(n).sum() for n in (1,3,5,10,25,50)}, "hhi": float((p**2).sum()*1e4), "n_efetivo": float(1/(p**2).sum())}, s
RK = []
for nome, x in (("2010-2026", base), ("2022-2026", rec), ("2022-2026 sem atas", rec[~rec.tipo_valor.str.startswith("ata")]), ("2010-2026 com extremos", d)):
    for k in ("g_fab", "g_forn"):
        r, s = curva(x, k, nome); R[f"{nome}|{k}"] = r
        RK += [dict(periodo=nome, papel="fabricante/titular" if k == "g_fab" else "fornecedor contratado", posicao=i+1, grupo=g, valor_mi=v/1e6, parcela=v/s.sum(), acumulado=s.iloc[:i+1].sum()/s.sum()) for i, (g, v) in enumerate(s.head(50).items())]
rk = pd.DataFrame(RK); nm = base.drop_duplicates("g_forn").set_index("g_forn").fornecedor.astype(object); nm = nm[nm.index.astype(str).str.startswith("raiz")]; rk["nome"] = rk.grupo.map(nm).fillna(rk.grupo).str.strip(" -"); rk.to_csv(D9/"ranking_beneficiarios.csv", index=False)
# mercados
SUB = {"AME":["nusinersena","risdiplam","onasemnogeno"],"Duchenne":["atalureno","delandistrogeno"],"Complemento (HPN/SHUa)":["eculizumabe","ravulizumabe"],"PD-1/PD-L1":["pembrolizumabe","nivolumabe","durvalumabe"],"Amiloidose por TTR":["tafamidis","patisirana","vutrisirana"]}
m2 = {m: k for k, v in SUB.items() for m in v}; base["substituivel"] = base.med.astype(object).map(m2).fillna(base.med.astype(object)).astype("category")
def mercado(x, k, quem="g_fab"):
    x = x[x[k].notna() & x[quem].notna()]; g = x.groupby([k, quem], observed=True).v.sum().reset_index(); T = g.groupby(k, observed=True).v.transform("sum"); g["p"] = g.v/T; g["q"] = g.p**2*1e4; g = g.sort_values("p", ascending=False); g["p2"] = g.p.where(g.groupby(k, observed=True).cumcount() < 3, 0)
    o = g.groupby(k, observed=True).agg(valor=("v","sum"), n=(quem,"nunique"), hhi=("q","sum"), cr1=("p","max"), cr3=("p2","sum")); return o
Q = []; 
for per, x in (("2010-2026", base), ("2022-2026", base[base.ano >= 2022])):
    for k, n in (("pdm","princípio ativo"),("catmat","apresentação"),("classe_t","classe terapêutica"),("substituivel","alternativas clínicas (prioritários)")):
        a = mercado(x, k); b = mercado(x, k, "g_forn"); a = a.join(b[["n","hhi","cr1"]].add_suffix("_forn")); a["definicao"], a["periodo"] = n, per; Q.append(a.rename_axis("mercado").reset_index())
        w = a.valor/a.valor.sum(); R[f"mercado|{per}|{n}"] = dict(mercados=len(a), hhi_medio_ponderado=float((a.hhi*w).sum()), hhi_mediano=float(a.hhi.median()), hhi_forn_ponderado=float((a.hhi_forn*w).sum()), parcela_valor_1_fabricante=float(w[a.n == 1].sum()), parcela_valor_dominante_90=float(w[a.cr1 >= .9].sum()), parcela_valor_hhi_2500=float(w[a.hhi > 2500].sum()), parcela_valor_1_fab_varios_forn=float(w[(a.n == 1) & (a.n_forn >= 3)].sum()), n_1_fab_varios_forn=int(((a.n == 1) & (a.n_forn >= 3)).sum()))
q = pd.concat(Q); q["mercado"] = q.mercado.astype(str); q.to_csv(D9/"concentracao_mercados.csv", index=False)
C = []
for k in ("regiao","comprador","modalidade","judicial"):
    for z, x in base[base.ano >= 2015].groupby(k, observed=True):
        if x.v.sum() < 5e8: continue
        a = mercado(x, "pdm"); w = a.valor/a.valor.sum(); r, _ = curva(x, "g_fab", ""); C.append(dict(dimensao=k, valor=str(z), total_bi=x.v.sum()/1e9, cr5_grupos=r["cr5"], hhi_grupos=r["hhi"], hhi_dentro_pdm=float((a.hhi*w).sum()), parcela_1_fabricante=float(w[a.n == 1].sum())))
pd.DataFrame(C).to_csv(D9/"concentracao_recortes.csv", index=False)
an = [dict(ano=y, **{k: v for k, v in curva(x, "g_fab", "")[0].items()}, hhi_dentro_pdm=float((lambda a: (a.hhi*a.valor).sum()/a.valor.sum())(mercado(x, "pdm")))) for y, x in base.groupby("ano")]; pd.DataFrame(an).to_csv(D9/"concentracao_ano.csv", index=False)
# fluxo por medicamento prioritário
F = base[base.med.notna()]; f = F.groupby(["med","g_fab","g_forn","comprador","judicial","tipo_valor","regiao"], observed=True).agg(compras=("v","size"), valor_real_mi=("v", lambda s: s.sum()/1e6)).reset_index(); f.to_csv(D9/"fluxos_prioritarios.csv", index=False)
F2 = base.groupby([base.comprador, base.g_forn.astype(object).where(base.g_forn.isin(base.groupby("g_forn", observed=True).v.sum().nlargest(40).index), "Outros"), base.g_fab.astype(object).fillna("Não identificado").where(base.g_fab.isin(base.groupby("g_fab", observed=True).v.sum().nlargest(40).index) | base.g_fab.isna(), "Outros")]).v.sum().div(1e6).reset_index(name="valor_mi"); F2.to_csv(D9/"matriz_fluxos.csv", index=False)
json.dump(R, open(D9/"res_concentracao.json","w"), ensure_ascii=False, indent=1, default=float)
pd.set_option("display.width", 210, "display.max_rows", 200)
for k, v in R.items(): print(k, {a: round(float(b), 3) for a, b in v.items()})
print(rk[(rk.periodo == "2022-2026") & (rk.posicao <= 15)][["papel","posicao","nome","valor_mi","parcela","acumulado"]].round(3).to_string()); print(pd.DataFrame(C).round(2).to_string())
s = F.groupby("med", observed=True).agg(v=("v","sum"), forn=("g_forn","nunique"), fab=("g_fab","nunique"), jud=("judicial","mean")); s["ms"] = F[F.comprador == "Ministério da Saúde"].groupby("med", observed=True).v.sum()/s.v; print(s.round(2).to_string())
