"""Projeções 2027-2050 em R$ de 2026. Dois blocos que NÃO se somam: (A) 11 doenças raras da Fase VIII; (B) judicialização nacional da Fase VII, cenário intermediário. Estratégias entram como fatores de preço."""
from cb import *; import pandas as pd, numpy as np
from scipy.stats import spearmanr
rng = np.random.default_rng(90); N = 4000; A = np.arange(2027, 2051); T = np.arange(1, 25); q3 = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]; tr = lambda a, m, b: rng.triangular(a, m, b, N); R = {}; RT = (0, .03, .05, .07)
S8 = json.load(open(D8/"res_simulacao.json")); e = pd.read_csv(D8/"exposicao_doenca.csv").set_index("doenca"); pr = pd.read_csv(D8/"precos_doencas.csv").set_index("medicamento").razao; per = pd.read_csv(D8/"permanencia.csv").set_index("doenca"); E = json.load(open(DB/"res_estrategias.json")); st = pd.read_csv(DB/"estrategias.csv").set_index("estrategia"); ev = pd.read_csv(DB/"evento_entrada.csv")
D = list(e.index); C = e.custo_paciente_ano; S0 = e.tratados; w8 = .8
RZ = {"AME 5q": (pr["nusinersena"]+pr["risdiplam"])/2, "Fibrose cística": pr["elexacaftor"], "HPN": pr["eculizumabe"], "Fabry": pr["alfagalsidase"], "Gaucher": pr["taliglicerase"], "Pompe": pr["alfa-alglicosidase"], "MPS I": pr["laronidase"], "MPS II": pr["idursulfase"], "MPS IVA e VI": 1.0, "Amiloidose hereditária": pr["tafamidis 20 mg"], "Hipofosfatemia ligada ao X": 1.0}
# ano a partir do qual a concorrência é juridicamente plausível (patente localizada); None = sem patente localizada, entrada possível, data incerta
PT = {"AME 5q": 2035, "Fibrose cística": 2037, "HPN": 2026}
ta = E["trajetoria_ms"]["um fabricante"]["var_aa"]; nego = tr(ta[1], ta[2], ta[3]); red = tr(.10, .31, .50); at = tr(1, 3, 8); con = {"cobertura atual": 0., "convergência ao p75": 1.}
def caminho(cob, preco, entradas="alvo", saida=1.):
    X = np.zeros((N, 24))
    for k in D:
        a = S0[k]+cob*S8["convergencia"]["percentil 75"]["por_doenca"][k]; meta = S0[k]+(a-S0[k])*np.minimum(1, T/9); pf = np.ones((N, 24)); r = np.minimum(1, T/3)
        if "desc" in preco: pf = pf*RZ[k]
        if "nego" in preco: pf = pf*(1+nego[:, None])**np.minimum(T, 10)
        if "conc" in preco: ini = max(PT.get(k, 2027), 2027)+at; pf = pf*np.where(A[None, :] >= ini[:, None], 1-red[:, None]*np.minimum(1, np.maximum(A[None, :]-ini[:, None], 0)/3), 1)
        if "vol" in preco: pf = pf*(1+(np.exp(-.0386*np.log(np.maximum(meta/S0[k], 1)))-1))
        if entradas == "fluxo":
            h = float(per.saida_12m[k])*saida; en = float(per.saida_12m[k])*S0[k]; s = S0[k]; tr_ = []
            for i in range(24): s = s*(1-h)+en; tr_.append(s)
            meta = np.array(tr_)
        X += meta[None, :]*C[k]*pf/1e9
    return X
CA = {"Ministério, cobertura atual": caminho(0, []), "Descentralizado, cobertura atual": caminho(0, ["desc"]), "Renegociação": caminho(0, ["nego"]), "Concorrência": caminho(0, ["conc"]), "Renegociação + concorrência": caminho(0, ["nego","conc"]), "Expansão ao p75": caminho(1, []), "Expansão ao p75, preço descentralizado": caminho(1, ["desc"]), "Expansão ao p75 + volume": caminho(1, ["vol"]), "Expansão + renegociação + concorrência": caminho(1, ["nego","conc"]), "Permanência: saída 50% maior": caminho(0, [], "fluxo", 1.5), "Permanência: saída 50% menor": caminho(0, [], "fluxo", .5)}
ac = lambda X: {"acum": {str(y): q3(X[:, A <= y].sum(1)) for y in (2030, 2035, 2040, 2050)}, "vp": {f"{int(r*100)}%": q3((X/(1+r)**(T-.5)).sum(1)) for r in RT}}
R["A"] = {k: ac(X) for k, X in CA.items()}; O = [dict(bloco="A", cenario=k, ano=int(y), p5=q3(X[:, i])[0], p50=q3(X[:, i])[1], p95=q3(X[:, i])[2]) for k, X in CA.items() for i, y in enumerate(A)]
# teto de despesa: despesa anual da expansão limitada ao gasto de 2027
Xe = CA["Expansão ao p75"]; R["A"]["Expansão com teto no gasto atual"] = ac(np.minimum(Xe, Xe[:, :1]*0+S0.mul(C).sum()/1e9))
# (B) nacional judicial: trajetória da Fase VII (percentis comonótonos); estratégia age só na parte paga por estados e municípios (64%), a União já paga preço do Ministério
f7 = pd.read_csv(D7/"projecao_2050.csv"); f7 = f7[f7.cenario.eq("intermediário")].set_index("ano").loc[A]; u = rng.uniform(.0, 1, N); base = np.array([np.interp(u, [0, .05, .5, .95, 1], [r.p5*.95, r.p5, r.p50, r.p95, r.p95*1.05]) for r in f7.itertuples()]).T; dec = .64; ramp = np.minimum(1, T/3)
pj = lambda k: float(st.judicial_pct[k]); K2, KV, KM = "2b. Preço do Ministério, mesmo fabricante (precedente)", "3b. Compra nacional conjunta (volume)", "4. Centralização + volume (modelo)"; lo_ = lambda c: tr(.5*c, c, 1.0001*c+1e-9)
def ef(s, onde=dec): return base*(1-onde*s[:, None]*ramp[None, :])
co = float(st.judicial_pct["2. Preço do Ministério (aritmética)"]); cf_ = tr(.10, .31, .50); quota = tr(.10, .25, .40)      # SUP: parcela do gasto que ganha concorrente até 2035
sens = {"precedente": tr(.5*pj(K2), pj(K2), co), "volume": lo_(pj(KV)), "central": lo_(pj(KM)), "nego": nego, "queda_concorrencia": cf_, "parcela_com_concorrente": quota, "base": u}
conc = 1-(quota*cf_)[:, None]*np.clip((T-at[:, None])/3, 0, 1); ng = np.where(True, (1+nego[:, None]*.5)**np.minimum(T, 10), 1)      # metade do ritmo: só parte do gasto é de fabricante único
CB = {"Fase VII, intermediário": base, "Preço do Ministério, com precedente": ef(sens["precedente"]), "Compra conjunta (volume)": ef(sens["volume"]), "Centralização + volume (modelo)": ef(sens["central"]), "Renegociação contínua": base*ng, "Concorrência adicional": base*conc}
cons = ef(tr(.02, .5*pj(K2)+.01, pj(K2)+.01)); inter = ef(sens["volume"]+sens["precedente"]*.5)*conc; otim = ef(sens["central"])*conc*ng; CB |= {"Conjunto conservador": cons, "Conjunto intermediário": inter, "Conjunto otimista": otim}
R["B"] = {k: ac(X) for k, X in CB.items()}; O += [dict(bloco="B", cenario=k, ano=int(y), p5=q3(X[:, i])[0], p50=q3(X[:, i])[1], p95=q3(X[:, i])[2]) for k, X in CB.items() for i, y in enumerate(A)]; pd.DataFrame(O).round(4).to_csv(DB/"projecoes.csv", index=False)
R["economia_B_2050"] = {k: dict(bi=q3((base-X).sum(1)), pct=q3(1-X.sum(1)/base.sum(1)), vp={f"{int(r*100)}%": q3(((base-X)/(1+r)**(T-.5)).sum(1)) for r in RT}) for k, X in CB.items() if k != "Fase VII, intermediário"}; b0 = CA["Ministério, cobertura atual"]; R["diferenca_A_2050"] = {k: q3((X-b0).sum(1)) for k, X in CA.items()}
y = (base-otim).sum(1); R["sens_B"] = {k: round(float(spearmanr(v, y)[0]), 2) for k, v in {**sens, "atraso_entrada": at}.items()}
# decomposição com as fases anteriores (bloco A): 94,7 bi da Fase VIII
R["ponte_A"] = {"Fase VIII (cobertura atual)": S8["atuarial"]["cobertura atual"]["acum"]["2050"][1], "sem a concorrência suposta na Fase VIII": float(np.median(b0.sum(1))), "preço descentralizado": float(np.median(CA["Descentralizado, cobertura atual"].sum(1))), "expansão p75 a preço do Ministério": float(np.median(Xe.sum(1))), "expansão p75 na Fase VIII": S8["atuarial"]["convergência ao p75"]["acum"]["2050"][1]}
# orçamento constante
P75 = S8["convergencia"]["percentil 75"]["por_doenca"]; G = []
for nome, s in {"5%": .05, "10%": .10, "renegociação, 5 anos no ritmo observado": 1-(1+ta[2])**5, "concorrência (−31%)": .31, "sair do preço descentralizado": None}.items():
    for k in D: ss = 1-1/RZ[k] if s is None else s; n = S0[k]*ss/(1-ss); G.append(dict(reducao=nome, doenca=k, reducao_pct=ss, tratados=S0[k], tratamentos_adicionais=n, economia_mi=S0[k]*C[k]*ss/1e6, lacuna_p75=P75[k], cobre_p75=n >= P75[k]))
G = pd.DataFrame(G); G.to_csv(DB/"orcamento_constante.csv", index=False); H = G.groupby("reducao", sort=False).agg(adicionais=("tratamentos_adicionais","sum"), economia_mi=("economia_mi","sum"), doencas_cobertas=("cobre_p75","sum")); H["lacuna"] = sum(P75.values()); R["orcamento"] = H.reset_index().to_dict("records"); g0 = float((S0*C).sum()/1e9); x75 = S8["convergencia"]["percentil 75"]["bi"]; xr = S8["convergencia"]["referência epidemiológica"]["bi"][1]; R["reducao_que_paga_p75"] = x75/(g0+x75); R["reducao_que_paga_referencia"] = xr/(g0+xr); R["custo_expansao_ano_bi"] = {"p75, preço do Ministério": x75, "p75, preço descentralizado": sum(P75[k]*C[k]*RZ[k] for k in D)/1e9, "referência epidemiológica": xr, "gasto atual": g0}
json.dump(R, open(DB/"res_projecoes.json","w"), ensure_ascii=False, indent=1)
for b in "AB": print(b, {k: [round(z, 1) for z in v["acum"]["2050"]] for k, v in R[b].items()})
for k in ("economia_B_2050","diferenca_A_2050","sens_B","ponte_A","orcamento","reducao_que_paga_p75","reducao_que_paga_referencia","custo_expansao_ano_bi"): print(k, json.dumps(R[k], ensure_ascii=False)[:1700])
assert abs(R["B"]["Fase VII, intermediário"]["acum"]["2050"][1]/193.2-1) < .05
