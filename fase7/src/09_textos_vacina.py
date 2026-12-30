"""Comentários dos gestores sobre a ação 20YE (vacinas) e 20AE, 2022-25."""
from c7 import *; import pandas as pd; T=[]
for f in sorted((BR/"metas/x").glob("*202[2-5]*.csv")):
    if "Fisico" in f.name or "Regional" in f.name: continue
    y=int(re.search(r"20\d\d",f.name)[0])
    for d in pd.read_csv(f,sep=";",dtype=str,encoding="latin1",chunksize=60000,on_bad_lines="skip"):
        d=d[d.orgao.eq("36000")&d.acao.isin(["20YE","20AE"])]
        for c in [c for c in d.columns if re.search("texto|coment",c)]:
            for r in d[d[c].fillna("").str.len()>40].itertuples(): T.append((y,r.acao,getattr(r,"codigo_po",""),str(getattr(r,"desc_pergunta",""))[:90],getattr(r,c)))
t=pd.DataFrame(T,columns=["ano","acao","po","pergunta","texto"]).drop_duplicates(["ano","acao","texto"]); t.to_csv(D7/"textos_vacina_basica.csv",index=False)
for r in t.sort_values(["ano","acao"]).itertuples(): print(f"[{r.ano} {r.acao}/{r.po}] {r.pergunta} >> {r.texto[:650]}\n")
