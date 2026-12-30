from c6 import *; import json, pandas as pd, numpy as np, markdown, html as H
R = json.load(open(D6/"resultados.json")); AP = json.load(open(D6/"res_apos_decisao.json")); PR = AP["pareado"]; dd = pd.read_csv(D6/"apos_decisao.csv"); z = pd.read_csv(D6/"avaliacoes.csv"); rc = pd.read_csv(D6/"rcei_recalculadas.csv"); T = pd.read_csv(D6/"limiares_precos.csv"); Q = pd.read_csv(D6/"qaly_condicional_judicial.csv"); ex = pd.read_csv(D6/"excluidos_revisao.csv"); f2 = pd.read_csv(D2/"rcei_recalculada.csv"); cj = pd.read_csv(D6/"exposicao_contratos_judiciais.csv")
n = lambda x, k=0: "–" if x != x or x is None else f"{x:,.{k}f}".replace(",", "X").replace(".", ",").replace("X", "."); pc = lambda x, k=0: "–" if x != x or x is None else n(100*x, k)+"%"; mil = lambda x: "–" if x != x else (n(x/1e6, 2)+" mi" if abs(x) >= 1e6 else n(x/1e3)+" mil")
def tab(h, L): return "\n".join(["| "+" | ".join(h)+" |", "|"+"---|"*len(h)] + ["| "+" | ".join(map(str, l))+" |" for l in L])
p = rc.pivot_table(index="medicamento", columns="preco_tipo", values="rcei"); np_ = rc.pivot_table(index="medicamento", columns="preco_tipo", values="n_precos"); Ti = T.set_index("medicamento"); o = Ti.rcei_original.sort_values().index; g = lambda m, c: p.at[m, c] if c in p and m in p.index else np.nan
D = R["dist"]; X = R["exposicao"]; C = R["cobertura"]; As = R["assoc"]; E1 = X["contratos judiciais do MS, 2023-26"]; E2 = X["compras judiciais, demais entes, 2020-26"]; am = E1["500 mil–1 mi"]["pela_menor"]+E1["acima de 1 mi"]["pela_menor"]
ad = pd.Series({m: g(m, "administrativo (mediana)")/g(m, "proposto à CONITEC") for m in o if np_.at[m, "administrativo (mediana)"] >= 3}).dropna(); ms = pd.Series({m: g(m, "Ministério (mediana)")/g(m, "proposto à CONITEC") for m in o}).dropna(); ju = pd.Series({m: g(m, "judicial (mediana)")/g(m, "administrativo (mediana)") for m in o if min(np_.at[m, "judicial (mediana)"], np_.at[m, "administrativo (mediana)"]) >= 3}).dropna(); amb = [m for m in o if m in ad.index and m in ms.index]
F = {"A1":"A1: reta exata, dois preços publicados","A2":"A2: custo do fármaco impresso ou dose única","C":"C: aproximado"}
tabela = tab(["Medicamento","Indicação do modelo","Fid.","QALY inc.","Proposto","Ministério","Outros, adm.","Outros, judicial"], [[m, Ti.at[m,"indicacao"], Ti.at[m,"fidelidade"], n(Ti.at[m,"dq"],2), mil(g(m,"proposto à CONITEC")), mil(g(m,"Ministério (mediana)")), mil(g(m,"administrativo (mediana)")), mil(g(m,"judicial (mediana)"))] for m in o])
desc = tab(["Medicamento","Preço observado (R$)","Unidade","Máximo p/ 120 mil","Desconto p/ 120 mil","p/ 200 mil","p/ 500 mil"], [[m, n(Ti.at[m,"preco_observado"],2), Ti.at[m,"unidade"], n(Ti.at[m,"preco_max_120k"],2) if Ti.at[m,"preco_max_120k"] == Ti.at[m,"preco_max_120k"] else "nenhum preço basta", *["já abaixo" if v < 0 else "nenhum preço basta" if v != v else pc(v) for v in (Ti.at[m,"desconto_120k"], Ti.at[m,"desconto_200k"], Ti.at[m,"desconto_500k"])]] for m in o])
NA, J24, RB = R["nacional"], R["judicial_2024"], json.load(open(D6/"res_robustez_2024.json"))
exe = f"""# Atlas, Fase VI: quanto o Estado paga por QALY
Relatório executivo. Valores em reais de novembro de 2026. **QALY aqui é o do modelo econômico, não benefício medido em pacientes.**

## Resposta curta
Entre {D['n']} avaliações de medicamentos com razão de custo-efetividade utilizável, a mediana é **R$ {mil(D['p50'])} por QALY**; metade fica entre R$ {mil(D['p25'])} e R$ {mil(D['p75'])}. Isso usa o preço levado à CONITEC. **Ao preço realmente pago, depende de quem compra:**

- **Ministério da Saúde:** paga pouco acima do prometido. Nos {PR['n']} medicamentos incorporados com compras dos dois tipos depois da decisão, a razão recalculada fica {pc(PR['ministerio']-1)} acima da original (mediana).
- **Estados, municípios e hospitais:** {pc(PR['administrativo']-1)} acima, nos mesmos medicamentos. Pagam mais que o Ministério em {PR['maior']} dos {PR['n']}.
- **Compra judicial x administrativa, nesses entes:** quase igual ({n(ju.median(),2)} vez, {len(ju)} medicamentos).

São poucos medicamentos, então o tamanho exato da diferença é incerto.

![Preços](../figuras/f6_02_precos.png)

## Principais achados
1. **O acordo de preço não acompanha o medicamento.** No Trikafta, a razão vai de R$ {mil(g('Elexacaftor/tezacaftor/ivacaftor','proposto à CONITEC'))} para R$ {mil(g('Elexacaftor/tezacaftor/ivacaftor','administrativo (mediana)'))} por QALY fora do Ministério.
2. **Os contratos judiciais federais compram caro por QALY.** {pc(am)} do valor (R$ 3,65 bi, 2023–2026) foi para medicamentos com razão acima de R$ 500 mil; {pc(E1['sem RCEI/QALY localizada']['pela_menor'])} para medicamentos sem razão por QALY localizada, como o atalureno.
3. **Nos outros entes é bem diferente.** Só {pc(E2['500 mil–1 mi']['pela_menor']+E2['acima de 1 mi']['pela_menor'])} do valor judicial está acima de R$ 500 mil, e {pc(E2['até 40 mil']['pela_menor']+E2['40–120 mil']['pela_menor'])} pode estar abaixo de R$ 120 mil.
4. **Para muitos, negociar não chega ao limiar.** Dos {len(T)} recalculados, {int((T.desconto_120k > .7).sum())} precisariam de desconto acima de 70% para atingir R$ 120 mil por QALY, e {int(T.preco_max_120k.isna().sum())} não chega nem de graça, pelos demais custos do modelo.
5. **A CONITEC passou a olhar mais para a razão.** Depois de novembro de 2022, uma razão dez vezes maior se associa a {n(1/As['depois']['lr']['rc'],1)} vezes menos chance de decisão favorável (IC 95% {n(1/As['depois']['lr']['hi'],1)} a {n(1/As['depois']['lr']['lo'],1)}). Antes, não havia associação.
6. **Na Justiça, não encontrei associação.** Em {n(R['judicial_rcei']['decisoes'])} decisões, a razão não se associou à concessão (razão de chances {n(R['judicial_rcei']['modelo']['rc'],2)}; {n(R['judicial_rcei']['modelo']['lo'],2)} a {n(R['judicial_rcei']['modelo']['hi'],2)}). Isso esconde uma mudança: até setembro de 2024, os medicamentos de razão mais alta eram concedidos um pouco mais; depois, essa vantagem some. A mudança parece gradual e **não pode ser atribuída ao STF**.
7. **A concessão caiu no país.** Nas ações de 2025, {pc(NA['sentenca Estadual']['bruto']['pos']['p'])} das sentenças estaduais e {pc(NA['sentenca Federal']['bruto']['pos']['p'])} das federais foram favoráveis; em 2022 eram {pc(NA['sentenca Estadual']['bruto']['a22']['p'])} e {pc(NA['sentenca Federal']['bruto']['a22']['p'])}. O detalhe por tribunal está em `fase4b/relatorios/01_taxas_33_tribunais.html`.

## Como não ler estes números
- Superar o limiar **não** é motivo automático para negar tratamento; a regra oficial prevê exceções.
- A compra não informa a indicação, e a razão muda conforme a indicação.
- A conta mantém o modelo clínico original, inclusive os modelos feitos pelos fabricantes.
"""
tec = f"""# Atlas, Fase VI: relatório científico
## 1. Base
{C['avaliacoes']} relatórios com razão por QALY, {C['medicamentos']} de medicamentos: {C['trio']} com custo e QALY incrementais e {C['so_rcei']} só com a razão. {C['quadrantes'].get('SE dominante',0)} são dominantes (mais eficazes e mais baratos), {C['quadrantes'].get('NO dominado',0)} dominados. As distribuições usam {D['n']} com custo e benefício positivos, fora os de ganho próximo de zero ou implausível.

## 2. Distribuição, preço original
{tab(['Grupo','n','P10','P25','Mediana','P75','P90','Média geom.'], [[k,v['n'],*[mil(v[c]) for c in ('p10','p25','p50','p75','p90','geometrica')]] for k,v in [('Todas',D),('Só com custo e QALY',R['dist_trio'])]+list(R['grupos'].items())])}

P1 = R$ {n(D['p1'])}; P5 = R$ {mil(D['p5'])}; P95 = R$ {mil(D['p95'])}; P99 = R$ {mil(D['p99'])}. Média de R$ {mil(D['media'])} e desvio-padrão de R$ {mil(D['dp'])}: a média é puxada por poucos extremos, quase todos doenças ultrarraras ou ganho de QALY muito pequeno. **É distribuição de avaliações, não custo médio do SUS**; não somei razões entre populações diferentes.

![Distribuição](../figuras/f6_01_distribuicao.png)

{tab(['Faixa por QALY','Avaliações','Decisão favorável'], [[k,v['n'],pc(v['incorporado'])] for k,v in R['faixas'].items()])}

Medianas por ano: {'; '.join(f"{k}: {mil(v['p50'])} (n={v['n']})" for k,v in R['ano'].items())}.

## 3. Razões recalculadas com preços observados (R$ por QALY)
{tabela}

**Fidelidade.** A1: o relatório publica duas razões para dois preços, o que define a reta exata. A2: o relatório imprime o custo do medicamento, ou a dose é única. C: esse custo não é impresso; supus que ele é 90% a 105% do custo incremental, faixa vista nos modelos que o imprimem. **O comparador não foi atualizado.** Compras desde 2023.

- **Zolgensma:** o custo incremental do modelo (R$ 11,5 mi) supera o preço (R$ 6,2 mi), porque há outros custos no modelo, comparado ao risdiplam. Não consegui explicar toda a diferença.
- **Elevidys:** o preço observado vem de só 3 registros, dois deles sem empenho.
- **Risdiplam e nusinersena:** o preço do modelo supunha isenção de impostos; parte da diferença é tributária.
- **Mepolizumabe 40 mg, tafamidis 61 mg e lumasirana:** até 3 compras cada.

**Só compras posteriores à decisão** (razão recalculada ÷ original; grupos com menos de 3 compras não entram nas medianas dos demais entes):

{tab(['Medicamento','Decisão','Ministério (compras)','Outros, administrativo','Outros, judicial'], [[x.medicamento,'favorável' if str(x.decisao)=='True' else 'desfavorável',*[f"{n(getattr(x,'rz_'+k),2)} ({getattr(x,'n_'+k)})" if getattr(x,'n_'+k) else '–' for k in ('ministerio','administrativo','judicial')]] for x in dd.itertuples()])}

## 4. Preço compatível com cada limiar
{desc}

"Nenhum preço basta" significa que os outros custos do modelo já ultrapassam o limiar com o medicamento de graça. Oficiais: R$ 40 mil (referência) e R$ 120 mil (até três vezes, para casos especiais), de novembro de 2022. As demais faixas são cenários meus; todas estão em `limiares_precos.csv`.

## 5. Exposição judicial por faixa
A indicação da compra é desconhecida. Por isso cada coluna traz dois valores: usando a menor e a maior razão encontrada para o fármaco.

{tab(['Faixa', *X.keys()], [[l, *[f"{pc(v[l]['pela_menor'])} / {pc(v[l]['pela_maior'])}" for v in X.values()]] for l in list(E1)[:-1]]+[['Total (R$ mi)', *[n(v['total_mi']) for v in X.values()]]])}

![Exposição](../figuras/f6_03_exposicao.png)

**QALYs modelados, condicionais.** Se tudo tivesse sido entregue, com a duração e a eficácia do modelo:

{tab(['Medicamento','Contratado (R$ mi)','Fármaco por tratamento completo (R$ mi)','Tratamentos equivalentes','QALYs modelados'], [[r.medicamento,n(r.contratado_mi),n(r.custo_farmaco_tratamento_mi,2),n(r.tratamentos_equivalentes,1),n(r.qaly_modelados)] for r in Q.itertuples()])}

"Tratamentos equivalentes" **não é número de pacientes**: em uso contínuo, o mesmo valor atende muito mais gente por menos tempo. O custo do modelo tem desconto de 5% ao ano; a compra não.

## 6. Associações
{tab(['Modelo','Razão de chances por RCEI 10× maior','IC 95%','n'], [[k,n(v['lr']['rc'],2),f"{n(v['lr']['lo'],2)} a {n(v['lr']['hi'],2)}",v['n']] for k,v in As.items() if k != 'interação']+[['diferença depois/antes de nov/2022',n(As['interação']['lr:pos22']['rc'],2),f"{n(As['interação']['lr:pos22']['lo'],2)} a {n(As['interação']['lr:pos22']['hi'],2)}",As['interação']['n']]])}

- **Reversão após consulta pública:** {R['reversao']['revertidas']} de {R['reversao']['n']} recomendações iniciais desfavoráveis viraram favoráveis. A razão mediana foi R$ {mil(R['reversao']['mediana_revertida'])} nas revertidas e R$ {mil(R['reversao']['mediana_mantida'])} nas mantidas, mas a associação não é conclusiva (RC {n(R['reversao']['modelo']['lr']['rc'],2)}; {n(R['reversao']['modelo']['lr']['lo'],2)} a {n(R['reversao']['modelo']['lr']['hi'],2)}).
- **Decisões judiciais, por menor razão do fármaco:** {'; '.join(f"{k}: {pc(v['mean'])} (n={v['size']})" for k,v in R['judicial_faixa'].items())}.

### A razão passou a pesar na Justiça depois de 2024?
{tab(['Decisões', 'n', 'Concedidas', 'Razão de chances por RCEI 10× maior'], [['até set/2024', J24['antes']['n'], pc(J24['antes']['taxa']), f"{n(J24['lr_antes']['rc'],2)} ({n(J24['lr_antes']['lo'],2)} a {n(J24['lr_antes']['hi'],2)})"], ['desde out/2024', J24['depois']['n'], pc(J24['depois']['taxa']), n(J24['lr_antes']['rc']*J24['interacao']['rc'],2)]])}

A diferença entre os períodos é de {n(J24['interacao']['rc'],2)} vez ({n(J24['interacao']['lo'],2)} a {n(J24['interacao']['hi'],2)}), ajustada por tribunal. Ela resiste ao controle por câncer e doença rara e à retirada de cada um dos 12 fármacos mais frequentes e de cada tribunal. **Mas não é uma quebra em 2024:**

- com uma tendência gradual da associação no modelo, a diferença deixa de ser distinguível de zero ({n(RB['lr x tendência junto']['rc'],2)}; {n(RB['lr x tendência junto']['lo'],2)} a {n(RB['lr x tendência junto']['hi'],2)});
- uma data falsa, setembro de 2022, produz diferença ainda maior ({n(RB['datas falsas']['2022-09'][0],2)});
- ela aparece nos recursos dos tribunais, mas não nas turmas recursais nem na primeira instância, onde há poucos casos.

A leitura mais segura é uma erosão gradual da vantagem dos medicamentos de razão alta, sem data nem causa identificadas. A razão é a do fármaco, porque a indicação do processo não é conhecida.

### Concessão por tribunal
A base do CNJ não informa o medicamento. Por isso as taxas por tribunal **não** podem ser cruzadas com a razão de cada fármaco, e não estimei QALYs de obrigações judiciais por tribunal. Mudança ajustada da liminar entre jul/2023–ago/2024 e 2025: {n(100*NA['liminar Estadual']['pos_menos_pre']['p'])} pontos no tribunal estadual típico e {n(100*NA['liminar Federal']['pos_menos_pre']['p'])} no federal. Variação semelhante já ocorria antes na Justiça Estadual.

São associações. A Lei 14.313/2022 e a mudança no tipo de tecnologia avaliada são explicações concorrentes, e só entram relatórios que publicaram razão por QALY.

## 7. Incerteza
Há sensibilidade ao preço (P10 a P90) e ao ganho de QALY (±20%, em `limiares_precos.csv`). **Não fiz simulação probabilística nem curva de aceitabilidade:** os relatórios raramente publicam as distribuições, e inventá-las daria precisão falsa.
"""
met = f"""# Atlas, Fase VI: método, validação e limitações
## Extração
1. Em cada página que trata de QALY, procuro três números em que **custo ÷ QALY = razão**, dentro do arredondamento publicado.
2. Escolho o caso-base por regras: coerência com os totais, nome do medicamento na linha e razão citada no resumo.
3. **Li a linha de origem de todos os casos selecionados** e abri a página quando havia dúvida.

## Validação
{tab(['Amostra cega','Trio correto','Caso-base correto'], [['1ª, 34 casos','30 (88%)','27 (79%)'],['2ª, 30 casos inéditos, regras revistas','26 (87%); 28 (93%) aceitando erro de custo até 0,5%','24 (80%)']])}

O acerto do caso-base no automático ficou em cerca de 80%, por isso revisei tudo: {int(z.revisao.str.startswith('corrigido').sum())} casos corrigidos ou incluídos à mão e {len(ex)} excluídos. **A base final revisada não passou por nova amostra cega**, e o revisor fui eu mesmo. As {int((z.revisao=='não relido').sum())} avaliações só com a razão vêm da Fase I (precisão de 89%) e não foram relidas.

- **Teste de previsão:** no nivolumabe, a reta de dois preços previu R$ 225.211 por QALY para um terceiro; o relatório publica R$ 225.200.
- **Testes automáticos:** 10, em `testes/test_f6.py`.

## Comparação com a Fase II
{tab(['Caso','Fase II, outros compradores','Fase VI, administrativo','Motivo'], [[r.caso.split(',')[0].split(' (')[0], mil(r.rcei_outras), mil(next((g(m,'administrativo (mediana)') for m in o if m.lower()[:6] == r.caso.lower()[:6]), np.nan)), 'valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui'] for r in f2.itertuples()])}

A edaravona administrativa tem uma única compra; não deve ser interpretada.

A Fase II usava retas de dois preços, que continuam válidas. No nivolumabe, ela partia de dois preços quase iguais; aqui uso dois mais distantes. Nada foi alterado naquela fase.

## Excluídos na revisão
{tab(['Relatório','Motivo'], [[r.id,r.revisao.replace('excluído: ','')] for r in ex.itertuples()])}

## O que não foi feito
- **Parâmetros internos dos modelos** (utilidades, adesão, eventos adversos, extrapolação de sobrevida): não estruturados. Horizonte, desconto e tipo de modelo vêm da Fase I.
- **Separação entre modelo do fabricante e reanálise da CONITEC:** só a origem da demanda foi usada; muitos relatórios misturam os dois.
- **Modelos internacionais (NICE, CDA-AMC, PBAC):** não coletados. Atalureno, volanesorsena, metreleptina, galsulfase e elosulfase seguem sem razão nacional utilizável.
- **Genéricos e biossimilares, PNCP estadual e raridade da doença:** não entraram no recálculo.
- **QALYs esperados das obrigações judiciais por tribunal:** a base do CNJ não informa o medicamento.
- **Economia de negociação em reais:** não estimada; exigiria o número de pacientes por indicação.
"""
dic = "# Atlas, Fase VI: dicionário\n"+tab(["Arquivo em `data/`","Conteúdo"],[["avaliacoes.csv","Base principal: dc e dq (incrementais), rcei (impressa), rcei_calc, rcei_real, quadrante, origem (extraído, reconstruído, só RCEI), revisao, alerta, pagina"],["cenarios.csv","Todos os trios coerentes, com cenários alternativos; não revisados"],["rcei_recalculadas.csv","Uma linha por medicamento e tipo de preço; rcei_min e rcei_max só diferem na fidelidade C"],["limiares_precos.csv","preco_max_Xk, desconto_Xk e bmli_Xk (benefício monetário líquido) para 8 limiares; rcei_dq_80/120 = QALY ±20%"],["exposicao_contratos_judiciais.csv","Contratos por fármaco com menor e maior razão"],["qaly_condicional_judicial.csv","QALYs modelados, condicionais à entrega"],["componente_farmaceutico.csv","Custo do medicamento impresso no modelo"],["validacao_cega_1.csv, validacao_cega_2.csv","Erros encontrados; casos não listados estavam corretos"],["excluidos_revisao.csv","Exclusões e motivos"],["resultados.json","Estatísticas dos relatórios"]])
CSS = "<style>body{font:16px/1.55 system-ui;max-width:980px;margin:2rem auto;padding:0 1rem;color:#222}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border-bottom:1px solid #ddd;padding:6px 9px;text-align:left}th[onclick]{cursor:pointer}td.n{text-align:right;font-variant-numeric:tabular-nums}img{max-width:100%}input{padding:7px;width:260px;font:inherit}</style>"
pag = lambda t, b: f'<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{t}</title>{CSS}<body>{b}</body></html>'
for k, t in {"01_executivo": exe, "02_cientifico": tec, "03_metodo_validacao": met, "04_dicionario": dic}.items(): (F6/"relatorios"/f"{k}.md").write_text(t); (F6/"relatorios"/f"{k}.html").write_text(pag("Atlas, Fase VI", markdown.markdown(t, extensions=["tables","sane_lists"])))
# tabela ordenável
u = z[z.tipo.eq("Medicamento") & ~z.dup].copy(); nome = {i: m for i, m in zip(T.id, T.medicamento)}; val = {}
for r in cj.itertuples(): val[re.sub(r"[aeo]$", "", (re.findall(r"[a-z]{7,}", sa(r.n2)) or ["?"])[0])] = r.valor/1e6
def ev(t): return next((val[re.sub(r"[aeo]$","",w)] for w in re.findall(r"[a-z]{7,}", sa(t)) if re.sub(r"[aeo]$","",w) in val), np.nan)
L = []
for r in u.itertuples():
    m = nome.get(r.id); L.append([str(r.tecnologia), str(r.indicacao).replace("nan", "–")[:110], r.ano, str(r.decisao_positiva).replace("True","favorável").replace("False","desfavorável"), r.dq, r.dc*(r.fator if r.fator == r.fator else 1), r.rcei_real, g(m,"Ministério (mediana)") if m else np.nan, g(m,"administrativo (mediana)") if m else np.nan, g(m,"judicial (mediana)") if m else np.nan, ev(r.tecnologia), Ti.at[m,"desconto_40k"]*100 if m else np.nan, Ti.at[m,"desconto_120k"]*100 if m else np.nan, r.origem.split(":")[0]])
hd = ["Medicamento","Indicação","Ano","Decisão","QALY incremental","Custo incremental (R$)","RCEI original (R$/QALY)","RCEI Ministério","RCEI administrativa","RCEI judicial","Contratos judiciais do MS (R$ mi)","Desconto p/ 40 mil (%)","Desconto p/ 120 mil (%)","Origem"]
pd.DataFrame(L, columns=hd).to_csv(D6/"tabela_final.csv", index=False)
cel = lambda v, j: f"<td>{H.escape(v)}</td>" if isinstance(v, str) else f'<td class="n" data-v="{"" if v != v else v}">{"–" if v != v else n(v, 0) if j in (5,6,7,8,9,11,12) else str(int(v)) if j == 2 else n(v, 3 if j == 4 and abs(v) < .1 else 2 if j == 4 else 1)}</td>'
JS = """<script>const q=document.getElementById('q'),b=document.querySelector('tbody');q.oninput=()=>{const t=q.value.toLowerCase();for(const r of b.rows)r.hidden=!r.textContent.toLowerCase().includes(t)};let c=-1,d=1;function o(i){d=i==c?-d:1;c=i;const k=r=>{const e=r.cells[i];return 'v'in e.dataset?(e.dataset.v===''?null:+e.dataset.v):e.textContent.toLowerCase()};[...b.rows].sort((x,y)=>{const a=k(x),z=k(y);if(a===null)return 1;if(z===null)return -1;return(a>z?1:a<z?-1:0)*d}).forEach(r=>b.append(r))}</script>"""
cab = "".join(f'<th onclick="o({i})">{h}</th>' for i, h in enumerate(hd)); (F6/"relatorios/05_tabela_ordenavel.html").write_text(pag("Custo por QALY por medicamento", f'<h1>Custo por QALY, por medicamento e indicação</h1><p>Reais de nov/2026. Clique no título da coluna para ordenar. RCEI recalculada existe para {len(T)} casos. Desconto negativo: o preço atual já atende ao limiar. Contratos judiciais são do fármaco, não da indicação.</p><p><label>Filtrar <input id="q"></label></p><table><thead><tr>{cab}</tr></thead><tbody>'+"".join("<tr>"+"".join(cel(v, j) for j, v in enumerate(l))+"</tr>" for l in L)+"</tbody></table>"+JS)); print("ok", len(L), round(ad.median(),2), round(ms.median(),2), round(ju.median(),2), "ambos", len(amb))
