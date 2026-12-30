"""Recálculo ao preço observado. ΔC(P) = N + D*(P/P0): N = custo não farmacêutico + comparador; D = custo farmacêutico no modelo.
Fidelidade: A1 = dois preços e duas RCEIs do mesmo modelo (reta exata); A2 = componente farmacêutico impresso ou dose única; C = D não impresso: D entre 90% e 105% de ΔC (faixa observada nos modelos que o imprimem), só para fármaco caro x suporte.
Comparador e parâmetros clínicos ficam como no original. Tudo em R$ de nov/2026 (IPCA)."""
from c6 import *; import pandas as pd, numpy as np
r = pd.read_csv(D1/"relatorios_parametros.csv"); f = lambda p: next(i for i in r.id if i.startswith(p)); av = pd.read_csv(D6/"avaliacoes.csv").set_index("id"); LIM = [20e3,40e3,60e3,80e3,120e3,200e3,500e3,1e6]
G = lambda i: float(av.fator.get(i, 1.0)) if av.fator.get(i, 1.0) == av.fator.get(i, 1.0) else 1.0
# (id, rótulo, unidade, catmats, dq, método, dados, filtro de preço, conversão preço observado->unidade do modelo, fonte)
K = [("df7fd5","Olaparibe","câncer de ovário, manutenção","comprimido 150 mg",[458280],.51,"A1",(182.48,121481,157.66,104353.88),(0,1e9),1,"p.12, 24"),
("375182","Blinatumomabe","LLA pediátrica em recidiva","frasco 38,5 mcg",[441571],2.38,"A1",(8280.90,177000,7287.19,156022),(0,1e9),1,"p.48, 70 (modelo do NATS)"),
("589668","Mepolizumabe","asma eosinofílica, 6 a 17 anos","seringa 40 mg",[636844],.49,"A1",(2860.08,671899.62,776.60,216922.61),(0,1e9),1,"p.12, 41"),
("a7dfae","Finerenona","doença renal e diabetes tipo 2","comprimido",[608079],.343,"A1",(127.19/28,9586.90,117.97/28,7561.57),(0,30),1,"p.11"),
("99df1c","Edaravona","ELA","ampola 30 mg",[618502],.701,"A1",(223.19/2,58122,212.03/2,55624),(0,1e9),1,"p.25, 62; preço é de 2 ampolas"),
("49cce0","Nivolumabe","câncer de esôfago ou junção, adjuvante","mg",[436778],.95,"A1",(6436.60/100,287197,5045/100,225200),(0,5500),1/40,"p.12, 18, 28; frasco de 40 mg por faixa de preço"),
("a43ed3","Elexacaftor/tezacaftor/ivacaftor","fibrose cística, 6 anos ou mais","comprimido",[602611,601654],7.15,"A1",(36169.10/84,570944,33577.83/84,532423),(0,1e9),1,"p.90"),
("a15914","Lumasirana","hiperoxalúria primária tipo 1","frasco 0,5 mL",[483784],6.70,"A1",(364303.25,8205301,259570.54,5869306),(0,1e9),1,"p.11, 82"),
("a7462b","Delandistrogeno (Elevidys)","distrofia de Duchenne, 4 a 7 anos","tratamento",[624170],2.22,"A2",(11737756.36,11678132,11737756.36),(0,1e9),1,"p.22, 47; dose única"),
("c0b4be","Onasemnogeno (Zolgensma)","AME, 0 a 6 meses, x risdiplam","tratamento",[469504],10.38,"A2",(6203205.89,11488049.11,6203205.89),(0,1e9),1,"p.13, 26; dose única. ΔC supera o preço: o modelo inclui custos posteriores"),
("3d98d4","Alfagalsidase","doença de Fabry clássica","frasco 3,5 mg",[349794],24.40,"A2",(2987.00,4346010,4338246),(0,1e9),1,"p.18, 32"),
("065e1e","Inebilizumabe","neuromielite óptica","frasco 100 mg",[607992],5.13,"A2",(126146/3,2657652,2464776),(0,1e9),1,"p.13, 66; caixa com 3 frascos"),
("a79df9","Durvalumabe","câncer de pulmão estágio III","frasco 500 mg",[454939],1.583,"A2",(2136.56/120*500,217840,231011.31),(6000,1e9),1,"p.12, 62; preço de 120 mg convertido por mg"),
("a8cb9f","Vosoritida","acondroplasia, a partir de 6 meses","frasco",[485300,485301,485328],6.3,"C",(2484.71,1062627.18*6.3),(0,1e9),1,"p.39, 46"),
("dccb08","Tafamidis 61 mg","cardiomiopatia amiloide","cápsula 61 mg",[608053],2.43,"C",(218.59,296076.71),(0,1e9),1,"p.13, 71"),
("2eabec","Nusinersena","AME tipo 3 deambulante","frasco 12 mg",[439252],2.68,"C",(132800,7498247.45),(0,1e9),1,"p.11, 22, 52"),
("ff629a","Risdiplam","AME tipo 1 (modelo 2021), x suporte","frasco 60 mg",[478939],.63,"C",(25370,3205989.52),(0,1e9),1,"p.9, 41"),
("f5dd3a","Pembrolizumabe","câncer de pulmão, PD-L1 50% ou mais","frasco 100 mg",[440269],1.23,"C",(8021.43,247700),(0,1e9),1,"p.14, 89"),
("3af133","Brentuximabe vedotina","linfoma de Hodgkin","frasco 50 mg",[412830],1.39,"C",(11645.02,515537.89),(0,1e9),1,"p.21, 69"),
("be7b17","Patisirana","amiloidose hATTR","frasco 10 mg",[467058],10.24,"C",(23000,7419466),(0,1e9),1,"p.96, 97"),
("469398","Burosumabe","hipofosfatemia ligada ao X, adultos","mg",[458859],3.26,"C",(1255.38,6188871.22),(0,1e9),1/20,"p.20, 47"),
("c0be27","Riociguate","hipertensão pulmonar tromboembólica","comprimido",[437080,437081,437082,437079,436625],2.05,"C",(142.17,1178818.66),(0,1e9),1,"p.20, 36")]
if __name__ == "__main__":
    a = pd.read_parquet(D2/"aquisicoes.parquet", columns=["fonte","catmat","qtd","preco","preco_real","ano","tipo_compra","valor_suspeito","uasg","esfera","pf0_un","pmvg0_un","fator_ipca"]); a = a[(a.ano >= 2023) & (a.preco_real > 0)]; a = a[~a.valor_suspeito | a.uasg.eq("250005")]
    L, T = [], []
    for p, med, ind, un, cats, dq, met, dd, (lo, hi), cv, fonte in K:
        i = f(p); g = G(i); m = a[a.catmat.isin(cats) & a.preco.between(lo, hi)].copy(); m["u"] = m.preco_real*cv; ms = m.uasg.eq("250005"); jud = m.tipo_compra.eq("JUDICIAL"); q = m.u.quantile
        if met == "A1": p1, r1, p2, r2 = dd; b = (r1-r2)/(p1-p2); N = (r1-b*p1)*dq*g; D = b*p2*dq*g; P0 = p2*g; Dl = Dh = D; Nl = Nh = N; R0 = r2*g; dc0 = R0*dq
        elif met == "A2": P0, dc, D = dd[0]*g, dd[1]*g, dd[2]*g; N = dc-D; Dl = Dh = D; Nl = Nh = N; dc0 = dc; R0 = dc/dq
        else: P0, dc = dd[0]*g, dd[1]*g; D, Dl, Dh = dc, .90*dc, 1.05*dc; N, Nl, Nh = 0., .10*dc, -.05*dc; dc0 = dc; R0 = dc/dq
        R = lambda P: (N+D*P/P0)/dq; Rl = lambda P: min((Nl+Dl*P/P0)/dq, (Nh+Dh*P/P0)/dq); Rh = lambda P: max((Nl+Dl*P/P0)/dq, (Nh+Dh*P/P0)/dq)
        PR = {"proposto à CONITEC": (P0, 1), "administrativo (mediana)": (m.u[~jud & ~ms].median(), int((~jud & ~ms).sum())), "judicial (mediana)": (m.u[jud].median(), int(jud.sum())), "Ministério (mediana)": (m.u[ms].median(), int(ms.sum())), "estadual": (m.u[m.esfera.eq("ESTADUAL")].median(), int(m.esfera.eq("ESTADUAL").sum())), "municipal": (m.u[m.esfera.eq("MUNICIPAL")].median(), int(m.esfera.eq("MUNICIPAL").sum())), **{f"P{k}": (q(k/100), len(m)) for k in (10,25,50,75,90)}, "teto PF sem imposto": ((m.pf0_un*cv).median(), int(m.pf0_un.notna().sum())), "teto PMVG sem imposto": ((m.pmvg0_un*cv).median(), int(m.pmvg0_un.notna().sum()))}
        for k, (P, n) in PR.items():
            if P == P and n: L.append(dict(id=i, medicamento=med, indicacao=ind, unidade=un, fidelidade=met, preco_tipo=k, n_precos=n, preco=P, dq=dq, dc=N+D*P/P0, rcei=R(P), rcei_min=Rl(P), rcei_max=Rh(P), preco_sobre_modelo=P/P0))
        Po = m.u.median(); e = dict(id=i, medicamento=med, indicacao=ind, unidade=un, fidelidade=met, dq=dq, dc_original=dc0, rcei_original=R0, custo_nao_farmaceutico=N, preco_modelo=P0, preco_observado=Po, n_precos=len(m), fonte=fonte)
        for l in LIM: pm = P0*(l*dq-N)/D; e[f"preco_max_{int(l/1e3)}k"] = pm if pm >= 0 else np.nan; e[f"desconto_{int(l/1e3)}k"] = 1-pm/Po if pm >= 0 else np.nan; e[f"bmli_{int(l/1e3)}k"] = l*dq-(N+D*Po/P0)
        for s in (.8, 1.2): e[f"rcei_dq_{int(s*100)}"] = R(Po)/s
        T.append(e)
    L, T = pd.DataFrame(L), pd.DataFrame(T); L.to_csv(D6/"rcei_recalculadas.csv", index=False); T.to_csv(D6/"limiares_precos.csv", index=False)
    pv = L.pivot_table(index=["medicamento","fidelidade"], columns="preco_tipo", values="rcei")[["proposto à CONITEC","administrativo (mediana)","judicial (mediana)","Ministério (mediana)","P10","P90"]]/1e3; print(pv.round(0).sort_values("proposto à CONITEC").to_string())
    print(T[["medicamento","preco_modelo","preco_observado","n_precos","custo_nao_farmaceutico","preco_max_120k","desconto_40k","desconto_120k"]].round(2).to_string())
