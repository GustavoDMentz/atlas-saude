"""Base farmacoeconômica: uma linha por medicamento x indicação x cenário. Doses codificadas à mão a partir dos trechos lidos (relatório CONITEC, página). 
fonte 'BULA*' = posologia de bula NÃO conferida em documento coletado nesta fase; usar com cautela. Custo = só medicamento, frascos inteiros (com sobra)."""
from c5 import *; import pandas as pd, numpy as np
a = pd.read_parquet(D2/"aquisicoes.parquet", columns=["catmat","qtd","preco","ano","tipo_compra","valor_suspeito","uasg","teto_un","descricao"]); a = a[(a.ano >= 2024) & (~a.valor_suspeito | a.uasg.eq("250005")) & (a.preco > 0)]
def P(c, lo=0, hi=1e12):
    s = a[a.catmat.eq(c) & a.preco.between(lo, hi)].preco; return s.quantile(.25), s.median(), s.quantile(.75), len(s)
L = []
def add(med, ind, cat, un, ano1, manut, fonte, prem, dur="crônico", lo=0, hi=1e12, unico=False):
    """un = conteúdo por unidade; ano1/manut = unidades no 1º ano e nos seguintes"""
    q1, m, q3, n = P(cat, lo, hi); L.append(dict(medicamento=med, indicacao=ind, catmat=cat, unidade=un, unidades_ano1=round(ano1,1), unidades_manutencao=round(manut,1), preco_q1=q1, preco_mediano=m, preco_q3=q3, n_precos=n, custo_ano1=ano1*m, custo_ano1_q1=ano1*q1, custo_ano1_q3=ano1*q3, custo_manutencao=manut*m, dose_unica=unico, duracao=dur, premissas=prem, fonte=fonte, conferida=not fonte.startswith("BULA")))
c = np.ceil; S = 365.25/7
add("eculizumabe","HPN, adulto",368694,"frasco 300 mg",4*2+3*24,3*S/2,"CONITEC c55275c30e p.19","600 mg/sem x4; 900 mg a cada 2 sem (a dose de ataque de 600 mg vem da bula; ver nota)")
add("eculizumabe","SHUa, adulto",368694,"frasco 300 mg",3*4+4*24,4*S/2,"CONITEC 85f1fc491e p.21","900 mg/sem x4; 1.200 mg a cada 2 sem")
add("vosoritida","Acondroplasia",485300,"frasco 0,56 mg",365,365,"CONITEC a8cb9f69ce p.19","15 mcg/kg/dia; 1 frasco/dia (faixas de peso atendidas por um frasco); até fechar epífises","até o fim do crescimento")
for kg in (20, 60): add("alfagalsidase",f"Doença de Fabry, {kg} kg",349794,"frasco 3,5 mg",c(.2*kg/3.5)*26,c(.2*kg/3.5)*26,"CONITEC 086fe7ab29 p.16","0,2 mg/kg a cada 2 sem")
add("nusinersena","AME 5q",439252,"frasco 12 mg",6,3,"CONITEC 26eacd1dca p.19","ataque 4 doses; manutenção a cada 4 meses")
add("risdiplam","AME 5q, 20 kg ou mais",478939,"frasco 60 mg",365*5/60,365*5/60,"BULA*","5 mg/dia")
add("onasemnogeno","AME tipo 1",0,"dose única",1,0,"BULA*","dose única por peso","dose única",unico=True)
add("delandistrogeno","Distrofia de Duchenne",624170,"tratamento",1,0,"CONITEC a7462bee66 p.19","1,33e14 gv/kg, dose única; preço por tratamento","dose única",unico=True)
for kg in (20, 40): add("atalureno",f"Duchenne com mutação nonsense, {kg} kg",433073,"sachê 250 mg",c(40*kg/250)*365,c(40*kg/250)*365,"BULA*","40 mg/kg/dia em 3 tomadas; só sachês de 250 mg, arredondado para cima")
add("elexacaftor/tezacaftor/ivacaftor","Fibrose cística, 12 anos ou mais",602611,"comprimido",3*365,3*365,"CONITEC a43ed36d1e p.19","3 comprimidos/dia")
add("burosumabe","Hipofosfatemia ligada ao X, criança 20 kg",458859,"frasco 20 mg",26,26,"CONITEC 469398418c p.22","0,8 mg/kg a cada 2 sem, arredondado para 20 mg")
add("burosumabe","Hipofosfatemia ligada ao X, adulto 60 kg",458859,"frasco 20 mg",3*13,3*13,"CONITEC 469398418c p.39","1 mg/kg a cada 4 sem")
add("nintedanibe","Fibrose pulmonar idiopática",436345,"cápsula 150 mg",730,730,"CONITEC cb6da38130 p.15","150 mg 2x/dia")
add("pirfenidona","Fibrose pulmonar idiopática",434252,"cápsula 267 mg",7*3+7*6+351*9,365*9,"CONITEC 968ef3fe55 p.17","titulação; 2.403 mg/dia")
add("dupilumabe","Dermatite atópica, adulto",455337,"seringa 300 mg",2+25,26,"CONITEC 203a5cd025 p.32","600 mg; 300 mg a cada 2 sem")
add("dupilumabe","Asma, 200 mg",466650,"seringa 200 mg",2+25,26,"CONITEC 63c4e32ba7 p.43","400 mg; 200 mg a cada 2 sem")
for d, r in ((1, "150 mg a cada 4 sem"), (4, "300 mg a cada 2 sem")): add("omalizumabe",f"Asma alérgica grave, {r}",452740,"frasco 150 mg",13*d,13*d,"CONITEC d04593f7f7 p.28","dose por IgE e peso; 75 a 600 mg (extremos ilustrativos)")
add("ocrelizumabe","Esclerose múltipla",450888,"frasco 300 mg",4,4,"CONITEC 10245e9f46 p.16","300 mg x2; depois 600 mg a cada 6 meses (intervalo: bula)")
add("ranibizumabe","DMRI/EMD, 1 olho, mensal",358123,"frasco",12,12,"CONITEC 292263ae7a p.8","0,5 mg mensal; uso real costuma ser menor")
add("aflibercepte","EMD, 1 olho",435951,"frasco",5+4,6,"CONITEC 5007018f25 p.18","2 mg mensal x5; a cada 2 meses")
add("ustequinumabe","Psoríase, até 100 kg",400563,"seringa",5,S/12,"CONITEC 4afb33aa97 p.17","45 mg sem 0, 4 e a cada 12; ATENÇÃO: CATMAT não separa seringa de 45 e 90 mg")
add("pembrolizumabe","Tumores sólidos, 200 mg a cada 3 sem",440269,"frasco 100 mg",2*c(365/21),2*c(365/21),"CONITEC 7c1d496e70 p.17","até progressão, no máximo 24 meses","até 24 meses")
add("nivolumabe","Tumores sólidos, 240 mg a cada 2 sem",436778,"frasco 40 mg",6*26,6*26,"CONITEC ae9b7b83b2 p.18","CATMAT não separa 40 e 100 mg; usados preços abaixo de R$ 5.500 (compatíveis com 40 mg)","até progressão",hi=5500)
add("teriparatida","Osteoporose grave",331223,"caneta 28 dias",13,13,"CONITEC 371c2601d8 p.22","20 mcg/dia; 1 caneta a cada 28 dias","máximo 2 anos")
add("denosumabe","Osteoporose",421223,"seringa 60 mg",2,2,"BULA*","60 mg a cada 6 meses")
add("riociguate","Hipertensão pulmonar",437080,"comprimido",3*365,3*365,"CONITEC c0be2746f4 p.18","3 comprimidos/dia; preço quase igual entre concentrações")
add("belimumabe","Lúpus, 60 kg",427613,"frasco 120 mg",5*15,5*13,"CONITEC eb2a709f7e p.23","10 mg/kg dias 0, 14, 28 e a cada 4 sem")
add("lenalidomida","Mieloma, manutenção",365048,"cápsula 10 mg",365,365,"CONITEC b27ba90532 p.17","10 mg/dia contínuo","até progressão")
add("abiraterona","Câncer de próstata",412776,"comprimido 250 mg",4*365,4*365,"CONITEC 5ec86e7c88 p.12","1.000 mg/dia","até progressão")
add("rituximabe","GPA/PAM, indução, 1,8 m²",268520,"frasco 500 mg",4*2,0,"CONITEC 43edc3ccdf p.17","375 mg/m²/sem x4; preço mistura frascos de 100 e 500 mg: usados acima de R$ 500","ciclo único",lo=500)
add("rivaroxabana","Fibrilação atrial",412091,"comprimido 20 mg",365,365,"BULA*","20 mg/dia")
for d in (10, 20): add("canabidiol",f"Epilepsia refratária, 20 kg, {d} mg/kg/dia",620704,"frasco 30 mL a 200 mg/mL",d*20*365/6000,d*20*365/6000,"CONITEC 337ba2aca8 p.11" if d==20 else "BULA*","volume do frasco suposto em 30 mL (não consta do CATMAT)")
add("semaglutida","Diabetes, 1 mg/semana",462141,"caneta mensal",13,13,"BULA*","1 caneta a cada 4 sem")
d = pd.DataFrame(L); o = d.medicamento.eq("onasemnogeno"); d.loc[o, ["preco_q1","preco_mediano","preco_q3","custo_ano1","custo_ano1_q1","custo_ano1_q3"]] = 5647616.65; d.loc[o, "custo_manutencao"] = 0; d.loc[o, "premissas"] += "; preço de 35 doses do MS em 2022-2023 (CMED/AIR, tabela 9)"; d.loc[o,"n_precos"] = 8
d.to_csv(D5/"custos_tratamento.csv", index=False); x = d[["medicamento","indicacao","unidades_ano1","preco_mediano","n_precos","custo_ano1","custo_manutencao","conferida"]].copy(); print(x.round(0).to_string(index=False))
