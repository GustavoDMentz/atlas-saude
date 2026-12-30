"""Diferenças entre estados: identidade contábil, fatores multiplicativos, regressões (n=27) com blocos, validação deixando estados fora, Moran e municípios."""
from c8 import *; import pandas as pd, numpy as np, statsmodels.api as sm, itertools, importlib, warnings; warnings.filterwarnings("ignore")
B = pd.read_csv(D8/"base_uf.csv", index_col=0); R = {}; rng = np.random.default_rng(8); e6 = importlib.import_module("06_epidemio"); COD = e6.COD; P = BR.parent/"proc"
# índice de doenças genéticas tratadas (frequência quase constante): observado / esperado à taxa nacional
t = pd.read_csv(D8/"tratados_uf.csv", index_col=0); G = ["Fibrose cística","HPN","Fabry","Gaucher","MPS I","MPS II","MPS IVA e VI"]; r = t[G].sum(1); B["trat_raras"] = r/(B["pop"]*r.sum()/B["pop"].sum())
# demografia: taxa nacional por idade de quem está em tratamento especializado aplicada à estrutura de cada estado
d = e6.apac("2609"); d["ini"] = (d.idade.clip(0, 100)//5*5).astype(int); d["pid"] = np.where(d.ufat.isin(["SP","GO"]), d["aut"], d.pid); x = d.drop_duplicates(["pid","g"]).groupby("ini").size(); pi = pd.read_csv(D8/"pop_idade_uf.csv").groupby(["uf","ini"]).valor.sum().unstack(); tx = x/pi.sum(); B["f_demog"] = (pi*tx).sum(1)/pi.sum(1)/((pi.sum()*tx).sum()/pi.sum().sum())
hn = B.hemoA.sum()/(B["pop"]*B.homens).sum()*1e5; B["f_diag"] = B.hemoA_100k_h/hn
# identidade: gasto/hab = ações/hab x concessão x gasto por ação favorável
V = B[B.registra & ~B.index.isin(["AL","MG","MS","MT"])].copy(); N = B["pop"][V.index]; V["fav"] = V.acoes_tj*V.conc_pre; nat = dict(g=(V.desp_jud_pc*N).sum()/N.sum(), a=V.acoes_tj.sum()/N.sum(), c=V.fav.sum()/V.acoes_tj.sum()); V["l_g"] = np.log(V.desp_jud_pc/nat["g"]); V["l_acoes"] = np.log(V.acoes_tj/N/nat["a"]); V["l_conc"] = np.log(V.conc_pre/nat["c"]); V["l_custo"] = V.l_g-V.l_acoes-V.l_conc; V["l_demog"], V["l_diag"] = np.log(V.f_demog), np.log(V.f_diag); V["l_prop"] = V.l_acoes-V.l_demog-V.l_diag
K = ["l_demog","l_diag","l_prop","l_conc","l_custo"]; vt = V.l_g.var(); R["variancia_identidade"] = {k: float(V[[k,"l_g"]].cov().iloc[0,1]/vt) for k in K}; bs = [];
for _ in range(2000): w = V.sample(len(V), replace=True, random_state=int(rng.integers(1e9))); bs.append([w[[k,"l_g"]].cov().iloc[0,1]/w.l_g.var() for k in K])
R["variancia_ic"] = {k: [float(q) for q in np.nanpercentile(np.array(bs)[:, i], [5, 95])] for i, k in enumerate(K)}; R["ufs_identidade"] = list(V.index); f = np.exp(V[["l_g"]+K]); f.columns = ["gasto_relativo","demografia","diagnostico","propensao_ajuizar","concessao","gasto_por_acao_favoravel"]; f.to_csv(D8/"decomposicao_uf.csv"); print(f.round(2).to_string()); print({k: (round(v, 2), [round(z, 2) for z in R["variancia_ic"][k]]) for k, v in R["variancia_identidade"].items()})
# robustez: ações estaduais + federais
nt = B.acoes[V.index].sum()/N.sum(); alt = pd.DataFrame({"propensao": (B.acoes[V.index]/N/nt)/V.f_demog/V.f_diag, "concessao": V.conc_pre/nat["c"]}); alt["gasto_por_acao"] = (V.desp_jud_pc/nat["g"])/(B.acoes[V.index]/N/nt)/alt.concessao; alt.to_csv(D8/"decomposicao_todas_acoes.csv"); print(alt.round(2).to_string()); la = np.log(alt); R["variancia_todas"] = {k: float(np.cov(la[k], V.l_g)[0, 1]/vt) for k in alt}; print(R["variancia_todas"])
# regressões
esp = [c for c in ("neurologista_sus","geneticista_sus","hematologista_sus","pneumologista_sus") if c in B]; zc = lambda s: (s-s.mean())/s.std(); B["cap_diag"] = zc(sum(zc(np.log1p(B[c])) for c in esp)) if esp else zc(B.hemoA_100k_h)
X = pd.DataFrame(dict(p60=B.p60, renda=np.log(B.renda), estudo=B.estudo, plano=B.plano, adv=np.log(B.adv), cap=B.cap_diag, hemo=B.f_diag)).apply(zc); BL = {"demografia": ["p60"], "renda e educação": ["renda","estudo"], "diagnóstico": ["cap","hemo"], "advogados": ["adv"], "plano privado": ["plano"]}
R["correlacao_x"] = X.corr().round(2).to_dict(); from statsmodels.stats.outliers_influence import variance_inflation_factor as vif; xx = sm.add_constant(X).values; R["vif"] = {c: float(vif(xx, i+1)) for i, c in enumerate(X.columns)}
def r2(y, cols): return 0. if not cols else sm.OLS(y, sm.add_constant(X.loc[y.index, cols])).fit().rsquared
def shap(y):
    b = list(BL); S = {k: 0. for k in b}; M = {}
    for m in range(len(b)+1):
        for c in itertools.combinations(b, m): M[c] = r2(y, sum((BL[k] for k in c), []))
    from math import factorial as F; n = len(b)
    for k in b:
        for c in M:
            if k not in c: S[k] += F(len(c))*F(n-len(c)-1)/F(n)*(M[tuple(sorted(c+(k,), key=b.index))]-M[c])
    return S, M[tuple(b)]
Y = {"ações por 100 mil hab.": np.log(B.acoes_100k), "ações na Justiça Estadual por 100 mil": np.log(B.acoes_tj/B["pop"]*1e5), "gasto judicial por hab. (estados que registram)": np.log(V.desp_jud_pc), "doenças raras tratadas": np.log(B.trat_raras[B.trat_raras > 0]), "concessão (sentença, antes)": B.conc_pre, "concessão (sentença, depois)": B.conc_pos}
R["reg"] = {}
for n, y in Y.items():
    y = y.dropna(); S, tot = shap(y); cols = sum(BL.values(), []); 
    def loo(c): 
        pr = [sm.OLS(y.drop(u), sm.add_constant(X.loc[y.index, c]).drop(u)).fit().predict(np.r_[1, X.loc[u, c]])[0] for u in y.index]; return 1-((y-pr)**2).sum()/((y-y.mean())**2).sum()
    m = sm.OLS(y, sm.add_constant(X.loc[y.index])).fit(); uni = {c: (float(np.corrcoef(X.loc[y.index, c], y)[0, 1])) for c in cols}; per = [r2(pd.Series(rng.permutation(y.values), y.index), cols) for _ in range(500)]
    R["reg"][n] = dict(n=len(y), r2=float(tot), r2_aj=float(m.rsquared_adj), r2_acaso_p95=float(np.percentile(per, 95)), loo=float(loo(cols)), loo_melhor=max(((round(float(loo([c])), 3), c) for c in cols)), blocos={k: float(v) for k, v in S.items()}, correl=uni, residuo={u: float(v) for u, v in m.resid.items() if u in ("RS","SC","MS","MG","SP")})
    print(f"\n{n}: R2 {tot:.2f} (acaso p95 {R['reg'][n]['r2_acaso_p95']:.2f}) LOO {R['reg'][n]['loo']:.2f} melhor {R['reg'][n]['loo_melhor']} | "+"; ".join(f"{k} {v:.2f}" for k, v in S.items())+" | corr "+" ".join(f"{k}:{v:.2f}" for k, v in uni.items()))
# contagem com offset
g = sm.GLM(B.acoes.round(), sm.add_constant(X[["p60","adv","cap"]]), family=sm.families.NegativeBinomial(alpha=.5), offset=np.log(B["pop"])).fit(); R["nb"] = {k: [float(np.exp(g.params[k])), *[float(z) for z in np.exp(g.conf_int().loc[k])]] for k in ("p60","adv","cap")}; print(R["nb"]); pr = g.predict()/B["pop"]*1e5; R["rs_sc_predito"] = {u: [float(B.acoes_100k[u]), float(pr[u])] for u in ("RS","SC","MS","MG")}; print(R["rs_sc_predito"])
# Moran
mu = pd.read_csv(D8/"municipios.csv"); cen = mu.groupby("uf")[["latitude","longitude"]].mean().loc[B.index]; W = 1/np.maximum(np.hypot(*(cen.values[:, None]-cen.values[None]).transpose(2, 0, 1)), .5); np.fill_diagonal(W, 0); W /= W.sum(1, keepdims=True)
def moran(y): z = y-y.mean(); return float((z@W@z)/(z@z))
for n, y in {"ações": np.log(B.acoes_100k).values, "resíduo do modelo": sm.OLS(np.log(B.acoes_100k), sm.add_constant(X)).fit().resid.values, "concessão": B.conc_pre.values}.items(): I = moran(y); pv = np.mean([moran(rng.permutation(y)) >= I for _ in range(1999)]); R.setdefault("moran", {})[n] = [I, float(pv)]
print(R["moran"])
# municípios: raras tratadas ~ distância, renda da UF fixada por efeito de estado
f = d[d.g.isin(["AME 5q","Fibrose cística","HPN","Fabry e Gaucher (E75.2)","MPS I","MPS II","MPS IV, VI e outras"])].drop_duplicates("pid"); c = f.groupby("mun").size(); mu["c6"] = mu.codigo_ibge.astype(str).str[:6]; mu["n"] = mu.c6.map(c).fillna(0); mu["ld"] = np.log1p(mu.dist_km)/np.log(2); mu["lp"] = np.log(mu["pop"]); mu = mu[mu.uf.isin(set(d.ufat))]
XM = pd.concat([mu[["ld","lp"]], pd.get_dummies(mu.uf, drop_first=True).astype(float)], axis=1); mm = sm.GLM(mu.n, sm.add_constant(XM), family=sm.families.NegativeBinomial(alpha=.5), offset=np.log(mu["pop"])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(mu.uf)[0]}); m0 = sm.GLM(mu.n, sm.add_constant(mu[["ld","lp"]]), family=sm.families.NegativeBinomial(alpha=.5), offset=np.log(mu["pop"])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(mu.uf)[0]}); R["mun"] = dict(n=len(mu), com_uf=[float(np.exp(mm.params["ld"])), *np.exp(mm.conf_int().loc["ld"]).tolist()], sem_uf=[float(np.exp(m0.params["ld"])), *np.exp(m0.conf_int().loc["ld"]).tolist()]); print(R["mun"])
B.to_csv(D8/"base_uf_modelo.csv"); json.dump(R, open(D8/"res_modelos.json","w"), ensure_ascii=False, indent=1, default=str)
