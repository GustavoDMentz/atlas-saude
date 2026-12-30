"""Ataques ao achado 'referência baixa, pregão vazio'."""
import duckdb, pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
c = duckdb.connect("fase10/atlas.duckdb", read_only=True)
a = c.sql("""select idCompraItem, idCompra, unidadeOrgaoCodigoUnidade uasg, id_formulacao f, sit, valorUnitarioEstimado est, valorUnitarioResultado res, quantidade qtd, cast(dataInclusaoPncp as date) dt from compras.licitacoes where ordem_resultado=1 and mod='Pregão' and sit in ('Homologado','Fracassado','Deserto') and trim(lower(strip_accents(unidadeMedida))) in ('comprimido','capsula') and coalesce(orcamentoSigiloso,false)=false and valorUnitarioEstimado>0 and id_formulacao is not null""").df()
a["dt"] = pd.to_datetime(a.dt); a["q"] = a.dt.dt.to_period("Q"); a["falha"] = a.sit.ne("Homologado").astype(int)
w = a[a.falha.eq(0)&a.res.gt(0)]
def merc(col, src):
    h = src.groupby(["f","q"])[col].agg(["median","size"]).reset_index(); h = h[h["size"] >= 5]; h["q"] = h.q+1; return a.merge(h[["f","q","median"]].rename(columns={"median":"m"}), on=["f","q"])
def tab(b, nome):
    b = b[b.m.gt(0)]; r = b.est/b.m; ab = r < 1; print(f"{nome}: n={len(b)} abaixo={ab.mean():.0%} falha abaixo {b.falha[ab].mean():.1%} acima {b.falha[~ab].mean():.1%}"); return b.assign(r=r)
b = tab(merc("res", w), "original (preço vencedor)")
tab(merc("est", a), "alternativa: contra a REFERÊNCIA mediana do trimestre anterior (sem usar vencedores)")
tab(b[b.r.between(.5, 2)], "só razão 0,5 a 2 (sem erro de unidade)"); tab(b[b.r.between(.8, 1.25)], "só razão 0,8 a 1,25")
b["v"] = b.est*b.qtd
for lo, hi in ((0, 1000), (1000, 10000), (10000, 1e12)): tab(b[b.v.between(lo, hi)], f"valor do item {lo}-{hi:.0f}")
# dentro da mesma compra (edital): mesmo comprador, dia e regras
g = b[b.r.between(.2, 5)].copy(); g["ab"] = (g.r < 1).astype(float); g["n"] = g.groupby("idCompra").ab.transform("size"); g = g[g.n >= 2]; y = g.falha-g.groupby("idCompra").falha.transform("mean"); x = g.ab-g.groupby("idCompra").ab.transform("mean"); print("mesma licitação: diferença", round(100*(x@y)/(x@x), 1), "p.p.; itens", len(g), "editais", g.idCompra.nunique())
# mesma licitação E mesma formulação entre licitações (dupla projeção)
z = g[["falha","ab"]].astype(float).copy()
for _ in range(40):
    for k in ("idCompra","f"): z -= z.groupby(g[k].values).transform("mean")
print("mesma licitação + mesma formulação:", round(100*(z.ab@z.falha)/(z.ab@z.ab), 1), "p.p.")
# repetição: item que falhou e voltou no mesmo comprador em até 365 dias: subir a referência se associa a êxito?
s = a.sort_values("dt").copy(); s = s[s.groupby(["uasg","f","dt"]).f.transform("size") == 1]; s["e2"] = s.groupby(["uasg","f"]).est.shift(-1); s["f2"] = s.groupby(["uasg","f"]).falha.shift(-1); s["d2"] = (s.groupby(["uasg","f"]).dt.shift(-1)-s.dt).dt.days
t = s[(s.falha == 1)&s.d2.between(1, 365)].copy(); t["var"] = t.e2/t.est; t = t[t["var"].between(.2, 5)]; t["fx"] = pd.cut(t["var"], [0,.95,1.05,1.25,1.5,5]); r = t.groupby("fx").f2.agg(["size","mean"]); r["mean"] = (100*r["mean"]).round(1); print("nova tentativa após fracasso: variação da referência x nova falha (%)"); print(r)
u = s[(s.falha == 0)&s.d2.between(1, 365)].copy(); u["var"] = u.e2/u.est; u = u[u["var"].between(.2, 5)]; u["fx"] = pd.cut(u["var"], [0,.95,1.05,1.25,1.5,5]); r = u.groupby("fx").f2.agg(["size","mean"]); r["mean"] = (100*r["mean"]).round(1); print("comparação: itens que haviam dado certo"); print(r)
