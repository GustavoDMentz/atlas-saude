"""Comparação justa: só compras posteriores à publicação da decisão, por comprador; exige 3+ compras por grupo. Razão = RCEI recalculada / RCEI proposta."""
from c6 import *; import pandas as pd, numpy as np; from importlib import import_module
M = import_module("07_recalculo"); T = pd.read_csv(D6/"limiares_precos.csv").set_index("medicamento"); av = pd.read_csv(D6/"avaliacoes.csv").set_index("id")
a = pd.read_parquet(D2/"aquisicoes.parquet", columns=["catmat","preco","preco_real","data","tipo_compra","valor_suspeito","uasg"]); a = a[(a.preco_real > 0) & (~a.valor_suspeito | a.uasg.eq("250005"))]; L = []
for p, med, ind, un, cats, dq, met, dd, (lo, hi), cv, _ in M.K:
    i = M.f(p); t = pd.Timestamp(av.data_publicacao.get(i)); x = T.loc[med]; D = x.dc_original-x.custo_nao_farmaceutico; m = a[a.catmat.isin(cats) & a.preco.between(lo, hi) & (a.data > t)]; ms = m.uasg.eq("250005"); jud = m.tipo_compra.eq("JUDICIAL"); e = dict(medicamento=med, decisao=str(av.decisao_positiva.get(i)), publicacao=t.date())
    for k, s in (("ministerio", ms), ("administrativo", ~ms & ~jud), ("judicial", ~ms & jud)): q = m[s].preco_real*cv; e["n_"+k] = len(q); e["rz_"+k] = ((x.custo_nao_farmaceutico+D*q.median()/x.preco_modelo)/x.dq)/x.rcei_original if len(q) else np.nan
    L.append(e)
d = pd.DataFrame(L); d.to_csv(D6/"apos_decisao.csv", index=False); print(d.round(2).to_string()); R = {}
for nm, s in (("incorporados", d[d.decisao == "True"]), ("todos", d)):
    for k in ("ministerio","administrativo","judicial"): q = s[s["n_"+k] >= (1 if k == "ministerio" else 3)]; R[f"{nm}_{k}"] = dict(n=len(q), mediana=float(q["rz_"+k].median()), min=float(q["rz_"+k].min()), max=float(q["rz_"+k].max()))
b = d[(d.decisao == "True") & d.n_ministerio.gt(0) & d.n_administrativo.ge(3)]; R["pareado"] = dict(n=len(b), ministerio=float(b.rz_ministerio.median()), administrativo=float(b.rz_administrativo.median()), maior=int((b.rz_administrativo > b.rz_ministerio).sum())); json.dump(R, open(D6/"res_apos_decisao.json","w"), indent=1); print(json.dumps(R))
