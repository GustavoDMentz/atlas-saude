"""Potencial de economia por entrada de concorrente, medicamentos com um só fabricante, cruzando gasto 2023-2026 com o calendário de patentes (Fases III e IX-A). Redução: faixa do estudo de evento (10%, 31%, 50%)."""
from cb import *; import pandas as pd, numpy as np
d = pd.read_parquet(DB/"painel_precos.parquet", columns=["nome_pdm","med","ano","qtd","preco_real","comprador","g_fab","judicial"]); d = d[d.ano >= 2023]; d["v"] = d.qtd*d.preco_real/3.92/1e6; d["n"] = d.nome_pdm.fillna("").map({x: sa(x) for x in d.nome_pdm.dropna().unique()}).fillna("")
p = pd.read_csv(D3/"calendario_patentes.csv"); b = pd.read_csv(D9A/"base_ix_b_medicamentos.csv"); PRR = __import__("g9").PR; L = []; vistos = set(); EC = pd.read_csv(DB/"entradas_cmed.csv"); EC = EC[~EC.s.str.contains(";")]
def ncmed(rx): x = EC[EC.s.str.contains(rx.replace("$", ""), regex=True)]; return int(x.n_final.max()) if len(x) else 1
def lin(nome, rx, est, venc, conc):
    x = d[d.n.str.contains(rx, regex=True)|(d.med.eq(nome))]; 
    if not len(x): return
    v = x.v.sum(); L.append(dict(medicamento=nome, gasto_ano_mi=v, parcela_ministerio=x.v[x.comprador.eq("Ministério da Saúde")].sum()/v, fabricantes=ncmed(rx), fabricantes_nas_compras=int(x.g_fab.nunique()), situacao=est, vencimento=venc, concorrente_registrado=conc))
for r in b.itertuples():
    pb = str(r.patente_br); est = "protegido" if "em vigor até" in pb else "pedido pendente" if "pendente" in pb or "recurso" in pb else "sem patente localizada" if "nenhuma" in pb else "não lido"; lin(r.med, PRR[r.med][0], est, r.vencimento_br, isinstance(r.concorrente_mesmo_ativo, str)); vistos.add(r.med)
for r in p.itertuples():
    if r.medicamento in vistos or r.medicamento in ("tezacaftor","ivacaftor","olaparibe"): continue
    s = str(r.estado); est = "protegido" if s.startswith("protegido") else "vencida ou livre" if s.startswith("livre") else "sem patente localizada" if s.startswith("nenhum") else "pedido pendente" if "pedido" in s else "não lido"; rx = r.regex if isinstance(r.regex, str) else sa(r.medicamento); rx = "|".join(re.sub(r"^\^", "", q) for q in rx.split("|")); rx = r"^trastuzumabe? entansina" if "entansina" in r.medicamento else r"deruxtecan" if "deruxtecana" in r.medicamento else rx; lin(r.medicamento, rx, est, r.vencimento_chave, isinstance(r.entrada_observada, str))
o = pd.DataFrame(L); o["potencial_min_mi"], o["potencial_mi"], o["potencial_max_mi"] = [o.gasto_ano_mi*k for k in (.10,.31,.50)]; o["classe"] = np.where(o.concorrente_registrado|o.fabricantes.gt(1), "já há concorrente", np.where(o.situacao.isin(["vencida ou livre","sem patente localizada"]), "tecnicamente plausível agora", np.where(o.situacao.eq("protegido"), "só após o vencimento", "indefinido"))); o = o.sort_values("gasto_ano_mi", ascending=False); o.to_csv(DB/"potencial_concorrencia.csv", index=False); print(o.round(2).to_string()); print(o.groupby("classe")[["gasto_ano_mi","potencial_min_mi","potencial_mi","potencial_max_mi"]].sum().round(0))
# estratégias 6 e 7: referência internacional (menor preço de lista) e preço por QALY, sobre o gasto anual 2023-2026
g = o.set_index("medicamento"); I = []
for m, r in b.set_index("med").iterrows():
    if m not in g.index: continue
    for q, k, w in (("Ministério", r.ms_sobre_min, g.parcela_ministerio[m]), ("demais", r.outros_sobre_min, 1-g.parcela_ministerio[m])):
        if k == k: v = g.gasto_ano_mi[m]*w; I.append(dict(estrategia="6. Menor preço de lista estrangeiro", medicamento=m, comprador=q, razao=k, gasto_ano_mi=v, economia_ano_mi=v*max(0, 1-1/k), viavel=True))
l = pd.read_csv(D6/"limiares_precos.csv"); rr = pd.read_csv(D6/"rcei_recalculadas.csv"); ms = rr[rr.preco_tipo.eq("Ministério (mediana)")].set_index("medicamento").preco; AL = dict(zip(l.medicamento, [next((k for k in g.index if k[:7] in sa(n)), None) for n in l.medicamento]))
for x in l.itertuples():
    k = AL[x.medicamento]
    if k is None: continue
    p0 = ms.get(x.medicamento, x.preco_observado)
    for t, pm in (("120 mil", x.preco_max_120k), ("500 mil", x.preco_max_500k)): ok = pm == pm; I.append(dict(estrategia=f"7. Preço compatível com R$ {t}/QALY", medicamento=k, comprador="todos", razao=p0/pm if ok else np.nan, gasto_ano_mi=g.gasto_ano_mi[k], economia_ano_mi=g.gasto_ano_mi[k]*max(0, 1-pm/p0) if ok else 0, viavel=ok))
I = pd.DataFrame(I); I.to_csv(DB/"estrategias_6_7.csv", index=False); print(I.groupby(["estrategia","comprador"]).agg(n=("razao","size"), acima=("razao", lambda s: (s > 1).sum()), gasto=("gasto_ano_mi","sum"), eco=("economia_ano_mi","sum")).round(1).to_string())
