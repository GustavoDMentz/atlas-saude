"""Revisão humana de todos os casos-base (leitura da linha de origem; página quando houve dúvida). Correções explícitas; nada é alterado em silêncio."""
from c6 import *; import pandas as pd, numpy as np
x = pd.read_csv(D6/"base_economica.csv"); r = pd.read_csv(D1/"relatorios_parametros.csv").set_index("id"); m = pd.read_csv(D1/"base_relatorios_analise.csv", low_memory=False).sort_values("linha_planilha").drop_duplicates("id").set_index("id"); idd = lambda p: next(i for i in r.index if i.startswith(p))
# id: (pagina, dC, dQ, RCEI impressa, motivo)
FIX = {"0cfbac": (10,3653,.0100,365523,"trio era coincidência entre subgrupos"), "23f57e": (34,804387.51,1.58,510586.45,"ΔQALY era o total do comparador"), "8d16ec": (58,-3781.18,.0024,-1533821.63,"linha do MMF no lugar do metotrexato"), "68ad33": (36,3693550,1.64,2258270,"ΔC era o custo total"), "f5dd3a": (89,247700,1.23,201366,"população PD-L1 >=50%; o trio misturava populações"), "afef63": (14,651607.86,.01,51936499.36,"ΔC de outro cenário; iptacopana x pegcetacoplana"),
"c0b4be": (13,11488049.11,10.38,1106748.47,"incluído à mão: 0-6 meses, x risdiplam"), "a7462b": (47,11678132,2.22,5264618,"incluído à mão: dossiê do demandante"), "49cce0": (28,272800,.95,287197,"incluído à mão"), "a43ed3": (90,4122130,7.15,576521,"incluído à mão"), "3d98d4": (32,4346010,24.40,178095,"incluído à mão"), "ad523a": (64,61986.15,.336,184482.58,"linha do risanquizumabe"), "50cca9": (47,7684482,1.48,5194899,"ΔC era o custo total"), "e730c5": (58,7784409,2.41,3236021,"ΔC era o custo total"), "844fb6": (55,10495871,.78,13385441,"cenário 3 no lugar do proponente"), "a31456": (112,2520.54,.003,951290.76,"RCEI impressa usa o custo total: erro do relatório"), "51f521": (0,-808,.004,np.nan,"dominante; RCEI não impressa"), "1e084d": (50,1.9e6,3.7,532948,"x bypass sob demanda; ΔC arredondado no texto"), "0f22a4": (0,0,0,0,""), "a8cb9f": (46,6694551.2,6.3,1062627.18,"ΔQALY de 6,3 lido na p. 46; ΔC reconstruído; IC lido como QALY na versão automática")}
FIX.pop("0f22a4")
SAI = {"42ae5d":"coincidência aritmética","794dd6":"razão média, não incremental","491fcd":"linha de outra tecnologia","f80835":"tecnologia é o comparador","f7098b":"linha de outra estratégia","c2e0ff":"cenário não identificado","12f816":"QALY total 35-43: unidade implausível","e7f5a7":"direção invertida","2d302c":"linha de outra tecnologia","c91c64":"estudo estrangeiro","f1ea00":"RCEI não confirmada","340383":"desfecho clínico lido como QALY","84ea8e":"custo total lido como RCEI","e2598d":"RCEI por ano de vida","e5c04d":"anos de vida lidos como QALY","96c639":"duplicata","2352a6":"várias tecnologias"}
FLAG = {"0928b4":"ΔQALY de 11,8 em adulto: provável erro de unidade","e49d9b":"QALY por coorte rastreada","98a1d0":"ΔQALY de 4,9 pouco plausível","3e490a":"mesma tabela em dois relatórios"}
x["revisao"] = "lido, mantido"; x["p6"] = x.id.str[:6]
for p, mot in SAI.items(): x.loc[x.p6 == p, "revisao"] = "excluído: "+mot
for p, (pg, dc, dq, rr, mot) in FIX.items():
    i = idd(p)
    if not (x.id == i).any(): x.loc[len(x), ["id","p6"]] = [i, p]
    s = x.id == i; x.loc[s, ["dc","dq","rcei"]] = [dc, dq, rr]; x.loc[s, "origem"] = "extraído: revisão manual"; x.loc[s, "revisao"] = "corrigido: "+mot
    if pg: x.loc[s, "pagina"] = pg
ex = x[x.revisao.str.startswith("excluído")][["id","revisao"]]; x = x[~x.revisao.str.startswith("excluído")].copy()
x["rcei_calc"] = x.dc/x.dq; x["quadrante"] = np.select([(x.dc > 0) & (x.dq > 0), (x.dc <= 0) & (x.dq > 0), (x.dc > 0) & (x.dq < 0)], ["NE","SE dominante","NO dominado"], "SO")
# só RCEI (Fase I): sem ΔC e ΔQ comprovados
so = r[r.rcei_qaly.notna() & ~r.index.isin(x.id)]; mc = {"84ea8e": 301118, "e2598d": 320669, "e5c04d": 702259, "340383": 2401312.64, "faa79e": 811739, "26eacd": 1023351, "00d055": 90843, "fea7b7": 3012967.68}
y = pd.DataFrame(dict(id=so.index, p6=[i[:6] for i in so.index], pagina=so.rcei_qaly_pagina, rcei=so.rcei_qaly, origem="só RCEI (Fase I)", revisao="não relido", quadrante="NE", nivel=so.rcei_qaly_nivel))
for p, v in mc.items():
    y.loc[y.p6 == p, ["rcei","revisao"]] = [v, "RCEI lida na página"]
    if not (y.p6 == p).any(): y.loc[len(y)+9999] = dict(id=idd(p), p6=p, rcei=v, origem="só RCEI (Fase I)", revisao="RCEI lida na página", quadrante="NE", pagina=r.rcei_qaly_pagina.get(idd(p)))
y["rcei_calc"] = y.rcei; z = pd.concat([x, y], ignore_index=True)
for c in ["tecnologia","indicacao","tipo","tipo_demandante","area","data_publicacao","rec_positiva","decisao_positiva","acao"]: z[c] = z.id.map(m[c])
z["demanda"] = z.id.map(m.origem); z["portaria_grade"] = z.id.map(m.rec_final_pdf)
for c in ["num_relatorio","pcdt","modelo","horizonte_ae","taxa_desconto","rec_inicial_pdf","io5a","url","capa"]: z[c] = z.id.map(r[c])
z["ano"] = pd.to_datetime(z.data_publicacao).dt.year; f = pd.read_csv(D1/"ipca_fator.csv", parse_dates=["data"]); f["ym"] = f.data.dt.to_period("M"); F = f.set_index("ym").fator; z["fator"] = [F.get(pd.Timestamp(d).to_period("M"), 1.0) if d == d else np.nan for d in z.data_publicacao]; z["rcei_real"] = z.rcei_calc*z.fator
z["alerta"] = z.p6.map(FLAG).fillna(""); z.loc[z.dq.abs() < .005, "alerta"] += " ΔQALY próximo de zero: razão instável"
z["_v"] = z.tecnologia.isna(); z = z.sort_values(["_v","id"]).drop(columns="_v").reset_index(drop=True); z["dup"] = z.dc.notna() & z.duplicated([c for c in ["dc","dq"]], keep="first"); z.drop(columns=["p6","n_cenarios","lq","lc","lx"]).to_csv(D6/"avaliacoes.csv", index=False); ex.to_csv(D6/"excluidos_revisao.csv", index=False)
print(len(z), z.origem.str.split(":").str[0].value_counts().to_dict(), "excluídos", len(ex), "dup", int(z.dup.sum())); print(z.revisao.str.split(":").str[0].value_counts().to_dict())
u = z[~z.dup & z.quadrante.eq("NE")]; u = u[u.tipo.eq("Medicamento")]; print("medicamentos NE", len(u), u.rcei_real.describe(percentiles=[.01,.05,.1,.25,.5,.75,.9,.95,.99]).round(0).to_dict())
