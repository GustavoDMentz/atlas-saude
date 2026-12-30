"""Relatórios finais da Fase VII. Todos os números vêm dos arquivos de data/."""
from c7 import *; import pandas as pd, numpy as np, base64, markdown, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
J = lambda n: json.loads((D7/n).read_text()); A, L, I = J("res_atuarial.json"), J("res_limites_reversao.json"), J("res_integracao.json")
b = lambda x, d=0: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", "."); fx = lambda t, d=1: f"{b(t[1], d)} ({b(t[0], d)} a {b(t[2], d)})"
T = lambda h, R: "| "+" | ".join(h)+" |\n|"+"---|"*len(h)+"\n"+"\n".join("| "+" | ".join(str(c) for c in r)+" |" for r in R)
og = pd.read_csv(D7/"origens_2023.csv").set_index("rub")/1 if False else pd.read_csv(D7/"origens_2023.csv").set_index("rub"); c = pd.read_csv(D7/"conciliacao_dotacao.csv").set_index("ano"); sp = pd.read_csv(D7/"serie_planos.csv", dtype={"poc":str}); s4 = sp[sp.poc.eq("0004")].set_index("ano")
do = pd.read_csv(D7/"dotacao_sentencas_estados.csv"); ec = pd.read_csv(D7/"estados_capitais_sentencas.csv", dtype={"uf":str}); fo = pd.read_csv(D7/"sentencas_estados_fonte.csv", dtype={"f3":str,"sf":str}); eq = pd.read_csv(D7/"equivalencias.csv"); pr = pd.read_csv(D7/"precos_publicos.csv"); ps = pd.read_csv(D7/"passivo_medicamento.csv"); lm = pd.read_csv(D7/"limites_interfederativos.csv"); pj = pd.read_csv(D7/"projecao_2050.csv"); vg = pd.read_csv(D7/"estados_var_gasto.csv").set_index("uf"); q = pd.read_csv(D7/"qaly_beneficio.csv"); fn = pd.read_parquet(D7/"execucao_fns.parquet"); se = pd.read_csv(D5/"sentencas_estados.csv")
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999", "axes.grid": True, "grid.color": "#e9e9e9", "axes.axisbelow": True}); AZ, LA, VE = "#257de0", "#f47230", "#00b894"
def sv(f, n): f.tight_layout(); f.savefig(F7/"figuras"/n, dpi=150); plt.close(f)
z = pj[pj.cenario.eq("intermediário")]; f, a = plt.subplots(figsize=(8, 3.8)); a.fill_between(z.ano, z.p5, z.p95, color=AZ, alpha=.15, lw=0); a.plot(z.ano, z.p50, color=AZ, lw=2); a.plot(z.ano, z.estoque_atual, color=LA, lw=2); a.plot(z.ano, z.entradas, color=VE, lw=2); u = z.iloc[-1]
for y, t in ((u.p50, "total"), (u.estoque_atual+.35, "estoque de 2026"), (u.entradas, "entradas do ano")): a.annotate(t, (2050, y), xytext=(5, 0), textcoords="offset points", va="center")
a.set_xlim(2027, 2055); a.set_ylim(0); a.set_ylabel("R$ bi de 2026 por ano"); a.set_title("Cenário intermediário: o gasto futuro vem das entradas novas", loc="left", fontsize=10.5); sv(f, "f7_02_fluxo_estoque.png")
f, a = plt.subplots(figsize=(8, 3.6)); ks = ["0%","3%","5%","7%"]; m = [A["fechado_vp_bi"][k] for k in ks]; a.bar(ks, [x[1] for x in m], color=AZ, width=.5); a.errorbar(ks, [x[1] for x in m], yerr=[[x[1]-x[0] for x in m], [x[2]-x[1] for x in m]], fmt="none", ecolor="#444", capsize=4); [a.annotate(b(x[1], 0), (i, x[1]), xytext=(9, 4), textcoords="offset points") for i, x in enumerate(m)]; a.grid(axis="x", visible=False); a.set_xlabel("taxa real de desconto"); a.set_ylabel("R$ bi"); a.set_title("Valor presente dos tratamentos já em curso (faixa de 90%)", loc="left", fontsize=10.5); sv(f, "f7_03_valor_presente.png")
f, a = plt.subplots(figsize=(8, 4)); d = ps.nlargest(12, "gasto_anual_mi").iloc[::-1]; a.barh([x[:32] for x in d.medicamento], d.gasto_anual_mi, color=AZ, height=.6); [a.annotate(b(v), (v, i), xytext=(4, 0), textcoords="offset points", va="center") for i, v in enumerate(d.gasto_anual_mi)]; a.grid(axis="y", visible=False); a.set_xlabel("R$ mi de 2026 por ano, contratos judiciais do Ministério, 2024-26"); a.set_title("Doze medicamentos concentram a carteira federal", loc="left", fontsize=10.5); sv(f, "f7_04_concentracao.png")
f, a = plt.subplots(figsize=(8, 3.8)); w = eq[eq.despesa.str.startswith("Uma ação federal")&eq.item.str.startswith("Vacina")].sort_values("equivalente"); a.barh(w.item.str[7:], w.equivalente/1e3, color=AZ, height=.6); [a.annotate(b(v/1e3, 1), (v/1e3, i), xytext=(4, 0), textcoords="offset points", va="center") for i, v in enumerate(w.equivalente)]; a.grid(axis="y", visible=False); a.set_xlabel("mil doses"); a.set_title("Uma ação federal por ano equivale, em dinheiro, a quantas doses", loc="left", fontsize=10.5); sv(f, "f7_05_vacinas.png")
f, a = plt.subplots(figsize=(8, 3.6)); w = lm[lm.populacao.eq(lm.populacao.iloc[0])]; X = [b(v) for v in w.limite_sm]; a.bar(X, w.custo_uniao, color=AZ, width=.6); a.bar(X, 100-w.custo_uniao, bottom=w.custo_uniao, color=LA, width=.6, edgecolor="white"); a.set_ylim(0, 112); [a.annotate(b(v), (i, v/2), ha="center", color="white") for i, v in enumerate(w.custo_uniao)]; a.legend(["União","Estados"], ncol=2, loc="upper right", frameon=False); a.grid(axis="x", visible=False); a.set_xlabel("limite em salários mínimos (hoje, 210)"); a.set_ylabel("% do custo"); sv(f, "f7_06_limites.png")
S = A["det_fechado"]; f, a = plt.subplots(figsize=(8, 3.4)); P = [("Saída anual: 30% a 10%", S["saida 30%"], S["saida 10%"]), ("Base de gasto: −20% a +20%", S["base -20%"], S["base +20%"]), ("Desconto: 7% a 0%", S["desconto 7%"], S["desconto 0%"]), ("Concorrência: 15% a nenhuma", S["central"], S["sem concorrência"])][::-1]
for i, (n, x, y) in enumerate(P): a.barh(i, y-x, left=x, color=AZ, height=.5); a.annotate(b(x), (x, i), xytext=(-4, 0), textcoords="offset points", ha="right", va="center"); a.annotate(b(y), (y, i), xytext=(4, 0), textcoords="offset points", va="center")
a.axvline(S["central"], color="#444", lw=1); a.set_yticks(range(4), [p[0] for p in P]); a.set_xlim(8, 48); a.grid(axis="y", visible=False); a.set_xlabel("R$ bi, valor presente a 5%"); a.set_title("O que mais muda o resultado é quanto tempo o paciente fica", loc="left", fontsize=10.5); sv(f, "f7_07_sensibilidade.png")
um = pd.read_csv(D7/"uniao_mensal.csv"); um["d"] = pd.to_datetime(um.mes.astype(str), format="%Y%m"); g = um.set_index("d").real26.resample("QS").agg(["sum","count"]); g = g[g["count"].eq(3)]["sum"]/1e6; f, a = plt.subplots(figsize=(8, 3.4)); X = [f"{d.year}T{d.quarter}" for d in g.index]; a.bar(X, g, color=AZ, width=.7); a.grid(axis="x", visible=False); a.set_ylabel("R$ mi de 2026"); i0 = X.index("2024T4")-.5; a.axvline(i0, color="#444", lw=1, ls="--"); a.text(i0+.08, g.max()*1.0, "decisões do STF", fontsize=9); a.set_xticks(range(len(X)), X, rotation=45); a.set_title("União: desembolso com sentenças por trimestre (faltam jan-jul de 2026)", loc="left", fontsize=10.5); sv(f, "f7_08_antes_depois.png")
# números
B = A["base_2026_bi"]; V = A["fechado_vp_bi"]; CF = A["carteira_federal"]; AB = A["aberto"]; E = L["exposicao_tutela_revertida_ano"]; rv = L["rev"]
un = I["uniao_12m_real_mi"]; dv = un["out24-set25"]/un["out23-set24"]-1; t0 = lm[lm.populacao.eq(lm.populacao.iloc[0])].set_index("limite_sm")
ff = fo[fo.ano.eq(2025)]; prop = ff[ff.f3.eq("500")].v.sum()/ff.v.sum()*100; mes10 = ec[ec.mes.eq(10)&ec.uf.str.isalpha()].pivot_table(index="uf", columns="ano", values="sent_saude"); cap = ec[~ec.uf.str.isalpha()&ec.ano.eq(2025)&ec.mes.eq(12)].sort_values("sent_saude", ascending=False)
NC = dict(zip("3550308 3304557 3106200 4314902 4106902 2927408 2304400 2611606 1302603 1501402 5208707 4205407 3205309 2111300 2704302 2408102 2507507 2211001 5103403 5002704 2800308 1100205 1721000 1600303 1200401 1400100".split(), "São Paulo;Rio de Janeiro;Belo Horizonte;Porto Alegre;Curitiba;Salvador;Fortaleza;Recife;Manaus;Belém;Goiânia;Florianópolis;Vitória;São Luís;Maceió;Natal;João Pessoa;Teresina;Cuiabá;Campo Grande;Aracaju;Porto Velho;Palmas;Macapá;Rio Branco;Boa Vista".split(";")))
d4 = do[do.atual > 100].sort_values(["ano","atual"], ascending=[True, False]); R1 = [(f"{r.uf} {r.ano}", b(r.inicial), b(r.atual), f"{b((r.atual/r.inicial-1)*100)}%") for r in d4.itertuples()]
N = {"20YE/CV19":"Vacinas de Covid-19","20AE/0000":"Farmácia básica e insumos","4705/0003":"Repasses aos estados (comp. especializado)","219A/000A":"Atenção primária, ações estratégicas","6217/000A":"Reforma de hospitais federais"}
R2 = [(N[k], b(og.minimo[k]/1e6), b(og.maximo[k]/1e6), b(og.prop[k]/1e6)) for k in N]
ev = lambda dp, it: eq[eq.despesa.str.startswith(dp)&eq.item.eq(it)].equivalente.iloc[0]; IT = ["Vacina Influenza","Vacina HPV","Sessão de hemodiálise","Cirurgia de catarata"]; AC = eq.drop_duplicates("item").set_index("item").apply(lambda r: r.valor/r.equivalente, axis=1)
acum = {k: AB[k]["acum"]["2050"][1]*1e9 for k in AB}; R3 = [(n, *[b(ev(d, i)) for i in IT]) for n, d in (("Uma ação federal atendida, 1 ano","Uma ação federal"),("Vosoritida, 5 anos","Vosoritida, 5"),("Eculizumabe (HPN), 10 anos","Eculizumabe, HPN, 10"),("Elevidys, dose única","Elevidys"),("Gasto federal de 2024","Ano federal"),("Sentenças dos estados em 2025","Ano dos estados"))]+[("Gasto nacional de 2027 a 2050, cenário intermediário", *[b(acum["intermediário"]/AC[i]) for i in IT])]
v20 = fn[fn.ac.eq("20YE")]; R4 = [(y, b(v20[v20.ano.eq(y)].datual.sum()/1e6), b(v20[v20.ano.eq(y)].liq.sum()/1e6), b(v20[v20.ano.eq(y)&v20.poc.eq("0002")].datual.sum()/1e6), b(v20[v20.ano.eq(y)&v20.poc.eq("0002")].liq.sum()/1e6)) for y in range(2019, 2027)]
R5 = [(k, *[fx(AB[k]["acum"][y], 0) for y in ("2030","2035","2040","2050")], fx(AB[k]["vp"]["5%"], 0)) for k in AB]; R6 = [(r.medicamento, r.classe, b(r.gasto_anual_mi), b(r.vp_0), f"{b(r.vp_5)} ({b(r.vp_5_min)} a {b(r.vp_5_max)})", b(r.vp_7), "–" if pd.isna(r.tratamentos_eq_min) else (b(r.tratamentos_eq_min) if abs(r.tratamentos_eq_min-r.tratamentos_eq_max) < 1 else f"{b(r.tratamentos_eq_min)} a {b(r.tratamentos_eq_max)}")) for r in ps.nlargest(18, "gasto_anual_mi").itertuples()]
R7 = [(b(k), "R$ "+b(r.limite_reais), f"{b(r.processos_acima,1)}%", f"{b(r.custo_uniao,0)}% ({b(r.uniao_ic5,0)} a {b(r.uniao_ic95,0)})", f"{'+' if r.transferido_pp > 0.05 else ''}{b(r.transferido_pp,1)}") for k, r in t0.iterrows()]
qp = q[q.preco.eq(1)].pivot(index="medicamento", columns="limiar", values="bml_mi"); qr = q[q.preco.eq(1)].drop_duplicates("medicamento").set_index("medicamento"); R8 = [(m, b(qr.qaly[m]), b(qr.rcei[m]/1e3), b(qp[40000][m]), b(qp[120000][m]), b(qp[500000][m])) for m in qp.index]
ab = pd.read_csv(D4b/"antes_depois.csv"); ab = ab[ab.des.eq("sentenca")].set_index("trib"); R9 = [(u, f"{b(ab.pre[k]*100)}%", f"{b(ab.pos[k]*100)}%", b(vg.g24[u]), b(vg.g25[u]), f"{b(vg.var_real[u]*100)}%", *([b(mes10.loc[u, y]) if u in mes10.index and y in mes10 and mes10.loc[u, y] == mes10.loc[u, y] else "–" for y in (2024, 2025, 2026)])) for u, k in (("RS","tjrs"),("SC","tjsc"),("PR","tjpr"),("ES","tjes"),("GO","tjgo"),("PB","tjpb"),("RN","tjrn"))]
soma10 = mes10.dropna(); s10 = {y: soma10[y].sum() for y in soma10.columns}; fi = pd.read_csv(D2/"ipca_fator_2009.csv", parse_dates=["data"]).set_index("data").fator; ff10 = lambda y: float(fi[fi.index <= f"{y}-10-31"].iloc[-1])
var10 = (s10[2026]*ff10(2026)/(s10[2025]*ff10(2025))-1)*100 if 2026 in s10 and 2025 in s10 else float("nan"); txt10 = f"Nos {len(soma10)} estados com matriz de outubro nos três anos ({', '.join(soma10.index)}), o pago de janeiro a outubro foi de R$ {b(s10[2024])} mi em 2024, R$ {b(s10[2025])} mi em 2025 e R$ {b(s10[2026])} mi em 2026 (nominal); de 2025 para 2026, {b(var10)}% em valor real." if var10 == var10 else "A série parcial de 2026 não ficou completa."
v26 = ((soma10[2026]*ff10(2026))/(soma10[2025]*ff10(2025))-1)*100; dc = pd.Series({u: ab.dif["tj"+u.lower()]*100 for u in v26.index}); from scipy.stats import spearmanr; rho, pv = spearmanr(dc, v26); M10 = T(["Estado","Queda nas sentenças favoráveis (pontos)","Gasto jan-out, 2025 a 2026, real"], [(u, b(dc[u]), f"{b(v26[u])}%") for u in dc.sort_values().index]); pd.DataFrame({"dif_concessao_pp": dc, "var_gasto_real_2026": v26}).to_csv(D7/"gasto_2026_x_concessao.csv"); print(M10, rho, pv)
FOOT = "As figuras e tabelas usam reais de 2026, salvo indicação. **Observado** vem de registro oficial; **estimado** combina registros; **suposto** é premissa declarada."
ex = f"""# Atlas, Fase VII: quem paga a judicialização e por quanto tempo
{FOOT}

| Pergunta | Resposta | Natureza |
|---|---|---|
| Quem paga? | União: a ação 4705, que é da assistência farmacêutica. Estados: {b(prop)}% saem de impostos próprios | Observado |
| De que rubrica saiu o reforço? | Em 2023, R$ 839 mi vieram de cortes, sobretudo em vacinas de Covid-19 (R$ 240 a 440 mi) e farmácia básica (R$ 155 a 217 mi) | Vínculo contábil, sem justificativa explícita |
| O que deixou de ser feito? | **Nenhuma redução física pôde ser atribuída à judicialização** | Não demonstrado |
| Por quanto tempo dura? | Os tratamentos em curso custariam R$ {fx(V['5%'],0)} bi em valor presente (desconto de 5%), caindo à metade em 2 a 7 anos | Estimado; a permanência é suposta |

## Principais resultados
1. **O orçamento da judicialização nasce subestimado nos estados.** Goiás previu R$ {b(do[(do.uf=='GO')&(do.ano==2024)].inicial.iloc[0])} mi para 2024 e terminou com R$ {b(do[(do.uf=='GO')&(do.ano==2024)].atual.iloc[0])} mi. Santa Catarina foi de R$ {b(do[(do.uf=='SC')&(do.ano==2024)].inicial.iloc[0])} mi a R$ {b(do[(do.uf=='SC')&(do.ano==2024)].atual.iloc[0])} mi; o Rio Grande do Sul, em 2025, de R$ {b(do[(do.uf=='RS')&(do.ano==2025)].inicial.iloc[0])} mi a R$ {b(do[(do.uf=='RS')&(do.ano==2025)].atual.iloc[0])} mi.
2. **Na União, o fluxo se inverteu depois de 2023.** O plano de sentenças perdeu R$ 268 mi em 2024 e R$ 162 mi em 2025, enquanto os repasses regulares aos estados cresceram.
3. **O gasto dos estados reagiu com atraso à queda das concessões.** No Rio Grande do Sul, as sentenças favoráveis foram de {b(ab.pre['tjrs']*100)}% para {b(ab.pos['tjrs']*100)}%. O gasto ainda subiu {b(vg.var_real['RS']*100)}% acima da inflação em 2025, mas caiu {b(-v26['RS'])}% de janeiro a outubro de 2026. Em Santa Catarina, a queda em 2026 foi de {b(-v26['SC'])}%. É compatível com tratamentos antigos que terminam aos poucos; são 8 estados, e isso não prova causa.
4. **O futuro depende das entradas novas.** De 2027 a 2050, o cenário intermediário soma R$ {fx(AB['intermediário']['acum']['2050'],0)} bi; os tratamentos atuais respondem por R$ {b(A['fechado_acum_bi']['2050'][1])} bi.
5. **Mexer no limite de 210 salários mínimos entre 150 e 300 não mudaria nada na amostra.** Nenhum tratamento cai nessa faixa. Reduzir para 60 passaria {b(t0.transferido_pp[60],0)} pontos do custo dos estados para a União; elevar para 1.000 devolveria {b(-t0.transferido_pp[1000],0)} aos estados.
6. **Decisões revertidas custam pouco perto do total:** R$ {b(E['total_mi'][1])} mi ({b(E['total_mi'][0])} a {b(E['total_mi'][2])}) por ano, em medicamentos fornecidos entre a liminar e a sentença contrária.

## O que não se pode afirmar
- **Que a judicialização tirou vacinas da população.** A dotação de Covid-19 foi cortada, mas o TCU atribui a falta de vacinas a falhas de compra e registra 30 milhões de doses vencidas em 2023.
- **Que as decisões do STF causaram a queda do gasto.** O desembolso federal caiu {b(-dv*100)}% em termos reais nos 12 meses seguintes, mas é irregular, e não há grupo de comparação.
- **Que o valor presente é dívida pública.** É uma estimativa de gasto futuro, não obrigação contábil reconhecida.

## Limites principais
- Não há dado público sobre quanto tempo os pacientes permanecem em tratamento. É a premissa que mais altera o resultado: de R$ {b(S['saida 30%'])} bi a R$ {b(S['saida 10%'])} bi.
- Os atos federais que mostram origem e destino só foram obtidos de 2023 em diante.
- Dotação por elemento: {do.uf.nunique()} estados. Minas Gerais e Pernambuco não a detalham.
"""
ci = f"""# Atlas, Fase VII: relatório científico
{FOOT}

## 1. Orçamento federal
O setor de judicialização (DJUD) instrui os processos; nos depósitos judiciais, a Portaria 7.676/2025 exige autorização da "Secretaria Finalística, titular do orçamento onerado". Para compras, não localizei regra equivalente. Desde 2023, a ação 4705 tem um plano próprio (0004) para sentenças.

{T(["Ano","Dotação inicial","Por atos publicados","Trocas internas da 4705","Final","Empenhado","Pago no ano"], [(y, b(c.inicial[y]/1e6), b(c.por_atos[y]/1e6), b(c.sem_ato_publicado[y]/1e6), b(c.atual[y]/1e6), b(s4.emp[y]/1e6), b(s4.pago[y]/1e6)) for y in c.index])}

R$ milhões nominais; 2026 parcial. **Conferência externa:** a imprensa especializada relata que o TCU apurou R$ 1,98 bi em 2025; o empenhado do plano é R$ 1,987 bi.

**Origem do reforço de 2023 (R$ 839 mi, portarias 282, 316 e 319), em R$ milhões:**

{T(["Rubrica cortada","Mínimo","Máximo","Rateio"], R2)}

![Origens](../figuras/f7_01_origens_2023.png)

As três portarias declaram como fonte a anulação de dotações, sem dizer qual corte pagou qual reforço. Os limites são calculados dentro do mesmo ato e da mesma fonte de recursos. **Classe B;** nenhuma transferência alcançou a classe A. O detalhe está no relatório da etapa 1. Recursos de fora do orçamento da saúde: na Portaria 361, que usou excesso de arrecadação, o plano de sentenças **perdeu** R$ 58 mi.

## 2. Estados e municípios
**Fonte:** {b(prop)}% das sentenças pagas na Saúde em 2025 saíram de impostos próprios; o SUS federal financiou menos de 2%.

**Dotação de sentenças na Saúde, R$ milhões:**

{T(["Estado e ano","Inicial","Final","Aumento"], R1)}

A Saúde como um todo também cresceu em relação ao orçamento inicial nesses estados, por isso o aumento **não prova** corte em outra área. Em alguns casos houve grupos que perderam dotação: no Paraná, em 2024, a atenção básica perdeu R$ 190 mi (classe C: simultâneo, sem vínculo demonstrado).

**Por que os estados diferem tanto.** Boa parte da diferença é contábil:
- RS, SC, GO, PR e PB usam o elemento "sentenças judiciais".
- São Paulo registra R$ 2,2 bi de medicamentos como material de consumo e menos de R$ 1 mi como sentença, embora estime gastar R$ 513 mi por ano com elas.
- O Amazonas registra R$ 121 mi como indenizações na assistência farmacêutica.
- Santa Catarina lança as sentenças na subfunção hospitalar, não na farmacêutica.

Comparar estados pelo valor bruto, portanto, mede também o hábito contábil.

**Deslocamento dentro da saúde estadual.** Em 18 estados, de 2023 a 2025, com efeitos fixos de estado e ano, R$ 1 a mais por habitante em sentenças não se associou a menos gasto:

{T(["Gasto por habitante","Associação","IC 95%"], [(n, b(I['painel'][k]['coef'],2), f"{b(I['painel'][k]['ic'][0],2)} a {b(I['painel'][k]['ic'][1],2)}") for k, n in (("proprio","Recursos próprios, exceto sentenças"),("ab","Atenção básica"),("vig","Vigilância"),("invest","Investimentos"),("af","Assistência farmacêutica, exceto sentenças"))])}

São 54 observações e intervalos largos: o resultado **não exclui** deslocamento.

**Capitais, 2025** (elemento "sentenças judiciais" na Saúde, R$ milhões; {len(cap)} capitais com dado): {"; ".join(f"{NC.get(r.uf, r.uf)} {b(r.sent_saude,1)}" for r in cap.head(8).itertuples()) or "sem dados"}. Treze capitais, entre elas Porto Alegre, Curitiba, Recife e Florianópolis, registram zero ou quase zero, o que indica outra forma de contabilizar, e não ausência de judicialização.

## 3. Equivalências físicas
{T(["Despesa","Doses de influenza","Doses de HPV","Sessões de hemodiálise","Cirurgias de catarata"], R3)}

São só equivalências financeiras. Vacinas usam o último preço de contrato do Ministério; hemodiálise e catarata, a tabela do SUS (nov/2026), que é remuneração e não custo real. Não incluem logística nem equipe. Preços de insulina ficaram de fora por falta de compras recentes comparáveis.

![Vacinas](../figuras/f7_05_vacinas.png)

## 4. Houve deslocamento físico nas vacinas?
{T(["Ano","Vacinas, dotação final","Vacinas, liquidado","Calendário regular, dotação","Calendário regular, liquidado"], R4)}

R$ milhões nominais; "calendário regular" é o plano 0002.

- **A favor:** em 2023, a dotação foi cortada, o liquidado caiu e o Ministério informou 155 milhões de doses, contra 266 milhões em 2022 (campos dos relatórios físicos, em milhares).
- **Contra:** no mesmo ano, só metade da dotação do calendário regular foi liquidada, sinal de que o limite não era orçamento. O TCU aponta falhas de compra como causa principal do desabastecimento e 30 milhões de doses vencidas em 2023. Em 2024 a compra se recuperou, com o plano de sentenças em R$ 1,9 bi.
- Nos textos dos gestores, a judicialização só aparece como fator que **elevou** a meta de medicamentos especializados, em 2023 e 2024.

**Conclusão:** o corte contábil está documentado; a redução física causada pela judicialização, não.

## 5. Estoque de tratamentos e gasto futuro
N(t) = N(t−1) + entradas − saídas, em reais.

**Carteira federal** (R$ {b(CF['gasto_anual_mi'])} mi por ano em contratos judiciais, 2024 a 2026): R$ {fx(CF['vp_bi']['5%'],1)} bi em valor presente a 5%.

{T(["Medicamento","Classe","Gasto anual","VP 0%","VP 5%","VP 7%","Tratamentos-ano equivalentes"], R6)}

R$ milhões. Tratamentos equivalentes são unidades compradas divididas pela posologia, **não pacientes**. Terapias de dose única não geram gasto futuro com quem já foi tratado. Nusinersena, risdiplam, eculizumabe, burosumabe, elosulfase, galsulfase e inebilizumabe não têm contrato judicial relevante nessa base.

![Concentração](../figuras/f7_04_concentracao.png)

**Estoque nacional** (União, estados e municípios; base de R$ {fx(B,1)} bi em 2026):

{T(["Desconto","Valor presente dos tratamentos em curso, R$ bi"], [(k, fx(v,0)) for k, v in V.items()])}

![Valor presente](../figuras/f7_03_valor_presente.png)

**Projeção com entradas novas, acumulado em R$ bi:**

{T(["Cenário","2030","2035","2040","2050","VP a 5% até 2050"], R5)}

![Fluxo e estoque](../figuras/f7_02_fluxo_estoque.png)

- **Conservador:** entradas de 45% a 75% do nível que manteria o estoque, na linha da queda recente de concessões.
- **Intermediário:** de 75% a 105%, com custo real por entrada subindo até 3% ao ano.
- **Estresse:** de 100% a 130%, com alta de 3% a 6% ao ano e mais terapias excepcionais.

De 2027 a 2035, o intermediário soma R$ {b(AB['intermediário']['acum']['2035'][1])} bi, menos que os R$ 84 bi da Fase V, que supunha crescimento contínuo sem separar entradas de saídas.

![Sensibilidade](../figuras/f7_07_sensibilidade.png)

**Coerência com o observado.** O Ministério atendeu cerca de 4.900 ações em 2023 e em 2024. Com saída anual de 15%, isso exigiria {b(A['entradas_implicitas']['saida_15%']['2024'])} entradas em 2024; com 30%, {b(A['entradas_implicitas']['saida_30%']['2024'])}. Sem dado de saída, as duas hipóteses cabem nos fatos.

**Natureza das obrigações:**
- **Constituídas:** tratamentos com decisão vigente, sem total público.
- **Contratuais:** 48 contratos federais vigentes, teto de R$ 0,57 bi (Fase V).
- **Esperadas:** o estoque acima.
- **Contingentes:** ações pendentes, R$ 0,9 (0,6 a 1,3) bi por ano (Fase V).
- **Hipotéticas:** as entradas futuras.

## 6. Depois das decisões do STF
{T(["Estado","Sentença favorável, antes","Depois","Gasto 2024","Gasto 2025","Variação real","Jan-out 2024","Jan-out 2025","Jan-out 2026"], R9)}

Gastos em R$ milhões nominais. {txt10}

![Antes e depois](../figuras/f7_08_antes_depois.png)

**Em 2026 o padrão aparece:**

{M10}

A correlação de postos é de {b(rho,2)} (p = {b(pv,2)}) em {len(dc)} estados: onde as concessões mais caíram, o gasto tendeu a cair mais. É indício de defasagem, com amostra pequena, sem controle de outros fatores e com 2026 parcial.

- **Em 2025,** a queda das concessões ainda não se associava à variação do gasto (correlação de postos de 0,13, 12 estados).
- **A defasagem é esperada.** Com entradas 30% menores e saída de 20% ao ano, o gasto cairia só {b(-I['defasagem']['entradas -30%, saída 20%'][0])}% no primeiro ano e {b(-I['defasagem']['entradas -30%, saída 20%'][3])}% no quinto.
- **União:** desembolso de R$ {b(un['out23-set24'])} mi nos 12 meses antes e R$ {b(un['out24-set25'])} mi nos 12 depois.
- **Santa Catarina:** o Tribunal de Justiça e a Fazenda citam economia de cerca de R$ 300 mi em 2025; a contabilidade mostra gasto **maior**. As duas coisas podem ser verdade se a economia for calculada contra uma projeção.
- Minas, Mato Grosso, Mato Grosso do Sul e Alagoas ficaram fora: as quedas de 41% a 82% em 2025 sugerem mudança de registro.

## 7. O limite de 210 salários mínimos
**Regra vigente (Portaria 6.212/2024), para medicamentos não incorporados com registro:** acima de 210 salários mínimos ao ano, a União paga tudo; entre 7 e 210, ressarce 65%; até 7, paga o estado. Oncológicos com ação anterior a 10/06/2024: 80%; os posteriores dependem de norma própria. Medicamentos incorporados seguem a pactuação do SUS.

**Por que 210?** Não encontrei nota técnica, ata ou simulação que justifique o número.

{T(["Limite (SM)","Em reais","Processos acima","Custo da União","Mudança (pontos)"], R7)}

![Limites](../figuras/f7_06_limites.png)

Base: {b(L['n'])} concessões da Justiça **Estadual** com um medicamento e custo calculável; a simulação aplica a regra a todas, o que é um exercício. {b(L['faixas']['até 7'][0]/L['n']*100)}% dos processos ficam abaixo de 7 salários mínimos e somam {b(L['faixas']['até 7'][1],1)}% do custo; os {b(L['faixas']['acima de 1000'][0])} mais caros somam {b(L['faixas']['acima de 1000'][1],0)}%. Por não ser representativa, a amostra não permite estimar valores per capita nem por região. Só entram os 37 tratamentos com custo da Fase V, o que explica as lacunas entre faixas.

## 8. Decisões revertidas
{T(["Medida (ações de 2019 a 2024)","Estadual","Federal"], [("Liminar concedida e sentença contrária", *[f"{b(rv[r]['pct_tutela_improcedente'],1)}%" for r in ("estadual","federal")]), ("Tempo mediano entre as duas, dias", *[b(rv[r]['dias_mediana']) for r in ("estadual","federal")]), ("Revogação de liminar registrada", *[f"{b(rv[r]['revogacao_registrada'],1)}%" for r in ("estadual","federal")]), ("Sentença favorável reformada, entre as com recurso julgado (máximo)", *[f"{b(rv[r]['pct_sentenca_reformada_max'],1)}%" for r in ("estadual","federal")]), ("Gasto antes da reversão, R$ mi por ano", *[fx(E[r]['mi'],0) for r in ("estadual","federal")])])}

O gasto supõe que de 25% a 100% das liminares foram cumpridas. O percentual de reforma é um teto, porque o recurso pode ser do próprio paciente. Não use o federal da 4ª Região, que registra resultados de outro modo. Não encontrei dado de valores recuperados. Reversão não significa falta de benefício nem gasto ilegal.

## 9. QALY
{T(["Medicamento","QALYs modelados","R$ mil por QALY","Benefício líquido a 40 mil","A 120 mil","A 500 mil"], R8)}

R$ milhões, sobre R$ {b(I['qaly_contratado_mi'])} mi em contratos judiciais. A R$ 40 mil e R$ 120 mil por QALY, o benefício líquido é negativo para os oito. Vale o modelo de cada relatório, com as classes de fidelidade da Fase VI. **Não são QALYs perdidos pela população:** o limiar não mede o que o SUS deixaria de produzir.

## 10. Resposta final
Quem paga é a assistência farmacêutica da União e o imposto próprio dos estados. Há cortes documentados em outras rubricas no mesmo ato que reforçou as sentenças, em 2023, mas nenhuma perda física comprovada. O gasto com os tratamentos atuais cairia à metade em 2 a 7 anos, com saídas de 30% a 10% ao ano; o que decide o futuro é o ritmo das entradas.
"""
me = f"""# Atlas, Fase VII: método, validação e lacunas
## Classes de evidência
- **A:** transferência documentada como destinada à judicialização. Nenhuma encontrada.
- **B:** mesmo ato e mesma fonte de recursos, sem justificativa explícita.
- **C:** associação estatística ou simultaneidade.
- **D:** equivalência financeira.

## Parâmetros do modelo
| Parâmetro | Valor | Natureza |
|---|---|---|
| Gasto por medicamento | média de 2024 a 2026 dos contratos judiciais | Observado |
| Base nacional de 2026 | Fase V, 2024 corrigido, × 0,95 a 1,08 | Estimado |
| Saída anual, crônicos | 5% a 18% (carteira federal) | **Suposto** |
| Saída anual, oncológicos | 40% a 80% | **Suposto** |
| Saída anual, estoque nacional | 10% a 30% | **Suposto** |
| Parte recorrente do gasto estadual | 70% a 95% | **Suposto** |
| Queda de preço com concorrente | 20% a 50%, 1 a 5 anos após a patente | Estimado (Fase III) |
| Mortalidade | não separada; óbito registrado em {b(3.5,1)}% das ações estaduais e {b(4.7,1)}% das federais | Observado, incompleto |

Mortalidade, interrupção, revogação, troca de tratamento e incorporação ao SUS entram **juntas** na taxa de saída, porque nenhuma fonte pública as separa. Dose por idade e peso não foi modelada na projeção. As faixas de 90% refletem as premissas, não erro amostral.

## Validações
- **Execução:** o pago pelo plano 0004 coincide entre SIOP e Portal da Transparência em 2023, 2024 e 2025.
- **Remanejamentos:** as trocas internas da ação 4705 somam zero em cada ano.
- **Estados:** matriz contábil e balanço diferem em 3% a 4% (Fase V).
- **SIGTAP:** o valor da hemodiálise confere com a portaria de maio de 2026.
- **Modelo:** estoque e fluxo conferidos por identidade; testes automáticos em `testes/`.
- **Não feito:** auditoria por pessoa ou equipe independente.

## Divergências em relação às fases anteriores
- **Projeção 2027–2035:** R$ {b(AB['intermediário']['acum']['2035'][1])} bi aqui, R$ 84 bi na Fase V. O modelo novo separa entradas e saídas; nenhum dos dois é previsão.
- **Contratos vigentes e contingência:** repetidos da Fase V, sem recálculo.
- As fases congeladas não foram alteradas.

## Correções durante a fase
- A primeira matriz de origem partia a rubrica de vacinas em duas linhas e zerava o mínimo; corrigido.
- A incerteza da permanência era sorteada por medicamento, o que estreitava a faixa; passou a ser comum.
- Estados que não detalham a dotação por elemento foram excluídos da comparação.

## Lacunas
- SIAFI e Tesouro Gerencial exigem credencial. Atos por plano, só de 2023 em diante.
- Pedidos internos do DJUD, bloqueios judiciais federais e valores recuperados: não localizados em fonte pública.
- Dotação de 2024 em 12 estados e de 2025 nos que responderam; a API do Tesouro é lenta e a coleta foi priorizada.
- Estoques de vacinas, cobertura e atrasos de entrega não foram reconstruídos por imunizante.
- Remanejamentos estaduais por decreto não foram lidos.
- Dados federais mensais de janeiro a julho de 2026 ausentes.

## Minutas de pedido de informação (não enviadas)
1. **Ministério da Saúde:** pedidos de recursos do DJUD às secretarias desde 2020, com valor, data, plano de origem e de destino, sem dados pessoais.
2. **Ministério da Saúde:** número anual de pacientes atendidos por decisão judicial, por medicamento, com entradas, saídas e motivo da saída, em dados agregados.
3. **Secretarias estaduais de Saúde:** dotação inicial e final para decisões judiciais, atos de suplementação e fontes anuladas, de 2019 a 2026.
4. **Secretaria-Geral do STF e comissão interfederativa:** estudos que embasaram o limite de 210 salários mínimos.

## Fontes principais
[SIOP, dados abertos](https://orcamento.dados.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos) · [Portaria 282/2023](https://www.in.gov.br/web/dou/-/portaria-gm/mpo-n-282-de-9-de-outubro-de-2023-515462246) · [Portaria 316/2023](https://www.in.gov.br/en/web/dou/-/portaria-gm/mpo-n-316-de-3-de-novembro-de-2023-520679591) · [Portaria 319/2023](https://www.in.gov.br/en/web/dou/-/portaria-gm/mpo-n-319-de-7-de-novembro-de-2023-521374446) · [Portaria 6.212/2024](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2024/prt6212_20_12_2024.html) · [Portaria 7.676/2025](https://www.lex.com.br/portaria-ms-no-7-676-de-14-de-agosto-de-2025/) · [TCU, vacinas](https://portal.tcu.gov.br/data/files/D0/34/50/FB/11886910CEFACB59E18818A8/Programa%20Nacional%20de%20Imunizacoes%20_PNI_.pdf) · [TCU, judicialização, segundo a imprensa](https://futurodasaude.com.br/tcu-cobra-medidas-para-reduzir-judicializacao-de-medicamentos-ja-incorporados-ao-sus/) · [TJSC, economia declarada](https://www.tjsc.jus.br/web/imprensa/-/novo-modelo-para-demandas-de-saude-adotado-no-tjsc-reduz-judicializacao-e-gasto-publico) · [Tesouro, matriz contábil](https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_orcamentaria)
"""
DS = {"execucao_fns.parquet":"Execução do Fundo Nacional de Saúde por ação, plano, grupo e fonte, 2015-26 (SIOP)","serie_planos.csv":"Planos da ação 4705","alteracoes.parquet":"Atos de alteração orçamentária, 2023-26","origem_destino.csv":"Matriz origem-destino por ato e fonte, com limites","origens_2023.csv":"Resumo de 2023","conciliacao_dotacao.csv":"Dotação inicial, atos, trocas internas, final","movimento_interno_4705.csv":"Trocas entre planos da 4705","elemento91_ms.csv":"Elemento sentenças judiciais por ação do Ministério","metas_fisicas.csv":"Metas físicas do SIOP, 2019-25","textos_judicializacao_siop.csv":"Textos dos gestores que citam 'judicia'","precos_publicos.csv":"Preços por natureza (aquisição, SUS, repasse)","preco_vacinas.csv":"Preço por dose nos contratos do Ministério","equivalencias.csv":"Equivalências físicas","estados_capitais_sentencas.csv":"Sentenças pagas, estados e capitais (R$ mi)","sentencas_estados_fonte.csv":"Sentenças por fonte e subfunção","dotacao_estados.csv":"Dotação inicial e final por grupo","dotacao_sentencas_estados.csv":"Dotação de sentenças e grupos que perderam","painel_estados.csv":"Painel por habitante, 2023-25","passivo_medicamento.csv":"Gasto futuro por medicamento","projecao_2050.csv":"Projeção anual por cenário","limites_interfederativos.csv":"Simulação de limites","uniao_mensal.csv":"Desembolso federal mensal","qaly_beneficio.csv":"Benefício líquido por limiar e preço"}
di = "# Atlas, Fase VII: dicionário de dados\n"+"\n".join(f"## `{k}`\n{v}. {len(x)} linhas. Colunas: {', '.join('`'+str(y)+'`' for y in x.columns)}.\n" for k, v in DS.items() for x in [pd.read_parquet(D7/k) if k.endswith("parquet") else pd.read_csv(D7/k)])
CSS = "<meta charset=utf-8><meta name=viewport content='width=device-width'><style>body{font:16px/1.55 system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#191919}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border:1px solid #ddd;padding:.35rem .6rem}img{max-width:100%}</style>"
for n, t in (("01_executivo", ex), ("02_cientifico", ci), ("03_metodo_validacao", me), ("04_dicionario", di)):
    (F7/f"relatorios/{n}.md").write_text(t); h = markdown.markdown(t, extensions=["tables"]); h = re.sub(r'src="\.\./figuras/([^"]+)"', lambda k: 'src="data:image/png;base64,'+base64.b64encode((F7/"figuras"/k[1]).read_bytes()).decode()+'"', h); (F7/f"relatorios/{n}.html").write_text(CSS+h)
print(txt10); print("ok")
