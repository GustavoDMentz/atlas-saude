"""Exposição fiscal por doença: custo por paciente (dose x peso real x preço público), convergência territorial, cobertura, equalização, atuarial até 2050, triagem de AME, QALY."""
from c8 import *; import pandas as pd, numpy as np, importlib, math; e6 = importlib.import_module("06_epidemio"); rng = np.random.default_rng(80); N = 4000; q3 = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]; R = {}
B = pd.read_csv(D8/"base_uf.csv", index_col=0); t = pd.read_csv(D8/"tratados_uf.csv", index_col=0); o = pd.read_csv(D8/"esperado_registrado.csv").set_index("doenca"); per = pd.read_csv(D8/"permanencia.csv").set_index("doenca"); d = e6.apac("2609"); d["fx"] = pd.cut(d.idade, [-1,2,5,10,15,20,200]).astype(str); d = d.reset_index(drop=True); d["pv"] = d.peso.where(d.peso.between(2, 180)); md = d.groupby(["g","fx"]).pv.transform("median"); d["w"] = d.pv.where((d.pv >= .4*md)&(d.pv <= 2*md)).fillna(md); ct = pd.read_csv(D5/"custos_tratamento.csv")
def fr(g, pr, mgkg, vial, preco, ano):    # frascos inteiros por dose, no peso de cada paciente
    x = d[d.g.eq(g)&d.proc.str.match(pr)].drop_duplicates("aut"); w = x.w.dropna().values; return float((np.ceil(w*mgkg/vial-1e-9)*preco*ano).mean())
PM = {"elexacaftor": (443.6, 1000.6), "nusinersena": (177635.2, 357294.2), "risdiplam": (22618.8, 47165.9), "eculizumabe": (16099.5, 18162.8), "galsulfase": (5831.6, 5831.6), "elosulfase": (6788.7, 6788.7), "alfagalsidase": (3316.2, 6658.9), "idursulfase": (6746.8, 7033.1), "laronidase": (1219.0, 1455.5), "taliglicerase": (935.6, 1064.7), "tafamidis 20 mg": (526.4, 720.2), "alfa-alglicosidase": (1336.3, 2061.5)}      # OBS, Fase II: maior compra recente do Ministério; mediana de todas as compras (elosulfase: só uma compra, pequena)
pd.DataFrame([(k, *v, v[1]/v[0]) for k, v in PM.items()], columns=["medicamento","preco_ministerio","mediana_todas","razao"]).to_csv(D8/"precos_doencas.csv", index=False); pm = lambda k: PM[k][0]
C = {}; c = lambda m, i=0: float(ct[ct.medicamento.str.contains(m)].iloc[i].custo_manutencao); nus = 3*pm("nusinersena")
x = d[d.g.eq("AME 5q")].drop_duplicates("aut"); s = x.proc.eq("0604790023").mean(); kg = x[x.proc.eq("0604790023")].w; dose = np.where(kg.fillna(20) >= 20, 5, kg.fillna(20)*.25); C["AME 5q"] = s*float((dose*365/60*pm("risdiplam")).mean())+(1-s)*nus      # frasco de 60 mg (80 mL a 0,75 mg/mL)
C["Fibrose cística"] = 1095*pm("elexacaftor"); C["HPN"] = 78.3*pm("eculizumabe"); C["Fabry"] = fr("Fabry e Gaucher (E75.2)","0604240120",.2,3.5,pm("alfagalsidase"),26); C["Gaucher"] = fr("Fabry e Gaucher (E75.2)","0604240031|0604240023|0604240058",30,200,pm("taliglicerase"),26)
C["Pompe"] = fr("Pompe e glicogenoses","0604240104",20,50,pm("alfa-alglicosidase"),26); C["MPS I"] = fr("MPS I","0604240066",.58,2.9,pm("laronidase"),52); C["MPS II"] = fr("MPS II","0604240074",.5,6,pm("idursulfase"),52); x46 = d[d.g.eq("MPS IV, VI e outras")]; r6 = (x46.proc.eq("0604240082")).mean(); C["MPS IVA e VI"] = r6*fr("MPS IV, VI e outras","0604240082",1,5,pm("galsulfase"),52)+(1-r6)*fr("MPS IV, VI e outras","0604240090",2,5,pm("elosulfase"),52)
C["Amiloidose hereditária"] = pm("tafamidis 20 mg")*365; C["Hipofosfatemia ligada ao X"] = float(ct[ct.medicamento.eq("burosumabe")].custo_manutencao.mean())
# tratados que geram esse custo (FC: só modulador) e elegíveis entre prevalentes (SUP)
trat = t.sum(); fcm = d[d.g.eq("Fibrose cística")&d.proc.str.match("0604860021|0604860030")]; tuf = t.copy(); fcm = fcm.assign(uf=fcm.mun.str[:2].map(e6.COD)); ok_ = ~fcm.ufat.isin(["SP","GO"]); tuf["Fibrose cística"] = fcm[ok_].groupby("uf").pid.nunique().add(fcm[~ok_].groupby("uf")["aut"].nunique()*fcm[ok_].pid.nunique()/fcm[ok_]["aut"].nunique(), fill_value=0).reindex(B.index).fillna(0); VV = pd.read_csv(D8/"volume_x_registro.csv").set_index("medicamento").pacientes_volume; ris_n = float(pd.read_csv(D8/"volume_x_registro.csv").set_index("medicamento").pacientes_registro["Risdiplam (AME)"]); alvo_v = {"AME 5q": VV["Nusinersena"]+ris_n, "Fibrose cística": VV["Modulador tríplice (FC)"]}
for k_, v_ in alvo_v.items(): tuf[k_] = tuf[k_]*v_/tuf[k_].sum()      # total nacional pelo volume comprado; distribuição entre estados pelo registro
trat = tuf.sum(); s = ris_n/alvo_v["AME 5q"]; C["AME 5q"] = s*float((dose*365/60*pm("risdiplam")).mean())+(1-s)*nus
EL = {"AME 5q":(.45,.75),"Fibrose cística":(.28,.50),"HPN":(.35,.60),"Fabry":(.40,.75),"Gaucher":(.60,.90),"Pompe":(.40,.80),"MPS I":(.60,.95),"MPS II":(.60,.95),"MPS IVA e VI":(.60,.95),"Amiloidose hereditária":(.25,.50),"Hipofosfatemia ligada ao X":(.35,.70)}      # SUP: fração dos prevalentes que atende a critérios de uso do medicamento caro
D = list(EL); L = []; tri = {}
for k in D:
    r = o.loc[k]; pv = rng.triangular(r.esperado_baixo, r.esperado, r.esperado_alto, N); el = pv*rng.uniform(*EL[k], N); tri[k] = el; T0 = trat[k]; gap = np.maximum(el-T0, 0); L.append(dict(doenca=k, custo_paciente_ano=C[k], tratados=T0, gasto_atual_mi=T0*C[k]/1e6, elegiveis_min=np.percentile(el,5), elegiveis=np.median(el), elegiveis_max=np.percentile(el,95), potencial_mi_min=np.percentile(el,5)*C[k]/1e6, potencial_mi=np.median(el)*C[k]/1e6, potencial_mi_max=np.percentile(el,95)*C[k]/1e6, adicional_mi_min=np.percentile(gap,5)*C[k]/1e6, adicional_mi=np.median(gap)*C[k]/1e6, adicional_mi_max=np.percentile(gap,95)*C[k]/1e6, cobertura=T0/np.median(el), prob_excede=float((el < T0).mean())))
e = pd.DataFrame(L).set_index("doenca"); e.to_csv(D8/"exposicao_doenca.csv"); print(e.round(2).to_string()); EX = sum(tri[k]*C[k] for k in D)/1e9; R["atual_bi"] = float(e.gasto_atual_mi.sum()/1e3); R["potencial_bi"] = q3(EX); R["cobertura_bi"] = {str(int(f*100)): q3(EX*f) for f in (.1,.25,.5,.75,.9,1)}
# convergência territorial com suavização empírica de Bayes (gama)
H = []; ad = {}
def eb(k):
    den = {"nasc": B.nasc}.get(o.base[k], B["pop"]); y = tuf[k]; m = y.sum()/den.sum(); r = y/den; s2 = max(((den*(r-m)**2).sum()/den.sum()-m/den.mean()), 1e-20); a = m*m/s2; b = m/s2; return (y+a)/(den+b), den
# o alvo não passa da taxa de elegíveis estimada
for nome, q in {"mediana": .5, "percentil 75": .75, "percentil 90": .9}.items():
    tot = 0; pc = 0; por = {}
    for k in D:
        sm, den = eb(k); alvo = min(sm.quantile(q), max(np.median(tri[k])/den.sum(), sm.median())); g = np.maximum(alvo*den-np.maximum(tuf[k], sm*den), 0); por[k] = float(g.sum()); tot += g*C[k]; pc += g
    ad[nome] = tot; R.setdefault("convergencia", {})[nome] = dict(pacientes=float(pc.sum()), bi=float(tot.sum()/1e9), por_doenca=por, regioes={r: float(v/1e6) for r, v in tot.groupby(B.regiao).sum().items()}); H += [dict(cenario=nome, uf=u, pacientes=pc[u], mi=tot[u]/1e6) for u in B.index]
R["convergencia"]["referência epidemiológica"] = dict(pacientes=q3(sum(np.maximum(tri[k]-trat[k], 0) for k in D)), bi=q3(sum(np.maximum(tri[k]-trat[k], 0)*C[k] for k in D)/1e9)); pd.DataFrame(H).to_csv(D8/"convergencia_uf.csv", index=False); print(json.dumps(R["convergencia"], ensure_ascii=False)[:1500])
# sensibilidade (uma por vez)
def tot(prev="esperado", el=.5, pr=1.): return sum(o.loc[k, prev]*(EL[k][0]+el*(EL[k][1]-EL[k][0]))*C[k]*pr for k in D)/1e9
R["sens"] = {"Prevalência: baixa a alta": [tot("esperado_baixo"), tot("esperado_alto")], "Elegibilidade: mínima a máxima": [tot(el=0), tot(el=1)], "Preço: −30% a +30%": [tot(pr=.7), tot(pr=1.3)], "Concorrência: −50% no preço": [tot(pr=.5), tot()]}; R["central_bi"] = tot()
# equalização do gasto judicial estadual (14 estados que registram)
f = pd.read_csv(D8/"decomposicao_uf.csv", index_col=0); bm = pd.read_csv(D8/"base_uf_modelo.csv", index_col=0).loc[f.index]; g0 = bm.desp_jud_pc*bm["pop"]; T = g0.sum()/1e9; Q = {"atual": T}
for n, cs in {"mesma propensão a ajuizar": ["propensao_ajuizar"], "mesma concessão": ["concessao"], "mesmo gasto por ação favorável": ["gasto_por_acao_favoravel"], "mesmo diagnóstico": ["diagnostico"], "tudo igual (mediana)": ["propensao_ajuizar","concessao","gasto_por_acao_favoravel","diagnostico"]}.items():
    m = 1.
    for c_ in cs: m = m*f[c_].median()/f[c_]
    Q[n] = float((g0*m).sum()/1e9)
R["equalizacao_bi"] = Q; R["rs_sc_em_todos_bi"] = {u: float(bm.desp_jud_pc[u]*bm["pop"].sum()/1e9) for u in ("RS","SC")}
# ajuste progressivo RS e SC: quanto da razão some a cada fator
R["rs_sc"] = {u: f.loc[u].to_dict() for u in ("RS","SC")}
# atuarial por doença
A = np.arange(2027, 2051); O = []; RT = (0, .03, .05, .07); R["atuarial"] = {}; CN = {}
for cen in ("cobertura atual", "convergência à mediana", "convergência ao p75", "convergência ao p90", "referência epidemiológica"):
    X = np.zeros((N, 24)); E0 = np.zeros((N, 24)); rng = np.random.default_rng(81); u_ = rng.uniform(0, 1, N)      # mesmos sorteios em todos os cenários
    for k in D:
        if k in per.index and per.estoque_set25[k] >= 20: hi_ = .34 if k == "Fibrose cística" else per.hi[k]; h = np.clip(per.lo[k]+u_*(hi_-per.lo[k]), .01, .6)*rng.uniform(.6, 1, N)      # parte da saída medida é interrupção temporária ou troca de canal
        else: h = rng.uniform(.05, .20, N)
        S = np.full(N, trat[k]); alvo = {"cobertura atual": S, "convergência à mediana": S+R["convergencia"]["mediana"]["por_doenca"][k], "convergência ao p75": S+R["convergencia"]["percentil 75"]["por_doenca"][k], "convergência ao p90": S+R["convergencia"]["percentil 90"]["por_doenca"][k], "referência epidemiológica": np.maximum(tri[k], S)}[cen]; cr = rng.uniform(.10, .40, N); ini = rng.integers(2, 9, N)
        s = S.copy()
        for i, y in enumerate(A): meta = S+(alvo-S)*min(1, (i+1)/9); ent = np.maximum(meta-s*(1-h), 0); s = s*(1-h)+ent; p = np.where(i >= ini, 1-cr, 1); X[:, i] += s*C[k]*p/1e9; E0[:, i] += ent
    CN[cen] = X; T_ = np.arange(1, 25); R["atuarial"][cen] = dict(acum={str(y): q3(X[:, A <= y].sum(1)) for y in (2030, 2035, 2040, 2050)}, vp={f"{int(r*100)}%": q3((X/(1+r)**(T_-.5)).sum(1)) for r in RT}, entradas_ano=float(np.median(E0[:, 12])))
    for i, y in enumerate(A): O.append(dict(cenario=cen, ano=int(y), **dict(zip(("p5","p50","p95"), q3(X[:, i]))), entradas=float(np.median(E0[:, i]))))
pd.DataFrame(O).to_csv(D8/"projecao_doencas.csv", index=False); R["adicional_2050_bi"] = {c_: q3((CN[c_]-CN["cobertura atual"]).sum(1)) for c_ in CN}
# triagem neonatal de AME: todos os nascidos
nb = B.nasc.sum(); inc = rng.triangular(1/13908, 1/12000, 1/8300, N); ex = rng.uniform(15, 60, N); cob = rng.uniform(.80, .95, N); cas = nb*inc*cob*.95; cust = nb*cob*ex/1e6; zol = float(ct[ct.medicamento.str.contains("onasemnog")].custo_ano1.iloc[0]); R["triagem_ame"] = dict(nascidos=float(nb), casos=q3(cas), custo_mi=q3(cust), custo_por_caso_mil=q3(cust*1e3/cas), dose_unica_mi=q3(cas*rng.uniform(.5, .7, N)*zol/1e6), continuo_mi=q3(cas*C["AME 5q"]/1e6), zolgensma=zol, nota="preço do exame SUPOSTO: R$ 15 a 60; sem valor publicado no SIGTAP")
IC = {"AME 5q": 1.52e6, "Fibrose cística": 6.3e5, "Fabry": 2.58e5, "Amiloidose hereditária": 1.526e6, "Hipofosfatemia ligada ao X": 2.1e6, "Pompe": 6.96e6, "MPS IVA e VI": 7.58e6}      # Fase VI, RCEI por QALY (R$)
R["qaly"] = {k: dict(rcei=v, adicional_mi=float(e.adicional_mi[k]), qaly_ano=float(e.adicional_mi[k]*1e6/v), bml120_mi=float(e.adicional_mi[k]*(120000/v-1)), preco_max_120=float(120000/v)) for k, v in IC.items()}
R["custos"] = C; json.dump(R, open(D8/"res_simulacao.json","w"), ensure_ascii=False, indent=1, default=float); print({k: R[k] for k in ("atual_bi","potencial_bi","sens","equalizacao_bi","rs_sc_em_todos_bi","adicional_2050_bi","triagem_ame")}); print({k: v["acum"]["2050"] for k, v in R["atuarial"].items()})
