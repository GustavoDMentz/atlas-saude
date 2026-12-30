"""Processos: variação entre tribunais x entre varas (logístico com interceptos aleatórios, Laplace/EM, glmm.py, testado em simulação), taxas ajustadas por padronização, ITS por data da sentença e placebos."""
import os
for v_ in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v_] = "1"
from c4 import *; import importlib, pandas as pd, numpy as np, statsmodels.api as sm, patsy, warnings; warnings.filterwarnings("ignore")
from glmm import ajusta; from scipy.stats import norm
P7 = importlib.import_module("07_probabilidades"); d = P7.base(); STF = P7.STF; R = {}; mor = lambda s: float(np.exp(np.sqrt(2) * s * norm.ppf(.75)))
def prep(x, y): x = x.assign(y=y.astype(int), je=(x.grau == "JE").astype(int), acp=(x.classe == 65).astype(int), ms=(x.classe == 120).astype(int), vara=x.trib + "_" + x.org.fillna(-1).astype(int).astype(str)); return x[x.aa.between(2019, 2026)]
COV = "C(aa) + je + acp + ms + nao_padron + padron + onco + sem_reg"
def multi(x, nome):
    x = x.copy(); x[["nao_padron", "padron", "onco", "sem_reg"]] = x[["nao_padron", "padron", "onco", "sem_reg"]].astype(int); r = {"n": len(x), "varas": int(x.vara.nunique()), "tribunais": int(x.trib.nunique())}
    for k, f in (("nulo", "1"), ("ajustado", COV)):
        X = patsy.dmatrix(f, x, return_type="dataframe"); X = X.loc[:, (X.nunique() > 1) | (X.columns == "Intercept")]; s = ajusta(x.y.values.astype(float), X.values.astype(float), pd.factorize(x.trib)[0], pd.factorize(x.vara)[0], 40)[:2]; q = 3.29; r[k] = dict(dp_tribunal=float(s[0]), dp_vara=float(s[1]), MOR_tribunal=mor(s[0]), MOR_vara=mor(s[1]), MOR_total=mor(np.hypot(*s)), ICC_tribunal=float(s[0]**2 / (s[0]**2 + s[1]**2 + q)), ICC_vara=float(s[1]**2 / (s[0]**2 + s[1]**2 + q)))
    X = patsy.dmatrix("C(trib) + " + COV, x, return_type="dataframe"); X = X.loc[:, X.nunique() > 1].assign(Intercept=1.); g = sm.GLM(x.y, X, family=sm.families.Binomial(), freq_weights=None).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(x.vara)[0]}); ut = sorted(x.trib.unique()); tc = [c for c in X if c.startswith("C(trib)")]; b0 = np.asarray(X.drop(columns=tc) @ g.params.drop(tc)); out = {}
    for t in ut:
        c = f"C(trib)[T.{t}]"; e = b0 + (g.params[c] if c in g.params else 0); p = 1 / (1 + np.exp(-e)); J = (X.drop(columns=tc).assign(**{q_: (1. if q_ == c else 0.) for q_ in tc})[X.columns].values * (p * (1 - p))[:, None]).mean(0); se = float(np.sqrt(J @ g.cov_params().values @ J)); out[t] = [round(float(p.mean()), 3), round(max(0, p.mean() - 1.96 * se), 3), round(min(1, p.mean() + 1.96 * se), 3), int((x.trib == t).sum())]
    r["ajustada"] = out; ci = g.conf_int(); r["efeitos"] = {k: [round(float(np.exp(v)), 2) for v in (g.params[k], ci.loc[k, 0], ci.loc[k, 1])] for k in X if not k.startswith(("C(", "Inter"))}; w_ = g.wald_test(np.eye(len(g.params))[[list(X).index(c) for c in tc]], scalar=True); r["wald_tribunal_p"] = float(w_.pvalue); return nome, r
m = d[d.mer]; u = d[d.tut_dec]; TAR = [(prep(m, m.suc), "procedencia"), (prep(u, u.tut_ok), "tutela")]
for rm in ("Estadual", "Federal"):
    x = m[m.ramo == rm]
    if x.trib.nunique() >= 3: TAR.append((prep(x, x.suc), "procedencia_" + rm))
def _go(i): return multi(*TAR[i])
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as pool: R.update(dict(pool.map(_go, range(len(TAR)))))
def its(x, corte, ini, fim, dat="sent_data"):
    try: return _its(x, corte, ini, fim, dat)
    except np.linalg.LinAlgError: return None
def _its(x, corte, ini, fim, dat):
    x = x[x[dat].between(ini, fim)].assign(t=lambda z: (z[dat] - corte).dt.days / 365.25, pos=lambda z: (z[dat] >= corte).astype(int)); x[["nao_padron", "onco"]] = x[["nao_padron", "onco"]].astype(int); x["idade"] = np.log1p((x[dat] - x.aj).dt.days.clip(lower=0) / 30); X = patsy.dmatrix("C(trib) + t + pos + t:pos + idade + nao_padron + onco", x, return_type="dataframe"); X = X.loc[:, X.nunique() > 1].assign(Intercept=1.); g = sm.GLM(x.y, X, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(x.vara)[0]}); ci = g.conf_int(); return {k: [round(float(np.exp(v)), 3) for v in (g.params[k], ci.loc[k, 0], ci.loc[k, 1])] for k in ("t", "pos", "t:pos")} | {"n": len(x)}
D = pd.Timestamp; a = prep(m, m.suc); b = prep(u, u.tut_ok); R["its"] = {"sentença": its(a, STF, D("2021-06-01"), D("2026-12-23")), "sentença, ajuizadas antes do STF": its(a[a.aj < STF], STF, D("2021-06-01"), D("2026-12-23")), "sentença, placebo set/2023": its(a, D("2023-09-19"), D("2021-06-01"), STF - pd.Timedelta(days=1)), "sentença, placebo set/2022": its(a, D("2022-09-19"), D("2021-01-01"), D("2024-06-30")), "tutela": its(b, STF, D("2021-06-01"), D("2026-12-23"), "tut_data"), "tutela, placebo set/2023": its(b, D("2023-09-19"), D("2021-06-01"), STF - pd.Timedelta(days=1), "tut_data")}
S = []; 
for nm, x, dt_ in (("sentença", a, "sent_data"), ("tutela", b, "tut_data")):
    q = x.assign(q=x[dt_].dt.to_period("Q").astype(str)); 
    for (rm, k), g in q.groupby(["ramo", "q"]): S.append(dict(tipo=nm, ramo=rm, trib="todos", q=k, **P7.w(g.y, g.peso)))
    for (t, k), g in q.assign(q=q[dt_].dt.year.astype(str)).groupby(["trib", "q"]):
        if len(g) >= 15: S.append(dict(tipo=nm, ramo="", trib=t, q=k, **P7.w(g.y, g.peso)))
pd.DataFrame(S).round(4).to_csv(D4 / "serie_processos.csv", index=False)
R["antes_depois"] = {t: [P7.w(g.y[g.sent_data < STF], g.peso[g.sent_data < STF]), P7.w(g.y[g.sent_data >= STF], g.peso[g.sent_data >= STF])] for t, g in a.groupby("trib") if min((g.sent_data < STF).sum(), (g.sent_data >= STF).sum()) >= 25}; json.dump(R, open(D4 / "res_multinivel.json", "w"), ensure_ascii=False, indent=1, default=float)
if __name__ == "__main__":
    for k, v in R.items(): print(k, json.dumps(v, ensure_ascii=False, default=float)[:1500])
