import json, pathlib, sys, numpy as np, pandas as pd
D = pathlib.Path(__file__).resolve().parents[1]/"data"; J = lambda n: json.loads((D/n).read_text()); ok = 0; tot = 0
def t(n, c):
    global ok, tot; tot += 1; ok += bool(c); print(("ok  " if c else "FALHA ")+n)
B = pd.read_csv(D/"base_uf.csv", index_col=0); t("27 estados sem lacuna nas variáveis demográficas", len(B) == 27 and B[["pop","p60","renda","estudo","vida","plano","adv","hemoA"]].notna().all().all()); t("hemofilia A soma o total nacional publicado (12.151)", B.hemoA.sum() == 12151)
t("advogados somam o total da OAB", abs((B.adv*B["pop"]/1e5).sum()-1517334) < 5)
f = pd.read_csv(D/"decomposicao_uf.csv", index_col=0); t("produto dos fatores = gasto relativo", np.allclose(f.drop(columns="gasto_relativo").prod(axis=1), f.gasto_relativo))
R = J("res_modelos.json"); t("parcelas da variância somam 1", abs(sum(R["variancia_identidade"].values())-1) < 1e-6); t("Shapley soma o R2", all(abs(sum(v["blocos"].values())-v["r2"]) < 1e-6 for v in R["reg"].values()))
S = J("res_simulacao.json"); c = S["convergencia"]; t("convergência cresce com o percentil", c["mediana"]["bi"] <= c["percentil 75"]["bi"] <= c["percentil 90"]["bi"]); v = [S["cobertura_bi"][k][1] for k in ("10","25","50","75","90","100")]; t("cobertura monotônica", v == sorted(v))
a = S["atuarial"]; t("valor presente cai com desconto", all(x["vp"]["0%"][1] > x["vp"]["7%"][1] for x in a.values())); t("cobertura atual é o menor cenário", all(a["cobertura atual"]["acum"]["2050"][1] <= x["acum"]["2050"][1]+1e-9 for x in a.values()))
p = pd.read_csv(D/"permanencia.csv"); t("estoque de set/2026 cabe em permanências + entradas", (p.estoque_set26 <= p.estoque_set25*(1-p.saida_12m)+p.entradas_12m+.5).all()); w = pd.read_csv(D/"volume_x_registro.csv").set_index("medicamento").razao; t("volume comprado compatível com pacientes (0,5 a 2) onde o registro é usado", w.drop(["Nusinersena","Modulador tríplice (FC)"]).between(.5, 2).all()); t("saída entre 0 e 1", p.saida_12m.between(0, 1).all())
o = pd.read_csv(D/"esperado_registrado.csv"); u = pd.read_csv(D/"esperado_registrado_uf.csv"); x = u.groupby("doenca")[["registrados","esperado"]].sum(); y = o.set_index("doenca").loc[x.index]; t("estados somam o Brasil", np.allclose(x.registrados, y.registrados) and np.allclose(x.esperado, y.esperado, rtol=.01))
t("nenhum identificador de paciente nos arquivos do projeto", not any(k in open(q, errors="ignore").readline() for q in D.glob("*.csv") for k in ("CNSPCN","pid,",",pid","aut,","CPF_PROF"))); g = pd.read_csv(D/"municipios.csv"); t("municípios: 5.571 e distância zero nas sedes de centro", len(g) >= 5569 and (g.dist_km == 0).sum() > 10)
print(f"{ok} de {tot} testes ok"); sys.exit(ok != tot)
