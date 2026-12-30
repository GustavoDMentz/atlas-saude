"""Relatórios da Fase III; números lidos dos resultados."""
from c3 import *; import pandas as pd, base64, markdown
J = lambda n: json.load(open(D3 / n)); C = lambda n, **k: pd.read_csv(D3 / n, **k)
R, T, V, DJ, ST, NJ, PR, ADI = J("robustez76.json"), J("res_tjdft.json"), J("res_validacao_juridico.json"), J("res_datajud.json"), J("res_stj.json"), J("natjus_painel.json"), J("res_projecao.json"), J("res_adi.json"); cal = C("calendario_patentes.csv"); pb = C("patentes_br_tipadas.csv"); pm = C("projecao_medicamento.csv"); pa = C("projecao_ano.csv", index_col=0); tr = C("trajetoria_pos_entrada.csv"); cr = C("cronologia_juridica.csv"); ds = C("datajud_semestre.csv"); lag = J("defasagens.json")
v = lambda x, c=1: f"{x:,.{c}f}".replace(",", "_").replace(".", ",").replace("_", "."); pc = lambda x, c=0: v(100 * x, c) + "%"; w = lambda a: f"{pc(a[0])} ({pc(a[1])}–{pc(a[2])}; n={v(a[3],0)})"; rc = lambda a: f"{v(a[0],2)} ({v(a[1],2)}–{v(a[2],2)})"
def tab(d): return "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * d.shape[1] + "\n" + "\n".join("| " + " | ".join("–" if (isinstance(x, float) and x != x) or str(x) in ("nan", "NaT", "None") else str(x) for x in l) + " |" for l in d.values)
dc = R["decomposição"]; pp = T["por_parecer"]; fu = T["fundamentacao"]; pj = ds.set_index(["ramo", "sem"]).procedencia; jp = R["decisão favorável por judicialização prévia"]; mj = R["modelo decisão ~ judicialização"]; dtb = lambda x: "–" if str(x) in ("nan", "NaT") else pd.Timestamp(x).strftime("%d/%m/%Y"); md = tr.groupby("rel").razao.agg(["median", "size"]); ny = NJ["por_ano"]; fav = {k: a / (a + b) for k, (a, b) in ny.items()}; pl = C("datajud_mensal.csv"); I = DJ
jud = f"""# Projeto Atlas, Fase III: judicialização
Coleta em 23/12/2026. Estudo observacional. **Observado**, *estimado* e projetado são separados; projeções ficam no relatório 2.

## Síntese
1. **Os 76% se confirmam, mas não significam que a CONITEC foi atropelada.** O intervalo por reamostragem é {pc(R['IC 95% reamostrando medicamentos'][0])}–{pc(R['IC 95% reamostrando medicamentos'][1])}. Até {pc(dc['antes do registro na Anvisa'])} do valor pode ter sido gasto antes do registro na Anvisa, quando a lei não permitia incorporar.
2. **Decisões e pareceres ficaram mais restritivos.** As notas favoráveis do NatJus caíram de {pc(fav['2021'])} (2021) para {pc(fav['2026'])} (2026). No TJDFT, as concessões em 2ª instância foram de {pc(T['por_ano']['2023'][0])} em 2023 para {pc(T['por_ano']['2026'][0])} em 2026.
3. **As decisões seguem o NatJus em cerca de três de cada quatro casos:** {w(T['concordancia'])} no TJDFT.
4. **A justificativa mudou depois dos Temas 6 e 1234.** Menções à CONITEC nas ementas passaram de {pc(fu['conitec'][0][0])} para {pc(fu['conitec'][1][0])}, e à evidência científica, de {pc(fu['evidencia'][0][0])} para {pc(fu['evidencia'][1][0])}.
5. **Judicializar antes não se associou a incorporar depois:** razão de chances {rc(mj['log_jud'])}.

## 1. Robustez dos 76%
Pergunta da Fase II: que parte das compras judiciais do Ministério (2010–2021) foi de medicamento ainda sem decisão da CONITEC?

| Teste | Proporção do valor |
|---|---|
| Resultado da Fase II | {pc(R['base (1ª decisão, 1º de julho)'])} |
| Corte em 1º de janeiro / 31 de dezembro | {pc(R['corte em 1º de janeiro'])} / {pc(R['corte em 31 de dezembro'])} |
| Antes do **protocolo** na CONITEC, não da decisão | {pc(R['antes do protocolo na CONITEC'])} |
| Sem eculizumabe | {pc(R['sem eculizumabe'])} |
| Sem os 5 / os 10 maiores medicamentos | {pc(R['sem os 5 maiores'])} / {pc(R['sem os 10 maiores'])} |
| Só 2015–2021 | {pc(R['só 2015–2021'])} |
| Por item comprado, sem peso de valor | {pc(R['por item, sem peso de valor'])} |

**Leitura.** O número é real, mas depende de poucos medicamentos e de um calendário: até 2018 a proporção anual fica entre 87% e 99%; de 2019 em diante, abaixo de 9%. Os maiores itens (eculizumabe, galsulfase, alfagalsidase, elosulfase) tiveram a primeira decisão em dezembro de 2018. Decomposição do valor:
- {pc(dc['antes do registro na Anvisa'])} antes do registro na Anvisa. É um **limite superior**: para parte dos itens a data vem da primeira lista de preços da CMED, posterior ao registro.
- {pc(dc['com registro, antes da decisão'])} com registro, mas antes da decisão. É a parcela em que uma avaliação mais cedo seria possível.
- {pc(dc['demais'])} depois da decisão ou sem decisão alguma.

## 2. A via judicial leva à incorporação?
| Compras judiciais anteriores à decisão | Decisões favoráveis |
|---|---|
{chr(10).join(f"| {k} | {pc(x['mean'])} (n={x['size']}) |" for k, x in jp.items())}

Com ajuste por origem do pedido e ano, não há associação. Judicialização e avaliação respondem às mesmas causas (preço, novidade, gravidade), e um efeito em sentidos opostos poderia se anular. A Fase II já mostrou o outro lado: após a aprovação, o gasto judicial médio caiu em 20 de 23 medicamentos.

## 3. O NatJus e as decisões
![NatJus](../figuras/f3_01_natjus_decisao.png)

O painel do CNJ registra **{v(NJ['total']['notas'],0)} notas técnicas**, {pc(NJ['total']['favoraveis']/NJ['total']['notas'])} favoráveis. Exemplos: rituximabe 58%, pembrolizumabe 51%, dupilumabe 45%, bevacizumabe 36%, rivaroxabana 18%, aripiprazol 14%.

No TJDFT ({v(T['n'],0)} acórdãos de mérito contra o SUS):

| Parecer do NatJus | Concedido até 19/09/2024 | Concedido depois |
|---|---|---|
| Favorável | {w(pp['favoravel|antes'])} | {w(pp['favoravel|depois'])} |
| Desfavorável | {w(pp['desfavoravel|antes'])} | {w(pp['desfavoravel|depois'])} |
| Não mencionado ou sem conclusão clara na ementa | {w(T['sem_natjus']['antes'])} | {w(T['sem_natjus']['depois'])} |

Com parecer desfavorável, ainda houve concessão em {pc(T['por_parecer_total']['desfavoravel'][0])}. Quando a ementa registra posição desfavorável da CONITEC, a concessão foi de {w(T['conitec_desfavoravel'])}. A queda geral concentra-se nos casos **sem** parecer claro.

![Fundamentação](../figuras/f3_03_fundamentacao.png)

Custo-efetividade continua rara nas ementas: {pc(fu['custo_efetividade'][0][0])} antes, {pc(fu['custo_efetividade'][1][0])} depois. Impacto orçamentário não mudou ({pc(fu['impacto_orcamentario'][0][0])} e {pc(fu['impacto_orcamentario'][1][0])}).

## 4. O que mudou após as decisões do STF
{tab(cr[['data','marco','conteudo','verificacao']].rename(columns={'data':'Data','marco':'Marco','conteudo':'O que mudou','verificacao':'Verificação'}))}

![Procedência](../figuras/f3_02_procedencia.png)

- **Desfecho:** nas ações estaduais, a procedência foi de {pc(pj['Estadual','2022S1'])} (ajuizadas no 1º semestre de 2022) para {pc(pj['Estadual','2025S1'])} (1º semestre de 2025); nas federais, de {pc(pj['Federal','2022S1'])} para {pc(pj['Federal','2025S1'])}. A data é a de **ajuizamento**, então a queda em ações de 2023–24 inclui julgamentos posteriores a setembro de 2024. Ações recentes ainda não foram todas julgadas.
- **Por data de julgamento (TJDFT):** a concessão já caía cerca de 10% ao ano em chances (RC {rc(T['its']['tend'])}). O degrau em setembro de 2024 não é estatisticamente claro (RC {rc(T['its']['pos'])}).
- **Volume:** a média mensal estadual foi de {v(I['ITS Tema 1234 Estadual']['media_12m_antes'],0)} para {v(I['ITS Tema 1234 Estadual']['media_12m_depois'],0)} ações nos 12 meses seguintes, e a federal, de {v(I['ITS Tema 1234 Federal']['media_12m_antes'],0)} para {v(I['ITS Tema 1234 Federal']['media_12m_depois'],0)}. A direção é a esperada pela regra de competência, mas o degrau estimado não se distingue de zero e um teste com data falsa (out/2023) produz variações do mesmo porte. **Não há efeito causal identificado.**
- **STJ:** em {ST['dias']} dias sorteados ({v(ST['n'],0)} decisões), predominam competência e honorários. O tribunal não serve para avaliar mérito clínico.

## 5. Limites
- O TJDFT não representa o país. É uma unidade com NatJus estruturado.
- As ementas são resumos, e {pc(1 - (T['taxa_total'][3]/T['n']))} dos acórdãos ficaram sem resultado identificado.
- O DataJud conta processos, não pacientes nem valores. Não há dado de valor econômico por decisão.
- Medicamento, indicação e resultado não estão juntos numa mesma base nacional pública.
- As notas do NatJus incluem procedimentos e produtos.
"""
prot = cal[cal.estado.str.startswith("protegido")]; livre = cal[cal.estado.str.startswith("livre")]; K = cal.copy(); K["Prazo"] = K.vencimento_chave.map(dtb); K["1º concorrente"] = K.entrada_observada; K["Litígio movido por"] = K.nulidade_ou_acao; LT = C("litigios_patentes.csv")
pi = f"""# Projeto Atlas, Fase III: propriedade intelectual, concorrência e projeções

## Síntese
1. **Depois do primeiro concorrente independente, o preço cai muito.** A mediana foi {pc(md.loc[1,'median'])} do preço anterior no 1º ano ({int(md.loc[1,'size'])} medicamentos) e {pc(md.loc[3,'median'])} no 3º ({int(md.loc[3,'size'])}).
2. **O fim da patente não basta.** Nos {PR['defasagem']['eventos']} medicamentos com concorrente, ele chegou {v(min(lag))} a {v(max(lag))} anos após o prazo da patente localizada. Outros {PR['defasagem']['censurados']} têm prazo encerrado e nenhum concorrente. Contando os dois grupos, a mediana *estimada* é {v(PR['defasagem']['mediana_anos'])} anos, com grande incerteza.
3. **Parte dessa espera foi judicial.** No nintedanibe e no ustequinumabe, decisões provisórias mantiveram a patente além do prazo do INPI, e o concorrente apareceu na lista da CMED até três meses depois de o INPI publicar o fim delas (no ustequinumabe, no mesmo mês, sem que se saiba a ordem exata). São dois casos: coincidência no tempo, não prova de causa.
4. **A ADI 5529 encurtou prazos de forma mensurável.** Em {ADI['n']} patentes lidas, o INPI corrigiu o prazo com corte mediano de {v(ADI['mediana'])} anos ({v(ADI['minimo'])} a {v(ADI['maximo'])}).
5. **Projeção:** entre 2027 e 2035, a entrada de concorrentes poderia reduzir o gasto nas compras captadas em R$ {v(PR['economia_total_bi'][1])} bi (faixa de 90%: {v(PR['economia_total_bi'][0])} a {v(PR['economia_total_bi'][2])}). É cenário, não previsão.

## 1. Calendário de patentes brasileiras
Prazos do INPI, lidos nos despachos reproduzidos pelo Google Patents. **Alta**: o INPI publicou o prazo. **Média**: 20 anos do depósito, patente concedida. **Baixa**: pedido não concedido.

{tab(K[['medicamento','estado','Prazo','tipo','confianca','documento','1º concorrente','Litígio movido por']].rename(columns={'medicamento':'Medicamento','estado':'Situação','tipo':'Tipo (classificação automática)','confianca':'Confiança','documento':'Documento'}))}

![Calendário](../figuras/f3_05_calendario.png)

**Não é parecer de liberdade de exploração.** Só foram consultadas famílias escolhidas como centrais; outras patentes (formulação, dose, processo) podem existir. "Não lido" indica que o Google Patents limitou o acesso antes da leitura ({int(cal.estado.eq('não lido').sum())} medicamentos). "Nenhum membro localizado" não significa ausência de patente. Datas estrangeiras não foram usadas.

**Casos que ilustram a diferença entre patente e concorrência**
- **Eculizumabe:** a patente da molécula foi extinta com prazo em 01/05/2015. Restaram patentes ligadas à hemoglobinúria paroxística noturna, até 15/03/2027, com pedidos de nulidade e ações judiciais. Concorrentes entraram na lista da CMED em outubro de 2026, 11 anos após o fim da patente da molécula.

**Litígio sobre o prazo.** Lido manualmente nos despachos do INPI. "Titular" move ação para ampliar ou defender a proteção; "concorrente", para derrubá-la.

{tab(LT[['medicamento','quem_moveu','litigio']].rename(columns={'medicamento':'Medicamento','quem_moveu':'Movido por','litigio':'O que consta'}))}

Pelo menos quatro titulares pediram compensação pela demora do INPI depois da ADI 5529. Se esses pedidos prosperarem, os prazos do calendário mudam. A data na CMED é a da lista, não a da primeira venda.

**Outros casos**
- **Nivolumabe:** prazo encerrado em 02/05/2026; nenhum concorrente na lista da CMED de dezembro de 2026.
- **Pembrolizumabe:** patentes do anticorpo até 13/06/2028.
- **Moduladores de CFTR:** ivacaftor até 24/06/2025; elexacaftor até 08/12/2037. A proteção passa da molécula antiga para a combinação nova, que também tem maior benefício clínico relatado pela CONITEC.
- **Eculizumabe e ravulizumabe:** o sucessor de ação prolongada, do mesmo fabricante, tem patente até 06/03/2035. Isso é compatível com inovação (menos infusões) e também com manutenção de mercado; os dados não separam as duas coisas.

## 2. Concorrência e preço
![Entrada](../figuras/f3_04_entrada.png)

| Anos após a entrada | Preço ÷ anterior (mediana) | Medicamentos |
|---|---|---|
{chr(10).join(f"| {k} | {pc(x['median'])} | {int(x['size'])} |" for k, x in md.iterrows() if 0 <= k <= 6)}

Trocas de titular (Alexion para AstraZeneca, MSD para Organon) e parceiros públicos de transferência de tecnologia não contam como concorrentes. Não há grupo de comparação, e a Fase II mostrou queda geral de cerca de 30% entre 2022 e 2026. Mesmo descontada, a redução continua grande. A paliperidona é exceção: um ano depois, o preço caiu só cerca de 5%. Tofacitinibe e eculizumabe ainda não têm dados pós-entrada suficientes.

## 3. Projeções 2027–2035 (simulação)
**Base:** R$ {v(PR['base_anual_bi'])} bi por ano em {len(pm)} medicamentos, compras captadas em 2024–2026. Não é o total do SUS.

**Premissas**
- Entrada do concorrente: prazo da patente mais uma defasagem sorteada de um modelo Weibull que inclui os casos ainda sem concorrente. Usar só os casos já resolvidos anteciparia a economia.
- Preço: trajetória sorteada das observadas ({', '.join(sorted(tr[tr.rel>=4].medicamento.unique()))}).
- Demanda: +3% ao ano, com desvio de 5 pontos. É suposição.
- Comparação: preço constante sem concorrente. Isso favorece a economia; se o preço já caísse 5% ao ano por outros motivos, ela seria menor (ver sensibilidade).
- Limite: as trajetórias de preço vêm de {tr[tr.rel>=4].medicamento.nunique()} medicamentos, quase todos biológicos de grande volume.

![Projeção](../figuras/f3_06_projecao.png)

{tab(pm.head(12)[['medicamento','gasto_anual_base_mi','vencimento_chave','economia_2027_35_mi_p5','mediana','p95']].round(0).astype({'gasto_anual_base_mi':int,'economia_2027_35_mi_p5':int,'mediana':int,'p95':int}).rename(columns={'medicamento':'Medicamento','gasto_anual_base_mi':'Gasto anual captado (R$ mi)','vencimento_chave':'Prazo usado','economia_2027_35_mi_p5':'Economia 2027–35, p5','mediana':'Mediana','p95':'p95'}))}

**Sensibilidade** (economia total em R$ bi, um fator por vez):

{tab(pd.DataFrame([[k, v(x)] for k, x in PR['sensibilidade_bi'].items()], columns=['Cenário','R$ bi']))}

O que mais importa é quando o concorrente chega e quanto o preço cai. O modelo não inclui substituição por tecnologias novas, que tende a **reduzir** a economia; nem uso maior com preço menor; nem compra centralizada, que na Fase II já se associou a preços menores.

**Custo-efetividade.** Na Fase II, seis relatórios permitiam calcular a RCEI em função do preço. Se o nivolumabe seguisse a trajetória mediana, seu preço chegaria a {pc(md.loc[3,'median'])} do atual no 3º ano após a entrada, o que levaria a RCEI de cerca de R$ 304 mil para perto de R$ {v(303979 - 111.36*2725.32*(1-md.loc[3,'median']) ,0)} por QALY. É extrapolação linear.
"""
val = f"""# Validação, qualidade e inventário de limitações, Fase III

## 1. Validação
| Extração | Amostra | Resultado |
|---|---|---|
| TJDFT: pedido concedido ou negado | 40 acórdãos do lote de teste, lidos antes de ver a classificação | {V['acesso']['acertos']}/{V['acesso']['classificados']} corretos; {V['acesso']['n']-V['acesso']['classificados']} de {V['acesso']['n']} sem classificação |
| TJDFT: conclusão do NatJus | idem | {V['natjus']['acertos']}/{V['natjus']['classificados']} corretos; {V['natjus']['n']-V['natjus']['classificados']} de {V['natjus']['n']} sem classificação |
| Situação e prazo de patentes | 14 patentes sorteadas; 9 com página lida | 9/9 coerentes com os despachos do INPI. É releitura da mesma fonte, não fonte independente |
| STJ: menções a temas e órgãos | até 5 trechos por termo, lote de teste | 35 de 35 trechos confirmam a menção; vários são citação padronizada das teses, não análise do caso |
| Famílias de patentes | {len(C('patentes_sementes.csv'))} publicações-semente, título e titular lidos | duas trocadas após a leitura |

Desenvolvimento e teste foram separados por hash, e as regras, congeladas antes da leitura. Houve um só leitor. Acerto de {V['acesso']['acertos']} em {V['acesso']['classificados']} é compatível com precisão real a partir de cerca de 88%. A leitura dos despachos do INPI **não** teve validação independente: a Revista da Propriedade Industrial recusou o download.

## 2. Fontes
| Fonte | Situação |
|---|---|
| DataJud (CNJ) | {len(pl.trib.unique())} de 33 tribunais, só contagens agregadas; chave pública do CNJ |
| STJ, dados abertos | {ST['dias']} dias sorteados |
| TJDFT, API de jurisprudência | 6.531 acórdãos; nomes mascarados |
| Painel do e-NatJus | Totais lidos em 23/12/2026 |
| e-NatJus, notas individuais | **Não obtidas**: reCAPTCHA |
| STF, portal | **Recusou acesso** (403); usados documentos de TJSC, TRF3, TJMG, TJES e CNJ |
| INPI, busca e RPI | **Não obtidas** (403) |
| Google Patents | Lido com pausas; houve limite de requisições |
| Orange e Purple Book | Consultados para seleção; datas dos EUA não usadas |
| AGU, TCU, secretarias | Não coletados |

## 3. Resultados negativos ou inconclusivos
- Judicialização prévia não se associou a decisão favorável da CONITEC.
- O efeito dos Temas 6 e 1234 no **volume** de ações não foi identificado: o teste com data falsa varia tanto quanto o real.
- O degrau nas concessões do TJDFT em setembro de 2024 não é estatisticamente claro, porque já havia queda.
- O STJ quase não discute mérito clínico.
- Não foi possível separar inovação de extensão comercial com dados públicos.

## 4. Problemas de dados
- Parte dos tribunais grava a data de ajuizamento em formato que vira "ano 2608"; os dois formatos foram somados.
- Desde 2022, tribunais usam subcódigos de assunto sozinhos. A primeira coleta os omitia e foi refeita.
- A base da Anvisa não traz a data do primeiro registro de forma confiável.
- Dois registros idênticos de 136 unidades de delandistrogeno, com 5 dias de diferença (R$ 2,0 bi cada), provavelmente são duplicata. Só um entrou nas projeções. **Isso também afeta a Fase II**, que somou os dois.
- O mascaramento de nomes é automático e pode falhar. Os 213 arquivos do TJDFT foram regravados após reforço do filtro; no manifesto, vale o último hash de cada arquivo. Os originais com nomes não foram guardados, por privacidade.

## 5. Questões em aberto
- Quanto da queda nas concessões vem de pedidos diferentes, e não de critérios diferentes?
- Quem deixou de obter o medicamento e com que consequência clínica?
- Por que demoram anos entre o fim da patente e o primeiro concorrente: registro, preço, processo judicial ou escala?
- Há outras patentes brasileiras que bloqueiem nivolumabe, daratumumabe ou secuquinumabe?

## 6. Próximos passos
1. Pedir ao CNJ, pela Lei de Acesso à Informação, as notas do e-NatJus sem dados pessoais.
2. Repetir a leitura de acórdãos em outros tribunais com API aberta, com dois leitores.
3. Conferir no INPI as patentes dos dez maiores itens da projeção.
"""
dic = """# Dicionário de dados, Fase III
| Arquivo (fase3/data) | Unidade | Conteúdo |
|---|---|---|
| manifesto_fase3.csv | arquivo | Fonte, URL, SHA-256, data |
| datajud_mensal.csv | tribunal × mês de ajuizamento | Processos de 1º grau e juizados; quantos têm cada movimento |
| datajud_semestre.csv | ramo × semestre | Procedência = (total + parcial) ÷ sentenças de mérito |
| tjdft_decisoes.csv | acórdão | Resultado, NatJus, menções, medicamentos, lote |
| stj_decisoes.csv | decisão | Amostra de dias sorteados |
| natjus_painel.json | total | Leitura do painel do CNJ |
| cronologia_juridica.csv | marco | Data, conteúdo, fonte, verificação |
| robustez76.json, judicial_ms_cronologia.csv | teste, medicamento | Reexame do resultado da Fase II |
| patentes_sementes.csv | publicação | Famílias de partida |
| patentes_br_tipadas.csv | patente brasileira | Situação, prazo, base, confiança, contestação |
| patentes_br_eventos.csv | despacho | Eventos do INPI |
| calendario_patentes.csv | medicamento | Patente mais longa entre as consultadas |
| litigios_patentes.csv | medicamento | Ações sobre a patente, codificadas à mão a partir dos despachos |
| concorrentes_cmed.csv, trajetoria_pos_entrada.csv | medicamento | Entrada de laboratórios e preço |
| projecao_*.csv, res_projecao.json | cenário | Simulação 2027–2035 |

| Variável | Definição |
|---|---|
| acesso (TJDFT) | Resultado para o paciente após o recurso; vazio = não identificado |
| natjus_conclusao | Conclusão do parecer segundo a ementa |
| situacao (patentes) | Pelo último despacho; "em vigor (presumida)" = concedida, dentro do prazo e sem extinção na fonte |
| confianca | alta = prazo publicado pelo INPI; média = estimado, concedida; baixa = estimado, não concedida |
| vencimento_antes_adi | Prazo com o mínimo de 10 anos da concessão, afastado pela ADI 5529 |
| tipo | Classificação automática pelo título; só orientativa |
"""
CSS = "body{max-width:900px;margin:2rem auto;padding:0 1rem;font:16px/1.6 system-ui,sans-serif;color:#191919}table{border-collapse:collapse;font-size:.86rem;display:block;overflow-x:auto}td,th{border:1px solid #ddd;padding:.35rem .6rem;text-align:left}img{max-width:100%}h2{margin-top:2.2rem}code{background:#f3f3f3;padding:0 .25em}"
for n, t in (("01_judicializacao", jud), ("02_patentes_concorrencia_projecoes", pi), ("03_validacao_limitacoes", val), ("04_dicionario", dic)):
    (F3 / "relatorios" / f"{n}.md").write_text(t); h = markdown.markdown(t, extensions=["tables", "sane_lists"]); h = re.sub(r'src="\.\./(figuras/[^"]+)"', lambda k: 'src="data:image/png;base64,' + base64.b64encode((F3 / k.group(1)).read_bytes()).decode() + '"', h); (F3 / "relatorios" / f"{n}.html").write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Atlas III – {n}</title><style>{CSS}</style>{h}</html>')
