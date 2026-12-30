"""Os 33 tribunais: concessão antes e depois de set/2024 com o mesmo tempo de observação, ajuste por composição e vara (efeitos absorvidos), datas falsas e síntese por efeitos aleatórios. Descritivo."""
import sys, importlib.util, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; sys.path.insert(0, "/mnt/dados_linux/projetos/atlas/fase4/src")
import c4; from c4 import *; import pandas as pd, numpy as np, statsmodels.api as sm
c4.D4 = D = pathlib.Path(__file__).resolve().parents[1] / "data"
s = importlib.util.spec_from_file_location("p7", F4 / "src/07_probabilidades.py"); pr = importlib.util.module_from_spec(s); s.loader.exec_module(pr)
d = pr.base(); d["t90"] = d.tut_dec & d.dias_tut.between(0, 90); d["s365"] = d.mer & d.dias_sent.between(0, 365)
PER = dict(a22=("2022-01-01", "2023-01-01"), pre=("2023-07-01", "2024-09-01"), pos=("2025-01-01", "2025-12-24")); d["per"] = None
for k, (a, b) in PER.items(): d.loc[(d.aj >= a) & (d.aj < b), "per"] = k
COV = ["nao_padron", "padron", "onco", "trat_hosp", "menor", "je"]; d["je"] = d.grau.eq("JE")
def dif(x, y, A, B):
    """diferença B-A em pontos, com efeito fixo de vara e covariáveis; erro agrupado por vara"""
    x = x[x.per.isin([A, B])].copy(); x["y"] = x[y].astype(float); x["b"] = x.per.eq(B).astype(float); x = x[x.groupby("org").b.transform("nunique") == 2]
    if len(x) < 60 or x.org.nunique() < 3: return None
    V = ["y", "b"] + COV; Z = x[V].astype(float); W = x.peso; m = Z.mul(W, axis=0).groupby(x.org).transform("sum").div(W.groupby(x.org).transform("sum"), axis=0); Z = Z - m; C = [c for c in COV if Z[c].abs().sum() > 1e-6]
    r = sm.WLS(Z.y, Z[["b"] + C], weights=W).fit(cov_type="cluster", cov_kwds={"groups": x.org.values}); return r.params["b"], r.bse["b"], len(x), x.org.nunique()
def dl(T):
    T = [t for t in T if t and t[1] > 0]; e, v = np.array([t[0] for t in T]), np.array([t[1] for t in T]) ** 2; w = 1 / v; m = (w * e).sum() / w.sum(); Q = (w * (e - m) ** 2).sum(); k = len(e); t2 = max(0, (Q - k + 1) / (w.sum() - (w ** 2).sum() / w.sum())); w = 1 / (v + t2); m = (w * e).sum() / w.sum(); se = w.sum() ** -.5
    return dict(k=k, p=m, lo=m - 1.96 * se, hi=m + 1.96 * se, tau=t2 ** .5, I2=max(0, 1 - (k - 1) / Q))
R, SY = [], {}
for nm, y, m in (("liminar", "tut_ok", d.t90 & (d.seg >= 90)), ("sentenca", "suc", d.s365 & (d.seg >= 365))):
    x = d[m]; ad = {}
    for t, g in x.groupby("trib"):
        v = {k: pr.w(g[y][g.per == k], g.peso[g.per == k]) for k in PER}; ad[t] = (dif(g, y, "pre", "pos"), dif(g, y, "a22", "pre")); a, b = ad[t]
        R.append(dict(des=nm, trib=t, **{f"{k}{s}": v[k][s2] for k in PER for s, s2 in (("", "p"), ("_lo", "lo"), ("_hi", "hi"), ("_n", "n"))}, dif=v["pos"]["p"] - v["pre"]["p"], aj=a and a[0], aj_ep=a and a[1], tend=b and b[0], tend_ep=b and b[1]))
    for rm, sel in (("Estadual", lambda t: t[:2] == "tj"), ("Federal", lambda t: t[:3] == "trf")):
        SY[nm + " " + rm] = dict(pos_menos_pre=dl([ad[t][0] for t in ad if sel(t)]), pre_menos_2022=dl([ad[t][1] for t in ad if sel(t)]))
        g = x[x.trib.map(sel)]; SY[nm + " " + rm]["bruto"] = {k: pr.w(g[y][g.per == k], g.peso[g.per == k]) for k in PER}
R = pd.DataFrame(R); R.round(4).to_csv(D / "antes_depois.csv", index=False)
print(R[["des", "trib", "a22", "pre", "pre_n", "pos", "pos_n", "dif", "aj", "aj_ep", "tend", "tend_ep"]].round(2).to_string(index=False))
for k, v in SY.items(): print(k, json.dumps(v, default=lambda z: round(float(z), 3))[:900])
# série mensal nacional por data da decisão e datas falsas
g = d[d.t90 & d.tut_data.between("2019-07-01", "2026-09-30")].copy(); g["mm"] = g.tut_data.dt.to_period("M"); PL = {}
for rm, q in g.groupby("ramo"):
    q = q.assign(yp=q.tut_ok * q.peso); s = q.groupby("mm")[["yp", "peso"]].sum(); s["n"] = q.groupby("mm").size(); r = s.yp / s.peso; f6 = {}
    for m in s.index[6:-5]: f6[str(m)] = s.yp[m:m + 5].sum() / s.peso[m:m + 5].sum() - s.yp[m - 6:m - 1].sum() / s.peso[m - 6:m - 1].sum()
    f6 = pd.Series(f6).sort_values(); fora = f6[[not "2024-04" <= i <= "2025-04" for i in f6.index]]; PL[rm] = dict(piores=f6.head(3).round(3).to_dict(), falsas=fora.head(3).round(3).to_dict(), n_falsas=len(fora), serie={str(k): round(v, 3) for k, v in r["2024-01":"2025-12"].items()}); print(rm, PL[rm])
json.dump(dict(sintese=SY, placebo=PL, processos=len(d)), open(D / "res_nacional.json", "w"), indent=1, default=float, ensure_ascii=False)
