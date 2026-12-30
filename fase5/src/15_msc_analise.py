"""Elemento 91 (sentenças judiciais) na função Saúde, por estado: contas 6221304 (empenhado liquidado pago). Piso contábil: não inclui compras em outros elementos; inclui sentenças que não são de medicamentos."""
from c5 import *; import pandas as pd
UF = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(), "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split())); L = []
for z in sorted((BR/"msc").glob("*.gz")):
    _, u, y = z.name.split(".")[0].split("_"); X = json.loads(gzip.open(z).read()); t = v = m = f3 = 0
    for x in X:
        if not str(x["conta_contabil"]).startswith("6221304"): continue
        n = str(x["natureza_despesa"]); s = x["valor"]*(1 if x["natureza_conta"]=="C" else -1); t += s
        if n[4:6]=="91": v += s; m += s if n[:2]=="33" else 0; f3 += s if n[:2]=="33" and str(x["subfuncao"])=="303" else 0
    L.append(dict(uf=UF[u], ano=int(y), saude_pago=t, sentencas_pago=v, sentencas_custeio=m, sentencas_303=f3, linhas=len(X)))
d = pd.DataFrame(L); d["entregou"] = d.linhas > 0; s = pd.read_csv(D5/"siconfi_estados.csv"); pop = s.drop_duplicates(["uf","ano"]).set_index(["uf","ano"])["pop"]; pg = s[s.conta.str.startswith("10 -") & s.coluna.eq("Despesas Pagas")].set_index(["uf","ano"]).valor; p3 = s[s.conta.str.startswith("10.303") & s.coluna.eq("Despesas Pagas")].groupby(["uf","ano"]).valor.sum()
d = d.join(pop.rename("pop"), on=["uf","ano"]).join(pg.rename("saude_dca"), on=["uf","ano"]).join(p3.rename("af303"), on=["uf","ano"]); d["confere_dca"] = d.saude_pago/d.saude_dca; d["pc"] = d.sentencas_custeio/d["pop"]; d["share_saude"] = d.sentencas_custeio/d.saude_pago; d.to_csv(D5/"sentencas_estados.csv", index=False)
print(d.groupby("ano").agg(ufs=("entregou","sum"), sentencas_bi=("sentencas_custeio", lambda x: round(x.sum()/1e9,3)), confere=("confere_dca","median")).to_string()); print(d[d.ano==2024].sort_values("sentencas_custeio", ascending=False)[["uf","sentencas_custeio","pc","share_saude","confere_dca"]].round(3).to_string())

g = d[d.entregou].groupby("ano")[["sentencas_custeio","sentencas_303"]].sum()/1e9; print(g.round(3))
