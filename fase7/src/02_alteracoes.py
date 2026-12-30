"""Atos que alteraram os planos judiciais do MS e as contrapartidas no MESMO ato. Saídas: atos_judiciais.csv, atos_contrapartidas.csv, serie_planos.csv"""
from c7 import *; import pandas as pd
P = []
for f in sorted((BR/"siop_sparql").glob("fns_*.csv")):
    d = pd.read_csv(f, dtype={"uo":str,"ac":str,"poc":str,"gnd":str,"fonte":str}); d["ano"] = int(f.stem[4:]); P.append(d)
s = pd.concat(P); s["jud"] = s.pol.map(sa).str.contains("judicia") | s.acl.map(sa).str.contains("judicia"); s.to_parquet(D7/"execucao_fns.parquet")
V = ["ploa","dini","datual","emp","liq","pago"]
j = s[s.jud].groupby(["ano","ac","poc","pol"])[V].sum().div(1e6).round(1); print(j.to_string())
s[s.ac.eq("4705")].groupby(["ano","poc","pol"])[V].sum().reset_index().to_csv(D7/"serie_planos.csv", index=False)
A = []
for y in range(2023, 2027):
    d = pd.read_csv(BR/f"alteracoes/alteracoes_{y}.csv", sep=";", dtype=str, encoding="utf-8-sig")
    for c in ("val_acrescimo","val_reducao"): d[c] = d[c].str.replace(".","",regex=False).str.replace(",",".").astype(float)
    A.append(d)
a = pd.concat(A); a["liq"] = a.val_acrescimo.fillna(0) - a.val_reducao.fillna(0); a["jud"] = a.plano_orcamentario.map(sa).str.contains("judicia") & a.orgao.str.startswith("36")
a["ms"] = a.orgao.str.startswith("36"); k = ["ano","tipo_instrumento_legal","numero_documento","data_publicacao_instrumento_legal"]
for c in k: a[c] = a[c].fillna("-")
a.to_parquet(D7/"alteracoes.parquet")
print(a[a.ms].groupby(["ano","classificacao_alteracao"])[["val_acrescimo","val_reducao"]].sum().div(1e6).round(0).to_string())
t = a[a.jud].groupby(k+["classificacao_alteracao","tipo_credito","acao","plano_orcamentario","fonte"])[["val_acrescimo","val_reducao"]].sum().reset_index(); t.to_csv(D7/"atos_judiciais.csv", index=False)
print(t.assign(acao=t.acao.str[:4], plano_orcamentario=t.plano_orcamentario.str[:22], fonte=t.fonte.str[:30], tipo_credito=t.tipo_credito.str[:40]).to_string())
