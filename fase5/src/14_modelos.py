"""Modelos separados: (1) gasto observado e estimado 2023; (2) obrigações documentadas; (3) exposição das decisões favoráveis; (4) contingente dos pendentes; (5) projeção 2027-2035.
Cada parâmetro traz origem: OBS (observado), EST (estimado), SUP (suposição). Reais de 2026 onde indicado."""
from c5 import *; import pandas as pd, numpy as np
rng = np.random.default_rng(20261223); N = 20000; U = lambda a, b: rng.uniform(a, b, N); T = lambda a, m, b: rng.triangular(a, m, b, N); q = lambda x: [round(float(v), 3) for v in np.percentile(x, [5, 50, 95])]
f = pd.read_csv(D2/"ipca_fator_2009.csv", parse_dates=["data"]); fa = f.groupby(f.data.dt.year).fator.mean(); R = {}
# 1. gasto anual com medicamentos judicializados em 2023, R$ bi de 2023
est10, gtm10 = 1.721278, 4.201064                                   # OBS Ipea TD 3119 tab. 14, 10 estados, liquidado
liq = 155.08                                                         # OBS SICONFI, saúde liquidada, 27 UFs, 2023
gtm = np.maximum(liq*U(.038, .046), 5.675); est = np.maximum(gtm*U(.329, est10/gtm10), est10)   # EST fração: média simples x agregada
POP_M, GT_M = 203.1-3.0, None
pc = U(36, 46); mun = POP_M*pc/1000*U(.081, 117.224/1128.37)*U(.6, .95)      # OBS R$ 41 por hab. em 1.009 municípios (TD 3120), faixa ±12%; EST fração (tab. 5); SUP cobertura populacional de municípios com ações
fed = np.full(N, 2.242405)                                           # OBS DJUD
R["m1_2023_bi"] = dict(federal=2.242, estados_observado_10=est10, estados_27=q(est), municipios=q(mun), total=q(fed+est+mun), documentado=round(2.242+est10+.117, 3)); s = fed+est+mun; R["m1_share"] = dict(federal=q(fed/s), estados=q(est/s), municipios=q(mun/s)); R["m1_per_capita_2023"] = q(s*1000/203.1)
R["serie_federal_djud"] = {str(y): dict(nominal_bi=v, real2026_bi=round(v*fa[y], 3), acoes=n, por_acao_mil=round(v*1e6/n, 1)) for y, v, n in ((2020,1.117854,2521),(2021,1.735302,3661),(2022,1.808658,4511),(2023,2.242405,4900),(2024,2.732452,4887))}
# 1b. 2024, por base contábil (Tesouro, elemento 91 na Saúde, custeio, pago)
se = pd.read_csv(D5/"sentencas_estados.csv"); z = se[(se.ano==2024) & se.entregou]; c91, a303 = z.sentencas_custeio.sum()/1e9, z.sentencas_303.sum()/1e9       # OBS
fora = z[z.pc < 5].uf.tolist()                                       # estados que quase não usam o elemento 91 (menos de R$ 5 por hab.)
fr = U(.50, .89); falt = U(.4, .7) + U(.1, .6)                       # EST fração de medicamentos fora da subfunção 303 (teto: PR 404/455, SC 713/830); SUP: SP ~R$ 0,51 bi informado + demais estados sem registro
est24 = a303 + (c91-a303)*fr + falt; mun24 = mun*fa[2023]/fa[2024]*U(1.0, 1.12); tot24 = 2.732452+est24+mun24
R["m1b_2024_bi"] = dict(federal=2.732, estados_sentencas_pagas=round(c91,3), estados_na_303=round(a303,3), estados_sem_registro=fora, documentado=round(2.732452+c91,3), estados_medicamentos=q(est24), municipios=q(mun24), total=q(tot24)); R["m1b_share"] = dict(federal=q(2.732452/tot24), estados=q(est24/tot24), municipios=q(mun24/tot24)); R["m1b_per_capita"] = q(tot24*1000/212.6); R["ipea_2023_em_reais_2024_bi"] = q(s*fa[2023]/fa[2024])
# 2. obrigações documentadas
c = pd.read_csv(D5/"contratos_judiciais_ms.csv", parse_dates=["dataVigenciaInicial","dataVigenciaFinal"]); viv = c[c.dataVigenciaFinal >= "2026-12-23"]
R["m2"] = dict(contratos_vigentes=len(viv), valor_global_bi=round(float(viv.valorGlobal.sum()/1e9), 3), empenhado_nao_pago_2025_bi=round((2000.1-1529.0)/1e3, 3), nota="valor global é teto do contrato, parte já paga")
# volume anual de ações novas (DataJud), 2023-2026
p = pd.read_parquet(D4/"processos.parquet"); p = p[~p.exec_autonoma]; t = p[(p.janela=="v2") & (p.ano==2023)].drop_duplicates("trib").set_index("trib").total_celula/3.97
f3 = pd.read_csv(D3/"datajud_ano_tribunal.csv").set_index("data"); m3 = f3.loc[[2023,2024,2025]].astype(float).mean(); com = [x for x in t.index if x in m3.index]; raz = float((t[com]/m3[com]).median())
b = {}; P4 = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase4b/bruto/processos_trimestral")
for z in P4.glob("*.gz"): o = json.loads(gzip.open(z).read()); b.setdefault(o["trib"], []).append(o["total"])
V = t.to_dict()
for x in m3.index: 
    if x not in V: V[x] = 4*np.mean(b[x]) if x in b and len(b[x]) >= 3 else m3[x]*raz
V = pd.Series(V); V.round(0).to_csv(D5/"acoes_novas_ano.csv"); NE, NF = float(V[~V.index.str.startswith("trf")].sum()), float(V[V.index.str.startswith("trf")].sum()); R["acoes_novas_ano"] = dict(estadual=round(NE), federal=round(NF), razao_f3=round(raz, 2))
# 3. decisões favoráveis de uma coorte anual (tutela OU sentença: um processo conta uma vez)
pe, pf = U(.650, .677), U(.335, .370)                                # OBS Fase IV, algum deferimento, ações com 24+ meses (IC95)
ce = T(17.2, 30, 46.8)/1e6                                           # EST R$ mi por paciente-ano -> bi: MS R$ 17,2 mil/autor; SC R$ 749 mi/16 mil pacientes
cf = T(300, 457.6, 559.1)/1e6*1.0                                    # EST: teto = gasto do MS por ação atendida (OBS); piso SUP
rep = U(.15, .60)                                                    # SUP: fração das ações federais concedidas com custo desse porte (4,9 mil atendidas x total concedidas)
nc_e, nc_f = NE*pe, NF*pf; atend = 4887/nc_f; x3e = nc_e*ce*1000/1000; x3f = nc_f*(rep*cf + (1-rep)*ce)
R["m3_coorte_anual_bi"] = dict(concedidas_estadual=q(nc_e), concedidas_federal=q(nc_f), atendidas_MS_por_concedida=q(atend), estadual=q(x3e), federal=q(x3f), total_100=q(x3e+x3f), **{f"cumprimento_{int(k*100)}": q((x3e+x3f)*k) for k in (.25, .5, .75)})
# 4. pendentes: ações 2022-2026 sem tutela favorável, sem sentença e sem extinção
d = p[p.aj.notna() & (p.aj >= "2022-01-01")].copy(); d["peso"] = d.peso.fillna(1); d["ramo"] = np.where(d.trib.str.startswith("trf"), "F", "E"); d["pend"] = ~d.tut_alguma.astype(bool) & d.sent.isna() & d.sem_merito.isna() & d.acordo.isna() & d.baixa.isna() & d.transito.isna()
sh = {r: float((g.pend*g.peso).sum()/g.peso.sum()) for r, g in d.groupby("ramo")}; anos = 4.97; se, sf = NE*anos*sh["E"], NF*anos*sh["F"]; ue, uf = U(.35, .55), U(.15, .36)    # EST: CIF êxito/(todos) em 3 anos como teto; SUP piso (pendentes antigos têm menos chance)
x4 = se*ue*ce + sf*uf*(rep*cf + (1-rep)*ce); R["m4_pendentes"] = dict(share_pendente=sh, estoque_estadual=round(se), estoque_federal=round(sf), exposicao_anual_bi=q(x4))
# 5. projeção 2027-2035, reais de 2026
base26 = tot24*fa[2024]*U(.95, 1.20); A = np.arange(2027, 2036); R["base_2026_bi"] = q(base26); R["crescimento_real_obs"] = dict(federal_2020_24=round((2.732452*fa[2024]/(1.117854*fa[2020]))**.25-1, 3), estados10_2019_23=round((1721.278/1222.659)**.25-1, 3), municipios_2019_23=round((86.457/70.651)**.25-1, 3))
pat = pd.read_csv(D3/"projecao_medicamento.csv"); red = float(pat.mediana.sum()/(pat.gasto_anual_base_mi.sum()*9)); R["reducao_media_patentes_f3"] = round(red, 3)
def cen(gm, gs, cho, comp, juris): # crescimento real de volume+mix, sd; probabilidade anual de novo medicamento de custo excepcional; redução final por concorrência; efeito jurisprudencial (nível)
    g = rng.normal(gm, gs, N); X = np.zeros((N, 9)); extra = np.zeros(N)
    for i, y in enumerate(A): extra = extra*.6 + (rng.uniform(size=N) < cho)*T(.1, .35, 1.2); X[:, i] = base26*(1+g)**(y-2026)*(1-comp*(i+1)/9)*(1-juris*np.minimum(1, (i+1)/3)) + extra
    return X
CE = {"conservador": cen(-.01, .02, .10, U(.10, .25), U(.05, .25)), "intermediário": cen(.03, .02, .25, U(.05, .20), U(0, .15)), "estresse": cen(.08, .025, .50, U(0, .10), U(-.05, .05))}
L = []; R["m5"] = {}
for k, X in CE.items():
    for i, y in enumerate(A): a = np.percentile(X[:, i], [5, 50, 95]); L.append(dict(cenario=k, ano=y, p5=a[0], p50=a[1], p95=a[2]))
    R["m5"][k] = dict(acumulado_bi=q(X.sum(1)), ano_2035=q(X[:, -1]))
pd.DataFrame(L).round(3).to_csv(D5/"projecao.csv", index=False)
X = CE["intermediário"].sum(1); R["m5_politicas_economia_bi"] = dict(preco_administrativo=q(X*U(0, .074)), quartil_inferior=q(X*U(.03, .108)), nota="contrafactuais de preço da etapa 09, aplicados ao intermediário; hipótese forte")
# sensibilidade do total de 2023 e da coorte: correlação de postos
from scipy.stats import spearmanr
R["sens_2023"] = {n: round(float(spearmanr(v, s)[0]), 2) for n, v in dict(gasto_medicamentos_estados=gtm, municipios=mun).items()}; y = x3e+x3f; R["sens_coorte"] = {n: round(float(spearmanr(v, y)[0]), 2) for n, v in dict(prob_estadual=pe, prob_federal=pf, custo_estadual=ce, custo_federal=cf, fracao_alto_custo_federal=rep).items()}
# oportunidade: equivalência HIPOTÉTICA
R["qaly_equivalente_2024"] = {str(l): round(2.732452e9/l) for l in (40000, 120000)}
json.dump(R, open(D5/"res_modelos.json","w"), ensure_ascii=False, indent=1, default=float); print(json.dumps(R, ensure_ascii=False, indent=0, default=float))
