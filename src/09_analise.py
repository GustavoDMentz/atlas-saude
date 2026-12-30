"""Análises exploratórias. Saídas: data/resultados.json (todos os números citados nos relatórios), tabelas em data/tab_*.csv e figuras/*.png"""
import json, warnings; import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter, PercentFormatter
import statsmodels.api as sm; from scipy import stats
from comum import *
warnings.filterwarnings("ignore"); rng = np.random.default_rng(20261223)
AZ, LA, AQ, INK, SEC, GR, EIXO = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": EIXO, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": SEC, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GR, "grid.linewidth": .7, "axes.axisbelow": True, "figure.dpi": 150, "axes.titlelocation": "left", "axes.titlesize": 11.5, "axes.titleweight": "bold", "legend.frameon": False})
def salva(f, n, nota):
    f.text(.01, -.02, nota, fontsize=7.5, color=SEC, ha="left", va="top", wrap=True); f.savefig(FIG / f"{n}.png", bbox_inches="tight"); plt.close(f)
def wilson(k, n, z=1.96):
    if n == 0: return (np.nan,) * 3
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d; return p, c - h, c + h
def taxa(d, por, col="decisao_positiva"):
    t = d.groupby(por)[col].agg(["sum", "size"]); w = t.apply(lambda r: wilson(r["sum"], r["size"]), axis=1, result_type="expand"); w.columns = ["taxa", "ic_inf", "ic_sup"]
    return pd.concat([t.rename(columns={"sum": "positivas", "size": "n"}), w.round(3)], axis=1)
S = {}
B = pd.read_csv(DADOS / "base_analitica.csv", parse_dates=["data_publicacao"]); L = pd.read_csv(DADOS / "ligacao_demandas.csv"); D = pd.read_csv(DADOS / "demandas.csv", parse_dates=["data_protocolo", "data_decisao"])
B = B.merge(L[["linha_planilha", "linha_demanda"]], how="left", on="linha_planilha").merge(D[["linha_planilha", "origem", "area", "tipo_demandante", "dias_ate_decisao"]].rename(columns={"linha_planilha": "linha_demanda"}), how="left", on="linha_demanda")
B["ano_pub"] = B.data_publicacao.dt.year; pib = pd.read_csv(DADOS / "pib_per_capita.csv").set_index("ano").pib_pc; ult = pib.index.max()
f = pd.read_csv(DADOS / "ipca_fator.csv", parse_dates=["data"]); f["m"] = f.data.dt.to_period("M"); f = f.set_index("m").fator
B["fator_ipca"] = B.data_publicacao.dt.to_period("M").map(f).fillna(1.0); B["pib_ref"] = B.ano_pub.clip(upper=ult).map(pib)
U = B[B.universo_acesso].copy(); g_ = U.dropna(subset=["id"]).groupby("id").decisao_positiva
U["decisao_homogenea"] = U.id.map(g_.nunique()).eq(1); S["relatorios_decisao_mista"] = int((g_.nunique() > 1).sum()); S["n_recomendacoes_total"] = len(B); S["n_universo_acesso"] = len(U); S["pdf_ligado"] = float(U.id.notna().mean().round(3)); S["pib_ultimo_ano"] = int(ult)
# 1 taxas
T = {}
for c in ("ano_pub", "tipo", "origem", "area", "tipo_demandante", "acao"): t = taxa(U, c); t.to_csv(DADOS / f"tab_taxa_{c}.csv"); T[c] = t
S["taxa_global"] = dict(zip(("p", "inf", "sup"), np.round(wilson(U.decisao_positiva.sum(), len(U)), 3))); S["taxa_origem"] = T["origem"].to_dict("index"); S["taxa_tipo"] = T["tipo"].to_dict("index"); S["taxa_demandante"] = T["tipo_demandante"].to_dict("index"); S["taxa_ano"] = {int(k): v for k, v in T["ano_pub"].to_dict("index").items()}
S["divergencias_ms"] = B[B.ms_divergiu][["linha_planilha", "ano", "tecnologia", "rec_conitec", "decisao_ms"]].to_dict("records")
t = taxa(U, ["ano_pub", "origem"]).reset_index(); fig, ax = plt.subplots(figsize=(8.6, 4))
for o, c in (("Interna", AZ), ("Externa", LA)):
    q = t[t.origem == o]; ax.fill_between(q.ano_pub, q.ic_inf, q.ic_sup, color=c, alpha=.13, lw=0); ax.plot(q.ano_pub, q.taxa, color=c, lw=2, marker="o", ms=5, label=f"Demanda {o.lower()}")
ax.yaxis.set_major_formatter(PercentFormatter(1)); ax.set_ylim(0, 1); ax.set_title("Proporção de decisões favoráveis, por origem da demanda"); ax.legend(ncol=2, loc="lower left"); ax.set_xticks(range(2012, 2027, 2))
salva(fig, "fig01_taxa_por_origem", "Fonte: planilhas oficiais da CONITEC (17/12/2026). Incorporar/ampliar, sem PCDT. Faixa: IC 95% de Wilson; linhas de um mesmo relatório não são independentes.")
t = T["area"][T["area"].n >= 15].sort_values("taxa"); fig, ax = plt.subplots(figsize=(7.6, 5.4)); y = np.arange(len(t)); ax.hlines(y, t.ic_inf, t.ic_sup, color=EIXO, lw=2); ax.plot(t.taxa, y, "o", color=AZ, ms=8, mec="white", mew=1.5)
ax.set_yticks(y, [f"{i} (n={n})" for i, n in zip(t.index, t.n)]); ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.set_xlim(0, 1); ax.axvline(S["taxa_global"]["p"], color=SEC, lw=1, ls=":"); ax.grid(axis="y", visible=False); ax.set_title("Decisões favoráveis por área terapêutica")
salva(fig, "fig02_taxa_por_area", "Áreas com n≥15; linha pontilhada = média global; barras = IC 95% (sem ajuste por comparações múltiplas). Área conforme painel oficial, reagrupada.")
# 2 desfecho de todas as demandas (inclui retiradas)
D["desfecho"] = np.select([D.status.str.contains("decisão de incorporação|decisão de exclusão"), D.status.str.contains("não incorporação|não exclusão"), D.status.str.contains("pedido do demandante"), D.status.str.contains("por decisão da Conitec")], ["favorável", "desfavorável", "retirada", "encerrada pela Conitec"], "em curso/outro")
x = pd.crosstab(D.origem, D.desfecho); x.to_csv(DADOS / "tab_desfecho_demandas.csv"); S["desfecho_demandas"] = x.to_dict("index")
# 3 prazos
E = D[D.dias_ate_decisao > 0].copy(); E["ano_dec"] = E.data_decisao.dt.year; t = E.groupby("ano_dec").dias_ate_decisao.describe(percentiles=[.25, .5, .75])[["count", "25%", "50%", "75%"]]
t["acima_180"] = E.groupby("ano_dec").dias_ate_decisao.apply(lambda s: (s > 180).mean()); t["acima_270"] = E.groupby("ano_dec").dias_ate_decisao.apply(lambda s: (s > 270).mean()); t.round(3).to_csv(DADOS / "tab_prazos.csv")
S["prazo_mediano"] = float(E.dias_ate_decisao.median()); S["prazo_acima_180"] = float((E.dias_ate_decisao > 180).mean()); S["prazo_acima_270"] = float((E.dias_ate_decisao > 270).mean()); S["prazo_origem"] = E.groupby("origem").dias_ate_decisao.median().to_dict(); S["n_prazo"] = len(E); S["prazo_270_2026"] = float(t.acima_270.get(2026, np.nan))
fig, ax = plt.subplots(figsize=(8.6, 3.8)); ax.fill_between(t.index, t["25%"], t["75%"], color=AZ, alpha=.15, lw=0); ax.plot(t.index, t["50%"], color=AZ, lw=2, marker="o", ms=5)
for v, n in ((180, "180 dias (prazo legal)"), (270, "270 dias (com prorrogação)")): ax.axhline(v, color=SEC, lw=1, ls=":"); ax.text(2026.25, v, n, va="center", fontsize=8, color=SEC)
ax.set_ylim(0); ax.set_ylabel("dias"); ax.set_xticks(range(2012, 2027, 2)); ax.set_title("Do protocolo à decisão: mediana e intervalo interquartil"); salva(fig, "fig03_prazos", "Fonte: painel oficial de demandas. Só processos com decisão; dias corridos, sem descontar suspensões. Processos em curso não entram (censura à direita).")
# 4 métodos ao longo do tempo (nível relatório, não PCDT, com PDF)
A = U.dropna(subset=["id"]).sort_values("linha_planilha").drop_duplicates("id").copy(); S["n_relatorios_com_pdf"] = len(A)
A["m_cua"] = A.tipo_analise.fillna("").str.contains("utilidade"); A["m_markov"] = A.modelo.fillna("").str.contains("markov"); A["m_psp"] = A.modelo.fillna("").str.contains("sobrevida_part"); A["m_psa"] = A.sensibilidade.fillna("").str.contains("psa"); A["m_desc5"] = A.taxa_desconto.eq(5); A["m_rcei_qaly"] = A.rcei_qaly.notna(); A["m_rcei"] = A.rcei_qaly.notna() | A.rcei_avg.notna(); A["m_limiar"] = A.limiares_citados.notna(); A["m_io"] = A.io5a.notna() | A.io1a.notna(); A["m_grade"] = A.certeza_min.notna(); A["m_vida"] = A.horizonte_ae.eq("vida_toda")
A["periodo"] = pd.cut(A.ano_pub, [2011, 2014, 2017, 2020, 2023, 2026], labels=["2012–14", "2015–17", "2018–20", "2021–23", "2024–26"]); ms = [c for c in A if c.startswith("m_")]
t = A.groupby("periodo", observed=False)[ms].mean().round(3); t["n"] = A.groupby("periodo", observed=False).size(); t.to_csv(DADOS / "tab_metodos_periodo.csv"); S["metodos"] = t.to_dict("index")
R = {"m_cua": "Custo-utilidade", "m_rcei_qaly": "RCEI por QALY reportada", "m_psa": "Sensibilidade probabilística", "m_markov": "Modelo de Markov", "m_psp": "Sobrevida particionada", "m_limiar": "Cita valor de limiar", "m_grade": "Certeza da evidência", "m_desc5": "Desconto de 5% a.a."}
fig, axs = plt.subplots(2, 4, figsize=(11, 4.8), sharey=True, sharex=True)
for a, (c, n) in zip(axs.flat, R.items()):
    a.plot(range(5), t[c], color=AZ, lw=2, marker="o", ms=5); a.set_title(n, fontsize=9.5); a.set_ylim(0, 1); a.yaxis.set_major_formatter(PercentFormatter(1)); a.set_xticks(range(5), t.index, rotation=40, fontsize=7.5); a.annotate(f"{t[c].iloc[-1]:.0%}", (4, t[c].iloc[-1]), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8.5)
fig.suptitle("Elementos metodológicos detectados no texto dos relatórios", x=.01, ha="left", fontsize=11.5, weight="bold"); fig.tight_layout(); salva(fig, "fig04_metodos", "Unidade: relatório (exceto PCDT). Detecção automática por padrões de texto: ausência significa 'não detectado', não 'não realizado'.")
# 5 RCEI x decisão
S["n_rcei_antes_filtros"] = int(A.rcei_qaly.gt(0).sum()); Q0 = A[A.rcei_qaly.gt(0) & A.rcei_qaly_explicita.eq(True) & A.decisao_homogenea].copy(); Q = Q0[Q0.rcei_qaly_nivel <= 3].copy(); Q["mult"] = Q.rcei_qaly / Q.pib_ref; Q["real"] = Q.rcei_qaly * Q.fator_ipca; Q["fase"] = np.where(Q.data_publicacao < "2022-11-07", "antes", "depois"); S["n_rcei_qaly"] = len(Q)
g = lambda s: dict(n=len(s), mediana=float(s.median()), q1=float(s.quantile(.25)), q3=float(s.quantile(.75))); S["rcei_real_por_decisao"] = {str(k): g(v) for k, v in Q.groupby("decisao_positiva").real}; S["rcei_mult_por_decisao"] = {str(k): g(v) for k, v in Q.groupby("decisao_positiva").mult}; S["rcei_mult_fase_decisao"] = {f"{a}|{b}": g(v) for (a, b), v in Q.groupby(["fase", "decisao_positiva"]).mult}
if Q.decisao_positiva.nunique() > 1: u = stats.mannwhitneyu(Q[Q.decisao_positiva].mult, Q[~Q.decisao_positiva].mult); S["rcei_prob_superioridade"] = float(1 - u.statistic / (Q.decisao_positiva.sum() * (~Q.decisao_positiva).sum())); S["rcei_mw_p"] = float(u.pvalue)
Q["faixa"] = pd.cut(Q.mult, [0, 1, 3, 10, np.inf], labels=["≤1", "1–3", "3–10", ">10"]); t = taxa(Q, ["fase", "faixa"]); t.to_csv(DADOS / "tab_rcei_faixa.csv"); S["rcei_faixa"] = {f"{a}|{b}": v for (a, b), v in t.to_dict("index").items()}
Q["faixa_nom"] = pd.cut(Q.rcei_qaly, [0, 40000, 120000, np.inf], labels=["≤40 mil", "40–120 mil", ">120 mil"]); t2 = taxa(Q[Q.fase == "depois"], "faixa_nom"); t2.to_csv(DADOS / "tab_rcei_limiar_nominal_pos2022.csv"); S["rcei_nominal_pos"] = {str(k): v for k, v in t2.to_dict("index").items()}
fig, ax = plt.subplots(figsize=(8.8, 4.4))
for v, c, n, mk in ((True, AZ, "Favorável", "o"), (False, LA, "Desfavorável", "s")): q = Q[Q.decisao_positiva == v]; ax.scatter(q.data_publicacao, q.mult, s=34, color=c, marker=mk, edgecolor="white", lw=.8, label=f"{n} (n={len(q)})", alpha=.9)
ax.set_yscale("log"); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}×")); ax.axvline(pd.Timestamp("2022-11-07"), color=SEC, lw=1); ax.text(pd.Timestamp("2022-12-01"), Q.mult.max(), "limiares (nov/2022)", fontsize=8, color=SEC, va="top")
for v in (1, 3): ax.axhline(v, color=SEC, lw=1, ls=":")
ax.set_ylabel("RCEI por QALY ÷ PIB per capita"); ax.legend(loc="lower left", ncol=2); ax.set_title("RCEI por QALY em múltiplos do PIB per capita, por decisão"); salva(fig, "fig05_rcei_decisao", f"Um ponto por relatório; valor principal pela regra do dicionário de dados. PIB per capita do ano ({ult} para anos posteriores). Escala log.")
t = taxa(Q, ["fase", "faixa"]).reset_index(); fig, ax = plt.subplots(figsize=(7.4, 3.9)); w = .38
for k, (fa, c, n) in enumerate((("antes", AZ, "Até nov/2022"), ("depois", LA, "Após nov/2022"))):
    q = t[t.fase == fa].set_index("faixa").reindex(["≤1", "1–3", "3–10", ">10"]); xx = np.arange(4) + (k - .5) * (w + .02); ax.bar(xx, q.taxa, w, color=c, label=n); ax.errorbar(xx, q.taxa, yerr=[q.taxa - q.ic_inf, q.ic_sup - q.taxa], fmt="none", ecolor=SEC, lw=1)
    for a_, r in zip(xx, q.itertuples()): ax.text(a_, .015, f"n={int(r.n) if r.n == r.n else 0}", ha="center", fontsize=8, color="white")
ax.set_xticks(range(4), ["≤1×", "1–3×", "3–10×", ">10×"]); ax.set_xlabel("RCEI por QALY em múltiplos do PIB per capita"); ax.yaxis.set_major_formatter(PercentFormatter(1)); ax.set_ylim(0, 1); ax.legend(); ax.grid(axis="x", visible=False); ax.set_title("Decisões favoráveis por faixa de RCEI"); salva(fig, "fig06_taxa_faixa_rcei", "IC 95% de Wilson. Associação observada em relatórios com RCEI/QALY explícita; não implica efeito causal do limiar.")
# 6 limiar citado
l = A.dropna(subset=["limiares_citados"]).assign(v=lambda d: d.limiares_citados.str.split("|")).explode("v"); l["v"] = l.v.astype(float); t = l.groupby("ano_pub").apply(lambda g_: pd.Series({"n_rel": g_.id.nunique(), "cita_40k": g_[g_.v == 40000].id.nunique(), "cita_120k": g_[g_.v == 120000].id.nunique(), "pib_pc": pib.get(g_.name, np.nan)})); t.to_csv(DADOS / "tab_limiar_citado.csv"); S["limiar_citado"] = {int(k): v for k, v in t.to_dict("index").items()}
# 7 impacto orçamentário
I = A[A.io5a.notna() & (A.io5a_nivel <= 3) & A.decisao_homogenea].copy(); I["real"] = I.io5a * I.fator_ipca; S["io5a_por_decisao_real"] = {str(k): g(v) for k, v in I.groupby("decisao_positiva").real}; S["io5a_economia"] = {str(k): float((v < 0).mean()) for k, v in I.groupby("decisao_positiva").real}
fig, ax = plt.subplots(figsize=(8.2, 3.6)); bins = np.arange(4, 12.01, .5)
for v, c, n in ((True, AZ, "Favorável"), (False, LA, "Desfavorável")): q = I[(I.decisao_positiva == v) & (I.real > 0)]; ax.hist(np.log10(q.real), bins=bins, weights=np.ones(len(q)) / len(q), histtype="step", lw=2, color=c, label=f"{n} (n={len(q)})")
ax.set_xticks(range(4, 13, 2), ["R$ 10 mil", "R$ 1 mi", "R$ 100 mi", "R$ 10 bi", "R$ 1 tri"]); ax.yaxis.set_major_formatter(PercentFormatter(1)); ax.legend(loc="upper left"); ax.set_title("Impacto orçamentário incremental em 5 anos, por decisão"); salva(fig, "fig07_impacto", "Valores positivos, em reais de nov/2026 (IPCA). Economias (valores negativos) ficam fora do histograma e são contadas no relatório.")
# 8 reversão após consulta pública
V = A[A.decisao_homogenea].dropna(subset=["rec_inicial_pdf"]).copy(); V["ini"] = V.rec_inicial_pdf.eq("favoravel"); t = pd.crosstab(V.ini, V.decisao_positiva); t.to_csv(DADOS / "tab_reversao.csv"); S["reversao"] = {str(k): {str(a): int(b) for a, b in v.items()} for k, v in t.to_dict("index").items()}
V["mudou"] = V.ini != V.decisao_positiva; S["reversao_periodo"] = {f"{a}|{'fav' if b else 'desf'}": v for (a, b), v in taxa(V, ["periodo", "ini"], "mudou").to_dict("index").items()}
# 9 modelo exploratório
M = U.dropna(subset=["origem"]).copy(); M["y"] = M.decisao_positiva.astype(int); M["grupo"] = M.id.fillna("l" + M.linha_planilha.astype(str)); M["ano_c"] = M.ano_pub - 2019
def logit(d, X, nome):
    X = sm.add_constant(X.astype(float)); r = sm.GLM(d.y, X, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.grupo)[0]}); c = r.conf_int(); o = pd.DataFrame({"RC": np.exp(r.params), "inf": np.exp(c[0]), "sup": np.exp(c[1]), "p": r.pvalues}).round(3); o["n"] = len(d); o.to_csv(DADOS / f"tab_modelo_{nome}.csv"); return o.drop("const").to_dict("index")
X = pd.DataFrame({"externa": M.origem.eq("Externa"), "procedimento": M.tipo.eq("Procedimento"), "produto": M.tipo.eq("Produto"), "oncologia": M.area.eq("Oncologia"), "infectologia": M.area.eq("Infectologia"), "genetica": M.area.eq("Genética"), "ano": M.ano_c}); S["modelo_A"] = logit(M, X, "A_todas")
q = M.merge(Q[["id", "mult"]], on="id"); q = q.drop_duplicates("id"); X = pd.DataFrame({"log10_rcei_pib": np.log10(q.mult), "externa": q.origem.eq("Externa"), "oncologia": q.area.eq("Oncologia"), "pos_limiar": q.data_publicacao >= "2022-11-07"}); X["interacao_rcei_pos"] = (X.log10_rcei_pib - X.log10_rcei_pib.mean()) * X.pos_limiar; S["modelo_B"] = logit(q, X, "B_rcei")
# 10 ausência não aleatória
S["ausencia_rcei"] = {f"{a}": v for a, v in taxa(A.assign(tem=A.m_rcei_qaly).dropna(subset=["origem"]), "origem", "tem").to_dict("index").items()}; S["taxa_com_sem_rcei"] = {str(k): v for k, v in taxa(A, "m_rcei_qaly").to_dict("index").items()}
# 11 sensibilidade à escolha do valor e à inclusão de valores do corpo do relatório
q = q.assign(rmin=q.id.map(Q.set_index("id").rcei_qaly_min), rmax=q.id.map(Q.set_index("id").rcei_qaly_max))
for nome, serie in (("min", q.rmin), ("max", q.rmax)): S[f"modelo_B_{nome}"] = logit(q, X.assign(log10_rcei_pib=np.log10(serie / q.pib_ref)).drop(columns="interacao_rcei_pos"), f"B_{nome}")["log10_rcei_pib"]
S["modelo_B_sem_interacao"] = logit(q, X.drop(columns="interacao_rcei_pos"), "B_sem_interacao")
q2 = Q0.dropna(subset=["origem"]).copy(); q2["y"] = q2.decisao_positiva.astype(int); q2["grupo"] = q2.id; S["modelo_B_todos_niveis"] = logit(q2, pd.DataFrame({"log10_rcei_pib": np.log10(q2.rcei_qaly / q2.pib_ref), "externa": q2.origem.eq("Externa"), "oncologia": q2.area.eq("Oncologia"), "pos_limiar": q2.data_publicacao >= "2022-11-07"}), "B_todos_niveis")["log10_rcei_pib"]
P = Q[Q.fase == "depois"].copy(); P["classe_limiar"] = np.select([P.rcei_qaly_max <= 40000, P.rcei_qaly_min > 120000, (P.rcei_qaly_min > 40000) & (P.rcei_qaly_max <= 120000)], ["todos ≤40 mil", "todos >120 mil", "todos entre 40 e 120 mil"], "cenários cruzam um limiar"); t = taxa(P, "classe_limiar"); t.to_csv(DADOS / "tab_pos2022_cenarios.csv"); S["pos2022_cenarios"] = t.to_dict("index")
S["pos_acima120_favoraveis"] = P[(P.rcei_qaly_min > 120000) & P.decisao_positiva][["ano_pub", "tecnologia", "indicacao", "area", "tipo_demandante", "rcei_qaly", "rcei_qaly_min", "rcei_qaly_max", "rcei_qaly_pagina", "id"]].to_dict("records")
S["pos_abaixo40_desfavoraveis"] = P[(P.rcei_qaly_max <= 40000) & ~P.decisao_positiva][["ano_pub", "tecnologia", "indicacao", "area", "tipo_demandante", "rcei_qaly", "rcei_qaly_min", "rcei_qaly_max", "rcei_qaly_pagina", "id"]].to_dict("records")
# 12 aglomeração junto aos limiares (valores finais, pós-2022): razão de contagens logo abaixo / logo acima
for v in (40000, 120000): S[f"aglomeracao_{v}"] = dict(abaixo_20pct=int(P.rcei_qaly.between(.8 * v, v).sum()), acima_20pct=int(P.rcei_qaly.between(v, 1.2 * v, inclusive="right").sum()))
A.to_csv(DADOS / "base_relatorios_analise.csv", index=False); json.dump(S, open(DADOS / "resultados.json", "w"), ensure_ascii=False, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
print(json.dumps(S, ensure_ascii=False, default=lambda v: v.item() if hasattr(v, "item") else str(v))[:9000])
