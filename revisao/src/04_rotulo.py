"""O DiD resiste a troca de rótulo (padronizado/não padronizado)?"""
import sys; sys.path.insert(0, "artigo_judicializacao/src")
from cj import *
b = base("liminar"); b = b[~b.fed].copy(); z = b[b.g.isin(["não padronizado","padronizado"])].copy(); z[CT] = z[CT].astype(float); z["tk"] = z.trib+"_"+z.k.astype(str); z["tg"] = z.trib+"_"+z.g; z["did"] = z.np_*z.pos
f = lambda v: ols(v, ["did"]+CT, ["tk","vara","tg"]).loc["did", ["b","lo","hi"]].round(1).tolist()+[len(v)]
s = b[b.k >= -4].groupby(["trib","pos"]).apply(lambda g: np.average(g.np_, weights=g.peso)).unstack(); s["dif"] = 100*(s[1.0]-s[0.0]); s["n"] = b.groupby("trib").size(); print(s.dif.round(1).sort_values().to_dict())
est = s.index[s.dif.abs() <= 5]; print("rótulo estável (±5 p.p.):", len(est), f(z[z.trib.isin(est)])); print("rótulo instável:", len(s)-len(est), f(z[~z.trib.isin(est)]))
# por vara: participação de np estável
q = b.groupby(["vara","pos"]).np_.agg(["mean","size"]).unstack(); ok = q.index[(q["size"].min(axis=1) >= 10)&((q["mean"][1.0]-q["mean"][0.0]).abs() <= .1)]; print("varas com rótulo estável:", len(ok), f(z[z.vara.isin(ok)]))
# pior caso: o excesso de np depois veio dos padronizados que seriam negados; devolve-se ao padronizado negações sorteadas dos np
rng = np.random.default_rng(2); neg = z.index[(z.pos == 1)&(z.np_ == 1)&(z.y == 0)]; n1 = int(((z.pos == 1)&(z.np_ == 1)).sum())
for p in (.05, .10, .15, .20):
    y = z.copy(); t = rng.choice(neg, int(p*n1), replace=False); y.loc[t, "np_"] = 0; y.loc[t, "tg"] = y.loc[t, "trib"]+"_padronizado"; y["did"] = y.np_*y.pos; print(f"pior caso: {p:.0%} dos 'não padronizados' pós seriam padronizados negados ->", f(y))
