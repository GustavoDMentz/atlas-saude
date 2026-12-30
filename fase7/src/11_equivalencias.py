"""Etapa 3c: tabela de equivalências físicas. Três naturezas de preço NÃO misturadas: aquisição (contrato/BPS), remuneração SIGTAP, repasse fixo federal. Equivalência financeira, não perda observada."""
from c7 import *; import pandas as pd
S = {}
for l in open(BR/"sigtap/x/tb_procedimento.txt", encoding="latin1"): S[l[:10]] = (l[10:260].strip(), int(l[282:294] or 0)/100, int(l[294:306] or 0)/100, int(l[306:318] or 0)/100)
def amb(c): return S[c][2]
def hosp(c): return S[c][1]+S[c][3]
v = pd.read_csv(D7/"preco_vacinas.csv").set_index("vacina"); i = pd.read_csv(D7/"preco_insumos.csv").set_index("item"); P = []
for k in v.index: P.append((f"Vacina {k}", "dose", v.ultimo[k], "aquisição", f"contratos do MS {v.anos[k]}; último preço"))
for k in i.index:
    if k.startswith(("Amox","Losar","Metfor","Azitro","Benzil")): P.append((k, "unidade", i.mediana[k], "aquisição", f"mediana de {int(i.n[k])} compras públicas, 2025-26"))
for c, n, f in (("0305010107","Sessão de hemodiálise",amb),("0202020380","Hemograma completo",amb),("0204030188","Mamografia de rastreamento",amb),("0206010079","Tomografia de crânio",amb),("0207010064","Ressonância de crânio",amb),("0405050372","Cirurgia de catarata",amb),("0304020133","Mês de quimioterapia (mama avançada, 1ª linha)",amb),("0407030034","Retirada de vesícula por vídeo",hosp),("0408040092","Prótese total de quadril",hosp),("0802010083","Diária de UTI adulto tipo II",hosp)): P.append((n, "procedimento", f(c), "remuneração SUS", f"SIGTAP {c}, nov/2026"))
P.append(("Equipe de Saúde da Família, um ano (só componente fixo)", "equipe-ano", 16000*12, "repasse federal", "Portaria 3.493/2024, estrato 2; não é o custo da equipe"))
p = pd.DataFrame(P, columns=["item","unidade","preco","natureza","fonte"]); p.to_csv(D7/"precos_publicos.csv", index=False)
c = pd.read_csv(D5/"custos_tratamento.csv"); fa = 3.04/2.732452
def m(x): return c[c.medicamento.str.contains(x)].iloc[0]
B = {"Ano federal (2024, R$ de 2026)": 3.04e9, "Ano dos estados (2025, nominal)": 3.86e9, "Uma ação federal atendida, um ano (2024)": 559100*fa}
for x, n in (("atalureno","Atalureno 40 kg"),("vosoritida","Vosoritida"),("eculizumabe","Eculizumabe, HPN"),("elexacaftor","Trikafta"),("risdiplam","Risdiplam"),("pembrolizumabe","Pembrolizumabe")):
    a = m(x); B[f"{n}, 1 ano"] = a.custo_ano1; B[f"{n}, 5 anos"] = a.custo_ano1+4*a.custo_manutencao; B[f"{n}, 10 anos"] = a.custo_ano1+9*a.custo_manutencao
for x, n in (("delandistrogeno","Elevidys, dose única"),("onasemnogeno","Zolgensma, dose única")): B[n] = m(x).custo_ano1
B.pop("Pembrolizumabe, 10 anos"); B.pop("Pembrolizumabe, 5 anos")  # tratamento oncológico raramente dura isso
E = [dict(despesa=k, valor=b, item=r.item, natureza=r.natureza, equivalente=b/r.preco) for k, b in B.items() for r in p.itertuples()]; e = pd.DataFrame(E); e.to_csv(D7/"equivalencias.csv", index=False)
print(p.to_string()); print(e[e.item.isin(["Vacina Influenza","Vacina HPV","Sessão de hemodiálise","Cirurgia de catarata"])].pivot(index="despesa", columns="item", values="equivalente").round(0).to_string())
assert abs(amb("0305010107")-251.57) < .001 and abs(amb("0405050372")-771.6) < .01
