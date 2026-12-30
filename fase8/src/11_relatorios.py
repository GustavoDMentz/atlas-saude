"""Relatórios finais da Fase VIII; todos os números vêm de data/."""
from c8 import *; import pandas as pd, numpy as np, base64, markdown, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
J = lambda n: json.loads((D8/n).read_text()); M, S, FC = J("res_modelos.json"), J("res_simulacao.json"), J("fator_paciente_autorizacao.json"); B = pd.read_csv(D8/"base_uf_modelo.csv", index_col=0); o = pd.read_csv(D8/"esperado_registrado.csv").set_index("doenca"); e = pd.read_csv(D8/"exposicao_doenca.csv").set_index("doenca"); p = pd.read_csv(D8/"permanencia.csv").set_index("doenca"); f = pd.read_csv(D8/"decomposicao_uf.csv", index_col=0); pj = pd.read_csv(D8/"projecao_doencas.csv"); cv = pd.read_csv(D8/"convergencia_uf.csv"); mu = pd.read_csv(D8/"municipios.csv")
b = lambda x, d=0: "–" if x is None or x != x else f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", "."); fx = lambda t, d=1: f"{b(t[1], d)} ({b(t[0], d)} a {b(t[2], d)})"; T = lambda h, R: "| "+" | ".join(h)+" |\n|"+"---|"*len(h)+"\n"+"\n".join("| "+" | ".join(str(c) for c in r)+" |" for r in R)
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999", "axes.grid": True, "grid.color": "#e9e9e9", "axes.axisbelow": True}); AZ, LA, CL = "#257de0", "#f47230", "#9dc8f7"
al = pd.read_csv(D8/"decomposicao_todas_acoes.csv", index_col=0); vr, pz = pd.read_csv(D8/"volume_x_registro.csv"), pd.read_csv(D8/"precos_doencas.csv")
def sv(g, n): g.tight_layout(); g.savefig(F8/"figuras"/n, dpi=150); plt.close(g)
RA = [k for k in e.index]; q = e.loc[RA]; r = o.loc[RA]; tr = pd.read_csv(D8/"tratados_uf.csv", index_col=0)
g, a = plt.subplots(figsize=(8, 4.2)); y = range(len(RA))[::-1]
for i, k in zip(y, RA): a.plot([o.esperado_baixo[k], o.esperado_alto[k]], [i, i], color=CL, lw=8, solid_capstyle="round"); a.plot(o.registrados[k], i, "o", color=LA, ms=8, mec="white", mew=1.5)
a.set_xscale("log"); a.set_yticks(list(y), RA); a.set_xlabel("pessoas, escala logarítmica"); a.set_title("Em tratamento no SUS (ponto) e faixa esperada pela epidemiologia (barra)", loc="left", fontsize=10.5); sv(g, "f8_01_esperado_registrado.png")
K = ["demografia","diagnostico","propensao_ajuizar","concessao","gasto_por_acao_favoravel"]; NK = ["idade da\npopulação","diagnóstico","propensão\na ajuizar","concessão","gasto por ação\nfavorável"]; g, a = plt.subplots(figsize=(8, 3.6)); w = .38
for j, (u, c) in enumerate((("RS", AZ), ("SC", LA))):
    v = f.loc[u, K].values; a.bar(np.arange(5)+(j-.5)*w, v, w*.94, color=c, label=u); [a.annotate(b(z, 2), (i+(j-.5)*w, z), xytext=(0, 3), textcoords="offset points", ha="center") for i, z in enumerate(v)]
a.axhline(1, color="#444", lw=1); a.set_xticks(range(5), NK); a.grid(axis="x", visible=False); a.legend(frameon=False); a.set_ylabel("vezes a média"); a.set_title("O que diferencia o gasto judicial de RS e SC (só ações estaduais; 1 = média)", loc="left", fontsize=10.5); sv(g, "f8_02_rs_sc.png")
g, a = plt.subplots(figsize=(8, 3.8)); 
for n, c in (("cobertura atual", AZ), ("convergência ao p75", LA), ("referência epidemiológica", "#00b894")): z = pj[pj.cenario.eq(n)]; a.fill_between(z.ano, z.p5, z.p95, color=c, alpha=.12, lw=0); a.plot(z.ano, z.p50, color=c, lw=2); a.annotate(n, (2050, z.p50.iloc[-1]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9)
a.set_xlim(2027, 2058); a.set_xticks([2027,2030,2035,2040,2045,2050]); a.set_ylim(0); a.set_ylabel("R$ bi de 2026 por ano"); a.set_title(f"Gasto anual com {len(RA)} doenças, por cenário de cobertura", loc="left", fontsize=10.5); sv(g, "f8_03_projecao.png")
z = B.sort_values("acoes_100k"); g, a = plt.subplots(figsize=(8, 5.4)); a.barh(z.index, z.acoes_100k, color=[LA if u in ("RS","SC") else AZ for u in z.index], height=.7); a.grid(axis="y", visible=False); [a.annotate(b(v), (v, i), xytext=(3, 0), textcoords="offset points", va="center", fontsize=8.5) for i, v in enumerate(z.acoes_100k)]; a.set_xlabel("ações novas de medicamentos por 100 mil habitantes ao ano, 2023 a 2025"); sv(g, "f8_04_acoes.png")
sn = S["sens"]; g, a = plt.subplots(figsize=(8, 3)); L = sorted(sn.items(), key=lambda x: x[1][1]-x[1][0]); [(a.barh(i, v[1]-v[0], left=v[0], color=AZ, height=.5), a.annotate(b(v[0], 1), (v[0], i), xytext=(-4, 0), textcoords="offset points", ha="right", va="center"), a.annotate(b(v[1], 1), (v[1], i), xytext=(4, 0), textcoords="offset points", va="center")) for i, (n, v) in enumerate(L)]; a.axvline(S["central_bi"], color="#444", lw=1); a.set_yticks(range(len(L)), [n for n, _ in L]); a.grid(axis="y", visible=False); a.set_xlim(2, 12); a.set_xlabel("R$ bi por ano se todos os elegíveis fossem tratados"); sv(g, "f8_05_sensibilidade.png")
rg = M["reg"]; ac = rg["ações por 100 mil hab."]; rt = rg["doenças raras tratadas"]; V = M["variancia_identidade"]; VI = M["variancia_ic"]; C = S["convergencia"]; AT = S["atuarial"]; EQ = S["equalizacao_bi"]; TA = S["triagem_ame"]; pc = lambda x: f"{b(x*100)}%"; vi = lambda k: f"{pc(V[k])} ({pc(VI[k][0])} a {pc(VI[k][1])})"; d500 = mu["pop"][mu.dist_km > 500].sum()/mu["pop"].sum()
menor = (o.registrados/o.esperado).loc[RA].sort_values(); rn = B.groupby("regiao").apply(lambda x: np.average(x.trat_raras, weights=x["pop"])); lo_, hi_ = B.trat_raras.idxmin(), B.trat_raras.idxmax(); NA = [k for k in p.index if k in ("AME 5q","Fibrose cística","HPN","Fabry","Gaucher","Amiloidose hereditária","MPS I","MPS II","MPS IVA e VI","Pompe","Esclerose múltipla","Hipertensão pulmonar","Artrite reumatoide","Asma","Dermatite atópica","Risdiplam (AME)","Nusinersena (AME)","Modulador tríplice (FC)","Eculizumabe (HPN)")]
G8 = [k for k in ("Fibrose cística","HPN","Fabry","Gaucher","MPS II","MPS IVA e VI") if k in p.index]; sm = float(np.average(p.saida_12m[G8], weights=p.estoque_set25[G8]))
FT = "Reais de 2026. **Observado:** registro administrativo. **Estimado:** epidemiologia aplicada à população. **Suposto:** premissa declarada."
Q = T(["Pergunta","Resposta","Natureza"], [
("Quanto da diferença de gasto judicial vem da idade da população?", f"Quase nada: {vi('l_demog')} da variação entre {len(f)} estados", "Estimado"),
("Quanto vem da capacidade de diagnóstico?", f"{vi('l_diag')} do gasto. Já nas doenças raras tratadas, especialistas e hemofilia respondem por {b(rt['blocos']['diagnóstico']*100)} dos {b(rt['r2']*100)} pontos explicados", "Associação"),
("E do acesso administrativo e judicial?", f"Propensão a ajuizar: {vi('l_prop')} do gasto; {pc(M['variancia_todas']['propensao'])} se incluídas as ações federais. Concessão: {vi('l_conc')}", "Associação; propensão é o que sobra das ações"),
("Onde a diferença entre esperado e registrado é maior?", ", ".join(f"{k} ({pc(v)})" for k, v in menor.head(4).items())+" do esperado em tratamento", "Estimado, faixa ampla"),
("Quanto custaria ampliar o acesso?", f"R$ {b(C['mediana']['bi'],2)} bi por ano se os estados abaixo chegassem à mediana; R$ {b(C['percentil 75']['bi'],1)} bi no percentil 75; R$ {b(C['percentil 90']['bi'],1)} bi no 90", "Simulação"),
("O que muda até 2050?", f"De R$ {fx(AT['cobertura atual']['acum']['2050'],0)} bi para R$ {fx(AT['convergência ao p75']['acum']['2050'],0)} bi no percentil 75", "Projeção condicional"),
("Quanto fica sem explicação?", f"{b((1-ac['r2'])*100)}% da diferença nas ações por habitante; {b((1-ac['loo'])*100)}% ao prever estados deixados de fora", "Estimado")])
ex = f"""# Atlas, Fase VIII: a demanda que os registros não mostram
{FT}

{Q}

## Principais resultados
1. **Rio Grande do Sul e Santa Catarina gastam mais sobretudo porque ajuízam mais.** São {b(B.acoes_100k['RS'])} e {b(B.acoes_100k['SC'])} ações por 100 mil habitantes ao ano, contra {b(B.acoes.sum()/B['pop'].sum()*1e5)} no país. Descontados idade e diagnóstico, a propensão a ajuizar é {b(al.propensao['RS'],1)} e {b(al.propensao['SC'],1)} vezes a média.
2. **O resultado do Rio Grande do Sul é firme; o de Santa Catarina depende da conta.** Lá, mais da metade das ações corre na Justiça Federal. Contando só as estaduais, a propensão catarinense fica quase na média ({b(f.propensao_ajuizar['SC'],1)}) e o que pesa é o gasto por ação ({b(f.gasto_por_acao_favoravel['SC'],1)}).
3. **Tratar doença rara depende de onde se mora.** Ajustado à população, {hi_} tem {b(B.trat_raras[hi_]/max(B.trat_raras[lo_],.01),0)} vezes mais pacientes em tratamento que {lo_}. No Norte, a taxa é {pc(rn['Norte'])} da nacional.
4. **A saída de tratamento agora foi medida.** Em 12 meses, {pc(sm)} dos pacientes de seis doenças raras deixaram de aparecer no programa. Isso cabe na faixa de 5% a 18% que a Fase VII havia suposto para doenças crônicas.
5. **Equalizar tem custo limitado; tratar todos os elegíveis, não.** Levar os estados ao percentil 75 custaria R$ {b(C['percentil 75']['bi'],1)} bi por ano; atender todos os elegíveis estimados, mais R$ {fx(C['referência epidemiológica']['bi'],0)} bi.
6. **Triar todos os recém-nascidos para AME é barato perto do tratamento.** O exame custaria R$ {fx(TA['custo_mi'],0)} mi por ano (preço suposto) e encontraria {fx(TA['casos'],0)} casos; tratá-los em dose única, R$ {fx(TA['dose_unica_mi'],0)} mi.

## O que é robusto e o que não é
- **Robusto:** a propensão a ajuizar no Rio Grande do Sul; a desigualdade regional no tratamento; o baixo peso da idade.
- **Depende de hipóteses:** quantos são os elegíveis, o custo de tratar todos e tudo depois de 2030.
- **Não identificável:** quantas pessoas estão sem diagnóstico. A diferença entre esperado e registrado também inclui quem se trata por plano, por ação judicial ou não precisa do remédio.

## Relação com a Fase VII
Os R$ 193 bi da Fase VII medem todo o gasto **judicial**. Aqui são {len(RA)} doenças, por **qualquer via do programa especializado do SUS**. Os dois números se sobrepõem em parte e não devem ser somados.
"""
ci = f"""# Atlas, Fase VIII: relatório científico
{FT}

## Perguntas obrigatórias
{Q}

## 1. Esperado e registrado
Pacientes com medicamento do componente especializado em agosto ou setembro de 2026, contados por identificador criptografado:

{T(["Doença","Registrados","Esperado (faixa)","Registrado ÷ esperado","Parâmetro"], [(k, b(o.registrados[k]) if o.registrados[k] > 0 else "sem código próprio", f"{b(o.esperado[k])} ({b(o.esperado_baixo[k])} a {b(o.esperado_alto[k])})", pc(o.razao[k]) if o.registrados[k] > 0 else "–", ("lido" if o.origem[k]=="R" else "literatura, não relida")+": "+o.nota[k]) for k in o.index])}

![Esperado e registrado](../figuras/f8_01_esperado_registrado.png)

**A diferença não é o número de não diagnosticados.** Ela mistura quem não tem diagnóstico, não é elegível, trata-se por plano ou ação judicial, recebe por outro canal ou não retirou o remédio naquele mês. Exemplos: o Paraná quase não registra AME nem fibrose cística nesse sistema, e a nusinersena foi comprada para cinco vezes mais pacientes do que os registrados (seção 6). Hemofilia usa o cadastro nacional. Duchenne, SHUa, neuromielite e acondroplasia não têm tratamento de alto custo registrado aqui.

**Classificação das diferenças:** AME, sub-registro mensal e canal; fibrose cística, canal e critérios (o registro nacional tinha 5.930 pessoas em 2023); HPN, Fabry e Pompe, possível subdiagnóstico e inelegibilidade; MPS, efeito fundador plausível no Nordeste (Pernambuco, Paraíba e Rio Grande do Norte acima do esperado); amiloidose, distribuição ligada à ascendência portuguesa.

## 2. Capacidade de diagnóstico
{T(["Região","Doenças raras tratadas (Brasil = 1)","Hemofilia A por 100 mil homens","Geneticistas no SUS por milhão","Neurologistas no SUS por 100 mil","Distância média ao centro, km"], [(x, b(np.average(v.trat_raras, weights=v['pop']),2), b(np.average(v.hemoA_100k_h, weights=v['pop']),1), b(np.average(v.geneticista_sus, weights=v['pop'])*10,2), b(np.average(v.neurologista_sus, weights=v['pop']),1), b(np.average(v.dist_raras, weights=v['pop']))) for x, v in B.groupby("regiao")])}

- **Centros:** {int(B.centros_raras.sum())} serviços habilitados em doenças raras, em {int((B.centros_raras > 0).sum())} estados; {pc(d500)} da população mora a mais de 500 km de um. Distância em linha reta, não tempo de viagem.
- **Hemofilia como termômetro:** a doença é genética e tem frequência quase uniforme, então a taxa registrada indica capacidade de encontrar casos. Vai de {b(B.hemoA_100k_h.min(),1)} ({B.hemoA_100k_h.idxmin()}) a {b(B.hemoA_100k_h.max(),1)} ({B.hemoA_100k_h.idxmax()}). O Distrito Federal é inflado por quem vem de fora.
- **Municípios:** a cada duplicação da distância, a taxa de tratamento muda {b((M['mun']['com_uf'][0]-1)*100)}% dentro do mesmo estado (IC 95%: {b((M['mun']['com_uf'][1]-1)*100)}% a {b((M['mun']['com_uf'][2]-1)*100)}%).
- O cadastro mostra vínculo profissional, não consulta realizada. Laboratórios moleculares não foram contados.

## 3. Por que os estados gastam diferente
**Identidade:** gasto por habitante = idade × diagnóstico × propensão a ajuizar × concessão × gasto por ação favorável.

{T(["Estado","Gasto relativo","Idade","Diagnóstico","Propensão","Concessão","Gasto por ação"], [(u, *[b(v, 2) for v in f.loc[u]]) for u in f.sort_values("gasto_relativo", ascending=False).index])}

![RS e SC](../figuras/f8_02_rs_sc.png)

**Parcela da variação entre estados (intervalo de 90%):** propensão {vi('l_prop')}; gasto por ação {vi('l_custo')}; concessão {vi('l_conc')}; diagnóstico {vi('l_diag')}; idade {vi('l_demog')}. São só {len(f)} estados: ficaram de fora os que quase não registram sentenças e quatro com quebra contábil em 2025. "Propensão" é o que resta das ações depois de idade e diagnóstico; inclui cultura jurídica, oferta administrativa e registro.

**Com as ações federais incluídas** (no Sul, o estado muitas vezes também é réu nelas):

{T(["Estado","Propensão","Gasto por ação"], [(u, b(al.propensao[u],2), b(al.gasto_por_acao[u],2)) for u in ("RS","SC","PR","TO","PB","ES","GO")])}

A verdade está entre as duas versões, porque não se sabe quanto o estado paga nas ações federais.

![Ações](../figuras/f8_04_acoes.png)

**Regressões com os 27 estados (parcelas de Shapley do R²):**

{T(["Resultado","n","R²","R² do acaso (p95)","R² fora da amostra","Idade","Renda e educação","Diagnóstico","Advogados","Plano"], [(n, v['n'], b(v['r2'],2), b(v['r2_acaso_p95'],2), b(v['loo'],2), *[b(v['blocos'][k],2) for k in ("demografia","renda e educação","diagnóstico","advogados","plano privado")]) for n, v in rg.items()])}

- R² fora da amostra negativo significa que o modelo prevê pior que a média: **gasto e concessão não são explicados por esses indicadores.**
- O modelo prevê {b(M['rs_sc_predito']['RS'][1])} ações por 100 mil no Rio Grande do Sul; há {b(M['rs_sc_predito']['RS'][0])}. Em Santa Catarina, {b(M['rs_sc_predito']['SC'][1])} contra {b(M['rs_sc_predito']['SC'][0])}.
- As variáveis andam juntas (inflação de variância de até {b(max(M['vif'].values()),0)}), então a divisão entre blocos é incerta.
- Há agrupamento espacial nas ações (Moran {b(M['moran']['ações'][0],2)}, p = {b(M['moran']['ações'][1],2)}), que some nos resíduos (p = {b(M['moran']['resíduo do modelo'][1],2)}).

## 4. Dez hipóteses para RS e SC
{T(["Hipótese","RS","SC"], [
("1. População mais velha", f"Fraca: fator {b(f.demografia['RS'],2)}", f"Rejeitada: {b(f.demografia['SC'],2)}"),
("2. Mais diagnóstico", f"Fraca: {b(f.diagnostico['RS'],2)}", f"Rejeitada: {b(f.diagnostico['SC'],2)}"),
("3. Mais advogados", f"Compatível: {b(B.adv['RS'])} por 100 mil, contra {b((B.adv*B['pop']).sum()/B['pop'].sum())} no país", f"Fraca: {b(B.adv['SC'])}"),
("4. Maior propensão a ajuizar", f"**Principal: {b(f.propensao_ajuizar['RS'],1)} vezes**", f"**Principal com as ações federais: {b(al.propensao['SC'],1)} vezes**; só com as estaduais, {b(f.propensao_ajuizar['SC'],1)}"),
("5. Maior concessão", f"Pequena: {b(f.concessao['RS'],2)}; caiu muito depois de 2024", f"Rejeitada: {b(f.concessao['SC'],2)}"),
("6 e 7. Tratamento mais caro ou mais longo", f"Rejeitada: {b(f.gasto_por_acao_favoravel['RS'],2)}", f"Entre {b(al.gasto_por_acao['SC'],1)} e {b(f.gasto_por_acao_favoravel['SC'],1)} vezes, conforme a conta (custo e duração não se separam)"),
("8. Contabilidade", "Possível", "Possível: lança na subfunção hospitalar"),
("9. Menor oferta administrativa", f"Sem apoio: doenças raras tratadas em {b(B.trat_raras['RS'],2)} da média", f"Sem apoio: {b(B.trat_raras['SC'],2)}"),
("10. Doença mais frequente", "Só esclerose múltipla e fibrose cística; efeito pequeno", "Idem")])}

## 5. Permanência em tratamento, medida
Pacientes de setembro de 2025 procurados em agosto e setembro de 2026, em {int(p.ufs.iloc[0])} estados:

{T(["Doença ou medicamento","Pacientes em 2025","Saíram em 12 meses (IC 95%)","Entradas em 12 meses","Variação do total"], [(k, b(p.estoque_set25[k]), f"{pc(p.saida_12m[k])} ({pc(p.lo[k])} a {pc(p.hi[k])})", b(p.entradas_12m[k]), f"{b(p.var_estoque[k]*100)}%") for k in NA])}

"Sair" inclui morte, interrupção, falha na retirada por dois meses, mudança de estado para SP ou GO e troca de canal. É, portanto, um **teto** para o abandono. SP e GO ficaram de fora porque o identificador vem corrompido. As entradas de Fabry refletem o início da distribuição do medicamento. A saída alta do modulador varia muito entre estados, o que sugere falha de entrega ou de registro, não abandono.

## 6. Gasto por doença
{T(["Doença","Custo por paciente-ano (R$ mil)","Tratados","Gasto atual (R$ mi)","Elegíveis estimados","Gasto se todos tratados (R$ mi)"], [(k, b(e.custo_paciente_ano[k]/1e3), b(e.tratados[k]), b(e.gasto_atual_mi[k]), f"{b(e.elegiveis[k])} ({b(e.elegiveis_min[k])} a {b(e.elegiveis_max[k])})", f"{b(e.potencial_mi[k])} ({b(e.potencial_mi_min[k])} a {b(e.potencial_mi_max[k])})") for k in e.index])}

Custo com a dose de bula, o peso registrado de cada paciente, frascos inteiros e o preço da maior compra recente do Ministério. Em AME e fibrose cística, o total de pacientes vem do volume comprado. **A fração elegível é suposta** (25% a 95%, conforme a doença). Gasto atual das {len(RA)} doenças: R$ {b(S['atual_bi'],1)} bi por ano; todos os elegíveis: R$ {fx(S['potencial_bi'],1)} bi.

{T(["Cobertura dos elegíveis","10%","25%","50%","75%","90%","100%"], [("R$ bi por ano", *[fx(S['cobertura_bi'][k],1) for k in ("10","25","50","75","90","100")])])}

![Sensibilidade](../figuras/f8_05_sensibilidade.png)

**Volume comprado contra registro:**

{T(["Medicamento","Pacientes pelo volume","Pacientes no registro","Razão"], [(x.medicamento, b(x.pacientes_volume), b(x.pacientes_registro), b(x.razao,1)) for x in vr.itertuples()])}

Em seis dos oito, volume e registro são compatíveis. Nusinersena e modulador de fibrose cística foram comprados para muito mais pacientes do que o sistema registra. A causa não é visível: outro canal de entrega, estoque ou registro falho.

**Preço do Ministério contra a mediana de todas as compras:** {"; ".join(f"{x.medicamento}, {b(x.razao,1)} vezes" for x in pz[pz.razao > 1.3].itertuples())}. As Fases V e VII usaram a mediana geral para esses tratamentos; ao preço federal, o custo por paciente é menor.

## 7. Se o diagnóstico fosse mais igual
{T(["Cenário","Pacientes adicionais","R$ bi por ano", "Norte","Nordeste","Sudeste","Sul","Centro-Oeste"], [("Mediana dos estados", b(C['mediana']['pacientes']), b(C['mediana']['bi'],2), *[b(C['mediana']['regioes'][x]) for x in ("Norte","Nordeste","Sudeste","Sul","Centro-Oeste")]), ("Percentil 75", b(C['percentil 75']['pacientes']), b(C['percentil 75']['bi'],2), *[b(C['percentil 75']['regioes'][x]) for x in ("Norte","Nordeste","Sudeste","Sul","Centro-Oeste")]), ("Percentil 90", b(C['percentil 90']['pacientes']), b(C['percentil 90']['bi'],2), *[b(C['percentil 90']['regioes'][x]) for x in ("Norte","Nordeste","Sudeste","Sul","Centro-Oeste")]), ("Referência epidemiológica", fx(C['referência epidemiológica']['pacientes'],0), fx(C['referência epidemiológica']['bi'],1), "–","–","–","–","–")])}

Regiões em R$ milhões. As taxas dos estados foram suavizadas (Bayes empírico) para não premiar flutuação de números pequenos. O cenário iguala **tratamento**, não diagnóstico: mais diagnósticos não viram automaticamente prescrição. Quase todo esse custo caberia à União, que compra esses medicamentos; infraestrutura e exames não foram estimados.

## 8. Se o acesso judicial fosse igual
Gasto judicial dos {len(f)} estados comparáveis: R$ {b(EQ['atual'],2)} bi por ano.

{T(["Igualando todos à mediana","Gasto (R$ bi)"], [(k, b(v,2)) for k, v in EQ.items() if k != "atual"])}

Aplicar o gasto por habitante do Rio Grande do Sul aos {len(f)} estados daria R$ {b(S['rs_sc_em_todos_bi']['RS'],1)} bi. **Não é projeção:** ignora idade, contabilidade e oferta. Não foi possível dividir essas mudanças entre União, estados e municípios.

## 9. Até 2050
{T(["Cenário","2030","2035","2040","2050","VP a 5%","Entradas por ano"], [(k, *[fx(v['acum'][x],0) for x in ("2030","2035","2040","2050")], fx(v['vp']['5%'],0), b(v['entradas_ano'])) for k, v in AT.items()])}

R$ bilhões acumulados desde 2027. Valor presente a 0%, 3% e 7% em `res_simulacao.json`.

![Projeção](../figuras/f8_03_projecao.png)

A saída usa a faixa medida, reduzida em até 40% porque parte é interrupção temporária. Preços caem de 10% a 40% em algum momento entre 2 e 8 anos. A mudança chega à meta em 2035. Nascimentos, progressão e troca de remédio não foram modelados um a um.

**Diferença para a Fase VII:** lá, todo o gasto judicial, R$ 193 (157 a 241) bi até 2050, com saída suposta. Aqui, {len(RA)} doenças em todas as vias do componente especializado, com saída medida. A saída observada fica {"acima" if sm > .18 else "dentro"} da faixa de 5% a 18% usada antes para doenças crônicas{"; com ela, o estoque da Fase VII cairia mais rápido e exigiria mais entradas para o mesmo gasto" if sm > .18 else ""}. Aquele resultado não foi alterado.

## 10. Triagem neonatal de AME
- **Onde existe:** segundo a Agência Brasil (ago/2026), Distrito Federal, Minas Gerais e Mato Grosso do Sul; o Espírito Santo anunciou em março. O país tem prazo até 2030.
- **Cobertura do teste básico:** cerca de 82% dos nascidos em 2023, segundo o Ministério, com desigualdade entre estados. Não obtive o dado por estado.
- **Frequência:** 1 em 13.908 no estudo de São Paulo (194.714 bebês).
- **Conta:** {b(TA['nascidos'])} nascidos por ano; exame a R$ {fx(TA['custo_mi'],0)} mi (**preço suposto**, R$ 15 a 60; sem valor na tabela do SUS); R$ {fx(TA['custo_por_caso_mil'],0)} mil por caso encontrado.
- **Tratar os encontrados:** R$ {fx(TA['dose_unica_mi'],0)} mi em dose única ou R$ {fx(TA['continuo_mi'],0)} mi por ano em uso contínuo. Custos evitados não foram estimados. O diagnóstico precoce pode aumentar o gasto e melhorar o desfecho ao mesmo tempo.

## 11. QALY
{T(["Doença","R$ mil por QALY (Fase VI)","Gasto adicional (R$ mi/ano)","QALYs modelados por ano","Benefício líquido a R$ 120 mil (R$ mi)","Preço compatível com 120 mil"], [(k, b(v['rcei']/1e3), b(v['adicional_mi']), b(v['qaly_ano']), b(v['bml120_mi']), pc(v['preco_max_120'])) for k, v in S['qaly'].items()])}

Aproximação: supõe que o custo incremental seja quase todo do medicamento. Preço compatível é a fração do atual. Isso mede custo por resultado, não capacidade de pagar nem equidade, e não serve para excluir pacientes.

## 12. Limites de causalidade
Os dados são de estados, não de pessoas (risco de falácia ecológica). Especialistas podem ser causa ou consequência da demanda. O sistema do CNJ não informa doença nem remédio, por isso não há ações por paciente de cada doença. São 27 observações: intervalos largos são a regra.
"""
me = f"""# Atlas, Fase VIII: método, validação e lacunas
## Fontes
| Fonte | Uso | Período |
|---|---|---|
| DATASUS, autorizações de medicamentos | Pacientes por doença, idade, peso, residência | set/2025, ago e set/2026 |
| CNES, profissionais e habilitações | Especialistas e centros | out/2026 |
| SIM | Óbitos com menção às doenças | 2024 |
| IBGE | População, renda, educação, longevidade | 2022 a 2026 |
| ANS | Planos privados | out/2026 |
| OAB | Advogados | consulta em dez/2026 |
| Hemovida (Ministério da Saúde) | Hemofilia por estado | 2025 |
| Fases II a VII | Preços, custos, processos, gasto judicial | – |

## Tipos de evidência
- **Observação direta:** pacientes em tratamento, especialistas, processos, gasto registrado, saída em 12 meses.
- **Estimativa epidemiológica:** casos esperados.
- **Reconstrução:** pacientes de SP e GO, custo por paciente.
- **Simulação:** convergência, equalização, projeções.
- **Não identificável:** número de não diagnosticados; propensão individual a ajuizar; separação entre custo e duração.

## Validações
- Hemofilia e advogados somam os totais nacionais publicados.
- Fatores multiplicados reproduzem o gasto; parcelas somam 100%.
- Modelos testados deixando cada estado de fora e contra dados embaralhados.
- Contagem de pacientes não usa a mesma fonte dos casos esperados.
- Testes automáticos em `testes/`. **Não houve** revisão por equipe independente.

## Problemas encontrados
- **SP e GO** têm o identificador do paciente inutilizado. Usei autorizações, corrigidas pela razão dos outros 25 estados ({", ".join(f"{k} {b(v,2)}" for k, v in FC.items() if v < .97)}; demais acima de 0,97).
- **Paraná** quase não registra AME e fibrose cística nesse sistema; seus zeros não são ausência de doença.
- **Pesos** implausíveis (abaixo de 2 kg ou acima de 180 kg) foram ignorados no custo.
- A primeira leitura da OAB pegou a tabela errada; corrigida antes de qualquer resultado.
- Amiloidose: a apresentação de 61 mg foi excluída, por tratar também formas não hereditárias.

## Divergências com fases anteriores
- Saída de tratamento: suposta na Fase VII, medida aqui. Os resultados congelados não mudaram.
- Preço: as Fases V e VII usaram a mediana de todas as compras; o Ministério paga perto da metade em modulador, nusinersena, risdiplam e alfagalsidase.
- Ações por estado incluem a Justiça Federal, repartida pelo município da vara; as fases anteriores mostravam por tribunal.

- **Santa Catarina:** com só as ações estaduais, parecia um caso de tratamento caro; incluir a Justiça Federal inverteu a leitura.
- A primeira versão usava registro e preço mediano; a conferência com o volume comprado mostrou erro nos dois sentidos e levou à correção.

## Lacunas
- Neoplasias, asma grave e dermatite: a fração elegível a biológicos não é identificável nessas bases; sem projeção.
- IDH: usei renda, educação e longevidade separadas, não o índice composto.
- Defensoria: sem dado atual por estado. Laboratórios moleculares e tempo de viagem: não obtidos.
- Prevalências marcadas como "literatura, não relida" vieram de conhecimento geral, não de documento conferido. Vale revisá-las antes de citar.
- Município de residência do autor não existe na base judicial; só o da vara.
- Incidência, progressão e mortalidade por doença não foram modeladas separadamente.
- Nenhum pedido de informação foi enviado.

## Privacidade
O identificador criptografado só foi usado em memória e em arquivos intermediários fora do projeto, para contar pessoas entre meses. Nada foi cruzado com outra base. O painel oculta contagens estaduais menores que 5.

## Fontes consultadas na web
[Hemofilia 2025](https://www.gov.br/saude/pt-br/composicao/saes/doacao-de-sangue/publicacoes/coagulopatias/dados-perfil-coagulopatias-hereditarias-brasil-2025.pdf) · [HPN, CONITEC 1.134](https://www.gov.br/conitec/pt-br/midias/relatorios/2026/relatorio-de-recomendacao-no-1134-ravulizumabe-crovalimabe-pegcetacoplana-e-iptacopana.pdf/@@display-file/file) · [Triagem de AME em São Paulo](https://medicinasa.com.br/?p=167771) · [Estados com triagem de AME](https://agenciabrasil.ebc.com.br/saude/noticia/2026-08/organizacoes-pedem-mais-agilidade-no-diagnostico-da-ame-no-pais) · [Cobertura do teste do pezinho](https://agenciagov.ebc.com.br/noticias/202406/ministerio-desenvolve-acoes-para-reestruturar-o-programa-nacional-de-triagem-neonatal) · [Fibrose cística, GBEFC](https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/cssf/apresentacoes-em-eventos/eventos-2026/20-05-2026-audiencia-publica-incorporacao-da-terapia-tripla-para-o-tratamento-da-fibrose-cistica/apresentacao-grupo-brasileiro-de-estudos-em-fibrose-cistica-gbefc/view) · [Quadro da OAB](https://www.oab.org.br/institucionalconselhofederal/quadroadvogados)
"""
DS = {"base_uf.csv":"Indicadores dos 27 estados","base_uf_modelo.csv":"Idem, com índices do modelo","municipios.csv":"População e distância ao centro de doenças raras","especialistas_mun.csv":"Especialistas do SUS por município","centros_raras.csv":"Centros habilitados","tratados_uf.csv":"Pacientes em tratamento por estado","esperado_registrado.csv":"Esperado e registrado, Brasil","esperado_registrado_uf.csv":"Idem, por estado","permanencia.csv":"Saída e entrada em 12 meses","decomposicao_uf.csv":"Fatores do gasto judicial","exposicao_doenca.csv":"Custo e gasto potencial","convergencia_uf.csv":"Pacientes e gasto adicionais por cenário","projecao_doencas.csv":"Projeção anual por cenário","fluxo_uf.csv":"Residência e atendimento por estado","obitos_uf.csv":"Óbitos de 2024 com menção à doença"}
ob = pd.concat([pd.read_parquet(x).assign(uf=x.stem[2:4]) for x in sorted((BR.parent/"proc/sim").glob("*.parquet"))]); ob.groupby(["doenca","uf"]).size().unstack(0).fillna(0).astype(int).to_csv(D8/"obitos_uf.csv")
di = "# Atlas, Fase VIII: dicionário de dados\n"+"\n".join(f"## `{k}`\n{v}. {len(x)} linhas. Colunas: {', '.join('`'+str(y)+'`' for y in x.columns)}.\n" for k, v in DS.items() for x in [pd.read_csv(D8/k)])
CSS = "<meta charset=utf-8><meta name=viewport content='width=device-width'><style>body{font:16px/1.55 system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#191919}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border:1px solid #ddd;padding:.35rem .6rem}img{max-width:100%}</style>"
for n, t in (("01_executivo", ex), ("02_cientifico", ci), ("03_metodo_validacao", me), ("04_dicionario", di)):
    (F8/f"relatorios/{n}.md").write_text(t); h = re.sub(r'src="\.\./figuras/([^"]+)"', lambda k: 'src="data:image/png;base64,'+base64.b64encode((F8/"figuras"/k[1]).read_bytes()).decode()+'"', markdown.markdown(t, extensions=["tables"])); (F8/f"relatorios/{n}.html").write_text(CSS+h)
print("ok")
