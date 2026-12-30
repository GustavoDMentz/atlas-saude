"""Etapa 5: limites alternativos ao de 210 salários mínimos e decisões revertidas."""
from c7 import *; import pandas as pd, numpy as np
SM = 1621.0; rng = np.random.default_rng(7); R = {}
d = pd.read_parquet(D5/"decisoes_custo.parquet"); d = d[d.custo_min.notna() & d.acesso.eq("concedido")].copy(); d["c"] = (d.custo_min+d.custo_max)/2
a = pd.read_csv(D6/"avaliacoes.csv", usecols=["tecnologia","decisao_positiva"]); inc = set()
fav = a[a.decisao_positiva.eq(True) | a.decisao_positiva.astype(str).isin(["1","1.0","True"])].tecnologia.map(sa)
d["algum_favoravel"] = [bool(fav.str.contains(re.escape(sa(x).split()[0][:9])).any()) for x in d.med1]; ON = "UMABE|INIBE|ABIRA|LENALID"; onc = {"PEMBROLIZUMABE","NIVOLUMABE","ABIRATERONA  ACETATO","LENALIDOMIDA","RITUXIMABE"}; d["onco"] = d.med1.isin(onc)
d["ramo"] = np.where(d.trib.str.startswith("trf"), "federal", "estadual"); R["n"] = len(d); R["por_ramo"] = d.ramo.value_counts().to_dict(); R["custo_mediano"] = float(d.c.median()); R["sm"] = SM
def sim(x, lim, k=1.0):     # x custo anual; k ajuste de preço para o teto CMED na faixa; regra: <=7 SM estado; 7-lim União 65%; >=lim União 100%
    v = x*k/SM; u = np.where(v >= lim, 1.0, np.where(v > 7, .65, 0)); return u
LIM = (7, 60, 100, 150, 210, 300, 500, 1000); O = []
for pop, z in {"todas as concessões com custo": d, "sem decisão favorável da CONITEC para o princípio ativo": d[~d.algum_favoravel], "não oncológicas": d[~d.onco]}.items():
    x = z.c.values; b = sim(x, 210)
    for L in LIM:
        u = sim(x, L); D = []
        for _ in range(400): i = rng.integers(0, len(x), len(x)); D.append((sim(x[i], L)*x[i]).sum()/x[i].sum()*100)
        O.append(dict(populacao=pop, n=len(x), limite_sm=L, limite_reais=L*SM, processos_acima=(x/SM >= L).mean()*100, processos_mudam=(np.abs(u-b) > 0).mean()*100, custo_uniao=(u*x).sum()/x.sum()*100, uniao_ic5=np.percentile(D, 2.5), uniao_ic95=np.percentile(D, 97.5), custo_uniao_teto13=(sim(x, L, 1.3)*x).sum()/x.sum()*100, transferido_pp=((u-b)*x).sum()/x.sum()*100))
o = pd.DataFrame(O); o.to_csv(D7/"limites_interfederativos.csv", index=False); print(o.round(1).to_string())
top = d.assign(sm=d.c/SM); R["faixas"] = {k: [int(((top.sm > lo)&(top.sm <= hi)).sum()), round(float(top.c[(top.sm > lo)&(top.sm <= hi)].sum()/top.c.sum()*100), 1)] for k, lo, hi in (("até 7",0,7),("7 a 210",7,210),("210 a 500",210,500),("500 a 1000",500,1000),("acima de 1000",1000,1e9))}
# reversões: DataJud 4b
p = pd.read_parquet(D4b/"processos.parquet"); p = p[~p.exec_autonoma & p.aj.between("2019-01-01","2024-12-31")].copy(); p["ramo"] = np.where(p.trib.str.startswith("trf"), "federal", "estadual"); p["peso"] = p.peso.fillna(1)
def pr(m, w): return float((m*w).sum()/w.sum()*100)
R["rev"] = {}
for r, z in p.groupby("ramo"):
    t = z[z.tut_alguma.astype(bool) & z.sent.notna()]; ruim = t.sent.eq("improc"); dias = (t.sent_data-t.tut_data).dt.days; dd = dias[ruim & (dias >= 0)]
    s = z[z.sent.isin(["proc","parc"]) & z.g2.isin(["g2_nao","g2_prov","g2_parc"])]; pv = s.g2.eq("g2_prov"); dg = (s.g2_data-s.sent_data).dt.days[pv]; dg = dg[dg >= 0]
    R["rev"][r] = dict(n_tutela_com_sentenca=len(t), pct_tutela_improcedente=pr(ruim, t.peso), dias_mediana=float(dd.median()), dias_q=[float(dd.quantile(.25)), float(dd.quantile(.75))], revogacao_registrada=pr(z[z.tut_alguma.astype(bool)].tut_revog, z[z.tut_alguma.astype(bool)].peso), n_sent_recurso=len(s), pct_sentenca_reformada_max=pr(pv, s.peso), dias_reforma=float(dg.median()), dias_reforma_q=[float(dg.quantile(.25)), float(dg.quantile(.75))], tutelas_ano=float((z.tut_alguma*z.peso).sum()/z.peso.sum()), sent_pct=float((z.tut_alguma.astype(bool)&z.sent.eq("improc")).mul(z.peso).sum()/z.peso.sum()))
v = pd.read_csv(D5/"acoes_novas_ano.csv", index_col=0).iloc[:, 0]; F = v.index.str.startswith("trf"); NN = 20000; T = lambda a,b,c: rng.triangular(a,b,c,NN); fa = 3.04/2.732452; E = {}; tot = 0
for r, n, c in (("estadual", v[~F].sum(), T(17.2,30,46.8)*fa), ("federal", v[F].sum(), None)):
    k = R["rev"][r]; 
    if c is None: rep = rng.uniform(.15,.6,NN); c = (rep*T(300,457.6,559.1)+(1-rep)*T(17.2,30,46.8))*fa
    dias = T(k["dias_q"][0], k["dias_mediana"], k["dias_q"][1]); cum = rng.uniform(.25, 1, NN); x = n*k["sent_pct"]*c*1e3*dias/365*cum/1e6; tot = tot+x; E[r] = dict(casos_ano=round(n*k["sent_pct"]), mi=[round(float(z)) for z in np.percentile(x, [5,50,95])])
E["total_mi"] = [round(float(z)) for z in np.percentile(tot, [5,50,95])]; R["exposicao_tutela_revertida_ano"] = E; json.dump(R, open(D7/"res_limites_reversao.json","w"), ensure_ascii=False, indent=1, default=float); print(json.dumps(R, ensure_ascii=False, default=float))
b = o[o.limite_sm.eq(210)]; assert (b.transferido_pp.abs() < 1e-9).all(); assert o.groupby("populacao").custo_uniao.apply(lambda s: s.is_monotonic_decreasing).all()
