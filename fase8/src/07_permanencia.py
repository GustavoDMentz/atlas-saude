"""Permanência MEDIDA: pacientes presentes em set/2025 e ausentes em ago e set/2026 (saída em 12 meses), e entradas (presentes em 2026, ausentes em set/2025). Só o componente especializado; GO e SP excluídos (identificador inválido)."""
from c8 import *; import pandas as pd, numpy as np, importlib; e6 = importlib.import_module("06_epidemio"); COD, PR = e6.COD, e6.PR
P = BR.parent/"proc"; ok = lambda m: {f.stem[2:4] for f in (P/"apac").glob(f"*{m}.parquet")}; U = sorted((ok("2509")&ok("2608")&ok("2609"))-{"GO","SP"})
def ap(m): return pd.concat([pd.read_parquet(P/f"apac/AM{u}{m}.parquet", columns=["g","pid","proc","mun","idade","obito"]) for u in U])
a, b1, b2 = ap("2509"), ap("2608"), ap("2609"); L = []; b = pd.concat([b1, b2]); rng = np.random.default_rng(1)
K = {k: v for k, v in PR.items()}; K.update({"Hipertensão pulmonar":("Hipertensão pulmonar",None),"Artrite reumatoide":("Artrite reumatoide",None),"Asma":("Asma",None),"Doença de Crohn e retocolite":("Doença de Crohn e retocolite",None),"Psoríase":("Psoríase",None),"Dermatite atópica":("Dermatite atópica",None),"ELA":("ELA",None),"Risdiplam (AME)":("AME 5q","0604790023"),"Nusinersena (AME)":("AME 5q","0604790015"),"Modulador tríplice (FC)":("Fibrose cística","0604860021|0604860030"),"Eculizumabe (HPN)":("HPN","0604320213")})
for k, (g, pr) in K.items():
    f = lambda d: set(d.pid[d.g.eq(g)&(d.proc.str.match(pr) if pr else True)]); A, B, C2 = f(a), f(b), f(b2)
    if len(A) < 20: continue
    s = len(A-B); n = len(A); z = 1.96; p = s/n; c = (p+z*z/2/n)/(1+z*z/n); h = z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); ob = a[a.g.eq(g)&a.obito.eq("1")].pid.nunique(); L.append(dict(doenca=k, estoque_set25=n, estoque_set26=len(C2), saida_12m=p, lo=c-h, hi=c+h, entradas_12m=len(B-A), entradas_taxa=len(B-A)/n, var_estoque=len(C2)/n-1))
d = pd.DataFrame(L); d["ufs"] = len(U); d.to_csv(D8/"permanencia.csv", index=False); print(len(U), "UFs"); print(d.round(3).to_string())
