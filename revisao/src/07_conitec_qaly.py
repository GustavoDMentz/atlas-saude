"""Limiar de nov/2022 é especial? E a mediana de QALY depende da escolha dos cenários?"""
import duckdb, pandas as pd, numpy as np, statsmodels.api as sm, warnings; warnings.filterwarnings("ignore")
c = duckdb.connect("fase10/atlas.duckdb", read_only=True)
q = c.sql("select * from saude.avaliacoes_qaly").df(); print("avaliações", len(q), "relatórios", q.id.nunique(), "dup", q.dup.sum(), q.nivel.value_counts().to_dict(), "tipo", q.tipo.value_counts().to_dict()); print("alerta", q.alerta.value_counts().head(8).to_dict()); print("quadrante", q.quadrante.value_counts(dropna=False).to_dict(), "origem", q.origem.value_counts(dropna=False).to_dict())
u = q[(~q.dup.astype(bool))&q.rcei_real.gt(0)&q.tipo.eq("Medicamento")]; print("base larga", len(u), "mediana", round(u.rcei_real.median()/1e3)); print("um por relatório", len(u.drop_duplicates("id")), round(u.groupby("id").rcei_real.median().median()/1e3)); m = u[u.alerta.isna()|u.alerta.astype(str).isin(["","None","nan"])]; print("sem alerta", len(m), round(m.rcei_real.median()/1e3)); print("por nível", (u.groupby("nivel").rcei_real.agg(["size","median"])/[1,1e3]).round(0).to_dict("index"))
t = u[u.dc.notna()&u.dq.notna()&(u.dq != 0)]; er = (t.dc/t.dq/t.rcei-1).abs(); print("aritmética: n", len(t), "erro>5%", int((er > .05).sum()), "| q1-q0 x dq", int((((u.q1-u.q0)/u.dq-1).abs() > .05).sum()), "de", int((u.q1.notna()&u.dq.notna()).sum()))
rng = np.random.default_rng(1); ids = u.id.unique(); G = {i: g.rcei_real.values for i, g in u.groupby("id")}; B = [np.median(np.concatenate([G[i] for i in rng.choice(ids, len(ids))])) for _ in range(500)]; print("IC da mediana (reamostrando relatórios), R$ mil", (np.percentile(B, [2.5, 97.5])/1e3).round())
# corte móvel
x = c.sql("select id, min(data_publicacao) dt, median(rcei_qaly) r, avg(decisao_positiva::int) y from saude.conitec where universo_acesso and rcei_qaly>0 and id is not null group by id").df(); x = x[x.y.isin([0, 1])]; x["dt"] = pd.to_datetime(x.dt); x["l"] = np.log10(x.r); x["l"] -= x.l.mean(); print("relatórios", len(x)); R = []
for d in pd.date_range("2018-06-01", "2025-06-01", freq="3MS"):
    p = (x.dt >= d).astype(float)
    if min(p.sum(), len(p)-p.sum()) < 40: continue
    f = sm.Logit(x.y, sm.add_constant(np.column_stack([x.l, p, x.l*p]))).fit(disp=0); R.append((d.date(), int(p.sum()), round(np.exp(f.params.iloc[1] if hasattr(f.params, "iloc") else f.params[1]), 2), round(float(np.exp(np.asarray(f.params)[1]+np.asarray(f.params)[3])), 2), round(float(np.asarray(f.pvalues)[3]), 3), round(f.llf, 1)))
print("corte | n depois | RC antes | RC depois | p | verossimilhança"); [print(*r) for r in R]
x["a"] = (x.dt-pd.Timestamp("2022-11-01")).dt.days/365; f = sm.Logit(x.y, sm.add_constant(np.column_stack([x.l, x.a, x.l*x.a]))).fit(disp=0); print("mudança gradual: p", round(float(np.asarray(f.pvalues)[3]), 3), "llf", round(f.llf, 1), "(3 parâmetros, comparável)")
# kappa NatJus (tabela da Fase III)
a = np.array([[143+139, 94-0], [44+33, 81+106]]); n = 640; fg, fn, dg, dn = 143+139, 188*2-143-139, 44+33, 125+139-44-33; po = (fg+dn)/n; pc = ((fg+fn)*(fg+dg)+(dg+dn)*(fn+dn))/n**2; print("NatJus: concordância", round(po, 3), "esperada por acaso", round(pc, 3), "kappa", round((po-pc)/(1-pc), 2), "| concedem com parecer desfavorável", round(dg/(dg+dn), 2), "| sem parecer claro na ementa: 1.161 casos + sem mérito")
