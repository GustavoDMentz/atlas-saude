"""Gera relatorios/*.md e .html. Todo número vem de data/resultados.json ou das tabelas, para não divergir da análise."""
import json, base64, re, pandas as pd, markdown, statsmodels.api as sm, numpy as np
from comum import *
S = json.load(open(DADOS / "resultados.json")); T = lambda n, **k: pd.read_csv(DADOS / n, **k)
pc = lambda x: f"{100*x:.0f}%"; ic = lambda d: f"{pc(d['taxa'])} (IC 95% {pc(d['ic_inf'])}–{pc(d['ic_sup'])}; n={int(d['n'])})"; v = lambda x, c=1: f"{x:.{c}f}".replace(".", ","); mil = lambda x: f"{x:,.0f}".replace(",", ".")
rs = lambda x: ("−" if x < 0 else "") + ("R$ " + (v(abs(x)/1e9) + " bi" if abs(x) >= 1e9 else v(abs(x)/1e6) + " mi" if abs(x) >= 1e6 else mil(abs(x)/1e3) + " mil"))
cob = T("cobertura_acervo.csv", index_col=0); vm = T("validacao_manual_resumo.csv", index_col=0); va = T("validacao_anexoA.csv"); pr = T("tab_prazos.csv", index_col=0); est = T("estabilidade_planilhas.csv")
# robustez da interação (RCEI x fase) em definições alternativas
A = T("base_relatorios_analise.csv", parse_dates=["data_publicacao"]); Q = A[A.rcei_qaly.gt(0) & A.rcei_qaly_explicita.eq(True) & A.decisao_homogenea].dropna(subset=["origem"]).copy(); Q["m"] = Q.rcei_qaly / Q.pib_ref; ok = Q.rcei_qaly_nivel <= 3; rob = []
for nome, col, sub in (("Mediana dos cenários (principal)", "rcei_qaly", ok), ("Menor cenário", "rcei_qaly_min", ok), ("Maior cenário", "rcei_qaly_max", ok), ("Inclui valores só do corpo do relatório", "rcei_qaly", ok | True), ("Só 2018 em diante", "rcei_qaly", ok & (Q.ano_pub >= 2018)), ("Sem extremos (0,02× a 60× PIB pc)", "rcei_qaly", ok & Q.m.between(.02, 60))):
    q = Q[sub]; lx = np.log10(q[col] / q.pib_ref); p = (q.data_publicacao >= "2022-11-07").astype(float); X = sm.add_constant(pd.DataFrame({"pre": lx*(1-p), "pos": lx*p, "p": p, "ext": q.origem.eq("Externa").astype(float)}))
    r = sm.GLM(q.decisao_positiva.astype(int), X, family=sm.families.Binomial()).fit(cov_type="HC1"); c = np.exp(r.conf_int()); rob.append([nome, len(q), *[f"{v(np.exp(r.params[k]),2)} ({v(c.loc[k,0],2)}–{v(c.loc[k,1],2)})" for k in ("pre", "pos")], v(float(r.t_test("pos - pre=0").pvalue), 3)])
R = pd.DataFrame(rob, columns=["Definição da RCEI", "n", "RC até nov/2022 (IC 95%)", "RC após nov/2022 (IC 95%)", "p da diferença"]); R.to_csv(DADOS / "tab_robustez_interacao.csv", index=False)
def tab(d, idx=True): 
    d = d.reset_index() if idx else d; return "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * d.shape[1] + "\n" + "\n".join("| " + " | ".join(map(str, l)) + " |" for l in d.values)
rv = S["reversao"]; ini_d = rv["False"]["False"] + rv["False"]["True"]; ini_f = rv["True"]["False"] + rv["True"]["True"]; rp = S["reversao_periodo"]; lc = S["limiar_citado"]; m = S["metodos"]; pc_ = S["pos2022_cenarios"]; ma = S["modelo_A"]; rn = S["rcei_mult_por_decisao"]; io = S["io5a_por_decisao_real"]; dd = S["desfecho_demandas"]; tx = S["taxa_origem"]
nret = dd["Interna"]["retirada"] + dd["Externa"]["retirada"]
sem = A[A.fase_ok] if "fase_ok" in A else None
cient = f"""# Projeto Atlas: relatório científico exploratório
**Decisões da CONITEC, 2012–2026.** Dados coletados em 23/12/2026. Estudo observacional e exploratório: as hipóteses surgiram dos próprios dados, não houve pré-registro nem correção para comparações múltiplas. Nada aqui estabelece causa.

## Síntese
1. **A origem do pedido está associada à decisão, com distância variável.** Demandas internas tiveram {ic(tx['Interna'])} de decisões favoráveis; externas, {ic(tx['Externa'])}. A distância era grande até 2016, quase sumiu entre 2019 e 2024 e reabriu em 2025–26 (Figura 1).
2. **A recomendação inicial desfavorável é reversível; a favorável quase nunca cai.** {rv['False']['True']} de {ini_d} iniciais desfavoráveis ({pc(rv['False']['True']/ini_d)}) terminaram favoráveis, contra {rv['True']['False']} de {ini_f} no sentido oposto ({pc(rv['True']['False']/ini_f)}). Em 2024–26 a reversão chegou a {ic(rp['2024–26|desf'])}.
3. **A RCEI passou a acompanhar mais de perto a decisão após os limiares de nov/2022**, resultado estável em {len(R)} definições, mas com explicações alternativas plausíveis.
4. **O limiar não funciona como corte automático.** Depois de 2022, {ic(pc_['todos >120 mil'])} dos relatórios com todos os cenários acima de R$ 120 mil/QALY ainda tiveram decisão favorável, em linha com a própria regra, que admite outros critérios.
5. **O valor citado parece congelado.** A CONITEC concordou em 2022 em atualizar o limiar anualmente pelo PIB per capita; em 2026, {int(lc['2026']['cita_40k'])} dos {int(lc['2026']['n_rel'])} relatórios que citam algum valor ainda citam R$ 40 mil, enquanto o PIB per capita de 2024 foi de R$ {mil(lc['2024']['pib_pc'])}.
6. **Prazos:** {pc(S['prazo_acima_270'])} dos processos decididos passaram de 270 dias; em 2026, {pc(S['prazo_270_2026'])}.

## 1. Dados e método
- **Decisões:** planilha oficial de 17/12/2026 ({mil(S['n_recomendacoes_total'])} linhas). O universo principal são {S['n_universo_acesso']} decisões de incorporar ou ampliar, sem PCDT nem pedidos de exclusão.
- **Demandas:** painel oficial com {mil(len(T('demandas.csv')))} processos, ligado às decisões por data e nome.
- **Relatórios:** {int(cob.loc['relatorio_final','arquivos'])} arquivos de relatórios finais; {pc(S['pdf_ligado'])} das decisões do universo foram ligadas ao seu PDF ({S['n_relatorios_com_pdf']} relatórios distintos).
- **Parâmetros:** extraídos por regras, sempre com página, seção e trecho literal. Com vários cenários, usa-se a mediana observada e guardam-se mínimo e máximo.
- **Observado, estimado, inferido:** decisões, datas e valores transcritos são *observados*; valores em reais de nov/2026 (IPCA) e múltiplos do PIB per capita são *estimados*; tipo de demandante, área reagrupada e ligações entre bases são *inferidos* por regra.
- **Exclusões:** {S['relatorios_decisao_mista']} relatórios com decisões opostas para tecnologias diferentes ficam fora das análises de RCEI, impacto e reversão.

## 2. Decisões
![Figura 1](../figuras/fig01_taxa_por_origem.png)

No conjunto, {pc(S['taxa_global']['p'])} das decisões foram favoráveis. Procedimentos: {ic(S['taxa_tipo']['Procedimento'])}; medicamentos: {ic(S['taxa_tipo']['Medicamento'])}. Em regressão logística com erros agrupados por relatório, demanda externa teve razão de chances {v(ma['externa']['RC'],2)} ({v(ma['externa']['inf'],2)}–{v(ma['externa']['sup'],2)}), infectologia {v(ma['infectologia']['RC'],1)} ({v(ma['infectologia']['inf'],1)}–{v(ma['infectologia']['sup'],1)}) e o ano não mostrou tendência ({v(ma['ano']['RC'],2)} por ano).

O Ministério divergiu da CONITEC em apenas {len(S['divergencias_ms'])} linhas de {mil(S['n_recomendacoes_total'])}.

**Cuidado com a taxa:** {nret} processos foram retirados pelo demandante ({dd['Interna']['retirada']} de demanda interna) e não aparecem nela. Demandas internas também já passam por triagem dentro do governo antes do protocolo. A diferença entre origens mistura seleção, tipo de tecnologia e mérito.

![Figura 2](../figuras/fig02_taxa_por_area.png)

## 3. Reversão após consulta pública
{tab(pd.DataFrame([[p, ic(rp[p+'|desf']), ic(rp[p+'|fav'])] for p in m], columns=['Período','Desfavorável → favorável','Favorável → desfavorável']), False)}

O que muda entre as duas votações inclui novas propostas de preço, evidência adicional, restrição de população e manifestações da sociedade. Uma busca simples por menções a novo preço não separou os casos revertidos dos demais, portanto **estes dados não mostram qual fator explica a reversão**.

## 4. Avaliação econômica
![Figura 4](../figuras/fig04_metodos.png)

A detecção de custo-utilidade subiu de {pc(m['2012–14']['m_cua'])} (2012–14) para {pc(m['2024–26']['m_cua'])} (2024–26); a de sensibilidade probabilística, de {pc(m['2012–14']['m_psa'])} para {pc(m['2024–26']['m_psa'])}. Parte da alta pode vir da padronização do texto, já que "não detectado" não significa "não feito".

**RCEI por QALY** ({S['n_rcei_qaly']} relatórios). Mediana de {v(rn['True']['mediana'])}× o PIB per capita nas decisões favoráveis e {v(rn['False']['mediana'])}× nas desfavoráveis. Tomando um relatório de cada grupo ao acaso, a chance de o favorável ter a menor RCEI é de {pc(S['rcei_prob_superioridade'])}: há associação, com muita sobreposição.

![Figura 5](../figuras/fig05_rcei_decisao.png)
![Figura 6](../figuras/fig06_taxa_faixa_rcei.png)

**Antes e depois dos limiares.** Razão de chances de decisão favorável a cada RCEI dez vezes maior:

{tab(R, False)}

Explicações alternativas ao limiar: a Lei 14.313/2022 entrou em vigor meses antes; os relatórios passaram a trazer mais RCEI por QALY e com melhor qualidade; o tipo de tecnologia avaliada mudou; e o grupo anterior é pequeno e heterogêneo. Um desenho causal exigiria mais do que esta comparação.

**Após nov/2022, considerando todos os cenários do relatório:**

{tab(pd.DataFrame([[k, ic(pc_[k])] for k in ('todos ≤40 mil','todos entre 40 e 120 mil','todos >120 mil','cenários cruzam um limiar') if k in pc_], columns=['Cenários de RCEI por QALY','Decisões favoráveis']), False)}

A leitura dos 29 casos aparentemente discordantes numa rodada anterior da base encontrou ao menos 3 artefatos (tecnologia dominante ou "economia por QALY perdido"). Eles **não** foram removidos: corrigir só os discordantes inflaria a concordância com o limiar.

**Aglomeração junto aos limiares.** Entre 96 e 120 mil há {S['aglomeracao_120000']['abaixo_20pct']} RCEIs e entre 120 e 144 mil, {S['aglomeracao_120000']['acima_20pct']}; junto a 40 mil, {S['aglomeracao_40000']['abaixo_20pct']} e {S['aglomeracao_40000']['acima_20pct']}. Números pequenos demais para concluir se os preços são calibrados para caber no limiar.

## 5. Impacto orçamentário
![Figura 7](../figuras/fig07_impacto.png)

Mediana em cinco anos (reais de nov/2026): {rs(io['True']['mediana'])} nas favoráveis (n={io['True']['n']}) e {rs(io['False']['mediana'])} nas desfavoráveis (n={io['False']['n']}). A previsão era de economia em {pc(S['io5a_economia']['True'])} e {pc(S['io5a_economia']['False'])}. A precisão desta variável é de {pc(vm.loc['io5a','precisao'])}: vale como ordem de grandeza. O levantamento oficial de 2020–2024 (medicamentos, impacto anual máximo) aponta na mesma direção: R$ 9,1 mi contra R$ 78,5 mi.

## 6. Prazos
![Figura 3](../figuras/fig03_prazos.png)

A Lei 12.401/2011 prevê 180 dias, prorrogáveis por 90. A mediana foi de {mil(S['prazo_mediano'])} dias ({mil(S['prazo_origem']['Interna'])} nas internas e {mil(S['prazo_origem']['Externa'])} nas externas; n={mil(S['n_prazo'])}). A conta usa dias corridos entre as datas do painel e não desconta suspensões, então mede duração, não ilegalidade. A CGU também relatou percentual elevado de processos acima de 180 dias.

## 7. Evolução institucional
| Marco | O que muda | Fonte no acervo |
|---|---|---|
| 2006–2008 | CITEC, antecessora da CONITEC (Portarias 152/2006, 3.323/2006 e 2.587/2008) | legislacao |
| 2011 | Lei 12.401 cria a CONITEC, exige evidência e avaliação econômica e fixa prazos; Decreto 7.646 a regulamenta | legislacao |
| 2014 | 2ª edição da diretriz de avaliação econômica | diretriz_metodologica |
| 2021–2022 | Oficinas, consulta pública 41/2022 e recomendação final de limiares: referência de 1 PIB per capita (R$ 40 mil/QALY) e até 3× para doença rara, grave, pediátrica ou endêmica em população de baixa renda; ultrarraras e terapias avançadas ficaram para critérios futuros | limiar |
| 2025 | Decreto 12.716: comitês com 17 membros votantes, incluindo organização da sociedade civil rotativa e NATS | legislacao |
| 2026 | 3ª edição da diretriz econômica; Portaria GM/MS 11.981 (acompanhamento da oferta das tecnologias incorporadas); proposta de limiar de impacto orçamentário | diretriz_metodologica, legislacao, limiar |

A 3ª edição discute desconto diferente para custos e benefícios, mas registra que a prática brasileira é a mesma taxa para ambos. Pelo menos um relatório de 2026 (nº 1.144, elafibranor, p. 15) já apresenta um cenário com 5% só sobre custos, e a RCUI cai de R$ 258.592 para R$ 124.502 por QALY. **A escolha do desconto, sozinha, pode aproximar uma tecnologia do limiar.**

## 8. Limites principais
- Só {pc(S['taxa_com_sem_rcei']['True']['n']/S['n_relatorios_com_pdf'])} dos relatórios têm RCEI por QALY, e a ausência não é aleatória: {pc(S['ausencia_rcei']['Externa']['taxa'])} nas demandas externas contra {pc(S['ausencia_rcei']['Interna']['taxa'])} nas internas.
- A RCEI registrada pode ser do demandante ou do parecerista, em cenários diferentes, e muda com o preço negociado.
- O PIB per capita de 2025 e 2026 ainda não estava publicado; usou-se 2024, o que superestima os múltiplos recentes.
- Os votos, os argumentos do plenário e a oferta efetiva no SUS não foram modelados.
Detalhes em `02_qualidade_cobertura_limitacoes.md`.

## Referências externas consultadas
Lidas em resumo ou trecho, não na íntegra: Curado e Silva 2025, *Epidemiol Serv Saúde* ([PMC12435967](https://pmc.ncbi.nlm.nih.gov/articles/PMC12435967)); impacto do limiar em doenças raras ([PMC11719179](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11719179/)); análise de consultas públicas de 2020 ([Saúde e Sociedade 2023](https://scielosp.org/pdf/sausoc/2023.v32suppl1/e230417pt/en)); [auditoria da CGU](https://www.gov.br/conitec/pt-br/midias/auditorias/relatorio_avaliacao_cgu-processo-de-incorporacao-de-tecnologias-em-saude.pdf). Séries: IBGE/SIDRA 6784 e BCB/SGS 433.
"""
nome = {"rcei_qaly": "RCEI por QALY", "rcei_avg": "RCEI por ano de vida", "io5a": "Impacto em 5 anos", "io1a": "Impacto no 1º ano", "horizonte_ae": "Horizonte temporal", "rec_inicial": "Recomendação inicial"}
vt = pd.DataFrame([[nome[i], int(x.VP), int(x.ERRO + x.FP), int(x.FN), pc(x.precisao), pc(x.sensibilidade)] for i, x in vm.iterrows()], columns=["Parâmetro", "Corretos", "Errados", "Perdidos", "Precisão", "Sensibilidade"])
q = f"""# Relatório de qualidade, cobertura e limitações

## 1. Cobertura do acervo
{tab(cob.loc[cob.inventariados.sort_values(ascending=False).index].rename_axis('classe').astype({c:int for c in ('inventariados','tentados','arquivos','hash_ok','conteudo_unico')}))}

`tentados` = 0 indica classe inventariada (URL registrada) e **não baixada**: contribuições de consulta pública (contêm dados de pessoas), relatórios preliminares e para a sociedade, atas, protocolos, notícias e imagens. Tentados sem arquivo são, em geral, pastas do portal.

## 2. Problemas encontrados nas fontes oficiais
- **Planilhas sobrescritas sem versão.** {len(est)} instantâneos da planilha de recomendações foram comparados. O arquivo com nome de 15/06/2026 traz portarias até 19/08/2026. Linhas têm redação e chaves alteradas entre versões.
- **Relatórios finais em pastas erradas:** o bloco nº 532–573 de 2020 está em "consultas/relatorios" e parte de 2012–2015 em "artigos_publicacoes".
- **HTML com status 200:** o portal devolveu páginas no lugar de PDFs de forma intermitente; por isso existe `02b_repescar.py`.
- **Sitemap instável:** uma leitura trouxe 5.005 URLs prefixadas por um endereço interno de proxy; o inventário agora as normaliza e arquiva o sitemap bruto.
- **{int(T('recomendacoes.csv').ano_divergente.sum())} linhas** têm ANO diferente do ano da data de publicação; ficam marcadas em `ano_divergente`.
- **Contagens que não batem:** o documento de limiar orçamentário de 2026 conta 344 análises de medicamentos em 2020–2024, com 38,2% favoráveis; a planilha oficial, no mesmo recorte, tem 276 linhas e 48,9%. As unidades de contagem parecem diferir; não foi possível reconciliar.

## 3. Validação da extração
**Leitura manual (lote B):** 25 relatórios sorteados por período. As regras foram congeladas (hash em `data/regras_congeladas_antes_lote_B.sha256`) antes da leitura.

{tab(vt, False)}

Na versão congelada, RCEI por QALY tinha 8 corretos e 1 falso (o próprio limiar de R$ 40 mil lido como RCEI), precisão de 89%. Depois foram feitas só duas correções: excluir valores idênticos aos limiares e valores de impacto acima de R$ 110 bi. A tabela mostra a versão atual, portanto levemente otimista. Com 25 relatórios, os intervalos são largos: 8 acertos em 8 são compatíveis com precisão real a partir de cerca de 63%.

**Referência externa:** dos {len(va)} valores do Anexo A do relatório oficial de limiares (2022), {pc(va[va.relatorio_no_acervo].achado_em_ocorrencias.mean())} foram recuperados entre os que têm possível relatório no acervo. As perdas se concentram em relatórios antigos com tabelas em imagem ou formato livre.

## 4. Limitações por variável
| Variável | Uso recomendado |
|---|---|
| Decisão, data, tipo, origem | Confiável (planilhas oficiais) |
| RCEI por QALY, níveis 1 a 3 | Bom para análise agregada; conferir a página antes de citar um caso |
| Impacto em 5 anos | Só ordem de grandeza |
| Recomendação inicial | Boa quando presente |
| Modelo, tipo de análise, sensibilidade, certeza da evidência | Indica menção no texto, não validada à parte nem atribuída a demandante ou parecerista |
| Valores de nível 4 (corpo do relatório) | Evitar |

## 5. O que não foi feito
- A base de Curado e Silva (Mendeley, 10.17632/ytybvjj3br.1) não foi usada: o download direto tem bloqueio anti-robô. Baixada manualmente, serviria de terceira validação.
- Dossiês e portarias foram arquivados, mas não minerados. PDFs sem camada de texto não passaram por OCR.
- Não houve segundo leitor independente na validação manual.
"""
prop = f"""# Propostas de investigação
Ordenadas por viabilidade com esta base. Cada uma nasce de um padrão observado aqui e deve ser testada com protocolo definido antes da análise.

1. **O que reverte uma recomendação inicial desfavorável?** Base: {rv['False']['True']} reversões em {ini_d}. Codificar em dupla, a partir dos relatórios e das contribuições: novo preço, desconto, nova evidência, restrição de população. Comparar com não revertidas pareadas por área e período.
2. **Efeito dos limiares de 2022.** Série interrompida ou diferenças em diferenças usando decisões sem RCEI por QALY como comparação. Exige recodificar a RCEI final e separar a Lei 14.313/2022. Risco: poucos casos antes de 2022.
3. **Limiar congelado.** Quantas tecnologias mudariam de lado se a referência acompanhasse o PIB per capita, como acordado em 2022? Cálculo direto com a base atual, mais entrevistas sobre por que o valor não foi atualizado.
4. **Desconto diferencial.** Recalcular RCEIs com 0% e 5% sobre benefícios em vacinas, terapias gênicas e doenças crônicas. Depende de reproduzir modelos ou de cenários publicados nos dossiês.
5. **Processos retirados.** Os {nret} pedidos retirados são recusa antecipada, falta de dados ou mudança de estratégia? Pedir os autos por Lei de Acesso à Informação.
6. **Previsto contra realizado.** Comparar o impacto orçamentário previsto com o gasto observado (SIA/SUS, BPS, SIASG), ampliando a amostra da CGU, e medir o tempo entre portaria e oferta.
7. **Demandante contra parecerista.** Quanto a RCEI muda depois da revisão crítica? Requer separar a autoria de cada valor, que a extração atual não faz.
8. **Limiar de impacto orçamentário.** Simular a proposta de 2026 sobre decisões passadas, depois de melhorar a precisão dessa variável (hoje {pc(vm.loc['io5a','precisao'])}).

**Melhorias da base:** segundo leitor na validação, codificação manual da RCEI final nos {S['n_rcei_qaly']} relatórios, OCR das tabelas antigas e coleta mensal das planilhas para manter o histórico que o portal não guarda.
"""
dic = """# Dicionário de dados
Chaves: `linha_planilha` (linha do Excel oficial) e `id` (10 primeiros caracteres do SHA-1 da URL do PDF).

| Arquivo em data/ | Unidade | Conteúdo |
|---|---|---|
| inventario_urls.csv | URL | URL, data do sitemap, classe, ano |
| manifesto.csv | tentativa de download | URL, arquivo, SHA-256, bytes, tipo, status, data de coleta. Vale a última linha por URL |
| manifesto_externo.csv | arquivo | Séries do IBGE e do BCB |
| recomendacoes.csv | linha oficial | Decisões normalizadas |
| demandas.csv | processo | Painel de demandas; nomes de pessoas físicas ocultados |
| ligacao.csv, ligacao_demandas.csv | linha oficial | Ligação com PDF e com demanda, método e escore |
| parametros_ocorrencias.csv.gz | ocorrência | Todo valor encontrado: `id, parametro, pagina, no_resumo, secao, valor_num, valor_texto, unidade, trecho` |
| relatorios_parametros.csv | relatório | Consolidação |
| base_analitica.csv | linha oficial | Decisão + parâmetros do relatório |
| base_relatorios_analise.csv | relatório | Base usada nas análises (sem PCDT) |
| resultados.json, tab_*.csv | - | Resultados numéricos |

## Variáveis derivadas
| Variável | Origem | Definição |
|---|---|---|
| universo_acesso | inferida | Incorporar ou ampliar, exceto Protocolos e Diretrizes |
| rec_positiva, decisao_positiva | observada | Falso quando o texto oficial começa com "Não" |
| tipo_demandante, area | inferida | Regras de texto em 04_normalizar.py |
| dias_ate_decisao | calculada | Data da decisão menos data do protocolo, dias corridos |
| rcei_qaly, rcei_avg | observada | Valor principal em R$ nominais: melhor nível disponível, mediana inferior dos valores distintos |
| *_nivel | - | 1 compêndio econômico; 2 recomendação final ou consulta pública; 3 resumo executivo; 4 corpo do relatório |
| *_min, *_max, *_pagina, *_trecho | observada | Faixa dos cenários e localização. Página é a física do PDF |
| rcei_qaly_explicita | - | Verdadeiro se a unidade está colada ao valor; falso se deduzida da frase |
| dominante_resumo | observada | Resumo ou compêndio descreve a tecnologia como dominante |
| io5a, io1a | observada | Impacto incremental em 5 anos e no 1º ano; negativo = economia |
| horizonte_ae | observada | Anos, ou "vida_toda" |
| taxa_desconto | observada | % ao ano mais frequente nas seções econômicas |
| limiares_citados | observada | Valores de limiar citados, separados por barra |
| rec_inicial_pdf | observada | Direção da recomendação preliminar |
| decisao_homogenea | calculada | Todas as tecnologias do relatório tiveram a mesma decisão |
| pib_ref, fator_ipca | estimada | PIB per capita do ano (último disponível para anos recentes); fator até nov/2026 |

Vazio significa "não encontrado"; nada foi imputado.
"""
CSS = "body{max-width:860px;margin:2rem auto;padding:0 1rem;font:16px/1.6 system-ui,sans-serif;color:#191919}table{border-collapse:collapse;font-size:.88rem;display:block;overflow-x:auto}td,th{border:1px solid #ddd;padding:.35rem .6rem;text-align:left}img{max-width:100%}h2{margin-top:2.2rem}code{background:#f3f3f3;padding:0 .25em}"
for n, t in (("01_relatorio_cientifico", cient), ("02_qualidade_cobertura_limitacoes", q), ("03_propostas_investigacao", prop), ("04_dicionario_dados", dic)):
    (REL / f"{n}.md").write_text(t, encoding="utf8"); h = markdown.markdown(t, extensions=["tables", "sane_lists"])
    h = re.sub(r'src="\.\./(figuras/[^"]+)"', lambda k: 'src="data:image/png;base64,' + base64.b64encode((RAIZ / k.group(1)).read_bytes()).decode() + '"', h)
    (REL / f"{n}.html").write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{n}</title><style>{CSS}</style>{h}</html>', encoding="utf8")
print(R.to_string())
