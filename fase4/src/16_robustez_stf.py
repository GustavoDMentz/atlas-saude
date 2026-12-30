"""Robustez do degrau de 19/09/2024 nas sentenças e tutelas: datas falsas em série, tendência própria por tribunal, retirada de um tribunal por vez, janela de exclusão e resultado por tribunal."""
import os
for v_ in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v_] = "1"
from c4 import *; import importlib, pandas as pd, numpy as np, statsmodels.api as sm, patsy, warnings; warnings.filterwarnings("ignore"); from multiprocessing import Pool
P7 = importlib.import_module("07_probabilidades"); d = P7.base(); STF = P7.STF
def prep(m, y, dt_): x = m.assign(y=y.astype(int), D=m[dt_], vara=m.trib + "_" + m.org.fillna(-1).astype(int).astype(str)); x = x[x.D.notna() & (x.D >= x.aj)]; x["idade"] = np.log1p((x.D - x.aj).dt.days / 30); x["np_"] = x.nao_padron.astype(int); x["on_"] = x.onco.astype(int); return x
S = prep(d[d.mer], d[d.mer].suc, "sent_data"); U = prep(d[d.tut_dec], d[d.tut_dec].tut_ok, "tut_data")
def deg(a):
    x, corte, jan, extra, donut = a; corte = pd.Timestamp(corte); x = x[(x.D - corte).dt.days.abs() <= jan].copy(); x = x[(x.D - corte).dt.days.abs() >= donut]; x["t"] = (x.D - corte).dt.days / 365.25; x["pos"] = (x.t >= 0).astype(int); n = x.groupby("trib").pos.agg(["sum", "size"]); x = x[x.trib.isin(n.index[(n["sum"] >= 10) & (n["size"] - n["sum"] >= 10)])]
    f = "C(trib) + pos + t + t:pos + idade + np_ + on_" + (" + C(trib):t" if extra else ""); X = patsy.dmatrix(f, x, return_type="dataframe"); X = X.loc[:, X.nunique() > 1].assign(Intercept=1.)
    if extra: X = X.drop(columns=["t"])
    try: g = sm.GLM(x.y, X, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(x.vara)[0]}); c = g.conf_int().loc["pos"]; return [round(float(np.exp(z)), 3) for z in (g.params["pos"], c[0], c[1])] + [len(x), int(x.trib.nunique())]
    except Exception as e: return None
if __name__ == "__main__":
    R = {}; T = []; falsas = [str(z.date()) for z in pd.date_range("2022-12-19", "2024-03-19", freq="MS")]; outras = [str(z.date()) for z in pd.date_range("2025-03-19", "2026-06-19", freq="MS")]
    for nm, x in (("sentença", S), ("tutela", U)):
        T += [((nm, "real, janela 6 meses"), (x, STF, 182, False, 0)), ((nm, "real, janela 12 meses"), (x, STF, 365, False, 0)), ((nm, "real, janela 24 meses"), (x, STF, 730, False, 0)), ((nm, "tendência própria por tribunal"), (x, STF, 730, True, 0)), ((nm, "sem 60 dias em torno da data"), (x, STF, 730, False, 60)), ((nm, "só ajuizadas antes"), (x[x.aj < STF], STF, 730, False, 0)), ((nm, "só Estadual"), (x[x.ramo == "Estadual"], STF, 730, False, 0)), ((nm, "só Federal"), (x[x.ramo == "Federal"], STF, 730, False, 0))]
        T += [((nm, "falsa " + f), (x, f, 180, False, 0)) for f in falsas + outras] + [((nm, "sem " + t), (x[x.trib != t], STF, 730, False, 0)) for t in x.trib.value_counts().index[:12]] + [((nm, "tribunal " + t), (x[x.trib == t], STF, 730, False, 0)) for t in x.trib.value_counts().index if (x.trib == t).sum() >= 400]
    with Pool(4) as p: o = p.map(deg, [t[1] for t in T], chunksize=1)
    for (k, _), r in zip(T, o): R.setdefault(k[0], {})[k[1]] = r
    for nm in R: v = [z[0] for k, z in R[nm].items() if k.startswith("falsa") and z]; b = R[nm]["real, janela 6 meses"][0]; l = [z[0] for k, z in R[nm].items() if k.startswith("sem tj") or k.startswith("sem trf")]; R[nm]["resumo"] = dict(falsas_n=len(v), falsas_min=min(v), falsas_mediana=float(np.median(v)), falsas_max=max(v), posicao_real=int(sum(z <= b for z in v)), sem_um_min=min(l), sem_um_max=max(l))
    json.dump(R, open(D4 / "res_robustez_stf.json", "w"), ensure_ascii=False, indent=1); [print(nm, k, z) for nm in R for k, z in R[nm].items() if not k.startswith("sem t") or k == "resumo"]
