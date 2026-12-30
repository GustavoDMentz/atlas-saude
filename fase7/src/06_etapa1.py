"""Relatório e figura da etapa 1."""
from c7 import *; import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
r = pd.read_csv(D7/"origem_destino.csv", dtype={"fonte":str}); r["rub"] = r.acao.str[:4]+"/"+r.plano.str[:4]
x = r[(r.sentido=="reforço")&(r.ano==2023)]; T = x.drop_duplicates(["ato","fonte"]).judicial.sum()
g = x.groupby("rub").agg(acao=("acao","first"), plano=("plano","first"), corte=("contrapartida","sum"), minimo=("minimo","sum"), maximo=("maximo","sum"), prop=("proporcional","sum")).sort_values("prop", ascending=False); g.to_csv(D7/"origens_2023.csv")
c = pd.read_csv(D7/"conciliacao_dotacao.csv").set_index("ano"); s = pd.read_csv(D7/"serie_planos.csv", dtype={"poc":str}); s = s[s.poc.eq("0004")].set_index("ano"); m = pd.read_csv(D7/"movimento_interno_4705.csv", dtype={"poc":str})
print((g[["corte","minimo","maximo","prop"]]/1e6).round(1).head(8)); print("total", T/1e6)
fig, ax = plt.subplots(figsize=(8, 3.6)); N = {"20YE/CV19":"Vacinas de Covid-19","20AE/0000":"Farmácia básica e insumos","4705/0003":"Repasses aos estados (comp. especializado)","219A/000A":"Atenção primária, ações estratégicas","6217/000A":"Reforma de hospitais federais"}
q = g[g.index.isin(N)].iloc[::-1]
for i, (k, w) in enumerate(q.iterrows()):
    ax.plot([w.minimo/1e6, w.maximo/1e6], [i, i], color="#9ec5f4", lw=9, solid_capstyle="round"); ax.plot(w.prop/1e6, i, "o", color="#1c5cab", ms=9, mec="white", mew=2); ax.annotate(f"{w.prop/1e6:.0f}", (w.prop/1e6, i), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9, color="#333")
ax.set_yticks(range(len(q)), [N[k] for k in q.index]); ax.set_ylim(-.6, len(q)-.3); ax.set_xlabel("R$ milhões destinados ao plano de sentenças"); fig.suptitle("De onde pode ter saído o reforço de 2023: faixa possível (barra) e rateio proporcional (ponto)", fontsize=9.5, x=.02, ha="left"); ax.grid(axis="x", color="#e5e5e5"); ax.set_axisbelow(True); [ax.spines[k].set_visible(False) for k in ("top","right","left")]; ax.tick_params(left=False); fig.tight_layout(); fig.savefig(F7/"figuras/f7_01_origens_2023.png", dpi=150)
b = lambda v: f"{v/1e6:,.0f}".replace(",", "."); L = []
for y in c.index: L.append(f"| {y} | {b(c.inicial[y])} | {b(c.por_atos[y])} | {b(c.sem_ato_publicado[y])} | {b(c.atual[y])} | {b(s.emp[y])} | {b(s.pago[y])} |")
O = "\n".join(f"| {N.get(k, w.acao[7:60])} | {b(w.corte)} | {b(w.minimo)} | {b(w.maximo)} | {b(w.prop)} |" for k, w in g.head(6).iterrows())
i = m.set_index(["ano","poc"]).interno
t = f"""# Atlas, Fase VII, etapa 1: de onde sai o dinheiro federal
Valores nominais em R$ milhões. Fonte: SIOP (execução e atos de alteração), Diário Oficial e Portaria GM/MS 7.676/2025. Os dados de 2026 são parciais.

## Quem paga
- **O setor de judicialização (DJUD) instrui e solicita; a despesa sai do orçamento de outra secretaria.** Para depósitos judiciais, a Portaria 7.676/2025 (arts. 17 e 18) exige autorização do secretário da "Secretaria Finalística, titular do orçamento onerado", que indica a programática e o plano orçamentário. A norma trata de depósitos; para compras, a regra equivalente não foi localizada.
- **Desde 2023 há um plano próprio** dentro da ação 4705 (componente especializado): o 0004, "Atendimento de sentenças judiciais". Antes, o gasto não era separável do regular.

## O plano 0004
| Ano | Inicial | Por atos publicados | Trocas dentro da ação 4705 | Final | Empenhado | Pago no ano |
|---|---|---|---|---|---|---|
{chr(10).join(L)}

As trocas internas são a diferença entre a variação da dotação e os atos publicados. Somadas em todos os planos da 4705, dão zero em cada ano, o que confirma que o dinheiro só mudou de plano.

## 2023: reforço de R$ {b(T)} milhões
Três portarias (282, 316 e 319) reforçaram o plano. As três declaram como fonte a **anulação de dotações**. Nenhuma diz qual corte pagou qual reforço, nem cita sentenças como motivo. Por isso a tabela dá limites, calculados dentro do mesmo ato e da mesma fonte de recursos.

| Rubrica cortada | Corte total | Mínimo destinado | Máximo | Rateio proporcional |
|---|---|---|---|---|
{O}

![Origens](../figuras/f7_01_origens_2023.png)

- **Classe da evidência: B** (vínculo contábil no mesmo ato e fonte, sem justificativa explícita). Nenhuma transferência alcançou a classe A.
- Na Portaria 316, a vacina de Covid-19 foi a **única** rubrica cortada naquela fonte; por isso há um mínimo.
- **Corte de dotação não prova falta de vacina.** A rubrica de Covid começou 2023 com R$ 1.885 mi e terminou com R$ 411 mi, todos executados. Os cortes também financiaram outras despesas. A etapa 3 verifica compras e estoques.
- R$ 58 mi foram retirados do plano em dezembro (Portaria 361).
- **Parte do reforço não ficou no plano.** Trocas internas retiraram mais R$ 360 mi, e o ganho líquido do ano foi de R$ 421 mi. Do total empenhado (R$ 1.897 mi), R$ 1.325 mi foram pagos no próprio ano.

## 2024 e 2025: o fluxo se inverteu
- **2024:** o plano perdeu R$ {b(-i[2024,'0004'])} mi em trocas internas, enquanto os repasses regulares aos estados ganharam R$ {b(i[2024,'0003'])} mi por esse caminho.
- **2025:** perdeu R$ {b(-i[2025,'0004'])} mi, e os repasses ganharam R$ {b(i[2025,'0003'])} mi. Os R$ 160 mi recebidos em 15/12 saíram uma semana depois, com destino provável à média e alta complexidade (mínimo de R$ 133 mi de R$ 161,5 mi).
- Portanto, nesses anos a dotação de sentenças **sobrou e cobriu outras despesas**. Isso não exclui deslocamento na montagem do orçamento, quando a dotação inicial subiu de R$ 1.476 mi para R$ 2.150 mi; a origem dessa alta não é observável nos atos.

## Fora da ação 4705
O elemento "sentenças judiciais" também aparece na ação 8585 (R$ 828 mi liquidados em 2024, R$ 247 mi em 2025), sem descrição do objeto, e nas ações de precatórios. Só em 2026 a 8585 ganhou um plano próprio de sentenças. Esses valores não foram somados ao gasto com medicamentos.

## Limites
- Atos de alteração por plano só foram obtidos de 2023 em diante; de 2015 a 2022 há execução, não origem e destino.
- As solicitações internas do DJUD às secretarias não são públicas; só elas permitiriam a classe A.
- Bloqueios judiciais federais não aparecem como tais no orçamento.
"""
(F7/"relatorios/etapa1_orcamento_federal.md").write_text(t)
import markdown; (F7/"relatorios/etapa1_orcamento_federal.html").write_text("<meta charset=utf-8><style>body{font:16px/1.55 system-ui;max-width:900px;margin:2rem auto;padding:0 1rem}table{border-collapse:collapse;display:block;overflow-x:auto}td,th{border:1px solid #ddd;padding:.35rem .6rem}img{max-width:100%}</style>"+re.sub(r'src="\.\./figuras/([^"]+)"', lambda k: 'src="data:image/png;base64,'+__import__("base64").b64encode((F7/"figuras"/k[1]).read_bytes()).decode()+'"', markdown.markdown(t, extensions=["tables"])))
# testes
assert (m.groupby("ano").interno.sum().abs() < 1).all(); assert (r.minimo <= r.maximo+1).all(); assert ((r.proporcional <= r.maximo+1)).all(); assert abs(c.inicial+c.por_atos+c.sem_ato_publicado-c.atual).max() < 1
z = x.groupby(["ato","fonte"]).agg(j=("judicial","first"), p=("proporcional","sum")); print("rateio/judicial", (z.p/z.j).round(3).to_dict())
f = pd.read_csv(D5/"serie_plano_judicial.csv"); print("Transparência x SIOP pago:", {y: (round(f[f.ano==y].pago.sum(),3), round(s.pago[y]/1e9,3)) for y in (2023,2024,2025)}); print("TESTES OK")
