"""Quanto o Ministério da Saúde pagou a cada grupo (CGU, recebimentos por favorecido). Valor PAGO; não separa por medicamento. Inclui vacinas, testes e insumos do mesmo fornecedor."""
from c9 import *; from g9 import grupo; import pandas as pd, numpy as np
NOT = r"FUNDO |MUNICIP|PREFEIT|SECRETARIA|^ESTADO|BANCO |CAIXA ECON|FOLHA|SEM INFORM|TESOURO|UNIVERSID|ASSOCIAC|HOSPITAL |SANTA CASA|DROGARI|FARMACIA POP|RENAULT|VOLKSWAGEN|MERCEDES"
def ler(f):
    d = pd.read_csv(f, dtype=str, usecols=["Código Favorecido","Nome Favorecido","Nome Unidade Gestora","Ano e mês do lançamento","Valor Recebido"]); d.columns = ["cod","nome","ug","mes","v"]; d["v"] = d.v.str.replace(".", "", regex=False).str.replace(",", ".").astype(float) if d.v.str.contains(r"\.\d{3},").any() else d.v.str.replace(",", ".").astype(float)
    d["ano"] = d.mes.str[-4:].astype(int); return d.groupby(["cod","nome","ug","ano"], as_index=False).v.sum()
F = sorted(f for f in (BR/"favorecidos_ms").glob("*.csv.gz") if f.name[:4] >= "2014")  # série completa desde jan/2014
with ThreadPoolExecutor(3) as x: d = pd.concat(x.map(ler, F))
d = d.groupby(["cod","nome","ug","ano"], as_index=False).v.sum(); n = d.nome.drop_duplicates(); G = {a: grupo(a) for a in n}; d["grupo"] = d.nome.map(lambda a: G[a][0]); d["natureza"] = d.nome.map(lambda a: G[a][1])
d.loc[d.nome.str.contains(NOT, na=False) & ~d.grupo.isin(["Butantan","Fiocruz","Funed","Tecpar","Hemobrás","Lafepe"]), "grupo"] = None
ip = pd.DataFrame(json.load(open(BR/"contexto/bcb_ipca.json"))); ip["a"] = ip.data.str[-4:].astype(int); ip["m"] = ip.data.str[3:5].astype(int); ip["i"] = (1+ip.valor.astype(float)/100).cumprod(); 
f2 = pd.read_csv(D2/"ipca_fator_2009.csv"); f2.columns = [c.lower() for c in f2.columns]; k = f2.columns; an = f2.assign(a=f2[k[0]].astype(str).str.extract(r"(\d{4})")[0].astype(int)).groupby("a")[k[1]].mean(); d["real"] = d.v*d.ano.map(an)
p = d[d.grupo.notna()]; meses = {}; [meses.setdefault(int(f.name[:4]), []).append(f.name[4:6]) for f in F]; p.groupby(["ano","grupo","natureza"], as_index=False)[["v","real"]].sum().to_csv(D9/"pagos_ms_grupo_ano.csv", index=False)
r = p.groupby(["grupo","natureza"]).real.sum().sort_values(ascending=False).reset_index(); r["parcela"] = r.real/r.real.sum(); r["acumulado"] = r.parcela.cumsum(); r.to_csv(D9/"pagos_ms_ranking.csv", index=False)
u = d[d.grupo.isna() & ~d.nome.str.contains(NOT, na=False)].groupby("nome").real.sum().nlargest(40)
R = dict(meses={str(a): len(b) for a, b in sorted(meses.items())}, total_real_bi=float(r.real.sum()/1e9), grupos=len(r), **{f"cr{i}": float(r.parcela.head(i).sum()) for i in (1,3,5,10,25,50)}, hhi=float((r.parcela**2).sum()*1e4), parcela_publicos=float(r[r.natureza == "P"].parcela.sum()), parcela_intermediarios=float(r[r.natureza == "D"].parcela.sum())); json.dump(R, open(D9/"res_pagos.json","w"), indent=1); print(R); pd.set_option("display.width", 200)
print(r.head(30).assign(real=lambda x: x.real/1e6).round(3).to_string()); print((u/1e6).round(0).to_dict()); print(an.tail(6))
m = pd.read_parquet(D9/"compras_limpa.parquet", columns=["ano","comprador","g_forn","valor_real"]); m = m[m.comprador.eq("Ministério da Saúde") & m.ano.between(2021, 2026)].groupby("g_forn").valor_real.sum()/1e6
z = pd.concat([m.rename("registrado_mi"), (p[p.ano.between(2021, 2026)].groupby("grupo").real.sum()/1e6).rename("pago_mi")], axis=1).dropna().sort_values("registrado_mi", ascending=False); z["pago_sobre_registrado"] = z.pago_mi/z.registrado_mi; z.rename_axis("grupo").to_csv(D9/"registrado_x_pago_ms.csv")
