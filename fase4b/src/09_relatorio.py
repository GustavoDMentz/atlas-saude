"""Figuras, matriz de taxas e relatório da coleta complementar."""
import sys, importlib.util, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; sys.path.insert(0, "/mnt/dados_linux/projetos/atlas/fase4/src")
import c4; from c4 import *; import pandas as pd, numpy as np, markdown, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R4 = pathlib.Path(__file__).resolve().parents[1]; c4.D4 = D = R4 / "data"
s = importlib.util.spec_from_file_location("p7", F4 / "src/07_probabilidades.py"); pr = importlib.util.module_from_spec(s); s.loader.exec_module(pr)
d = pr.base(); A = pd.read_csv(D / "antes_depois.csv"); N = json.load(open(D / "res_nacional.json")); V = pd.read_csv(D / "volume_tribunal.csv", index_col=0); C = pd.read_csv(D / "cobertura_trimestral.csv"); VC = json.load(open(D / "res_validacao_codigos.json"))["comparacoes"]
f4 = json.load(open(F4 / "data/res_prob.json")); H = {r: pr.linha(g) for r, g in d.groupby("ramo")}; T = d.groupby("trib").apply(pr.linha, include_groups=False)
pc = lambda x: "–" if x is None or x != x else f"{x*100:.0f}%"; pt = lambda x: "–" if x is None or x != x else f"{x*100:+.0f}".replace("-", "−"); nm = lambda x: f"{int(x):,}".replace(",", ".")
tab = lambda h, L: "\n".join(["| " + " | ".join(h) + " |", "|" + "---|" * len(h)] + ["| " + " | ".join(map(str, l)) + " |" for l in L])
BL, OR, G, K = "#2a78d6", "#eb6834", "#b9b8b2", "#3b3a37"; plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": G, "text.color": K, "axes.labelcolor": K, "xtick.color": K, "ytick.color": K})
f, ax = plt.subplots(1, 2, figsize=(11, 8.5))
for a, (de, t) in zip(ax, (("liminar", "Liminar decidida em até 90 dias"), ("sentenca", "Sentença em até um ano"))):
    x = A[(A.des == de) & (A.pre_n >= 30) & (A.pos_n >= 30)].sort_values("pos").reset_index(drop=True); a.hlines(x.index, x.pre, x.pos, color=G, lw=2); a.scatter(x.pre, x.index, s=48, color=BL, zorder=3, label="ações de jul/2023 a ago/2024"); a.scatter(x.pos, x.index, s=48, color=OR, zorder=3, label="ações de 2025"); a.set_yticks(x.index, x.trib.str.upper()); a.set_xlim(0, 1); a.set_xticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"]); a.set_title(t, loc="left", fontsize=11); a.set_xlabel("favorável, total ou parcial"); a.grid(axis="x", color="#eee"); a.set_axisbelow(True)
h, l = ax[0].get_legend_handles_labels(); f.legend(h, l, loc="upper center", ncol=2, frameon=False); f.tight_layout(rect=(0, 0, 1, .96)); f.savefig(R4 / "figuras/f4b_01_antes_depois.png", dpi=150); plt.close(f)
g = d[d.tut_dec & d.dias_tut.between(0, 90) & d.tut_data.between("2022-01-01", "2026-09-30")].copy(); g["q"] = g.tut_data.dt.to_period("Q"); f, a = plt.subplots(figsize=(10, 4.8))
for lb, m, c, dy in (("RS", g.trib == "tjrs", OR, -.035), ("SP", g.trib == "tjsp", BL, .03), ("demais estaduais", g.trib.str.startswith("tj") & ~g.trib.isin(["tjrs", "tjsp"]), "#1baf7a", .03), ("federais", g.trib.str.startswith("trf"), "#8a63d2", -.03)):
    z = g[m].assign(yp=lambda x: x.tut_ok * x.peso).groupby("q")[["yp", "peso"]].sum(); y = z.yp / z.peso; t = [p.start_time for p in y.index]; a.plot(t, y, color=c, lw=2); a.text(t[-1] + pd.Timedelta(days=25), y.iloc[-1], lb, va="center")
a.axvline(pd.Timestamp("2024-09-19"), color=K, lw=1, ls=":"); a.text(pd.Timestamp("2024-09-25"), .99, "STF, set/2024", va="top"); a.set_ylim(0, 1); a.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"]); a.set_xlim(right=pd.Timestamp("2027-02-15")); a.grid(axis="y", color="#eee"); a.set_title("Liminares favoráveis, por trimestre da decisão", loc="left", fontsize=11); f.tight_layout(); f.savefig(R4 / "figuras/f4b_02_serie.png", dpi=150); plt.close(f)
S = N["sintese"]; br = lambda k, p: S[k]["bruto"][p]; ic = lambda v: f"{pc(v['p'])} ({pc(v['lo'])} a {pc(v['hi'])})"; dv = lambda v: f"{pt(v['p'])} ({pt(v['lo'])} a {pt(v['hi'])})"; Q = A[A.des == "liminar"].set_index("trib"); W = A[A.des == "sentenca"].set_index("trib")
al = lambda x: ", ".join(t.upper() for t in x[x.alem_hi < 0].index)
rep = f"""# Atlas, coleta complementar: concessão judicial nos 33 tribunais, 2019 a 2026
Complementa a Fase IV, que continua congelada. Fonte: API pública do DataJud (CNJ), {len(C)} janelas consultadas, todas obtidas, até 24/12/2026. Para comparar tribunais e períodos, use estes números; os da Fase IV tinham períodos desiguais.

## Resposta curta
**A chance de conseguir o medicamento caiu em quase todo o país, mas não do mesmo jeito.** Comparo ações de julho/2023 a agosto/2024 com ações de 2025, com o mesmo tempo de observação. Cada tribunal pesa conforme o número de ações.

{tab(['Resultado favorável','2022','jul/2023–ago/2024','2025'], [[t, *[ic(br(k, p)) for p in ('a22','pre','pos')]] for t, k in (('Liminar, Justiça Estadual','liminar Estadual'),('Sentença, Justiça Estadual','sentenca Estadual'),('Liminar, Justiça Federal','liminar Federal'),('Sentença, Justiça Federal','sentenca Federal'))])}

![Antes e depois](../figuras/f4b_01_antes_depois.png)

## O que os dados sustentam
1. **A queda já vinha de antes.** No tribunal estadual típico, a liminar favorável variou {pt(S['liminar Estadual']['pre_menos_2022']['p'])} pontos de 2022 ao período anterior ao STF, e mais {pt(S['liminar Estadual']['pos_menos_pre']['p'])} depois (síntese em que cada tribunal pesa de forma parecida, já ajustada).
2. **Alguns tribunais romperam a tendência.** Descontada a queda anterior, sobra uma queda adicional na liminar em: {al(Q)}. Na sentença: {al(W)}.
3. **Outros mudaram pouco.** TJPA, TJPE, TJPI, TJGO e TJPB seguem com mais de 70% de liminares e sentenças favoráveis em 2025.
4. **RS e SP puxam a média nacional.** São os tribunais com mais ações entre os estaduais, ao lado de MG, e estão entre os que mais caíram.
5. **O número de ações caiu em SP e RS, não no conjunto dos demais.** De 2023 a 2025: SP {pt(V.var_23_25['tjsp'])}%, RS {pt(V.var_23_25['tjrs'])}%; nos outros 31 somados, estável ({nm(V.drop(index=['tjsp','tjrs'])['2023'].sum())} para {nm(V.drop(index=['tjsp','tjrs'])['2025'].sum())}), embora TRF4 ({pt(V.var_23_25['trf4'])}%) e MG ({pt(V.var_23_25['tjmg'])}%) também tenham caído.

![Série](../figuras/f4b_02_serie.png)

**Não é prova de efeito do STF.** A queda coincide com os Temas 6 e 1234, e em nenhuma das 63 datas falsas testadas na Justiça Estadual a queda foi tão grande (a pior foi de 4 pontos, contra 15 em novembro de 2024). Mas não há grupo não afetado para comparar, a tendência já era de queda, e o perfil de quem ajuíza pode ter mudado. Na Justiça Federal a queda aparece antes, por volta de meados de 2024.

## Diferença ajustada por tribunal
Pontos percentuais entre 2025 e o período anterior, comparando a mesma vara e ajustando por medicamento padronizado ou não, câncer, tratamento hospitalar, menor de idade e juizado. "Além da tendência" desconta a queda anterior, supondo que ela seguiria no mesmo ritmo. São muitos testes: um ou dois resultados isolados podem ser acaso.

{tab(['Tribunal','Liminar antes','Liminar 2025','Diferença ajustada','Além da tendência','Sentença antes','Sentença 2025','Diferença ajustada','Além da tendência'], [[t.upper(), *sum([[f"{pc(X.pre[t])} (n={int(X.pre_n[t])})", f"{pc(X.pos[t])} (n={int(X.pos_n[t])})", pt(X.aj[t]), f"{pt(X.alem[t])} ({pt(X.alem_lo[t])} a {pt(X.alem_hi[t])})" if X.alem[t] == X.alem[t] else '–'] for X in (Q, W)], [])] for t in sorted(Q.index)])}

## Taxas de todo o período, por tribunal
Ações de 2019 a 2026. "Êxito desde o ajuizamento" usa só ações com 24 meses ou mais; quando "sem resultado" é alto, ele é um piso.

{tab(['Tribunal','Ações na amostra','Liminar favorável','Sentença favorável','Êxito desde o ajuizamento','Sem resultado identificado','Dias até a sentença (mediana)'], [[t.upper(), nm(r.n), pc(r.tutela_concedida), f"{pc(r.procedencia)} ({pc(r.procedencia_lo)} a {pc(r.procedencia_hi)})", pc(r.exito_ajuizada), pc(r.sem_resultado), int(r.dias_sentenca)] for t, r in T.iterrows()])}

## Comparação com a Fase IV
{tab(['Indicador','Estadual, Fase IV','Estadual, agora','Federal, Fase IV','Federal, agora'], [[t, pc(f4['Estadual'][k]), pc(H['Estadual'][k]), pc(f4['Federal'][k]), pc(H['Federal'][k])] for t, k in (('Liminar favorável','tutela_concedida'),('Sentença favorável','procedencia'),('Êxito desde o ajuizamento','exito_ajuizada'))])}

A Fase IV não estava errada para o que tinha, mas misturava tribunais com anos diferentes. Nada foi alterado nela.

## Validação e limites
- **Códigos do CNJ contra o texto das decisões:** sentença igual ao texto em {VC['sentença: código x texto da sentença'][0]} de {VC['sentença: código x texto da sentença'][1]}; igual à narrada no acórdão em {VC['sentença: código x origem narrada no acórdão'][0]} de {VC['sentença: código x origem narrada no acórdão'][1]}; recurso em {VC['recurso: código x texto'][0]} de {VC['recurso: código x texto'][1]}. O texto foi lido pelo classificador da Fase IV, não por pessoa. São dez tribunais, mais da metade dos casos do TJES; nenhum federal, e SP não está entre eles.
- **Amostra:** até 300 ações por trimestre, ou até 600 por ano nos tribunais pequenos, ponderadas pelo total da janela. Os intervalos por tribunal não consideram o agrupamento por vara; os da diferença ajustada, sim.
- **TRF3:** em 2025–26, uma única unidade (código 91255) concentra a maioria das liminares da amostra e quase todas são negadas. Dentro da mesma vara, a taxa não caiu; a mudança é de para onde as ações vão.
- **TRF4:** quase não usa o código de provimento integral. **Não use a taxa de reforma em recurso desse tribunal.**
- **TJAL, TJAM, TJRR e, em parte, TJAC:** poucas decisões no período comparado; sem estimativa ajustada confiável.
- **Tribunais que registram pouco:** o volume de alguns (TJDFT, TJAL desde 2022) é baixo demais para ser o total real; provavelmente faltam assuntos ou remessas ao CNJ.
- **2026** está incompleto. Ações de 2025 podem ainda estar sendo remetidas, o que afeta o volume.
- O DataJud não informa o medicamento, a gravidade, o laudo nem se houve entrega.
"""
(R4 / "relatorios/01_taxas_33_tribunais.md").write_text(rep); CSS = "<style>body{font:16px/1.55 system-ui;max-width:1040px;margin:2rem auto;padding:0 1rem;color:#222}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border-bottom:1px solid #ddd;padding:6px 9px;text-align:left}img{max-width:100%}</style>"
(R4 / "relatorios/01_taxas_33_tribunais.html").write_text(f'<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Atlas, 33 tribunais</title>{CSS}<body>{markdown.markdown(rep, extensions=["tables","sane_lists"])}</body></html>'); print(rep)
