"""Elemento 91 (sentenças judiciais) em todas as ações do FNS e demais unidades do MS, 2015-26, SIOP. E conciliação atos x variação da dotação do plano 0004."""
from c7 import *; import pandas as pd
Q = """PREFIX loa: <http://vocab.e.gov.br/2013/09/loa#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?uo ?ac ?acl ?poc ?el (SUM(?e) AS ?emp) (SUM(?l) AS ?liq) (SUM(?p) AS ?pago) FROM <http://orcamento.dados.gov.br/%d/> WHERE { ?i loa:temUnidadeOrcamentaria ?u . ?u loa:codigo ?uo . FILTER(REGEX(?uo, "^36"))
?i loa:temElementoDespesa ?x . ?x loa:codigo ?el . FILTER(?el = "91") ?i loa:temAcao ?a . ?a loa:codigo ?ac . ?a rdfs:label ?acl . ?i loa:temPlanoOrcamentario ?po . ?po loa:codigo ?poc . ?i loa:valorEmpenhado ?e . ?i loa:valorLiquidado ?l . ?i loa:valorPago ?p } GROUP BY ?uo ?ac ?acl ?poc ?el"""
f = lambda y: baixar("siop_sparql", "https://orcamento.dados.gov.br/sparql/", f"el91_{y}.csv", {"query": Q % y, "format": "text/csv"}, t=70, magic=b'"uo"')
with ThreadPoolExecutor(3) as ex: P = list(ex.map(f, range(2015, 2027)))
D = []
for y, p in zip(range(2015, 2027), P):
    if p: d = pd.read_csv(p, dtype={"uo":str,"ac":str,"poc":str}); d["ano"] = y; D.append(d)
d = pd.concat(D); d.to_csv(D7/"elemento91_ms.csv", index=False)
t = d.groupby(["ac","ano"]).liq.sum().div(1e6).unstack(fill_value=0).round(0); t["acao"] = d.drop_duplicates("ac").set_index("ac").acl.str[:45]; print(t[t.drop(columns="acao").max(axis=1) > 5].to_string())
o = pd.read_csv(D7/"atos_judiciais.csv", dtype=str); o = o[o.acao.str.startswith("4705") & o.plano_orcamentario.str.startswith("0004")]; o["l"] = o.val_acrescimo.astype(float) - o.val_reducao.astype(float)
s = pd.read_csv(D7/"serie_planos.csv", dtype={"poc":str}); s = s[s.poc.eq("0004")].set_index("ano"); c = pd.DataFrame({"inicial": s.dini, "atual": s.datual}); c["variacao"] = c.atual - c.inicial; c["por_atos"] = o.groupby(o.ano.astype(int)).l.sum(); c = c.fillna(0); c["sem_ato_publicado"] = c.variacao - c.por_atos; c.to_csv(D7/"conciliacao_dotacao.csv"); print(c.div(1e6).round(1))
x = pd.read_parquet(D7/"execucao_fns.parquet"); print(x[(x.ano==2026)&(x.ac=="4705")][["poc","pol"]].drop_duplicates().to_string())
# mudanças internas da ação 4705: variação de todos os planos menos atos
a = pd.read_parquet(D7/"alteracoes.parquet"); a = a[a.acao.str.startswith("4705") & a.unidade.str.startswith("36901")]; a["poc"] = a.plano_orcamentario.str[:4]
m = a.groupby([a.ano.astype(int), "poc"]).liq.sum(); v = x[x.ac.eq("4705") & x.ano.ge(2023)].groupby(["ano","poc"])[["dini","datual"]].sum(); r = pd.DataFrame({"var": v.datual - v.dini, "atos": m}).fillna(0); r["interno"] = r["var"] - r.atos; r.to_csv(D7/"movimento_interno_4705.csv"); print(r.div(1e6).round(0).to_string()); print(r.interno.groupby(level=0).sum().div(1e6).round(1).to_dict())
