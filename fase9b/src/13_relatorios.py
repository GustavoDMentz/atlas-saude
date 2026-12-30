"""Relatórios da IX-B. Todos os números vêm de data/."""
from cb import *; import pandas as pd, numpy as np, base64, markdown, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
J = lambda n: json.load(open(DB/n)); C = lambda n: pd.read_csv(DB/n); br = lambda x, d=1: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", "."); pc = lambda x, d=0: br(100*x, d)+"%"; ab = lambda x, d=0: br(abs(x), d)+"%"
P, E, S, K, L, Q, PJ, SE, RC = J("res_pares.json"), J("res_entrada.json"), J("res_estrategias.json"), J("res_poder.json"), J("res_licitacoes.json"), J("res_qaly.json"), J("res_projecoes.json"), J("res_sensibilidade.json"), J("res_contratos.json")
mo = pd.concat([C("modelos_preco_a.csv"), C("modelos_preco_b.csv")]); st = C("estrategias.csv").set_index("estrategia"); ev = C("evento_entrada.csv"); pt = C("potencial_concorrencia.csv"); ac = C("acordos_risco.csv"); oc = C("orcamento_constante.csv"); rq = C("rcei_cenarios.csv"); par = C("pares_centralizado.csv"); tr = C("trajetoria_ministerio.csv"); pri = C("prioritarios_ms_x_outros.csv")
def m(mod, a, v, c="efeito_pct"): return float(mo[(mo.modelo == mod)&(mo.amostra == a)&(mo.variavel == v)][c].iloc[0])
e = lambda r, g="todas", c="efeito_pct": float(ev[(ev.grupo == g)&(ev.medida == "preço")&(ev.rel == r)][c].iloc[0]); k3 = ev[(ev.grupo == "todas")&(ev.medida == "preço por nº de grupos")].set_index("rel").efeito_pct
t = lambda d: "|"+"|".join(d.columns)+"|\n|"+"---|"*len(d.columns)+"\n"+"\n".join("|"+"|".join(str(x) for x in r)+"|" for r in d.itertuples(index=False)); IM, IV, IF = "item×ano", "item×ano + volume", "item×ano×fabricante + volume"
pv = 1-m(IV, "todos", "ms", "coef")/m(IM, "todos", "ms", "coef"); p2 = "2b. Preço do Ministério, mesmo fabricante (precedente)"; pa = P["apresentação×ano"]; pf = P["mesmo fabricante"]; b = PJ["B"]; a = PJ["A"]; ec = PJ["economia_B_2050"]; A5 = lambda x: f"{br(x[1],0)} ({br(x[0],0)} a {br(x[2],0)})"; cla = pt.groupby("classe")[["gasto_ano_mi","potencial_min_mi","potencial_mi","potencial_max_mi"]].sum()
fal = lambda k: L["falha_por_fabricantes"][k]["deserto"]+L["falha_por_fabricantes"][k]["fracassado"]; ds = lambda k: L["desconto_por_fabricantes"][k]["desconto_mediano"]; prg = L["situacao"]["Pregão"]; anos = " a ".join([min(L["por_ano"]), max(L["por_ano"])])
A, Bc = "#257de0", "#f47230"; plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
def sv(g, n): g.tight_layout(); g.savefig(FB/"figuras"/n, dpi=150); plt.close(g)
z = ev[(ev.grupo == "todas")&(ev.medida == "preço")]; g, x = plt.subplots(figsize=(7.2, 3.5)); x.axhline(0, color="#999", lw=1); x.axvline(-.5, color="#bbb", ls="--", lw=1); x.fill_between(z.rel, z.lo, z.hi, color=A, alpha=.18, lw=0); x.plot(z.rel, z.efeito_pct, color=A, marker="o"); x.set_xlabel("anos desde o segundo fabricante na lista da CMED"); x.set_ylabel("preço frente ao esperado (%)"); sv(g, "entrada.png")
g, x = plt.subplots(figsize=(7.2, 3.6)); pj = C("projecoes.csv"); w = pj[pj.bloco == "B"]
for n, c, l in (("Fase VII, intermediário", Bc, "sem mudança (Fase VII)"), ("Conjunto intermediário", A, "conjunto intermediário"), ("Conjunto otimista", "#2a9d6f", "conjunto otimista")): q = w[w.cenario == n]; x.plot(q.ano, q.p50, color=c, label=l, lw=2)
x.set_ylim(0); x.set_ylabel("R$ bi por ano, reais de 2026"); x.legend(frameon=False); sv(g, "projecao.png")
q = pri[pri.razao_adm_ms.notna()&~pri.med.isin(["mepolizumabe","burosumabe"])].sort_values("v_ms_mi", ascending=False).drop_duplicates("med").sort_values("razao_adm_ms"); g, x = plt.subplots(figsize=(7.2, 4.8)); x.barh(q.med.str.capitalize(), q.razao_adm_ms, color=A, height=.6); x.axvline(1, color="#777", lw=1); [x.text(v+.02, i, br(v, 2), va="center", fontsize=9) for i, v in enumerate(q.razao_adm_ms)]; x.set_xlabel("preço dos demais compradores ÷ preço do Ministério"); sv(g, "ministerio.png")
i67 = C("estrategias_6_7.csv"); i6 = i67[i67.estrategia.str.startswith("6")]; i6m, i6o = i6[i6.comprador.eq("Ministério")], i6[i6.comprador.eq("demais")]; i7a, i7b = i67[i67.estrategia.str.contains("120")], i67[i67.estrategia.str.contains("500")]; top6 = " e ".join(i6.groupby("medicamento").economia_ano_mi.sum().nlargest(2).index); red = PJ["reducao_que_paga_p75"]; red2 = PJ["reducao_que_paga_referencia"]; cx = PJ["custo_expansao_ano_bi"]; tj = S["trajetoria_ms"]["um fabricante"]; H = {h["reducao"]: h for h in PJ["orcamento"]}
top = ", ".join(x.capitalize() for x in list(S["precedente_top"])[:3]); pla = cla.loc["tecnicamente plausível agora"]; rest = PJ["ponte_A"]
Q10 = [("Quanto da diferença de preço vem do volume?", f"Cerca de {pc(pv)} da diferença entre o Ministério e os demais. Dobrar a quantidade se associa a preço {ab(m(IV,'todos','lq'),1)} menor", "associação"),
("Quanto o Ministério economiza?", f"Na mediana, paga {pc(1-pa['mediana'])} menos ({pc(1-pa['ic'][1])} a {pc(1-pa['ic'][0])}) que os demais no mesmo item e ano; {pc(1-pf['mediana'])} menos com o mesmo fabricante. Parte pode ser imposto", "observado"),
("Quanto o preço cai com concorrentes?", f"{ab(e(1))} no primeiro ano, {ab(e(3))} no terceiro e {ab(e(5))} no quinto", "estimado"),
("Que parcela da despesa é reduzível?", f"Fora do Ministério: {pc(st.pct_da_base[p2])} com precedente, {pc(st.pct_da_base['3b. Compra nacional conjunta (volume)'])} com compra conjunta e até {pc(st.pct_da_base['4. Centralização + volume (modelo)'])} no modelo, que é hipotético", "simulado"),
("Quais medicamentos concentram o potencial?", f"{top}: juntos, {pc(sum(list(S['precedente_top'].values())[:3])/st.economia_ano_mi[p2])} da economia com precedente", "simulado"),
("Quanto custa expandir o acesso?", f"R$ {br(cx['p75, preço do Ministério'])} bi por ano a preço do Ministério e R$ {br(cx['p75, preço descentralizado'])} bi a preço dos demais, para levar os estados ao percentil 75 em 11 doenças raras", "simulado"),
("A economia pagaria a nova demanda?", f"Só com preço {pc(red)} menor nos 11 tratamentos. No ritmo de queda já observado, isso levaria cerca de cinco anos", "simulado"),
("Quanto muda até 2050?", f"Na judicialização, de R$ {br(b['Fase VII, intermediário']['acum']['2050'][1],0)} bi para {br(b['Conjunto conservador']['acum']['2050'][1],0)} (conservador), {br(b['Conjunto intermediário']['acum']['2050'][1],0)} (intermediário) ou {br(b['Conjunto otimista']['acum']['2050'][1],0)} (otimista)", "projetado"),
("O que é observado, plausível ou hipotético?", "Observado: preço do Ministério e queda com concorrentes. Plausível: compra conjunta. Hipotético: centralizar tudo, preço por QALY", "classificação"),
("O que não dá para identificar?", "Descontos sigilosos, número de participantes, atrasos, multas, aditivos e o efeito causal de centralizar", "lacuna")]
ex = f"""# Fase IX-B: quanto o Estado consegue negociar

*Projeto Atlas, dezembro de 2026. Reais de 2026. Projeções são cenários, não previsões.*

## Resposta curta
**O que mais baixa preço é a concorrência, não o tamanho da compra.** Quando surge um segundo fabricante, o preço cai {ab(e(3))} em três anos. Dobrar a quantidade comprada se associa a só {ab(m(IV,'todos','lq'),1)} de redução. O Ministério compra mais barato, mas estender o preço dele aos outros compradores, com o mesmo fabricante, economizaria R$ {br(st.economia_ano_mi[p2],0)} milhões por ano, {pc(st.pct_da_base[p2])} do que eles gastam.

## As dez perguntas
{t(pd.DataFrame(Q10, columns=["Pergunta","Resposta","Tipo"]))}

## O que mais chama atenção
- **Um em cada quatro itens em pregão termina sem vencedor.** {pc(prg['deserto']+prg['fracassado'])} ficam desertos ou fracassados. Com um só fabricante, são {pc(fal('1 fabricante'))}; com dez ou mais, {pc(fal('10 ou mais'))}. Depois de falhar, o mesmo item falha de novo em {pc(L['apos_falha']['falha_de_novo'])} das vezes.
- **Nusinersena é o caso mais claro.** Estados e hospitais pagam o dobro do Ministério. Sozinha, responde por R$ {br(S['precedente_top']['NUSINERSENA'],0)} milhões por ano da economia com precedente.
- **Mesmo com fornecedor único, o Ministério vem obtendo quedas.** Nesses itens, o preço caiu {ab(100*tj['var_aa'][2],1)} ao ano na mediana, em {tj['itens']} apresentações desde 2019.
- **Há espaço legal para concorrência que não aconteceu.** Medicamentos com um só fabricante registrado e sem patente localizada, ou já vencida, custam R$ {br(pla.gasto_ano_mi/1e3)} bi por ano. Se a entrada ocorresse, a economia seria de R$ {br(pla.potencial_min_mi/1e3)} a {br(pla.potencial_max_mi/1e3)} bi.
- **O acordo do Zolgensma protege pouco se a terapia funcionar.** Com falha de 5% ao ano, o Estado deixa de pagar {pc(RC['zolgensma']['falha 5%/ano'])}. As falhas reais não são públicas; esse percentual é cenário.

## Cuidados
- **Imposto:** se os demais pagassem 17% de ICMS e o Ministério nada, a diferença mediana de preço desapareceria. Nos casos grandes, como a nusinersena, não.
- **Atas de registro:** sem elas, a vantagem do Ministério, já descontado o volume, cai de {ab(SE['central (corte 20x)']['ministerio_pct'])} para {ab(SE['sem atas de registro']['ministerio_pct'],1)}.
- **Compra registrada não é pagamento**, e preço do Ministério não está automaticamente disponível para estados.
- **Os R$ {br(b['Fase VII, intermediário']['acum']['2050'][1],0)} bi da judicialização e os R$ {br(rest['sem a concorrência suposta na Fase VIII'],0)} bi das 11 doenças não se somam:** há sobreposição.
"""
vol = [("1 fabricante","1 fabricante"),("2 a 3","2 a 3"),("4 a 9","4 a 9"),("10 ou mais","10 ou mais")]
sc = f"""# Poder de negociação do Estado: preços, concorrência e projeções

*Projeto Atlas, Fase IX-B. Classes: OBS observado, EST estimado, SIM simulado sob premissas.*

## 1. Dados
- **Compras registradas de 2010 a 2026** (BPS e Compras.gov.br), limpas na IX-A: {br(m(IM,'todos','ms','n'),0)} linhas após excluir preço de embalagem e valores a mais de 20 vezes da mediana do item. Faltam 2017 a 2019.
- **Licitações da Lei 14.133**, classe medicamentos: {br(L['itens'],0)} itens de {anos}, novos nesta fase. Trazem valor estimado, resultado e situação.
- **CMED de 2011 a 2026:** datas de entrada de cada grupo por substância.
- **Fases V a IX-A:** QALY, projeções, patentes e preços internacionais, sem alteração.

## 2. Centralização e volume (EST)
{t(pd.DataFrame([dict(Modelo=n, **{"Ministério": br(m(k,'todos','ms'))+"%", "Judicial": br(m(k,'todos','judicial'))+"%", "Dobrar o volume": (br(m(k,'todos','lq'))+"%") if v else "—"}) for n, k, v in (("Mesmo item e ano", IM, 0), ("+ volume", IV, 1), ("+ mesmo fabricante", IF, 1), ("+ trimestre e região", "item×ano×trimestre + região + volume", 1), ("Só BPS, com modalidade", "só BPS, com modalidade", 1))]))}

- **{pc(pv)} da vantagem do Ministério some ao controlar o volume.** O resto pode ser negociação, imposto, seleção de itens ou condições de entrega; os dados não separam.
- **Estados pagam o mesmo que municípios** depois do volume ({br(m(IV,'todos','est'))}%).
- **Dispensa** sai {br(m('só BPS, com modalidade','todos','disp'))}% mais cara e **inexigibilidade**, {br(m('só BPS, com modalidade','todos','inex'))}%, no BPS.
- **O prêmio judicial depende da concorrência:** {br(m('volume por nº de fabricantes','10 ou mais','judicial'))}% com dez ou mais fabricantes e {br(m('volume por nº de fabricantes','1 fabricante','judicial'))}% com um só. Onde há monopólio, o desconto obrigatório (CAP) pode explicar o sinal negativo.

### Desconto por volume e concorrência
{t(pd.DataFrame([dict(Fabricantes=n, **{"Dobrar o volume": br(m('volume por nº de fabricantes',k,'lq'))+"%", "Ministério": br(m('volume por nº de fabricantes',k,'ms'))+"%"}) for n, k in vol]))}

Com um só fabricante, comprar mais rende menos, mas comprar pelo Ministério rende mais: {ab(m('volume por nº de fabricantes','1 fabricante','ms'))}. É o padrão esperado quando quem negocia é um comprador grande e único, mas não o prova.

### Pares do mesmo item e ano (OBS)
{t(pd.DataFrame([dict(Comparação=n, Pares=br(v['pares'],0), **{"Ministério ÷ demais": br(v['mediana'],2), "IC 95%": f"{br(v['ic'][0],2)} a {br(v['ic'][1],2)}", "Ministério mais barato": pc(v['ms_mais_barato'])}) for n, v in P.items() if isinstance(v, dict) and 'pares' in v]))}

O Ministério gastou R$ {br(pa['valor_ms_bi'],0)} bi nesses itens. Aos preços dos demais, teria gasto R$ {br(pa['custo_a_preco_dos_outros_bi'],0)} bi. **Essa diferença é um teto aritmético:** as compras dos demais são pequenas, e ninguém compraria milhões de unidades àquele preço. Secuquinumabe, tofacitinibe e upadacitinibe puxam o número.

![Ministério](../figuras/ministerio.png)

- **Elexacaftor, nusinersena, risdiplam e alfagalsidase:** os demais pagam de 1,7 a 2,2 vezes o preço do Ministério, com mesma unidade e fabricante. Confirma a Fase VIII.
- **Imposto:** com ICMS de 12% só para os demais, a razão mediana vai a {br(S['imposto']['ICMS 12%']['mediana_ms_sobre_outros'],2)}; com 17%, a {br(S['imposto']['ICMS 17%']['mediana_ms_sobre_outros'],2)}. O registro não diz se o preço inclui imposto.

## 3. Licitações (OBS)
{t(pd.DataFrame([dict(Fabricantes=k, Itens=br(v['n'],0), Deserto=pc(v['deserto']), Fracassado=pc(v['fracassado']), **{"Desconto mediano sobre o estimado": pc(ds(k))}) for k, v in L['falha_por_fabricantes'].items()]))}

- **Por modalidade:** pregão fecha {pc(L['desconto_modalidade']['Pregão']['desconto_mediano'])} abaixo do estimado; dispensa, {pc(L['desconto_modalidade']['Dispensa']['desconto_mediano'])}; inexigibilidade, zero em {pc(L['desconto_modalidade']['Inexigibilidade']['sem_desconto'])} dos itens.
- **O desconto depende da estimativa** feita pelo próprio órgão. Desconto grande pode ser estimativa alta.
- **Falha repetida:** após falhar, o item falha de novo em {pc(L['apos_falha']['falha_de_novo'])}; após dar certo, em {pc(L['apos_falha']['depois_de_sucesso'])}. Isso pode ser característica do item, não efeito da falha.
- **Fragmentação:** para o mesmo volume anual, dobrar o número de compras se associa a preço {br(K['fragmentacao']['dobrar_numero_de_compras_pct'])}% maior.
- **Concorrência de vendedores não é concorrência de fabricantes:** entre compradores recorrentes, {pc(K['dependencia']['varios_vendedores_um_fabricante'])} do valor tem vários vendedores do mesmo fabricante.
- **Não há indício de fraude nessa análise**, nem ela foi desenhada para isso.

## 4. Entrada de concorrentes (EST)
![Entrada](../figuras/entrada.png)

- **Antes da entrada, o preço não se movia** (entre {br(ev[(ev.grupo=='todas')&(ev.medida=='preço')&(ev.rel<0)].efeito_pct.min())}% e {br(ev[(ev.grupo=='todas')&(ev.medida=='preço')&(ev.rel<0)].efeito_pct.max())}%). Isso favorece ler a queda como efeito, sem provar.
- **Número de concorrentes:** {br(k3[2.0],0)}% com o primeiro, {br(k3[3.0],0)}% com o segundo e {br(k3[4.0],0)}% com três ou mais. São médias de períodos e substâncias diferentes; mais concorrentes também significa mais tempo.
- **Biológicos:** {br(e(3,'biológicos'),0)}% no terceiro ano, com intervalo de {br(e(3,'biológicos','lo'),0)}% a {br(e(3,'biológicos','hi'),0)}% e poucas substâncias.
- **Do registro à primeira venda pública:** mediana de {br(E['atraso_lista_a_compra_anos'][1])} ano. O entrante cobra {pc(1-E['preco_entrante_sobre_pioneiro'])} menos que o pioneiro.
- **Em {E['sem_reducao']['n']} de {E['sem_reducao']['de']} substâncias a queda foi menor que 5%** entre o segundo e o quinto ano.
- **Volume:** já subia no ano anterior à entrada; não dá para atribuir o aumento à concorrência.
- **Alternativa terapêutica e centralização** não têm data única por medicamento; não estimei evento para elas.

## 5. Poder de mercado
- **Concentração:** ir de mercado disperso a monopólio se associa a preço {br(100*(np.exp(K['modelo_hhi']['HHI fabricantes (0 a 1)']['coef'])-1),0)}% maior, com volume e número de vendedores controlados.
- **Vendedores:** dobrar o número deles, a {br(100*(1-2**K['modelo_hhi']['log nº de vendedores']['coef']),0)}% menor.
- **Monopólio bilateral:** em {K['bilateral']['itens']} apresentações, um só fabricante vende ao menos 80% ao Ministério. São R$ {br(K['bilateral']['valor_bi'],0)} bi desde 2022. Das {K['bilateral']['com_serie']} com série, só {K['bilateral']['sem_queda']} não tiveram queda real de preço.

## 6. Compartilhamento de risco
{t(ac[["pais","tecnologia","tipo","situacao","clausulas"]].rename(columns=dict(pais="País",tecnologia="Tecnologia",tipo="Tipo",situacao="Situação",clausulas="Cláusulas documentadas")))}

Simulação do contrato vigente do Zolgensma (SIM; falhas são cenários):

{t(pd.DataFrame([dict(Falha=k, **{"Deixa de pagar": pc(v)}) for k, v in RC['zolgensma'].items()]))}

Só por parcelar, sem falha alguma e com desconto de 5% ao ano, o valor presente cai {pc(RC['so_parcelar_5%'])}. Na proposta do Elevidys, 75% seria pago no primeiro ano; a CONITEC a considerou inadequada, entre outros motivos por isso.

## 7. Estratégias de compra (SIM)
Base: R$ {br(S['base_descentralizada_ano_mi']/1e3)} bi por ano registrados fora do Ministério e da Fiocruz, 2023 a 2026.

{t(pd.DataFrame([dict(Estratégia=i, **{"R$ mi por ano": br(r.economia_ano_mi,0), "% da base": pc(r.pct_da_base,1), "Gasto com referência": pc(r.coberto), "Tipo": tp}) for (i, r), tp in zip(st.iterrows(), ["aritmética","negociável, há precedente","plausível","plausível","hipotética","aritmética","aritmética"])]))}

- **A troca só ocorre quando o preço de referência é menor.** Trocar sempre reduz a economia: o quartil inferior cai para R$ {br(st.liquida_ano_mi['5. Quartil inferior, compras de porte comparável'],0)} mi.
- **Menor preço de lista estrangeiro (6):** o Ministério já paga menos em {int((i6m.razao<=1).sum())} de {len(i6m)} medicamentos. Igualar os demais casos economizaria R$ {br(i6m.economia_ano_mi.sum(),0)} mi por ano no Ministério e R$ {br(i6o.economia_ano_mi.sum(),0)} mi nos outros compradores, {pc(i6.groupby("medicamento").economia_ano_mi.sum().nlargest(2).sum()/i6.economia_ano_mi.sum())} em {top6}. Lista não é preço líquido.
- **Preço compatível com o QALY (7), hipotético:** nos {i7a.medicamento.nunique()} medicamentos com modelo, chegar a R$ 120 mil/QALY exigiria cortar {pc(i7a.economia_ano_mi.sum()/i7a.gasto_ano_mi.sum())} do gasto de R$ {br(i7a.gasto_ano_mi.sum()/1e3)} bi por ano; a R$ 500 mil, {pc(i7b.economia_ano_mi.sum()/i7b.gasto_ano_mi.sum())}. O Zolgensma entra com economia zero, porque nenhum preço o levaria a esses valores. Nada indica que os fabricantes aceitariam.
- **Teto de despesa:** limitar a expansão ao gasto atual evitaria R$ {br(a['Expansão ao p75']['acum']['2050'][1]-a['Expansão com teto no gasto atual']['acum']['2050'][1],0)} bi até 2050, mas transfere ao fabricante ou ao paciente o que passar do teto.
- **Capacidade produtiva** e abastecimento não têm dado público por fabricante. Entram só como atraso de 1 a 8 anos na entrada.

### Potencial com concorrência, por situação de patente
{t(pd.DataFrame([dict(Situação=i, **{"Gasto por ano, R$ mi": br(r.gasto_ano_mi,0), "Economia, R$ mi (10% a 50%)": f"{br(r.potencial_min_mi,0)} a {br(r.potencial_max_mi,0)}"}) for i, r in cla.iterrows()]))}

{t(pt[pt.classe.eq("tecnicamente plausível agora")].head(10).assign(g=lambda x: x.gasto_ano_mi.map(lambda v: br(v,0)), q=lambda x: x.potencial_mi.map(lambda v: br(v,0)), m=lambda x: x.medicamento.str.capitalize())[["m","situacao","g","q"]].set_axis(["Medicamento","Patente","Gasto por ano, R$ mi","Economia central (31%)"], axis=1))}

"Sem patente localizada" não é "sem patente": a busca não cobriu todas as famílias.

## 8. Custo por QALY
- **Fora do Ministério, o custo por QALY é {pc(Q['pares_ms_desc']['razao']-1)} maior** na mediana de {Q['pares_ms_desc']['n']} medicamentos.
- **Ao preço do Ministério, {Q['Ministério (mediana)']['ate_120k']} de {Q['Ministério (mediana)']['n']} ficam abaixo de R$ 120 mil** e {Q['Ministério (mediana)']['ate_500k']} abaixo de R$ 500 mil, que é só um cenário. Com queda de 37%, {Q['entrada de concorrentes (3º ano)']['ate_120k']} de {Q['entrada de concorrentes (3º ano)']['n']} atingiriam R$ 120 mil.
- **Zolgensma não chega a R$ 120 mil nem de graça:** os outros custos do modelo já passam disso.

{t(rq.pivot_table(index=["medicamento","fidelidade"], columns="cenario", values="rcei")[["descentralizado (mediana)","Ministério (mediana)","entrada de concorrentes (3º ano)"]].dropna().div(1e3).map(lambda v: br(v,0)).reset_index().set_axis(["Medicamento","Fidelidade","Demais, R$ mil/QALY","Ministério","Com concorrentes"], axis=1))}

A1 e A2 são reconstruções; C é aproximação.

## 9. Expansão sob orçamento constante (SIM)
{t(pd.DataFrame([dict(Redução=k, **{"Economia, R$ mi por ano": br(h['economia_mi'],0), "Tratamentos a mais": br(h['adicionais'],0), "Doenças em que cobre a lacuna": f"{h['doencas_cobertas']} de 11"}) for k, h in H.items()]))}

- **A lacuna até o percentil 75 é de {br(H['5%']['lacuna'],0)} pacientes.** Redução média de {pc(red)} pagaria a expansão; para a referência epidemiológica, seriam {pc(red2)}.
- **Na última linha**, a economia só existe para quem hoje paga o preço descentralizado.
- **Nada garante que o recurso poupado volte para a mesma política.**

## 10. Projeções até 2050 (SIM)
![Projeção](../figuras/projecao.png)

### Judicialização nacional
{t(pd.DataFrame([dict(Cenário=k, **{y: br(v['acum'][y][1],0) for y in ("2030","2035","2040")}, **{"2050 (5% a 95%)": A5(v['acum']['2050']), "Valor presente a 5%": br(v['vp']['5%'][1],0)}) for k, v in b.items()]))}

### Onze doenças raras
{t(pd.DataFrame([dict(Cenário=k, **{y: br(v['acum'][y][1],0) for y in ("2030","2035","2040")}, **{"2050": A5(v['acum']['2050']) if v['acum']['2050'][2]-v['acum']['2050'][0] > .1 else br(v['acum']['2050'][1],0)}) for k, v in a.items()]))}

- **Os R$ 95 bi da Fase VIII** viram R$ {br(rest['sem a concorrência suposta na Fase VIII'],0)} bi sem a concorrência que ela supunha, e R$ {br(rest['preço descentralizado'],0)} bi se tudo fosse comprado ao preço dos demais.
- **O que mais pesa na incerteza da economia:** o tamanho futuro do próprio gasto (correlação {br(PJ['sens_B']['base'],2)}) e o ritmo de renegociação ({br(PJ['sens_B']['nego'],2)}).
- **Linhas sem intervalo** são contas determinísticas; não atribuí distribuição a elas.
- **Desconto real de 0%, 3%, 5% e 7%** está em `res_projecoes.json`.
"""
mt = f"""# Método, validação e limites

## Integridade
Fases I a IX-A conferidas por hash, sem alteração. A IX-A foi congelada antes do fechamento desta fase; a IX-B começou enquanto terminava a coleta de pagamentos da IX-A, que não alimenta estes cálculos.

## Métodos
- **Preços:** logaritmo do preço real, efeito fixo de apresentação e ano, erro agrupado por apresentação.
- **Entrada:** imputação. Efeitos de item e ano são ajustados só em observações sem concorrente; o efeito é o observado menos o previsto. Intervalo por 300 reamostragens de substâncias.
- **QALY:** custo incremental = parte fixa + parte do remédio × preço novo ÷ preço do modelo. Nunca multipliquei a razão inteira.
- **Projeções:** Fase VII para a judicialização e Fase VIII para as 11 doenças. Estratégias entram como fator de preço, com implantação em três anos. Preço menor só age nos 64% pagos por estados e municípios.

## Premissas minhas (SUP)
- Queda com concorrentes nas projeções: 10% a 50%, centro 31%.
- Parte do gasto judicial que ganha concorrente até 2035: 10% a 40%.
- Renegociação: ritmo observado entre os quartis, por até dez anos; metade do ritmo na judicialização.
- Falhas das terapias gênicas: cenários de 0 a 30% ao ano.

## Auditoria
- **Leitura de 40 pares sorteados** Ministério × demais: apresentação e unidade coincidem em 40. Em 3 (omalizumabe, burosumabe 10 mg e bosentana), o preço sugere cadastro trocado. Leitura minha, não independente.
- **Fiocruz** foi retirada da base descentralizada depois da primeira rodada.
- **Suspeita descartada:** os preços muito baixos do Ministério não eram erro de unidade; repetem-se por vários anos.
- **Testes automáticos:** `testes/testes.py`.

### Sensibilidade
{t(pd.DataFrame([dict(Amostra=k, Ministério=br(v['ministerio_pct'])+"%", Judicial=br(v['judicial_pct'])+"%", **{"Dobrar o volume": br(v['dobrar_volume_pct'])+"%"}) for k, v in SE.items()]))}

**Duas conclusões são frágeis.** A vantagem do Ministério líquida de volume depende das atas de registro, que são preço-teto. E o prêmio judicial some quando se cortam preços a mais de 2 vezes da mediana: ele vem de poucas compras muito caras.

## Divergências com fases anteriores
- **Prêmio judicial:** a Fase V achou 16% com o mesmo volume; aqui são {br(m(IV,'todos','judicial'),0)}%, com base mais limpa.
- **Onze doenças:** R$ 95 bi e R$ {br(rest['sem a concorrência suposta na Fase VIII'],0)} bi diferem só pela concorrência suposta.
- Nada foi alterado retroativamente.

## O que ficou de fora
- **Número de participantes e propostas válidas, aditivos, multas e atrasos:** a API não informa.
- **Licitações de maio a setembro de 2026:** quase vazias na origem. Itens anteriores à Lei 14.133 não entram.
- **Tributação, frete e prazo:** não constam do registro de compra.
- **Resultado do acordo do Zolgensma e avaliação final do piloto da nusinersena:** não encontrei publicados.
- **Espanha, França e Alemanha:** não achei cláusulas em fonte oficial.
- **Economia por município:** a base permite por estado e tipo de comprador; ver o painel.

## O que pode ser publicado
| Resultado | Força |
|---|---|
| Queda após a entrada de concorrentes | alta, com o intervalo |
| Falhas em pregão por número de fabricantes | alta como descrição |
| Preço do Ministério menor no mesmo item | alta como descrição; imposto não separado |
| Vantagem do Ministério líquida de volume | baixa |
| Economia com precedente | média |
| Centralização de tudo e projeções | cenário; não citar como previsão |
"""
DIC = {"painel_precos.parquet":"Base comparativa de preços, uma linha por compra","pares_centralizado.csv":"Ministério e demais, por item e ano","prioritarios_ms_x_outros.csv":"O mesmo, medicamentos prioritários","modelos_preco_a.csv":"Regressões de preço (bloco a)","modelos_preco_b.csv":"Regressões de preço (bloco b)","entradas_cmed.csv":"Data do 2º, 3º e 4º grupo por substância","evento_entrada.csv":"Estudo de evento","entrada_por_substancia.csv":"Efeito por substância","licitacoes_itens.parquet":"Itens de licitação","estrategias.csv":"Economia por estratégia","estrategias_recortes.csv":"Economia por medicamento, estado e comprador","trajetoria_ministerio.csv":"Variação do preço do Ministério","monopolio_bilateral.csv":"Fabricante único e Ministério como comprador principal","potencial_concorrencia.csv":"Gasto, patente e economia potencial","estrategias_6_7.csv":"Referência internacional e preço por QALY","acordos_risco.csv":"Acordos, cláusulas e fonte","contratos_simulados.csv":"Contratos por resultado","rcei_cenarios.csv":"Custo por QALY, benefício líquido e preço máximo","orcamento_constante.csv":"Tratamentos adicionais","projecoes.csv":"Projeções anuais","amostra_auditoria_pares.csv":"Pares lidos na auditoria"}
def cols(n): import pyarrow.parquet as pq; return ", ".join(pd.read_csv(DB/n, nrows=2).columns if n.endswith("csv") else pq.ParquetFile(DB/n).schema_arrow.names)
dc = "# Dicionário de dados\n\nArquivos em `data/`. Preços em reais de 2026; `coef` em logaritmo; `efeito_pct` em porcentagem.\n\n"+"\n".join(f"### `{k}`\n{v}.\n\nColunas: {cols(k)}.\n" for k, v in DIC.items())
CSS = "<meta charset=utf-8><meta name=viewport content='width=device-width'><style>body{font:16px/1.55 system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#191919;background:#fff}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border:1px solid #ddd;padding:.35rem .6rem;text-align:left}img{max-width:100%}</style>"
for n, x in (("01_executivo", ex), ("02_cientifico", sc), ("03_metodo_validacao", mt), ("04_dicionario", dc)):
    assert "nan" not in re.findall(r"\bnan\b", x), n; (FB/f"relatorios/{n}.md").write_text(x); h = re.sub(r'src="\.\./figuras/([^"]+)"', lambda k: 'src="data:image/png;base64,'+base64.b64encode((FB/"figuras"/k[1]).read_bytes()).decode()+'"', markdown.markdown(x, extensions=["tables"])); (FB/f"relatorios/{n}.html").write_text(CSS+h)
print(ex); print(sc)
