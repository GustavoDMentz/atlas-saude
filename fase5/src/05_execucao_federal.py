"""Execução do MS (Portal da Transparência 2024-2025): planos orçamentários judiciais e elemento 91. Empenhado, liquidado, pago e restos a pagar ficam separados."""
from c5 import *; import pandas as pd
V = {"Valor Empenhado (R$)": "empenhado", "Valor Liquidado (R$)": "liquidado", "Valor Pago (R$)": "pago", "Valor Restos a Pagar Pagos (R$)": "rap_pago"}; P = []
for f in sorted(list((B2/"transparencia_ms").glob("*.gz")) + list((BR/"transparencia_ms").glob("*.gz"))):
    d = pd.read_csv(f, dtype=str)
    m = d["Plano Orçamentário"].map(sa).str.contains("judicia") | d["Nome Elemento de Despesa"].map(sa).str.contains("sentencas judiciais|deposit|indeniza|ressarc") | d["Nome Ação"].map(sa).str.contains("judicia|sentenca|precator")
    P.append(d[m])
d = pd.concat(P)
for a, b in V.items(): d[b] = d[a].str.replace(".", "", regex=False).str.replace(",", ".", regex=False).astype(float)
d["ano"] = d["Ano e mês do lançamento"].str[:4]; d["po_judicial"] = d["Plano Orçamentário"].map(sa).str.contains("judicia")
g = d.groupby(["ano", "po_judicial", "Nome Unidade Gestora", "Código Ação", "Nome Ação", "Plano Orçamentário", "Nome Modalidade da Despesa" if "Nome Modalidade da Despesa" in d else "Modalidade da Despesa", "Nome Elemento de Despesa"])[list(V.values())].sum().reset_index(); g.to_csv(D5/"execucao_federal.csv", index=False)
j = g[g.po_judicial]; print(j.groupby("ano")[list(V.values())].sum().div(1e6).round(1)); print(j.groupby([c for c in j.columns if c in ("ano","Código Ação","Plano Orçamentário","Nome Elemento de Despesa","Modalidade da Despesa","Nome Modalidade da Despesa")])[list(V.values())].sum().div(1e6).round(1).query("empenhado>1 or rap_pago>1").to_string())
o = g[~g.po_judicial]; print(o.groupby(["ano","Código Ação","Plano Orçamentário","Nome Elemento de Despesa"])[list(V.values())].sum().div(1e6).round(1).query("empenhado>15 or rap_pago>15").to_string())
x = g[g.po_judicial & g["Código Ação"].astype(str).eq("4705")]; s = x.groupby(["ano","Nome Elemento de Despesa"])[list(V.values())].sum().div(1e9).reset_index(); s.to_csv(D5/"serie_plano_judicial.csv", index=False); M = d.groupby("ano")["Ano e mês do lançamento"].nunique(); json.dump({"meses_por_ano": M.to_dict()}, open(D5/"cobertura_transparencia.json","w")); print(M.to_dict())
z = g[~g.po_judicial & g["Nome Elemento de Despesa"].map(sa).str.contains("sentencas judiciais") & g["Código Ação"].astype(str).isin(["8585","4705"])].groupby(["ano","Código Ação","Nome Unidade Gestora"])[list(V.values())].sum().div(1e6).round(1); print(z.to_string())
