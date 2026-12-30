"""Preços internacionais por unidade comparável, com tipo de preço e data. Câmbio contemporâneo, PPC e renda."""
from c9 import *; from g9 import PR; import pandas as pd, numpy as np, zipfile, io, requests
P = BR/"precos"; L = []
def ad(med, un, pais, tipo, valor, moeda, data, fonte, imp="sem imposto"): L.append(dict(med=med, unidade=un, pais=pais, tipo=tipo, valor=float(valor), moeda=moeda, data=data, fonte=fonte, imposto=imp))
U = {"nusinersena":"frasco 12 mg","risdiplam":"frasco 60 mg","onasemnogeno":"tratamento","delandistrogeno":"tratamento","vosoritida":"frasco","lumasirana":"frasco 94,5 mg","patisirana":"frasco 10 mg","vutrisirana":"seringa 25 mg","eculizumabe":"frasco 300 mg","ravulizumabe":"frasco 300 mg","elexacaftor":"ano de tratamento, adulto","inebilizumabe":"frasco 100 mg","burosumabe":"frasco 20 mg","alfagalsidase":"frasco 3,5 mg","galsulfase":"frasco 5 mg","elosulfase":"frasco 5 mg","alfacerliponase":"kit 2 x 150 mg","pembrolizumabe":"frasco 100 mg","nivolumabe":"frasco 100 mg","durvalumabe":"frasco 500 mg","blinatumomabe":"frasco 38,5 mcg","olaparibe":"comprimido 150 mg","mepolizumabe":"dose 100 mg","tafamidis":"cápsula 61 mg","aflibercepte":"frasco 40 mg/mL"}
# EUA: limite Medicare = 106% do preço médio de venda (líquido de descontos do fabricante no mercado comercial)
z = zipfile.ZipFile(next((P/"eua").glob("*limit*"))); n = [x for x in z.namelist() if "Payment Limit" in x and x.endswith("csv")][0]; T = {}
for l in csv.reader(z.read(n).decode("latin1").splitlines()):
    if len(l) > 3 and re.fullmatch(r"[A-Z0-9]\d{4}", l[0] or ""):
        try: T[l[0]] = float(l[3])
        except ValueError: pass
for m, c, k in (("patisirana","J0222",100),("lumasirana","J0224",189),("vutrisirana","J0225",25),("burosumabe","J0584",20),("eculizumabe","J1299",150),("ravulizumabe","J1303",30),("elosulfase","J1322",5),("galsulfase","J1458",5),("inebilizumabe","J1823",100),("mepolizumabe","J2182",100),("blinatumomabe","J9039",35),("durvalumabe","J9173",50),("pembrolizumabe","J9271",100),("nivolumabe","J9299",100),("aflibercepte","J0178",2)): ad(m, U[m], "Estados Unidos", "líquido médio de venda (ASP)", T[c]/1.06*k, "USD", "2027-01", f"CMS, {c}, limite/1,06")
# Itália, classe H: preço ex-factory (lista, antes de descontos obrigatórios e confidenciais)
IT = {"nusinersena":(r"SPINRAZA",1),"risdiplam":(r"EVRYSDI",1),"onasemnogeno":(r"ZOLGENSMA",1),"vosoritida":(r"VOXZOGO\*10 flaconcini SC 0,56",10),"lumasirana":(r"OXLUMO",1),"patisirana":(r"ONPATTRO",1),"vutrisirana":(r"AMVUTTRA",1),"eculizumabe":(r"SOLIRIS",1),"ravulizumabe":(r"ULTOMIRIS.*3 ml",1),"inebilizumabe":(r"UPLIZNA\*3",3),"burosumabe":(r"CRYSVITA.*20 mg",1),"alfagalsidase":(r"REPLAGAL",1),"galsulfase":(r"NAGLAZYME",1),"elosulfase":(r"VIMIZIM",1),"alfacerliponase":(r"BRINEURA",1),"pembrolizumabe":(r"KEYTRUDA\*1 flaconcino infus",1),"nivolumabe":(r"OPDIVO.*10 ml 10 mg",1),"durvalumabe":(r"IMFINZI.*10 ml",1),"blinatumomabe":(r"BLINCYTO",1),"olaparibe":(r"LYNPARZA.*150",56),"tafamidis":(r"VYNDAQEL.*61 mg",30),"aflibercepte":(r"EYLEA\*1 flaconcino intravitreale 3,6",1)}
R = [l.split(";") for l in open(P/"italia/classe_H.csv", encoding="latin1")]; num = lambda s: float(s.replace(".","").replace(",",".")) if s.count(",") == 1 else float(s)
for m, (r, k) in IT.items():
    x = [i for i in R if len(i) > 5 and re.search(r, i[2])]; assert x, m; ad(m, U[m], "Itália", "lista ex-factory", num(x[0][4])/k, "EUR", "2026-07", "AIFA, classe H")
for i in (l.split(";") for l in open(P/"italia/classe_A.csv", encoding="latin1")):
    if len(i) > 4 and re.search(r"KAFTRIO\*56 cpr rivestite 100", i[2]): kaf = num(i[3])/28*365.25
    if len(i) > 4 and re.search(r"KALYDECO\*28 cpr rivestite 150", i[2]): kal = num(i[3])/28*365.25
    if len(i) > 4 and re.search(r"NUCALA\*1 siringa preriempita SC 100", i[2]): ad("mepolizumabe", U["mepolizumabe"], "Itália", "varejo ao público", num(i[3]), "EUR", "2026-07", "AIFA, classe A", "com imposto")
ad("elexacaftor", U["elexacaftor"], "Itália", "varejo ao público", kaf+kal, "EUR", "2026-07", "AIFA, classe A: Kaftrio + Kalydeco", "com imposto")
# Japão: tarifa NHI (regulada, de reembolso, com imposto de consumo embutido)
J = pd.concat([pd.read_excel(P/f"japao/nhi_{i}.xlsx") for i in (1, 2)]); nome = J.iloc[:, 7].astype(str)
JP = {"nusinersena":r"スピンラザ髄注１２","risdiplam":r"エブリスディドライ","patisirana":(r"オンパットロ",10/8.8),"vutrisirana":r"アムヴトラ","vosoritida":r"ボックスゾゴ.*０．５６","eculizumabe":r"ソリリス","ravulizumabe":r"ユルトミリスＨＩ点滴静注３００","inebilizumabe":r"ユプリズナ","burosumabe":r"クリースビータ皮下注２０ｍｇ$","alfagalsidase":r"リプレガル","galsulfase":r"ナグラザイム","elosulfase":r"ビミジム","alfacerliponase":(r"ブリニューラ",2),"pembrolizumabe":r"キイトルーダ点滴静注１００","nivolumabe":r"オプジーボ点滴静注１００","durvalumabe":r"イミフィンジ点滴静注５００","blinatumomabe":(r"ビーリンサイト",1),"olaparibe":r"リムパーザ錠１５０","mepolizumabe":r"ヌーカラ皮下注１００ｍｇペン","tafamidis":r"ビンマック","aflibercepte":r"アイリーア硝子体内注射液４０"}
for m, r in JP.items():
    r, k = r if isinstance(r, tuple) else (r, 1); x = J[nome.str.contains(r, regex=True)]
    if len(x): ad(m, U[m], "Japão", "regulado de reembolso (NHI)", float(x.iloc[0, 12])*k, "JPY", "2026-03", "MHLW, tarifa NHI", "com imposto")
    else: print("JP falta", m)
# França: preço público de medicamentos dispensados em farmácia (com imposto e margens)
fr = lambda s: float(s.replace(",", "", s.count(",") - 1).replace(",", "."))
F = pd.read_csv(P/"franca/CIS_CIP_bdpm.txt", sep="\t", header=None, encoding="utf-8", dtype=str).merge(pd.read_csv(P/"franca/CIS_bdpm.txt", sep="\t", header=None, encoding="latin1", dtype=str)[[0,1]].rename(columns={1:"nome"}), on=0)
for m, r, k in (("risdiplam","EVRYSDI 0,75",1),("vosoritida","VOXZOGO 0,56",10),("lumasirana","OXLUMO",1),("vutrisirana","AMVUTTRA",1),("burosumabe","CRYSVITA 20 mg, solution injectable$",1),("olaparibe","LYNPARZA 150",112),("tafamidis","VYNDAQEL 61",30),("aflibercepte","EYLEA 40 mg/mL, solution injectable en flacon",1),("mepolizumabe","NUCALA 100 mg, solution injectable en stylo",1)):
    x = F[F.nome.str.contains(r, na=False) & F[9].notna()]
    if len(x): ad(m, U[m], "França", "varejo ao público", fr(x.iloc[0][9])/k, "EUR", "2026-12", "BDPM", "com imposto")
    else: print("FR falta", m)
kf = [fr(F[F.nome.str.contains(r, na=False) & F[9].notna()].iloc[0][9]) for r in ("KAFTRIO 75 mg", "KALYDECO 150")]; ad("elexacaftor", U["elexacaftor"], "França", "varejo ao público", sum(kf)/28*365.25, "EUR", "2026-12", "BDPM: Kaftrio 56 + Kalydeco 28 comprimidos", "com imposto")
# Reino Unido: preço de lista citado pelo NICE (descontos confidenciais existem em quase todos)
for m, v, d, t in (("ravulizumabe",4533,"2021","TA698"),("burosumabe",5984,"2018","HST8, 2 x 10 mg"),("patisirana",7676.45,"2019","HST10"),("lumasirana",61068.98,"2023","HST25"),("nivolumabe",2633/2.4,"2020-03","TA655"),("durvalumabe",2466,"2022-04","TA798"),("mepolizumabe",840,"2020-11","TA671"),("tafamidis",10685/30,"2024-04","TA984"),("aflibercepte",816,"2012","TA294"),("nusinersena",75000,"2026","TA1162"),("risdiplam",7900,"2026-05","TA1162"),("olaparibe",2317.50/56,"2023-01","TA886"),("onasemnogeno",1795000,"2021","HST15")): ad(m, U[m], "Reino Unido", "lista", v, "GBP", d, "NICE "+t)
ad("vosoritida", U["vosoritida"], "Canadá", "proposto à avaliação", 950, "CAD", "2025", "CDA-AMC SR0873"); ad("elexacaftor", U["elexacaftor"], "Canadá", "lista", 306810, "CAD", "2025", "CDA-AMC SR0837; custo anual por paciente")
d = pd.DataFrame(L)
# Brasil
c = pd.read_parquet(D9/"compras_limpa.parquet", columns=["med","catmat","descricao","unidade","comprador","ano","data","preco","qtd","judicial","valor_real","n_unid"]); c = c[c.med.notna() & c.ano.ge(2024)]; s = c.descricao.map(sa)
fil = {"nivolumabe":~s.str.contains("relatlim") & c.preco.between(5500, 11000),"durvalumabe":c.preco > 8000,"aflibercepte":s.str.contains("40 mg/ml") & c.unidade.str.contains("FRASCO|SERINGA", na=False),"burosumabe":s.str.contains(": 20 mg"),"tafamidis":s.str.contains("61 mg"),"olaparibe":s.str.contains("150 mg"),"vosoritida":s.str.contains("0,56"),"ravulizumabe":c.preco < 30000,"elexacaftor":s.str.contains("100 ?mg|elexacaftor")}
B = []
for m, g in c.groupby("med"):
    if m in fil: g = g[fil[m].reindex(g.index)]
    for q, x in (("Ministério da Saúde", g[g.comprador.eq("Ministério da Saúde")]), ("demais compradores", g[~g.comprador.eq("Ministério da Saúde")])):
        if len(x) == 0: continue
        v = x.sort_values("data"); p = (v.preco*v.qtd).sum()/v.qtd.sum() if q[0] == "M" else v.preco.median(); u = v.ano.max(); B.append(dict(med=m, quem=q, n=len(v), preco=p, minimo=v.preco.min(), p25=v.preco.quantile(.25), p75=v.preco.quantile(.75), ultimo_ano=u, unidades=v.qtd.sum(), valor_mi=(v.preco*v.qtd).sum()/1e6))
b = pd.DataFrame(B); w = b.med.eq("elexacaftor"); b.loc[w, ["preco","minimo","p25","p75"]] *= 3*365.25; b.to_csv(D9/"precos_brasil.csv", index=False)
for r in b.itertuples(): ad(r.med, U.get(r.med, ""), "Brasil", "aquisição pública, "+r.quem, r.preco, "BRL", "2024-2026", f"compras registradas, n={r.n}", "conforme contrato")
cm = pd.read_parquet(D2/"cmed_precos.parquet"); cm = cm[cm.data_lista == cm.data_lista.max()]; k = cm.substancia.fillna("").map(sa) + " " + cm.apresentacao.map(sa)
CM = {"nusinersena":("nusinersen","",1),"risdiplam":("risdiplam","0,75",1),"onasemnogeno":("onasemnog","",1),"vosoritida":("vosoritida","0,56",1),"lumasirana":("lumasiran","",1),"patisirana":("patisiran","",1),"vutrisirana":("vutrisiran","",1),"eculizumabe":("^eculiz","",1),"ravulizumabe":("ravuliz","3 ml",1),"elexacaftor":("elexacaf","100 mg",1),"inebilizumabe":("inebiliz","",1),"burosumabe":("burosum","20 mg",1),"alfagalsidase":("^alfagalsid","",1),"galsulfase":("galsulf","",1),"elosulfase":("alfaelosulf","",1),"alfacerliponase":("cerlipon","",1),"pembrolizumabe":("pembroliz","x 4 ml|4 ml",1),"nivolumabe":("^nivolumabe ","10 ml",1),"durvalumabe":("durvalum","10 ml",1),"blinatumomabe":("blinatum","",1),"olaparibe":("olaparib","150 mg",1),"mepolizumabe":("mepoliz","100 mg",1),"tafamidis":("^tafamidis ","61 mg",1),"aflibercepte":("aflibercepte","40 mg",1),"atalureno":("atalur","250",1)}
for m, (r, f, _) in CM.items():
    x = cm[k.str.contains(r) & k.str.contains(f) & cm.pf0.notna()]; x = x[~x.laboratorio.str.contains("NATCO|BIONOVIS|AMGEN|CELLTRION|BIOCON", na=False) & ~x.produto.str.contains("IMREVITE|NIVDIREC", na=False) | (m in ("inebilizumabe","blinatumomabe"))]
    if not len(x): print("CMED sem preço", m); continue
    y = x.sort_values("pf0"); y = y.iloc[len(y)//2]; q = 1 if m in ("risdiplam","onasemnogeno","alfacerliponase") else y.n_unid if y.n_unid and y.n_unid == y.n_unid else 1; print(m, "|", y.produto, "|", str(y.apresentacao)[:70], "| pf0", y.pf0, "n", q, "pmvg0", y.pmvg0)
    ad(m, U.get(m, ""), "Brasil", "regulado: Preço Fábrica (sem ICMS)", y.pf0/q, "BRL", "2026-12", "CMED", "sem ICMS"); ad(m, U.get(m, ""), "Brasil", "regulado: teto de venda ao governo (PMVG, sem ICMS)", y.pmvg0/q if y.pmvg0 == y.pmvg0 else np.nan, "BRL", "2026-12", "CMED", "sem ICMS")
x = cm[cm.substancia.fillna("").str.contains("ELEXACAF") & cm.apresentacao.str.startswith("(100 +  50")].iloc[0]
for t, v in (("regulado: Preço Fábrica (sem ICMS)", x.pf0), ("regulado: teto de venda ao governo (PMVG, sem ICMS)", x.pmvg0)): ad("elexacaftor", U["elexacaftor"], "Brasil", t, v/28*365.25, "BRL", "2026-12", "CMED, caixa de 28 dias", "sem ICMS")
d = pd.DataFrame(L).dropna(subset=["valor"])
fx = {"BRL":1.0}
for mo in ("USD","EUR","GBP","JPY","CAD","CHF"):
    q = baixar("contexto", f"https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@i,dataFinalCotacao=@f)?@moeda='{mo}'&@i='10-01-2026'&@f='12-23-2026'&$format=json&$select=cotacaoVenda,tipoBoletim", f"ptax_{mo}.json"); v = [x["cotacaoVenda"] for x in json.load(open(q))["value"] if "Fechamento" in x["tipoBoletim"]]; fx[mo] = float(np.mean(v[-60:]))
json.dump(fx, open(D9/"cambio.json","w")); print(fx); d["brl"] = d.valor*d.moeda.map(fx)
d["comparavel_lista"] = d.tipo.str.contains("lista|Fábrica|NHI|varejo")
C3 = {"Brasil":"BRA","Estados Unidos":"USA","Itália":"ITA","Japão":"JPN","França":"FRA","Reino Unido":"GBR","Canadá":"CAN"}
def wb(i):
    j = json.load(open(BR/"contexto"/f"wb_{i}.json"))[1]; o = {}
    for x in j:
        if x["value"] is not None and (x["countryiso3code"] not in o or x["date"] > o[x["countryiso3code"]][0]): o[x["countryiso3code"]] = (x["date"], x["value"])
    return o
ppp, gdp, ghe = wb("PA.NUS.PPP"), wb("NY.GDP.PCAP.CD"), wb("SH.XPD.GHED.PC.CD"); iso = d.pais.map(C3)
d["brl_ppc"] = d.valor/iso.map(lambda x: ppp[x][1])*ppp["BRA"][1]; d["pct_pib_pc"] = d.brl/fx["USD"]/iso.map(lambda x: gdp[x][1]); d["x_gasto_publico_saude_pc"] = d.brl/fx["USD"]/iso.map(lambda x: ghe[x][1])
d.to_csv(D9/"precos_internacionais.csv", index=False); json.dump({k: {a: v[C3[a]] for a in C3} for k, v in dict(ppp=ppp, pib_pc_usd=gdp, gasto_publico_pc_usd=ghe).items()}, open(D9/"contexto_paises.json","w"), indent=1, ensure_ascii=False)
q = d.assign(col=d.pais.where(d.pais != "Brasil", "BR " + d.tipo.str.replace("aquisição pública, ","").str.replace("regulado: ","").str[:14])).pivot_table(index="med", columns="col", values="brl"); pd.set_option("display.width", 230, "display.max_columns", 20); print(q.round(0).to_string())
