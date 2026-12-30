"""Concessão x economia, no nível da decisão com UM medicamento identificado: preço, gasto por compra, concorrência, situação da CONITEC na data, RCEI, patente. Associação, não causa. Erro-padrão agrupado por medicamento."""
from c4 import *; import pandas as pd, numpy as np, statsmodels.api as sm, patsy, warnings; warnings.filterwarnings("ignore")
rng = np.random.default_rng(9); V = json.load(open(D4 / "res_validacao_textos.json")); d = pd.read_parquet(D4 / "decisoes_analise.parquet"); d = d[~d.med1.isin(["vários", "não identificado"])].copy(); d["k"] = d.med1.map(sa); R = {"n_decisoes": len(d)}
a = pd.read_parquet(D2 / "aquisicoes.parquet", columns=["nome_pdm", "pdm", "ano", "data", "qtd", "preco_real" if False else "preco", "tipo_compra", "valor_nominal" if False else "total_calc"]); a = a[(a.ano_arquivo >= 2019) if "ano_arquivo" in a else pd.to_datetime(a.data, errors="coerce").dt.year >= 2019]; a["k"] = a.nome_pdm.map(sa); a = a[a.k.isin(d.k.unique()) & (a.preco > 0)]
p = a.groupby("k").agg(preco=("preco", "median"), valor_compra=("total_calc", "median"), n_compras=("preco", "size"), jud=("tipo_compra", lambda s: s.eq("JUDICIAL").mean())); pdm = a.groupby("k").pdm.agg(lambda s: s.mode().iloc[0])
c = pd.read_parquet(D2 / "cmed_precos.parquet", columns=["substancia", "laboratorio", "tipo", "data_lista"]); c = c[c.data_lista == c.data_lista.max()]; c["s"] = c.substancia.map(sa); L = {}
for k in p.index:
    w0 = k.split()[0]; g = c[c.s.str.startswith(w0)]
    if len(g): L[k] = (g.laboratorio.nunique(), bool(g.tipo.str.contains("enérico|enerico|imilar", na=False).any()), bool(g.tipo.str.contains("iol", na=False).any()))
p["labs"] = p.index.map(lambda k: L.get(k, (np.nan,) * 3)[0]); p["generico"] = p.index.map(lambda k: L.get(k, (np.nan,) * 3)[1]); p["biologico"] = p.index.map(lambda k: L.get(k, (np.nan,) * 3)[2]); d = d.join(p, on="k"); d["pdm"] = d.k.map(pdm)
v = pd.read_csv(D2 / "vinculo_conitec_pdm.csv"); b = pd.read_csv(D1 / "base_analitica.csv", usecols=["linha_planilha", "data_publicacao", "decisao_positiva", "rcei_qaly", "acao", "universo_acesso"]); v = v.merge(b, on="linha_planilha"); v["dt"] = pd.to_datetime(v.data_publicacao, errors="coerce"); v = v[v.dt.notna()]
G = {k: g.sort_values("dt") for k, g in v.groupby("codigoPdm")}
def sit(r):
    g = G.get(r.pdm); 
    if g is None or pd.isna(r.pdm): return "nunca avaliado", np.nan
    h = g[g.dt <= r.data]; rc = g.rcei_qaly.dropna(); rc = rc.iloc[-1] if len(rc) else np.nan
    if not len(h): return "avaliado só depois", rc
    f = h.decisao_positiva.astype(float); return ("só favoráveis" if f.min() == 1 else "só desfavoráveis" if f.max() == 0 else "mista (depende da indicação)"), rc
z = [sit(r) for r in d.itertuples()]; d["conitec_sit"], d["rcei"] = [x[0] for x in z], [x[1] for x in z]
ca = pd.read_csv(D3 / "calendario_patentes.csv"); ca["k"] = ca.medicamento.map(sa); prot = ca.set_index("k").vencimento_chave; d["venc"] = pd.to_datetime(d.k.map(prot[~prot.index.duplicated()]), errors="coerce"); d["patente"] = np.where(d.venc.isna(), "não consultada", np.where(d.venc > d.data, "vigente na data", "encerrada na data"))
d["lpreco"] = np.log10(d.preco); d["fx"] = pd.cut(d.preco, [0, 2, 20, 200, 2000, 1e9], labels=["até R$ 2", "R$ 2–20", "R$ 20–200", "R$ 200–2.000", "acima de R$ 2.000"]); R["cobertura"] = {k: round(float(d[k].notna().mean()), 3) for k in ("preco", "labs", "rcei")}; R["n_medicamentos"] = int(d.k.nunique())
B = lambda q: rng.beta(q[0] + .5, q[1] - q[0] + .5); M = 40; YS = []
for _ in range(M): cc, n, u = B(V["vp_concedido"]), B(V["vp_negado"]), B(V["sem_classe_concedido"]); q = np.where(d.y == 1, cc, np.where(d.y == 0, 1 - n, u)); q = np.where((d.inst == "G1") & d.y.notna(), d.y, q); YS.append((rng.random(len(d)) < q).astype(float))
YS = np.column_stack(YS); d = d.reset_index(drop=True)
def tx(ix): m = YS[ix].mean(0); n = len(ix); s = np.sqrt((m * (1 - m) / n).mean() + 1.025 * m.var()); return [round(float(x), 3) for x in (m.mean(), max(0, m.mean() - 1.96 * s), min(1, m.mean() + 1.96 * s))] + [n]
for c_ in ("fx", "conitec_sit", "generico", "patente"): R["por_" + c_] = {str(k): tx(g.index.values) for k, g in d.groupby(c_, observed=True) if len(g) >= 20}
def mod(f, dd):
    X = patsy.dmatrix(f, dd, return_type="dataframe"); X = X.loc[:, X.nunique() > 1].assign(Intercept=1.); P, S = [], []; g = pd.factorize(dd.loc[X.index, "k"])[0]
    for j in range(M): r = sm.GLM(YS[X.index, j], X, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": g}); P.append(r.params); S.append(r.bse)
    P, S = pd.DataFrame(P), pd.DataFrame(S); t = np.sqrt((S ** 2).mean() + (1 + 1 / M) * P.var()); o = pd.DataFrame(dict(rc=np.exp(P.mean()), lo=np.exp(P.mean() - 1.96 * t), hi=np.exp(P.mean() + 1.96 * t))).round(3); return {k: v for k, v in o.T.to_dict("list").items() if not re.search("trib|ano|Intercept", k)}, len(X), len(set(g))
bs = "C(trib) + C(ano) + oncologico + raro"; R["m_preco"] = mod(bs + " + lpreco", d); R["m_preco_tudo"] = mod(bs + " + lpreco + C(conitec_sit, Treatment('nunca avaliado')) + generico + C(nat, Treatment('sem menção'))", d.dropna(subset=["generico"]).assign(generico=lambda x: x.generico.astype(int))); R["m_rcei"] = mod(bs + " + lrcei", d[d.rcei > 0].assign(lrcei=lambda x: np.log10(x.rcei))) if (d.rcei > 0).sum() > 60 else None
d["dp"] = (d.data >= "2024-09-19").astype(int); R["m_preco_x_stf"] = mod(bs + " + lpreco*dp", d); R["contra_conitec"] = {k: tx(g.index.values) for k, g in d[d.conitec_sit == "só desfavoráveis"].groupby("dp")}
# exposição financeira: valor MEDIANO de uma compra pública do medicamento (não é valor do pedido nem custo anual)
e = d.dropna(subset=["valor_compra"]).groupby("med1").agg(decisoes=("uid", "size"), preco=("preco", "first"), valor_mediano_compra=("valor_compra", "first")); e["taxa"] = [round(YS[d.index[d.med1 == m]].mean(), 3) for m in e.index]; e.sort_values("decisoes", ascending=False).round(2).to_csv(D4 / "medicamento_economia.csv"); d.drop(columns=["venc"]).to_csv(D4 / "decisoes_economia.csv", index=False); json.dump(R, open(D4 / "res_economia.json", "w"), ensure_ascii=False, indent=1, default=float)
if __name__ == "__main__": print(json.dumps(R, ensure_ascii=False, default=float))
