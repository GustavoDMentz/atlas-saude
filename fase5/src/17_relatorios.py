from c5 import *; import pandas as pd, markdown
J = lambda n: json.load(open(D5/n)); R, B, ER, C, cov = J("res_modelos.json"), J("res_base_integrada.json"), J("errata_fase2.json"), J("contrafactual_preco.json"), J("cobertura_transparencia.json")["meses_por_ano"]; csv_ = lambda n, **k: pd.read_csv(D5/n, **k)
n = lambda x, k=1: f"{x:,.{k}f}".replace(",", "X").replace(".", ",").replace("X", "."); I = lambda v, k=1: f"{n(v[1],k)} ({n(v[0],k)} a {n(v[2],k)})"; pc = lambda x, k=0: n(100*x, k)+"%"
def tab(h, L): return "\n".join(["| "+" | ".join(h)+" |", "|"+"---|"*len(h)] + ["| "+" | ".join(map(str, l))+" |" for l in L])
ci = csv_("contratos_judiciais_itens.csv"); cj = csv_("contratos_judiciais_ms.csv"); far = csv_("contratos_judiciais_farmaco.csv"); sit = csv_("contratos_judiciais_situacao.csv", index_col=0); pr = csv_("premio_preco.csv", index_col=0); cu = csv_("custos_tratamento.csv"); pj = csv_("serie_plano_judicial.csv"); se = csv_("sentencas_estados.csv"); se = se[se.entregou]; ac = csv_("acoes_novas_ano.csv", index_col=0)
uf = lambda u: se[(se.uf==u)&(se.ano==2025)].iloc[0]
top10 = far.total.head(10).sum()/far.total.sum(); m1 = R["m1_2023_bi"]; mb = R["m1b_2024_bi"]; sb = R["m1b_share"]; semreg = ', '.join(sorted(mb['estados_sem_registro'])); S = R["serie_federal_djud"]; sem = 1-sit.share["com decisão favorável"]; ca = cj.groupby("ano").valorGlobal.sum()/1e9
full = [y for y in sorted(cov) if cov[y] >= 11]; pjt = pj[pj.ano.astype(str).isin(full)]; sa_ = se.groupby("ano").agg(ufs=("uf","nunique"), bi=("sentencas_custeio", lambda x: x.sum()/1e9), conf=("confere_dca","median")).reset_index(); sa_ = sa_[sa_.ufs==27]
quatro = f"""## As quatro respostas
| Pergunta | Resposta | Natureza |
|---|---|---|
| Quanto sabemos que foi gasto? | **R$ {n(mb['documentado'],1)} bi em 2024**: R$ 2,73 bi da União e R$ {n(mb['estados_sentencas_pagas'],2)} bi de sentenças pagas pelos estados na Saúde | Observado; a parte dos estados inclui itens que não são medicamentos e é um piso |
| Quanto o país gastou com medicamentos por ordem judicial? | **R$ {I(mb['total'])} bi em 2024**, ou R$ {n(R['m1b_per_capita'][1],0)} por habitante. Pela pesquisa do Ipea, R$ {I(R['ipea_2023_em_reais_2024_bi'])} bi em 2023 (reais de 2024) | Estimado, dois métodos |
| Quanto pode ser gasto? | R$ {I(R['m5']['intermediário']['acumulado_bi'],0)} bi de 2027 a 2035 no cenário intermediário; R$ {n(R['m5']['conservador']['acumulado_bi'][1],0)} bi no conservador e R$ {n(R['m5']['estresse']['acumulado_bi'][1],0)} bi no de estresse | Projeção; depende de suposições |
| O que segue desconhecido? | O que foi entregue a cada paciente; {len(mb['estados_sem_registro'])} estados que quase não registram sentenças ({semreg}); a maioria dos municípios; o total de cirurgias, internações e insumos | Ausência de dado, não erro estatístico |

**Por que os números divergem.** As fontes medem coisas diferentes: contrato, empenho, pagamento e estimativa do setor de judicialização. Os dois totais nacionais também diferem no método: o do Ipea extrapola 10 estados; o de 2024 parte da contabilidade dos 27 e supõe valores para os que quase não registram, entre eles SP e RJ. As faixas não cobrem essa diferença entre métodos. Além disso, 32,9% e 41% são a mesma pesquisa: a primeira é a média simples entre 10 estados, a segunda é o gasto somado."""
exec_ = f"""# Atlas, Fase V: quanto custa a judicialização da saúde
Relatório executivo. Valores em reais; "de 2026" indica correção pelo IPCA. Faixas são de 90%.

{quatro}

## Principais achados
1. **Quem paga.** Os estados ficam com a maior parte: {pc(sb['estados'][1])}, contra {pc(sb['federal'][1])} da União e {pc(sb['municipios'][1])} dos municípios (estimativa para 2024). Pelo método do Ipea, estados e União quase empatam.
2. **Rio Grande do Sul e Santa Catarina se destacam.** Em 2025, pagaram R$ {n(uf('RS').sentencas_custeio/1e9,2)} bi e R$ {n(uf('SC').sentencas_custeio/1e9,2)} bi em sentenças na Saúde, R$ {n(uf('RS').pc,0)} e R$ {n(uf('SC').pc,0)} por habitante. Parte da diferença para os outros pode ser só forma de contabilizar.
3. **Cresceu rápido.** O gasto federal real subiu {pc(R['crescimento_real_obs']['federal_2020_24'])} ao ano entre 2020 e 2024. Em 10 estados, {pc(R['crescimento_real_obs']['estados10_2019_23'])} ao ano entre 2019 e 2023. O número de ações atendidas pela União parou de crescer em 2024; o custo por ação subiu de R$ 458 mil para R$ 559 mil.
4. **Muito concentrado.** Dez medicamentos somam {pc(top10)} do valor dos contratos judiciais do Ministério desde dezembro de 2023; vosoritida e atalureno, sozinhos, {pc(far.total.head(2).sum()/far.total.sum())}.
5. **Quase sempre fora da CONITEC.** {pc(sem)} do valor desses contratos foi para medicamentos sem decisão favorável na data: {pc(sit.share['nunca avaliado (até out/2026)'])} nunca avaliados, {pc(sit.share['antes da 1ª decisão'])} antes da primeira decisão e {pc(sit.share['só decisões desfavoráveis'])} só com recusas. Na medida usada na Fase II (nenhuma decisão até a data), são {pc(sit.share['nunca avaliado (até out/2026)']+sit.share['antes da 1ª decisão'])}, contra 76% em 2010–2021.
6. **O prêmio de preço é menor do que parece.** A diferença bruta é {pc(pr.premio.iloc[0])}; com o mesmo volume, {pc(pr.premio['+ volume'])}; com o mesmo fabricante, {pc(pr.premio['+ volume, mesmo fabricante'])}. Nos medicamentos acima de R$ 500 por unidade, não há diferença detectável ({pc(pr.premio.iloc[10],1)}; IC 95% {pc(pr.lo.iloc[10])} a {pc(pr.hi.iloc[10])}).
7. **Correção da Fase II.** O Elevidys aparecia com R$ 3,99 bi. O contrato assinado com a Roche foi de R$ 102,7 mi, e a ata de registro de preços mostra zero unidades empenhadas.

![Gasto federal](../figuras/f5_01_federal.png)
![Medicamentos](../figuras/f5_02_medicamentos.png)

## Cuidados
- Gasto não é número de pacientes, e decisão favorável não é entrega.
- Não há evidência aqui de irregularidade: diferença de preço não é sobrepreço.
- As projeções são cenários, não previsões.
"""
tec = f"""# Atlas, Fase V: relatório técnico
{quatro}

## 1. O que cada fonte mede
{tab(['Fonte','Mede','Período','Limite'],[['DJUD/MS, publicado pela CMED e pela AGU','Gasto federal com decisões','2020–2024','Total agregado; método não publicado'],['Portal da Transparência','Empenhado, liquidado, pago, restos a pagar',', '.join(full),'Só o plano orçamentário específico'],['Contratos do MS (Compras.gov.br)','Valor contratado por medicamento','dez/2023–dez/2026','Só o setor de judicialização; não cobre itens tirados de estoque'],['Ipea, TD 3119','Despesa liquidada com medicamentos judicializados','2019–2023','10 estados e 388 municípios consistentes'],['Tesouro, matriz contábil','Elemento "sentenças judiciais" na Saúde, pago',f"{int(sa_.ano.min())}–{int(sa_.ano.max())}",'Piso; depende de como cada estado contabiliza'],['BPS e Compras.gov.br','Preço e quantidade','2009–2026','Declaratório']])}

## 2. União
{tab(['Ano','Gasto (R$ bi)','Em R$ de 2026','Ações atendidas','Por ação (R$ mil)'],[[y,n(v['nominal_bi'],2),n(v['real2026_bi'],2),n(v['acoes'],0),n(v['por_acao_mil'],0)] for y,v in S.items()])}

**Execução do plano "atendimento de sentenças judiciais", R$ bi:**

{tab(['Ano','Elemento','Empenhado','Liquidado','Pago','Restos a pagar pagos'],[[r.ano,r[2],n(r.empenhado,2),n(r.liquidado,2),n(r.pago,2),n(r.rap_pago,2)] for r in pjt[pjt.empenhado>.005].itertuples()])}

**Reconciliação de 2024.** Contratos somam R$ {n(ca[2024],2)} bi e o empenho em material de consumo, R$ 1,43 bi: diferença de 4%. Somando pagamentos do ano (R$ 1,62 bi) e restos a pagar (R$ 0,56 bi), chega-se a R$ 2,18 bi, contra R$ 2,73 bi do DJUD. **Os R$ 0,55 bi restantes não foram explicados.** O relatório da CMED aponta uma causa possível: medicamentos de compras regulares usados para cumprir decisões.

**Antes de 2023** não havia plano orçamentário próprio. O elemento de sentenças na ação 4705 pagou R$ 0,11 bi em 2020, R$ 0,64 bi em 2021 e R$ 0,37 bi em 2022, muito abaixo do total do DJUD: as compras estavam misturadas às regulares.

**Fora de medicamentos.** Na ação 8585 (média e alta complexidade), o elemento "sentenças judiciais" pagou R$ 0,83 bi em 2024 e R$ 0,25 bi em 2025. Os dados não dizem a que se referem; não foi somado.

**Ressarcimento.** O Ipea relata R$ 1,3 bi solicitados por estados e municípios à União, relativos a 2017–2022. Somá-lo ao gasto deles contaria a mesma despesa duas vezes.

## 3. Estados e municípios
- **Ipea, 10 estados:** R$ 1,22 bi em 2019 e R$ 1,72 bi em 2023 (reais de 2023), {pc(1.721278/4.201064)} do gasto somado com medicamentos.
- **Ipea, 271 municípios:** R$ 70,7 mi em 2019 e R$ 86,5 mi em 2023; média de 8,4% do gasto com medicamentos.
- **Santa Catarina:** cerca de R$ 749 mi em 2024, mais de 9% do orçamento da saúde, segundo notícia sobre o Tribunal de Contas do Estado.
- **Paraná:** mais de R$ 455 mi empenhados em 2024, R$ 404 mi em medicamentos (Secretaria de Saúde).
- **Minas Gerais:** 7,74% do gasto em saúde em 2024, cerca de dois quintos por bloqueio ou depósito judicial (Saúde em Debate).
- **Mato Grosso do Sul:** R$ 328,8 mi empenhados de 2019 a 2023 para 19.158 autores, cerca de R$ 17 mil por autor.

Esses valores têm escopos diferentes e não devem ser somados.

**Sentenças pagas na função Saúde (Tesouro):**

{tab(['Ano','Estados com dado','R$ bi','Total da saúde: matriz ÷ balanço'],[[int(r.ano),r.ufs,n(r.bi,2),n(r.conf,2)] for r in sa_.itertuples()])}

![Estados](../figuras/f5_05_estados.png)

{tab(['Estado','2024 (R$ mi)','2025 (R$ mi)','R$ por hab., 2025','Parte da Saúde, 2025'],[[u,n(se[(se.uf==u)&(se.ano==2024)].sentencas_custeio.iloc[0]/1e6,0),n(uf(u).sentencas_custeio/1e6,0),n(uf(u).pc,0),pc(uf(u).share_saude,1)] for u in se[se.ano==2025].sort_values('sentencas_custeio',ascending=False).uf.head(12)])}

Em 2024, R$ {n(mb['estados_na_303'],2)} bi dos R$ {n(mb['estados_sentencas_pagas'],2)} bi estavam na subfunção de assistência farmacêutica. Valor baixo pode ser só contabilidade: São Paulo registra menos de R$ 1 mi, mas estima gastar R$ 513 mi por ano. Em Santa Catarina, o registro (R$ 639 mi) é compatível com os R$ 749 mi noticiados. O total subiu {pc(sa_.bi.iloc[1]/sa_.bi.iloc[0]-1)} de 2023 para 2024 e ficou estável em 2025, em valores nominais. Três anos não medem tendência: Minas e Alagoas caíram muito em 2025, possivelmente por mudança de registro.

**Como a estimativa de 2024 foi montada:** valor na subfunção farmacêutica, mais 50% a 89% do restante, mais R$ 0,5 a 1,3 bi supostos para os estados sem registro.

## 4. Custos de tratamento
{len(cu)} combinações de medicamento e indicação, {int(cu.conferida.sum())} com posologia lida em relatório da CONITEC. Só o medicamento, em unidades inteiras; **não inclui** administração, exames nem procedimentos.

{tab(['Medicamento','Indicação','1º ano (R$ mil)','Anos seguintes (R$ mil)','Posologia conferida'],[[r.medicamento,r.indicacao,n(r.custo_ano1/1e3,1),n(r.custo_manutencao/1e3,1),'sim' if r.conferida else 'não'] for r in cu.sort_values('custo_ano1',ascending=False).itertuples()])}

## 5. Processos e custos
Das {n(B['decisoes'],0)} decisões com texto, {n(B['com_medicamento'],0)} têm um único medicamento identificado e {n(B['com_custo'],0)}, custo calculado. Entre as concessões, o custo anual mediano é R$ {n(B['custo_mediano_concedidas']/1e3,0)} mil e o médio, R$ {n(B['custo_medio_concedidas']/1e3,0)} mil: poucos casos puxam a média. A taxa de concessão é parecida nas três primeiras faixas:

{tab(['Custo anual','Processos','Concedido','Parte do custo'],[[k,v['n'],pc(v['concedido']),pc(v['share_custo'])] for k,v in B['faixas'].items()])}

**Vínculo com compras:** não foi possível ligar processo a compra. As compras não trazem o número do processo judicial, e as bases de decisões foram pseudonimizadas. Qualquer vínculo por medicamento e data seria adivinhação.

## 6. Exposição financeira
{tab(['Modelo','Resultado','Natureza'],[['1. Despesa em 2024',f"R$ {I(mb['total'])} bi",'Observado + estimado'],['2. Obrigações documentadas',f"R$ {n(R['m2']['empenhado_nao_pago_2025_bi'],2)} bi empenhados e não pagos em 2025; {R['m2']['contratos_vigentes']} contratos vigentes de R$ {n(R['m2']['valor_global_bi'],2)} bi (teto, parte já paga)",'Observado'],['3. Ações favoráveis de um ano',f"R$ {I(R['m3_coorte_anual_bi']['total_100'])} bi por ano se tudo for cumprido; R$ {n(R['m3_coorte_anual_bi']['cumprimento_50'][1],1)} bi com metade",'Condicional'],['4. Ações pendentes desde 2022',f"R$ {I(R['m4_pendentes']['exposicao_anual_bi'])} bi por ano",'Contingente'],['5. Projeção 2027–2035','ver seção 9','Cenário']])}

Os modelos 1, 3 e 4 **não se somam**: uma ação favorável vira despesa, e uma pendente pode virar favorável. No modelo 3, tutela e sentença do mesmo processo contam uma vez. São cerca de {n(R['acoes_novas_ano']['estadual'],0)} ações estaduais e {n(R['acoes_novas_ano']['federal'],0)} federais por ano. O que mais pesa na incerteza é a fração de ações federais de alto custo, que foi **suposta** (15% a 60%).

**Conferência de ordem de grandeza.** O gasto anual é cerca de três vezes a exposição de uma coorte. Isso é compatível com tratamentos que duram alguns anos, mas também com custo por paciente subestimado.

## 7. Prêmio de preço
{tab(['Comparação','Diferença','IC 95%','Compras judiciais'],[[k,pc(r.premio,1),f"{pc(r.lo,1)} a {pc(r.hi,1)}",n(r.jud,0)] for k,r in pr.iterrows()])}

![Prêmio](../figuras/f5_03_premio.png)

O prêmio cai quase à metade com o volume e a cerca de um quinto com o mesmo fabricante. Isso é compatível com falta de escala e troca de marca, mas não prova causa. **Em valor, o quadro muda:** nas compras judiciais do BPS com comparador, o total ficou {pc(-C['diferenca_liquida_mediana'])} **abaixo** do que custaria à mediana administrativa. Pagar no máximo a mediana administrativa pouparia {pc(C['so_quando_mais_barato'],1)}; o quartil inferior, {pc(C['quartil_inferior'],1)}. Só {pc(C['com_comparador_mi']/C['gasto_judicial_bps_2020_26_mi'])} do valor tem comparador.

## 8. CONITEC
{tab(['Situação na data do contrato','R$ mi','Parte'],[[k,n(r.total,0),pc(r.share)] for k,r in sit.iterrows() if r.total>.1])}

A situação é por princípio ativo, não por indicação. **Vosoritida:** contratada antes da decisão e, em 2026, já depois de decisão desfavorável.

**Custo de oportunidade, só como equivalência.** Aos limiares de R$ 40 mil e R$ 120 mil por QALY, os R$ 2,73 bi de 2024 equivaleriam a {n(R['qaly_equivalente_2024']['40000'],0)} e {n(R['qaly_equivalente_2024']['120000'],0)} QALYs. **Não são QALYs perdidos:** o limiar não mede a produtividade do SUS, e os tratamentos judiciais também geram saúde, que não foi medida.

## 9. Projeções 2027–2035
{tab(['Cenário','Acumulado (R$ bi de 2026)','Em 2035'],[[k,I(v['acumulado_bi'],0),I(v['ano_2035'])] for k,v in R['m5'].items()])}

![Projeções](../figuras/f5_04_projecao.png)

- **Conservador:** −1% real ao ano, mais concorrência e redução jurisprudencial de 5% a 25%.
- **Intermediário:** +3% ao ano e um novo medicamento de custo excepcional a cada 4 anos.
- **Estresse:** +8% ao ano, próximo do observado em 10 estados, e um a cada 2 anos.

São suposições, não ajustes a dados: com 5 anos de série, a tendência não é estimável com segurança. O efeito dos Temas 6 e 1234 no gasto **não foi identificado**. As economias por preço (até {pc(C['quartil_inferior'],0)}) supõem que o mercado aceitaria o preço menor.
"""
val = f"""# Atlas, Fase V: validação, errata e lacunas
## Errata da Fase II
{tab(['Item','Fase II','Correto'],[['Elevidys em 2025','R$ 3,99 bi (2 registros de 136 doses)','R$ 102,7 mi com a Roche (contrato 159/2025), além de R$ 53 mi ou R$ 95 mi com a Uniphar'],['Ministério em 2025, base Compras','R$ 14,56 bi','R$ 10,67 bi'],['Recusados pela CONITEC ou antes da decisão, MS centralizado','inclui o valor acima',f"reduzir R$ {n(ER['excesso_real_bi'],2)} bi (reais)"]])}

- **Origem:** um dos registros é ata de registro de preços, que fixa um teto. A ata 116/2025 mostra quantidade empenhada zero.
- **O contrato não é o gasto total com Elevidys:** a imprensa relata R$ 352 mi empenhados até agosto de 2025, o que pode incluir depósitos judiciais. Não consegui conferir em fonte primária.
- **É mais amplo que o Elevidys:** registros de preço são 19% a 40% do valor do Ministério de 2021 a 2025 e 88% em 2026. As somas da Fase II devem ser lidas como **valor homologado, não gasto**.
- **Outros repetidos:** {ER['outros_repetidos_n']} registros acima de R$ 20 mi, somando R$ {n(ER['outros_repetidos_bi'],2)} bi, estão em `candidatos_duplicidade_grandes.csv`. São suspeitos, não confirmados.
- **Não muda:** preços medianos, prêmio judicial e os 76% (que param em 2021).
- **Fase III:** nenhum número muda. O relatório dela diz que um dos registros entrou nas projeções, mas a tabela publicada não inclui o Elevidys.

## Validação
{tab(['Item','Resultado'],[['Marcador de setor judicial','O contrato 246/2023 define COPJUD como coordenação de demandas judiciais. 30 de 30 contratos sorteados são de medicamentos'],['Itens x valor global do contrato','99% dos contratos dentro de ±2%'],['Contratos x empenho, 2024','R$ 1,38 bi x R$ 1,43 bi (4%)'],['Gasto federal anual','AGU e CMED publicam os mesmos totais anuais'],['Matriz contábil x balanço dos estados',f"mediana {n(se.confere_dca.median(),2)}"],['Posologias',f"{int(cu.conferida.sum())} de {len(cu)} lidas em relatório da CONITEC; as demais vêm de conhecimento de bula, não conferido"]])}

**Não validado de forma independente:** eu mesmo codifiquei e conferi as posologias; não houve segunda leitura.

## Resultados negativos
- Não foi possível ligar processo a compra.
- O prêmio judicial não aparece nos medicamentos caros.
- A concessão não varia com o custo até R$ 600 mil por ano; acima disso há só {B['faixas'].get('acima de 600 mil',{}).get('n','–')} processos.
- O efeito fiscal dos Temas 6 e 1234 não foi identificado.

## Lacunas
- **Estados:** {semreg} quase não usam o elemento contábil de sentenças na Saúde; para eles o valor foi suposto. A série dos 27 cobre só 2023 a 2025. Os portais de transparência estaduais não foram varridos um a um.
- **Bloqueios e depósitos:** só valores parciais de MG, MS e RS.
- **Fora de medicamentos:** cirurgias, internações, fórmulas e insumos não foram estimados.
- **Custos:** faltam administração, exames e perdas; medicamentos de menor custo não estão na base.
- **CATMAT:** não separa seringas de 45 e 90 mg de ustequinumabe nem frascos de 40 e 100 mg de nivolumabe.
- **Fontes não acessadas:** PNCP estadual, SIOPS detalhado, auditorias do TCU posteriores a 2017.

## Minutas de pedido de acesso à informação (não enviadas)
**Ao Ministério da Saúde (DJUD):** "Solicito, em formato aberto e sem dados pessoais, de 2015 a 2026: gasto anual com decisões judiciais por medicamento e forma de cumprimento (compra, depósito, estoque regular, ressarcimento); número de ações e de pacientes atendidos; quantidade entregue; e a metodologia que explica a diferença entre os R$ 2,73 bi informados para 2024 e a execução do plano orçamentário 'atendimento de sentenças judiciais'."

**Às secretarias estaduais de saúde:** "Solicito, em formato aberto e sem dados pessoais, de 2019 a 2026: despesa empenhada, liquidada e paga com decisões judiciais, separada em medicamentos, procedimentos e outros; valores bloqueados ou depositados; valores ressarcidos pela União; número de pacientes ativos por medicamento; e datas de decisão, compra e entrega."

**Ao Fundo Nacional de Saúde:** "Solicito a relação, por ano, dos pagamentos no elemento 91 da ação 8585 em 2023–2025, com a natureza das ações, sem dados pessoais."
"""
dic = "# Atlas, Fase V: dicionário\n" + tab(["Arquivo em `data/`","Conteúdo"],[["contratos_judiciais_ms.csv","Contratos do setor de judicialização do MS; valorGlobal = contratado"],["contratos_judiciais_itens.csv","Itens: fármaco, quantidade, preço, situação na CONITEC (`sit`)"],["contratos_judiciais_farmaco.csv","R$ mi por fármaco e ano"],["execucao_federal.csv, serie_plano_judicial.csv","Empenhado, liquidado, pago e restos a pagar pagos"],["sentencas_estados.csv","Elemento 91 na Saúde: sentencas_custeio (pago), pc (por habitante), confere_dca"],["siconfi_estados.csv","Saúde e subfunção 303 por estado e estágio"],["custos_tratamento.csv","Custo por indicação; `conferida` = posologia lida em documento; `fonte` = relatório e página"],["posologia_trechos.csv","Trechos localizados automaticamente"],["decisoes_custo.parquet","Decisões da Fase IV com faixa de custo; pid é pseudônimo"],["premio_preco.csv, contrafactual_preco.json","Prêmio de preço e cenários"],["res_modelos.json","Modelos 1 a 5: [p5, mediana, p95]"],["projecao.csv","Cenários por ano, R$ bi de 2026"],["acoes_novas_ano.csv","Ações novas por ano e tribunal, estimativa DataJud"],["errata_fase2*.{json,csv}, candidatos_duplicidade_grandes.csv","Correções da Fase II"],["manifesto_fase5.csv, manifesto_msc.csv","URL, SHA-256 e data"]])
CSS = "<style>body{font:16px/1.55 system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#222}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border-bottom:1px solid #ddd;padding:6px 9px;text-align:left}img{max-width:100%}</style>"
for k, t in {"01_executivo": exec_, "02_tecnico": tec, "03_validacao_errata_lacunas": val, "04_dicionario": dic}.items():
    (F5/"relatorios"/f"{k}.md").write_text(t); (F5/"relatorios"/f"{k}.html").write_text(f'<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><title>Atlas, Fase V</title>{CSS}<body>'+markdown.markdown(t, extensions=["tables","sane_lists"])+"</body></html>")
print("ok")
