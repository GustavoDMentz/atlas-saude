"""Etapa 1: SIOP. Atos de alteração orçamentária (2023-26), acompanhamento físico (2019-25) e execução por ação/plano (2015-26, SPARQL). Pública, sem login."""
from c7 import *
R = "https://orcamento.dados.gov.br/siopdoc/lib/exe/fetch.php/"
L = [("alteracoes", R+f"dados_abertos:alteracoes:alteracoesorcamentarias_{y}.csv", f"alteracoes_{y}.csv") for y in range(2023, 2027)]
L += [("alteracoes", R+"acesso_publico:dados_abertos:dicionariodadosatosalteracoesorcamentarias.pdf", "dicionario.pdf")]
L += [("metas", R+"acesso_publico:dados_abertos:"+n, n) for n in ("acomp_orcamentario_jandez_2019.zip","acompanhamentoorcamentario_2020jandez.zip","acompanhamentoorcamentario_2021jandez_v2_20220523_ascii.zip","acompanhamentoorcamentario_2022jandez_20230217_ascii12_1.zip","acompanhamentoorcamentario_2023jandez_20250317_ascii.zip","acompanhamentoorcamentario_2024jandez_20260707_ascii.zip","acompanhamentoorcamentario_2025jandez_20260522_ascii.zip")]
Q = """PREFIX loa: <http://vocab.e.gov.br/2013/09/loa#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?uo ?ac ?acl ?poc ?pol ?gnd ?fonte (SUM(?pl) AS ?ploa) (SUM(?di) AS ?dini) (SUM(?da) AS ?datual) (SUM(?e) AS ?emp) (SUM(?l) AS ?liq) (SUM(?p) AS ?pago)
FROM <http://orcamento.dados.gov.br/%d/> WHERE { ?i loa:temUnidadeOrcamentaria ?u . ?u loa:codigo ?uo . FILTER(?uo = "36901")
?i loa:temAcao ?a . ?a loa:codigo ?ac . ?a rdfs:label ?acl . ?i loa:temPlanoOrcamentario ?po . ?po loa:codigo ?poc . ?po rdfs:label ?pol . ?i loa:temGND ?g . ?g loa:codigo ?gnd . ?i loa:temFonteRecursos ?f . ?f loa:codigo ?fonte .
?i loa:valorProjetoLei ?pl . ?i loa:valorDotacaoInicial ?di . ?i loa:valorLeiMaisCredito ?da . ?i loa:valorEmpenhado ?e . ?i loa:valorLiquidado ?l . ?i loa:valorPago ?p } GROUP BY ?uo ?ac ?acl ?poc ?pol ?gnd ?fonte"""
def sp(y):
    return baixar("siop_sparql", "https://orcamento.dados.gov.br/sparql/", f"fns_{y}.csv", {"query": Q % y, "format": "text/csv"}, t=90, magic=b'"uo"')
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        a = [ex.submit(baixar, f, u, n, None, 200) for f, u, n in L]; b = [ex.submit(sp, y) for y in range(2015, 2027)]
        for x in a + b:
            p = x.result(); print(p.name if p else "FALHA", p.stat().st_size if p else "")
