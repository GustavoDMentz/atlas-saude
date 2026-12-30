"""Decisões com texto: taxas brutas/ajustadas, NatJus, mesmo medicamento, antes/depois de 19/09/2024, economia. O erro do classificador entra por imputação múltipla (amostra C, regras finais)."""
from c4 import *; import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf, warnings; warnings.filterwarnings("ignore")
from scipy import stats
STF = pd.Timestamp("2024-09-19"); rng = np.random.default_rng(44); MI = 60; V = json.load(open(D4 / "res_validacao_textos.json")); R = {}
LIXO = {"HILANO", "ACETATO", "AZUL PATENTE", "ÓLEO DE FÍGADO DE BACALHAU", "CARBONATO DE CÁLCIO", "DIOSMINA", "INSULINA", "PREDNISONA"}
d = pd.read_parquet(D4 / "decisoes.parquet"); d["data"] = pd.to_datetime(d.data, errors="coerce"); tot = d; d = d[d.merito_alvo & d.data.between("2019-01-01", "2026-12-31")].reset_index(drop=True); d["y"] = d.acesso.map({"concedido": 1., "negado": 0.}); d["pos"] = (d.data >= STF).astype(int); d["t"] = (d.data - STF).dt.days / 365.25; d["ano"] = d.data.dt.year
d["nat"] = d.natjus_conclusao.fillna("sem menção"); d["rep"] = d.rep.fillna("não identificada"); d["inst2"] = np.where(d.inst == "G1", "sentença", np.where(d.inst == "TR", "turma recursal", "2º grau")); d["U"] = d.trib + np.where(d.inst == "G1", " (1º grau)", "")
R["corpus"] = dict(total=len(tot), merito=len(d), classificados=int(d.y.notna().sum()), por_trib=d.groupby("U").size().to_dict())
b = lambda kn, m=1: rng.beta(kn[0] + .5, kn[1] - kn[0] + .5, m)
def sorteio():
    c, n, u = b(V["vp_concedido"])[0], b(V["vp_negado"])[0], b(V["sem_classe_concedido"])[0]; p = np.where(d.y == 1, c, np.where(d.y == 0, 1 - n, u)); p = np.where((d.inst == "G1") & d.y.notna(), d.y, p); return (rng.random(len(d)) < p).astype(float)
Y = np.column_stack([sorteio() for _ in range(MI)])
def mi(f):
    """combina estimativa e erro-padrão (Rubin)"""
    q, s = map(np.array, zip(*[f(Y[:, k]) for k in range(MI)])); m = q.mean(0); T = (s ** 2).mean(0) + (1 + 1 / MI) * q.var(0, ddof=1); return m, np.sqrt(T)
ex = lambda x: 1 / (1 + np.exp(-x)); lg = lambda p: np.log(p / (1 - p))
def taxa(ix):
    n = len(ix); m, s = mi(lambda y: (lg((y[ix].sum() + .5) / (n + 1)), np.sqrt(1 / (y[ix].sum() + .5) + 1 / (n - y[ix].sum() + .5)))); return [round(float(ex(m + z * s)), 3) for z in (0, -1.96, 1.96)] + [n]
bruta = lambda ix: round(float(d.y[ix].mean()), 3)
T = {u: dict(bruta=bruta(ix), corrigida=taxa(np.array(ix)), sem_classe=round(float(d.y[ix].isna().mean()), 3), piso=round(float((d.y[ix] == 1).mean()), 3), teto=round(float((d.y[ix] != 0).mean()), 3)) for u, ix in d.groupby("U").groups.items()}; R["taxa_tribunal"] = T
R["antes_depois"] = {u: [taxa(np.array(g.index[g.pos == k])) for k in (0, 1)] for u, g in d.groupby("U") if min((g.pos == 0).sum(), (g.pos == 1).sum()) >= 25}
# --- NatJus
N = {}
def tab(ix):
    g = d.loc[ix]; f, n_ = g.index[g.nat == "favoravel"].values, g.index[g.nat == "desfavoravel"].values
    if min(len(f), len(n_)) < 5: return None
    def h(y): a, c = y[f].sum() + .5, y[n_].sum() + .5; p, q = a / (len(f) + 1), c / (len(n_) + 1); return np.array([lg(p) - lg(q), np.log(p / q), p - q]), np.array([np.sqrt(1/a + 1/(len(f)+1-a) + 1/c + 1/(len(n_)+1-c)), np.sqrt((1-p)/a + (1-q)/c), np.sqrt(p*(1-p)/len(f) + q*(1-q)/len(n_))])
    m, s = mi(h); I = lambda i, fn: [round(float(fn(m[i] + z * s[i])), 3) for z in (0, -1.96, 1.96)]; conc = np.mean([(np.r_[Y[f, k], 1 - Y[n_, k]]).mean() for k in range(MI)]); return dict(fav=taxa(f), desf=taxa(n_), sem_mencao=taxa(g.index[g.nat == "sem menção"].values), indef=taxa(g.index[g.nat == "indefinida"].values) if (g.nat == "indefinida").sum() > 4 else None, RC=I(0, np.exp), RR=I(1, np.exp), dif=I(2, float), concordancia=round(float(conc), 3), n=len(f) + len(n_))
N["todos"] = tab(d.index); N["sem_tjdft"] = tab(d.index[d.trib != "tjdft"])
for c in ("U", "inst2", "pos"): N[c] = {str(k): v for k, v in ((k, tab(g.index)) for k, g in d.groupby(c)) if v}
for k, g in d[d.pos == 1].groupby("trib"): N.setdefault("depois_trib", {})[k] = tab(g.index)
R["natjus"] = N; R["natjus_uso"] = {u: [round(float((g.natjus[g.pos == k]).mean()), 3) for k in (0, 1)] for u, g in d.groupby("U")}
# --- medicamentos
E = d[["med"]].assign(m=d.med.str.split("|")).explode("m"); E = E[E.m.fillna("").ne("") & ~E.m.isin(LIXO)]; nm = E.groupby(level=0).m.agg(list); d["med1"] = [x[0] if isinstance(x, list) and len(x) == 1 else ("vários" if isinstance(x, list) else "não identificado") for x in nm.reindex(d.index)]; top = d.med1.value_counts(); top = [m for m in top.index if top[m] >= 30 and m not in ("vários", "não identificado")]; d["medg"] = d.med1.where(d.med1.isin(top), np.where(d.med1.isin(["vários", "não identificado"]), d.med1, "outro único"))
R["medicamentos"] = {}
for m, g in d[~d.med1.isin(["vários", "não identificado"])].groupby("med1"):
    if len(g) < 25: continue
    q = {u: taxa(h.index.values) for u, h in g.groupby("trib") if len(h) >= 8}; r = dict(todas=taxa(g.index.values), tribunais=q)
    if len(q) >= 2:
        k = [t for t in q]; pv = [stats.chi2_contingency(np.array([[Y[g.index[g.trib == t], j].sum() + .5, (1 - Y[g.index[g.trib == t], j]).sum() + .5] for t in k]))[1] for j in range(0, MI, 3)]; r["p_heterogeneidade_mediana"] = round(float(np.median(pv)), 4)
    R["medicamentos"][m] = r
for m in ("ECULIZUMABE", "MEPOLIZUMABE", "ONASEMNOGENO", "NUSINERSENA", "SEMAGLUTIDA", "ELEXACAFTOR", "IVACAFTOR", "RISDIPLAM", "PEMBROLIZUMABE", "CANABIDIOL"):
    ix = d.index[d.med1 == m].values; R.setdefault("pedidos", {})[m] = dict(n=len(ix), taxa=taxa(ix) if len(ix) >= 5 else None, tribunais=d.trib[ix].value_counts().to_dict())
# --- modelos: jurisdição como fator independente
for c in ("oncologico", "raro", "conitec_desfavoravel", "alegou_nao_incorporado", "of_label", "tutela", "plano", "registro_anvisa"): d[c] = d[c].astype(int)
F0 = "C(U, Sum)"; F1_ = F0 + " + C(ano)"; F2_ = F1_ + " + C(medg) + oncologico + raro + of_label"; F3_ = F2_ + " + C(nat, Treatment('sem menção')) + conitec_desfavoravel + alegou_nao_incorporado + C(rep) + tutela"
import patsy
def ajusta(f, dd=d):
    X = patsy.dmatrix(f, dd, return_type="dataframe"); X = X.loc[:, X.nunique() > 1].assign(Intercept=1.); ix = dd.index.values; cl = pd.factorize(dd.U)[0]; us = [c for c in X if c.startswith("C(U, Sum)")]; K = sorted(dd.U.unique()); L, St, res = [], [], []
    for k in range(0, MI, 2):
        r = sm.GLM(Y[ix, k], X, family=sm.families.Binomial()).fit(); bt = np.append(r.params[us], -r.params[us].sum()); vc = r.cov_params().loc[us, us].values; se = np.append(np.sqrt(np.diag(vc)), np.sqrt(vc.sum())); mu = bt.mean(); tau2 = max(0, bt.var(ddof=1) - (se ** 2).mean()); L.append((tau2, r.llf)); eta = r.predict(X, which="linear") if False else np.asarray(X @ r.params); e0 = eta - np.asarray(X[us] @ r.params[us]); St.append([ex(e0 + b_).mean() for b_ in bt]); res.append((r.params, r.bse))
    tau = float(np.sqrt(np.mean([x[0] for x in L]))); P = np.array(St); se_ = np.array([np.append(x[1][us], np.nan) for x in res]).mean(0); return dict(MOR=round(float(np.exp(np.sqrt(2) * tau * stats.norm.ppf(.75))), 2), tau=round(tau, 3), padronizada={k: round(float(v), 3) for k, v in zip(K, P.mean(0))}, llf=float(np.mean([x[1] for x in L])), n=len(ix), p=X.shape[1]), res
M = {}
for nome, f in (("1 só tribunal", F0), ("2 + ano", F1_), ("3 + medicamento e doença", F2_), ("4 + NatJus, CONITEC, representação", F3_)): M[nome], res = ajusta(f)
par = pd.DataFrame([r[0] for r in res]); bse = pd.DataFrame([r[1] for r in res]); tt = np.sqrt((bse ** 2).mean() + 1.05 * par.var()); co = pd.DataFrame(dict(rc=np.exp(par.mean()), lo=np.exp(par.mean() - 1.96 * tt), hi=np.exp(par.mean() + 1.96 * tt))).round(3); co.to_csv(D4 / "modelo_decisoes.csv"); R["modelos"] = M; R["efeitos"] = {k: v for k, v in co[~co.index.str.contains("U, Sum|medg|ano|Intercept")].T.to_dict("list").items()}
sg, _ = ajusta(F3_.replace(F0 + " + ", "C(U, Sum) + ")) if False else (None, None); s0 = "C(ano) + C(medg) + oncologico + raro + of_label + C(nat) + conitec_desfavoravel + alegou_nao_incorporado + C(rep) + tutela"; X0 = patsy.dmatrix(s0, d, return_type="dataframe"); X0 = X0.loc[:, X0.nunique() > 1].assign(Intercept=1.); l0 = np.mean([sm.GLM(Y[:, k], X0, family=sm.families.Binomial()).fit().llf for k in range(0, MI, 4)]); gl = M["4 + NatJus, CONITEC, representação"]["p"] - X0.shape[1]; lr = 2 * (M["4 + NatJus, CONITEC, representação"]["llf"] - l0); R["teste_jurisdicao"] = dict(LR=round(lr, 1), gl=gl, p=float(stats.chi2.sf(lr, gl)))
# mesmo medicamento, só casos com um medicamento identificado e volume
q = d[d.medg.isin(top)]; q = q[q.groupby("U").uid.transform("size") >= 15]; R["mesmo_medicamento"], _ = ajusta("C(U, Sum) + C(ano) + C(medg) + oncologico + C(nat, Treatment('sem menção')) + conitec_desfavoravel", q)
# --- STF: tendência, degrau e placebo por tribunal (composição controlada)
def its(dd, corte): x = dd.assign(tt=(dd.data - corte).dt.days / 365.25, pp=(dd.data >= corte).astype(int)); X = patsy.dmatrix("C(U) + tt + pp + tt:pp + C(medg) + oncologico", x, return_type="dataframe"); X = X.loc[:, X.nunique() > 1].assign(Intercept=1.); m, s = mi(lambda y: (lambda r: (r.params[["tt", "pp", "tt:pp"]].values, r.bse[["tt", "pp", "tt:pp"]].values))(sm.GLM(y[x.index.values], X, family=sm.families.Binomial()).fit())); return {k: [round(float(np.exp(m[i] + z * s[i])), 3) for z in (0, -1.96, 1.96)] for i, k in enumerate(("tendencia_pre", "degrau", "mudanca_tendencia"))}
MI_ = MI; MI = 20; g2 = d[d.inst != "G1"]; R["its"] = {"todos": its(g2, STF), "sem_tjdft": its(g2[g2.trib != "tjdft"], STF), "placebo_2022-09": its(g2[g2.data < STF], pd.Timestamp("2022-09-19")), "placebo_2021-09": its(g2[g2.data < STF], pd.Timestamp("2021-09-19"))}; MI = MI_
me = ["natjus", "conitec", "evidencia", "tema6", "tema1234", "tema106", "custo_efetividade", "impacto_orcamentario"]; S = d.assign(sem=d.data.dt.year.astype(str) + "S" + ((d.data.dt.month > 6) + 1).astype(str)); mt = S.groupby(["trib", "sem"])[me].mean(); mt["n"] = S.groupby(["trib", "sem"]).size(); mt.round(3).to_csv(D4 / "mencoes_tribunal_semestre.csv"); R["mencoes"] = {k: [round(float(d[k][d.pos == p].mean()), 3) for p in (0, 1)] for k in me}
sr = {}; 
for (u, s_), g in S.groupby(["U", "sem"]):
    if len(g) >= 15: sr.setdefault(u, {})[s_] = taxa(g.index.values)
R["serie"] = sr; json.dump(R, open(D4 / "res_textos.json", "w"), ensure_ascii=False, indent=1, default=float); d.drop(columns=["y"]).assign(y=d.y, pbar=Y.mean(1)).to_parquet(D4 / "decisoes_analise.parquet", index=False)
if __name__ == "__main__":
    print(json.dumps(R["corpus"], ensure_ascii=False)[:500]); print(pd.DataFrame(T).T.to_string()); print("ANTES/DEPOIS", R["antes_depois"]); print("NATJUS", json.dumps(N["todos"]), "\n", {k: (v["RC"], v["n"]) for k, v in N["U"].items()}); print({k: {a: b for a, b in v.items() if a != "padronizada"} for k, v in M.items()}, R["teste_jurisdicao"]); print(pd.DataFrame({k: v["padronizada"] for k, v in M.items()}).round(2).to_string()); print("MESMO MED", {k: v for k, v in R["mesmo_medicamento"].items()}); print(R["efeitos"]); print(R["its"]); print(R["mencoes"]); print(json.dumps(R["pedidos"], ensure_ascii=False)); print({k: (v["todas"], v.get("tribunais"), v.get("p_heterogeneidade_mediana")) for k, v in sorted(R["medicamentos"].items(), key=lambda z: -z[1]["todas"][3])[:14]})
