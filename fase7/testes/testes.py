import json, pathlib, sys, pandas as pd, numpy as np
D = pathlib.Path(__file__).resolve().parents[1]/"data"; J = lambda n: json.loads((D/n).read_text()); ok = 0
def t(n, c):
    global ok; print(("ok  " if c else "FALHA ")+n); ok += bool(c)
o = pd.read_csv(D/"origem_destino.csv"); t("limites min<=rateio<=max", ((o.minimo <= o.proporcional+1)&(o.proporcional <= o.maximo+1)).all())
m = pd.read_csv(D/"movimento_interno_4705.csv"); t("trocas internas somam zero", (m.groupby("ano").interno.sum().abs() < 1).all())
c = pd.read_csv(D/"conciliacao_dotacao.csv"); t("dotação concilia", (c.inicial+c.por_atos+c.sem_ato_publicado-c.atual).abs().max() < 1)
s = pd.read_csv(D/"serie_planos.csv", dtype={"poc":str}); s = s[s.poc.eq("0004")].set_index("ano").pago; f = pd.read_csv(D.parents[1]/"fase5/data/serie_plano_judicial.csv").groupby("ano").pago.sum()*1e9; t("SIOP = Transparência 2023-25", all(abs(s[y]/f[y]-1) < .005 for y in (2023, 2024, 2025)))
e = pd.read_csv(D/"equivalencias.csv"); p = pd.read_csv(D/"precos_publicos.csv").set_index("item").preco; t("equivalência x preço = valor", np.allclose(e.equivalente*e.item.map(p), e.valor)); t("preços positivos", (p > 0).all())
A = J("res_atuarial.json"); v = [A["fechado_vp_bi"][k][1] for k in ("0%","3%","5%","7%")]; t("valor presente cai com o desconto", v == sorted(v, reverse=True)); t("cenários ordenados", A["aberto"]["conservador"]["acum"]["2050"][1] < A["aberto"]["intermediário"]["acum"]["2050"][1] < A["aberto"]["estresse"]["acum"]["2050"][1])
j = pd.read_csv(D/"projecao_2050.csv"); t("total >= estoque e faixas coerentes", ((j.p50 >= j.estoque_atual-1e-6)&(j.p5 <= j.p50)&(j.p50 <= j.p95)).all())
h = .2; n = 100.; 
for _ in range(400): n = n*(1-h)+30
t("identidade do estoque converge a entradas/saída", abs(n-150) < 1e-6)
l = pd.read_csv(D/"limites_interfederativos.csv"); t("limite maior nunca aumenta a parte da União", l.groupby("populacao").custo_uniao.apply(lambda x: x.is_monotonic_decreasing).all()); t("210 é a referência", l[l.limite_sm.eq(210)].transferido_pp.abs().max() < 1e-9)
q = pd.read_csv(D/"passivo_medicamento.csv"); t("dose única sem passivo", (q[q.classe.eq("única ou curta")].vp_0 == 0).all())
d = pd.read_csv(D/"dotacao_estados.csv").groupby(["uf","ano"]).atual.sum(); g = pd.read_csv(D.parents[1]/"fase5/data/sentencas_estados.csv").set_index(["uf","ano"]).saude_pago/1e6; r = (g.reindex(d.index)/d).dropna(); print("   pago/dotação final:", r.round(2).to_dict()); t("pago não supera a dotação", (r < 1.02).all())
print(f"{ok} testes ok"); sys.exit(ok != 14)
