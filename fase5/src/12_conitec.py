"""Situação na CONITEC na data do contrato judicial do MS (2023-2026). Regra da Fase II: por princípio ativo (PDM), não por indicação."""
from c5 import *; import pandas as pd
cat = pd.read_csv(D2/"catmat_6505.csv.gz", usecols=["codigoItem","codigoPdm","nomePdm"]).drop_duplicates("codigoItem").set_index("codigoItem")
r = pd.read_csv(D1/"recomendacoes.csv", parse_dates=["data_publicacao"]); v = pd.read_csv(D2/"vinculo_conitec_pdm.csv"); v = v[v.alvo].merge(r[["linha_planilha","data_publicacao","decisao_positiva","acao"]], on="linha_planilha"); v = v[v.acao.isin(["incorporar","ampliar"])]
H = {p: g.sort_values("data_publicacao")[["data_publicacao","decisao_positiva"]].values.tolist() for p, g in v.groupby("codigoPdm")}
def situ(p, t):
    h = H.get(p)
    if not h: return "nunca avaliado (até out/2026)"
    a = [x for x in h if x[0] <= t]
    return "antes da 1ª decisão" if not a else "com decisão favorável" if any(x[1] for x in a) else "só decisões desfavoráveis"
j = pd.read_csv(D5/"contratos_judiciais_itens.csv", parse_dates=["dataVigenciaInicial"]); j["pdm"] = j.codigoItem.map(cat.codigoPdm); j["nome"] = j.codigoItem.map(cat.nomePdm).fillna(j.farmaco); j["sit"] = [situ(p, t) if p == p else "sem código" for p, t in zip(j.pdm, j.dataVigenciaInicial)]
t = j.pivot_table(index="sit", columns="ano", values="valor", aggfunc="sum").fillna(0)/1e6; t["total"] = t.sum(axis=1); t["share"] = t.total/t.total.sum(); t.round(3).to_csv(D5/"contratos_judiciais_situacao.csv"); print(t.round(2).to_string())
print((j.groupby(["sit","nome"]).valor.sum()/1e6).sort_values(ascending=False).groupby(level=0).head(8).sort_index().round(1).to_string()); j.to_csv(D5/"contratos_judiciais_itens.csv", index=False)
