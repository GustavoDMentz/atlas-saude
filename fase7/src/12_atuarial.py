"""Etapa 4: coortes. N(t)=N(t-1)+Entradas-Saídas, em reais constantes de 2026.
OBS = observado; EST = estimado; SUP = suposição explícita (não há dado público de permanência). (A) carteira federal por medicamento; (B) estoque nacional fechado; (C) nacional aberto até 2050."""
from c7 import *; import pandas as pd, numpy as np
rng = np.random.default_rng(20261224); N = 5000; U = lambda a, b, n=N: rng.uniform(a, b, n); q = lambda x: [round(float(v), 3) for v in np.percentile(x, [5, 50, 95])]
f = pd.read_csv(D2/"ipca_fator_2009.csv", parse_dates=["data"]); fa = f.groupby(f.data.dt.year).fator.mean(); R = {}; A = np.arange(2027, 2051); T = np.arange(1, 25)
it = pd.read_csv(D5/"contratos_judiciais_itens.csv"); it["v26"] = it.valor*it.ano.map(fa); it = it[it.ano.between(2024, 2026)]
it["farmaco"] = it.farmaco.replace({"composicao: associado ao lumacaftor":"lumacaftor + ivacaftor","composicao: sal bitartarato":"item com cadastro incompleto (sal bitartarato)"}); g = it.groupby("farmaco").agg(anual=("v26", lambda s: s.sum()/3/1e6), qtd_ano=("quantidadeItem", lambda s: s.sum()/3), n=("ano","size"), un=("descricaoIitem","first")).sort_values("anual", ascending=False)    # OBS média 2024-26
UNICA = "onasemnog|delandistrog|eladocag|dinutuxi|dinutux"; ONCO = "umabe$|inibe$|ciclibe|zomib|clax$|parvovec$"; NAOONCO = "ravulizum|eculizum|burosum|dupilum|ocrelizum|satralizum|inebiliz|omalizum|mepolizum|crovalim"
def cl(x):
    if re.search(UNICA, x): return "única ou curta"
    if re.search(NAOONCO, x): return "crônico"
    if re.search(ONCO, x): return "duração determinada"
    return "crônico"
g["classe"] = [cl(x) for x in g.index]
H = {"crônico": (.05, .18), "duração determinada": (.40, .80), "única ou curta": (1, 1)}                 # SUP saída anual: morte + interrupção + revogação + troca
pat = pd.read_csv(D3/"calendario_patentes.csv"); 
def venc(x):
    for r in pat.itertuples():
        if isinstance(r.regex, str) and re.search(r.regex, x): return pd.Timestamp(r.vencimento_chave).year if isinstance(r.vencimento_chave, str) else None
    return None
g["patente"] = [venc(x) for x in g.index]; L = []; RATES = (0, .03, .05, .07); PV = {r: 0 for r in RATES}
ucom = U(0, 1)     # incerteza sistemática: a mesma posição na faixa vale para todos os medicamentos
for x, r in g.iterrows():
    h = H[r.classe][0]+ucom*(H[r.classe][1]-H[r.classe][0]); 
    if r.classe == "única ou curta": S = np.zeros((N, 24))
    else: S = (1-h[:, None])**(T-.5)
    p = np.ones((N, 24))
    if r.patente == r.patente and r.patente: ent = max(r.patente, 2026)+U(1, 5); red = U(.2, .5); p = np.where(A[None, :] >= ent[:, None], 1-red[:, None], 1)    # EST redução observada na Fase III
    F = r.anual*S*p
    d = dict(medicamento=x, classe=r.classe, gasto_anual_mi=r.anual, compras=r.n, patente_br=r.patente); 
    for k in RATES: v = (F/(1+k)**(T-.5)).sum(1); PV[k] = PV[k]+v; d[f"vp_{int(k*100)}"], d[f"vp_{int(k*100)}_min"], d[f"vp_{int(k*100)}_max"] = np.median(v), *np.percentile(v, [5, 95])
    L.append(d)
m = pd.DataFrame(L); c = pd.read_csv(D5/"custos_tratamento.csv"); AL = {"vosoritida":"vosoritida","atalureno":"atalureno","alfagalsidase":"alfagalsidase","onasemnogene abeparvovec-xioi":"onasemnogeno","delandistrogeno moxeparvoveque":"delandistrogeno","nivolumabe":"nivolumabe","pembrolizumabe":"pembrolizumabe"}
def te(r):  # tratamentos-ano equivalentes: unidades compradas por ano / unidades por paciente-ano (faixa entre indicações)
    if r.medicamento not in AL: return pd.Series([None, None])
    z = c[c.medicamento.eq(AL[r.medicamento])]; v = [r.gasto_anual_mi*1e6/(w.custo_ano1 if w.dose_unica else w.custo_manutencao) for w in z.itertuples()]; return pd.Series([min(v), max(v)])
m[["tratamentos_eq_min","tratamentos_eq_max"]] = m.apply(te, axis=1); m.to_csv(D7/"passivo_medicamento.csv", index=False)
R["carteira_federal"] = dict(gasto_anual_mi=round(float(g.anual.sum()), 1), por_classe=g.groupby("classe").anual.sum().round(1).to_dict(), vp_bi={f"{int(k*100)}%": q(v/1e3) for k, v in PV.items()})
# identidade do estoque federal: ações atendidas (OBS) => entradas implícitas por taxa de saída
At = {2020:2521,2021:3661,2022:4511,2023:4900,2024:4887}; R["entradas_implicitas"] = {f"saida_{int(s*100)}%": {y: round(At[y]-At[y-1]*(1-s)) for y in range(2021, 2025)} for s in (.05, .15, .30, .50)}
# (B) e (C) nacional
fed, est, mun = 2.732452*fa[2024], None, None; m5 = json.loads((D5/"res_modelos.json").read_text())["m1b_2024_bi"]; est = rng.triangular(*m5["estados_medicamentos"], N)*fa[2024]; mun = rng.triangular(*m5["municipios"], N)*fa[2024]; base = (fed+est+mun)*U(.95, 1.08)          # EST; 2025 estável em valor nominal nos estados
rec = (fed*(1-g.anual[g.classe.eq("única ou curta")].sum()/g.anual.sum()) + (est+mun)*U(.70, .95))/(fed+est+mun)      # OBS federal; SUP demais
hz = U(.10, .30); R["base_2026_bi"] = q(base); R["recorrente"] = q(rec); comp = U(.05, .25)
fech = base[:, None]*rec[:, None]*(1-hz[:, None])**(T-.5)*(1-comp[:, None]*np.minimum(1, T/10)); R["fechado_vp_bi"] = {f"{int(k*100)}%": q((fech/(1+k)**(T-.5)).sum(1)) for k in RATES}; R["fechado_acum_bi"] = {str(y): q(fech[:, A <= y].sum(1)) for y in (2030, 2035, 2040, 2050)}
def ab(ent, cresc, novo):    # ent: múltiplo do fluxo que manteria o estoque; cresc: crescimento real do gasto por entrada
    e0 = base*(rec*hz + (1-rec)); s = base*rec; X = np.zeros((N, 24)); E = np.zeros((N, 24)); nov = np.zeros(N)
    for i, t in enumerate(T):
        en = e0*ent*(1+cresc)**t; un = en*(1-rec*hz/(rec*hz+1-rec)); nov = nov*.6+(rng.uniform(size=N) < novo)*rng.triangular(.1, .35, 1.2, N); s = s*(1-hz)+(en-un); E[:, i] = en; X[:, i] = (s+un)*(1-comp*min(1, t/10))+nov
    return X, E
CE = {"conservador": ab(U(.45, .75), U(-.02, .005), .08), "intermediário": ab(U(.75, 1.05), U(.0, .03), .20), "estresse": ab(U(1.0, 1.3), U(.03, .06), .40)}; O = []; R["aberto"] = {}
for k, (X, E) in CE.items():
    for i, y in enumerate(A): O.append(dict(cenario=k, ano=int(y), p5=np.percentile(X[:, i], 5), p50=np.median(X[:, i]), p95=np.percentile(X[:, i], 95), entradas=np.median(E[:, i]), estoque_atual=np.median(fech[:, i])))
    R["aberto"][k] = dict(acum={str(y): q(X[:, A <= y].sum(1)) for y in (2030, 2035, 2040, 2050)}, vp={f"{int(r*100)}%": q((X/(1+r)**(T-.5)).sum(1)) for r in RATES}, ano_2035=q(X[:, 8]), ano_2050=q(X[:, -1]))
pd.DataFrame(O).round(4).to_csv(D7/"projecao_2050.csv", index=False)
from scipy.stats import spearmanr
y = (fech/1.05**(T-.5)).sum(1); R["sens_fechado"] = {n: round(float(spearmanr(v, y)[0]), 2) for n, v in dict(saida_anual=hz, base=base, recorrente=rec, concorrencia=comp).items()}
det = lambda b, r, h, k=.05, cc=.15: float((b*r*(1-h)**(T-.5)*(1-cc*np.minimum(1, T/10))/(1+k)**(T-.5)).sum()); b0, r0 = float(np.median(base)), float(np.median(rec)); R["det_fechado"] = {"central": det(b0, r0, .2), "saida 10%": det(b0, r0, .1), "saida 30%": det(b0, r0, .3), "desconto 0%": det(b0, r0, .2, 0), "desconto 7%": det(b0, r0, .2, .07), "sem concorrência": det(b0, r0, .2, cc=0), "base -20%": det(.8*b0, r0, .2), "base +20%": det(1.2*b0, r0, .2)}
assert np.allclose(base*rec*(1-hz)+base*rec*hz, base*rec); assert R["fechado_vp_bi"]["0%"][1] > R["fechado_vp_bi"]["7%"][1]
json.dump(R, open(D7/"res_atuarial.json","w"), ensure_ascii=False, indent=1, default=float); print(json.dumps(R, ensure_ascii=False, default=float)); print(m.head(22)[["medicamento","classe","gasto_anual_mi","patente_br","vp_5","vp_5_min","vp_5_max","tratamentos_eq_min","tratamentos_eq_max"]].round(1).to_string())
