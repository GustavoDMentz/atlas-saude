"""Base de avaliações: 1 linha por relatório (caso-base). origem: extraído (trio impresso) ou reconstruído. Junta metadados da CONITEC."""
from c6 import *; import pandas as pd, numpy as np
b = pd.read_csv(D6/"base_candidata.csv"); b = b[b.classe.str[0].isin(["A","B"])].assign(origem=lambda d: "extraído: "+d.classe); t = pd.read_csv(D6/"reconstruidos.csv"); t["origem"] = "reconstruído: "+t.origem
x = pd.concat([b[["id","pagina","dc","dq","rcei","origem","pontos","n_cenarios","tot_q","tot_c","lq","lc","lx"]], t[["id","pagina","dc","dq","rcei","origem","c1","c0","q1","q0"]]], ignore_index=True)
# sinais: módulo de RCEI pode vir negativo ou sem sinal; recalcular
x["rcei_calc"] = x.dc/x.dq; x["quadrante"] = np.select([(x.dc > 0) & (x.dq > 0), (x.dc <= 0) & (x.dq > 0), (x.dc > 0) & (x.dq < 0)], ["NE: mais caro e mais eficaz","SE: dominante","NO: dominado"], "SO: mais barato e menos eficaz")
m = pd.read_csv(D1/"base_relatorios_analise.csv", low_memory=False).sort_values("linha_planilha").drop_duplicates("id").set_index("id"); r = pd.read_csv(D1/"relatorios_parametros.csv").set_index("id")
for c in ["tecnologia","indicacao","tipo","origem","tipo_demandante","area","data_publicacao","rec_positiva","decisao_positiva","acao"]: x["demanda" if c == "origem" else c] = x.id.map(m[c])
for c in ["num_relatorio","pcdt","modelo","horizonte_ae","taxa_desconto","rec_inicial_pdf","rec_final_pdf","io5a","io5a_nivel","limiares_citados","url","capa","rcei_qaly","rcei_qaly_nivel"]: x[c] = x.id.map(r[c])
f = pd.read_csv(D1/"ipca_fator.csv"); x["ano"] = pd.to_datetime(x.data_publicacao).dt.year; x.to_csv(D6/"base_economica.csv", index=False)
print(len(x), x.origem.value_counts().to_dict()); print(x.quadrante.value_counts().to_dict()); print("sem linha da planilha:", x.tecnologia.isna().sum(), "tipos", x.tipo.value_counts().to_dict()); print(list(f.columns), f.tail(2).to_string()); print(x.rcei_calc[x.quadrante.str[:2]=="NE"].describe(percentiles=[.05,.25,.5,.75,.95]).round(0).to_dict())
