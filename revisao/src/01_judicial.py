"""Ataques ao achado das liminares. Só lê as fases; imprime e grava em revisao/data."""
import sys, json; sys.path.insert(0, "artigo_judicializacao/src")
from cj import *
d = pr.base(); d = d[~d.trib.str.startswith("trf")].copy(); FIMC = d.atual.max(); R = {}
W = lambda y, p: round(100*float(np.average(np.asarray(y, float), weights=p)), 1)
d["k"] = np.floor(((d.aj.dt.year-2024)*12+d.aj.dt.month-9-(d.aj.dt.day < 20))/3)
d["d90"] = d.dias_tut.between(0, 90)
# 1. limites: denominador = ações ajuizadas (com ao menos 90 dias de observação)
x = d[(d.aj >= "2021-09-20")&(d.aj < pd.Timestamp("2026-09-20"))]
print("1. por ajuizamento, estadual: decididas em 90d | favoráveis entre decididas | favoráveis entre ajuizadas | generico | sentença<=90d sem liminar")
for k, g in x.groupby("k"): print(int(k), len(g), W(g.d90, g.peso), W(g.tut_ok[g.d90], g.peso[g.d90]), W(g.tut_ok&g.d90, g.peso), W(g.generico.notna(), g.peso), W(~g.d90&g.dias_sent.between(0, 90), g.peso))
# 2. generico: valores
print("2.", d.generico.value_counts(dropna=False).to_dict())
gg = x[x.generico.notna()&~x.tut_dec]; print(gg.groupby([gg.k, "generico"]).size().unstack().to_string())
# 3. janela decisões: antes 12m / depois 24m, por recorte
b = base("liminar"); b = b[~b.fed&(b.k >= -4)]
def q(z): return [W(z.y[z.pos == 0], z.peso[z.pos == 0]), W(z.y[z.pos == 1], z.peso[z.pos == 1]), len(z)]
print("3 geral", q(b), "sem peso", [round(100*b.y[b.pos == i].mean(), 1) for i in (0, 1)])
print("só concessão total", W(b.tut1[b.pos == 0].eq("sim"), b.peso[b.pos == 0]), W(b.tut1[b.pos == 1].eq("sim"), b.peso[b.pos == 1]))
s = {t: q(g)[1]-q(g)[0] for t, g in b.groupby("trib") if min((g.pos == 0).sum(), (g.pos == 1).sum()) >= 50}; s = pd.Series(s); print("tribunais: n", len(s), "caem", int((s < 0).sum()), "mediana", s.median(), "média simples", round(s.mean(), 1))
print("retirando um tribunal:", {t: (lambda v: [v[0], v[1], round(v[1]-v[0], 1)])(q(b[b.trib != t])) for t in ("tjsp", "tjrs", "tjmg", "tjgo", "tjsc")})
u = b.groupby("trib").peso.sum()/b.peso.sum(); print("peso por tribunal", u.sort_values(ascending=False).head(6).round(3).to_dict())
# varas presentes dos dois lados
v = b.groupby("vara").pos.agg(["min", "max", "size"]); vv = b[b.vara.isin(v[(v["min"] == 0)&(v["max"] == 1)].index)]; print("varas nos dois períodos", q(vv)); o = ols(b.assign(**{c: b[c].astype(float) for c in CT}), ["pos"]+CT, ["vara"]); print("mesma vara, ajustado", o.loc["pos"].round(1).to_dict())
# 4. reclassificação: participação dos grupos por ajuizamento
print("4. participação dos rótulos"); d["g"] = np.select([d.nao_padron&~d.padron, d.padron&~d.nao_padron, d.nao_padron&d.padron], ["np", "p", "ambos"], "sem"); x = d[(d.aj >= "2021-09-20")]; T = x.pivot_table(index="k", columns="g", values="peso", aggfunc="sum"); print((100*T.div(T.sum(1), axis=0)).round(1).to_string())
# 5. pior caso do DiD: rótulos trocados. Mistura np+p+sem => queda total; ponderação fixa por composição
b0 = base("liminar"); z = b0[~b0.fed&b0.g.isin(["não padronizado", "padronizado"])].copy(); z[CT] = z[CT].astype(float); z["tk"] = z.trib+"_"+z.k.astype(str); z["tg"] = z.trib+"_"+z.g; z["did"] = z.np_*z.pos
full = ols(z, ["did"]+CT, ["tk", "vara", "tg"]).loc["did"]; print("5. DiD", full.round(2).to_dict()); L = {}
for t in z.trib.unique(): L[t] = ols(z[z.trib != t], ["did"]+CT, ["tk", "vara", "tg"]).b.did
L = pd.Series(L).sort_values(); print("tirando um tribunal: de", L.iloc[0].round(2), L.index[0], "a", L.iloc[-1].round(2), L.index[-1])
z1 = z.copy(); z1["peso"] = 1.0; print("sem pesos", ols(z1, ["did"]+CT, ["tk", "vara", "tg"]).loc["did"].round(2).to_dict())
z2 = z[z.vara.isin(z.groupby("vara").size().pipe(lambda s: s[s >= 20]).index)]; print("varas >=20", ols(z2, ["did"]+CT, ["tk", "vara", "tg"]).loc["did"].round(2).to_dict())
print("placebo de data (só período anterior):")
for k0 in (-9, -8, -7, -6, -5, -4, -3):
    p = z[z.pos == 0].copy(); p["did"] = p.np_*(p.k >= k0); print("  corte", k0, ols(p, ["did"]+CT, ["tk", "vara", "tg"]).loc["did", ["b", "lo", "hi"]].round(1).tolist())
