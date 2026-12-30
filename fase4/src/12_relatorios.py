"""Relatórios da Fase IV; números lidos dos resultados. Matriz de cobertura e minutas LAI incluídas."""
from c4 import *; import pandas as pd, base64, markdown
J = lambda n: json.load(open(D4 / n)); P, X, M, E, V = J("res_prob.json"), J("res_textos.json"), J("res_multinivel.json"), J("res_economia.json"), J("res_validacao_textos.json"); T = pd.read_csv(D4 / "prob_tribunal.csv", index_col=0); VC = J("res_validacao_codigos.json"); AG = pd.read_csv(D4 / "agregado_33_tribunais.csv", index_col=0); RA = J("res_agregado.json")
v = lambda x, c=1: "–" if x is None or x != x else f"{x:,.{c}f}".replace(",", "_").replace(".", ",").replace("_", "."); pc = lambda x, c=0: "–" if x is None or x != x else v(100 * x, c) + "%"
t4 = lambda a: "–" if not a else f"{pc(a[0])} ({pc(a[1])}–{pc(a[2])}; n={v(a[3],0)})"; rc = lambda a: "–" if not a else f"{v(a[0],2)} ({v(a[1],2)}–{v(a[2],2)})"; g = lambda R, k: f"{pc(R[k])} ({pc(R[k+'_lo'])}–{pc(R[k+'_hi'])}; n={v(R[k+'_n'],0)})"; dw = lambda a: f"{pc(a['p'])} ({pc(a['lo'])}–{pc(a['hi'])}; n={v(a['n'],0)})"
def tab(d): return "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * d.shape[1] + "\n" + "\n".join("| " + " | ".join("–" if (isinstance(x, float) and x != x) or x is None else str(x) for x in l) + " |" for l in d.values)
Ee, F = P["Estadual"], P["Federal"]; mp, mt = M["procedencia"], M["tutela"]; N = X["natjus"]["todos"]; I = M["its"]; aj = mp["ajustada"]; ST = P["sentenca_por_tutela"]; mo = X["modelos"]; m1, m4 = mo["1 só tribunal"], mo["4 + NatJus, CONITEC, representação"]
proc = pd.read_parquet(D4 / "processos.parquet", columns=["trib", "aa" if False else "aj", "janela", "total_celula", "ano"]); jan = {t: (f"{x.aj.dt.year.min()}–{x.aj.dt.year.max()}" if x.janela.eq("v2").any() else "só 2022") for t, x in proc.groupby("trib")}
JUR = dict(trf1="sem conexão", trf2="sem conexão", trf3="aberta, não coletada", trf4="aberta; consulta não funcionou", trf5="sem conexão", trf6="sem conexão", tjsp="CAPTCHA", tjce="CAPTCHA", tjal="CAPTCHA", tjgo="CAPTCHA", tjmg="CAPTCHA", tjrj="CAPTCHA", tjse="CAPTCHA e robots.txt", tjpe="robots.txt veda", tjap="acesso recusado", tjpb="acesso recusado", tjro="bloqueio anti-robô", tjto="bloqueio após testes", tjmt="aberta, não coletada", tjrn="aberta, não coletada", tjrr="não localizada consulta aberta", tjma="CAPTCHA")
nt = X["corpus"]["por_trib"]; L = []
for t in TR: n = nt.get(t, 0) + nt.get(t + " (1º grau)", 0); r = T.loc[t] if t in T.index else None; q = "boa" if r is not None and jan[t] != "só 2022" and r.n >= 300 else "parcial" if r is not None else "só agregada"; L.append(dict(Tribunal=t.upper(), **{"Processos na amostra": "–" if r is None else v(r.n, 0), "Ajuizamento": jan.get(t, "–"), "Sem resultado (24+ meses)": "–" if r is None else pc(r.sem_resultado), "Decisões com texto": v(n, 0) if n else "–", "Jurisprudência": "coletada" + (" (1º e 2º graus)" if t == "tjes" else "") if n else JUR.get(t, "não testada"), "Avaliação": q}))
MC = pd.DataFrame(L); MC.to_csv(D4 / "matriz_cobertura.csv", index=False); falt = [t.upper() for t in TR if t not in T.index]
tt = T.sort_values("procedencia", ascending=False); TB = pd.DataFrame([dict(Tribunal=t.upper(), **{"Tutela concedida": f"{pc(r.tutela_concedida)} (n={v(r.tutela_concedida_n,0)})", "Sentença favorável": f"{pc(r.procedencia)} ({pc(r.procedencia_lo)}–{pc(r.procedencia_hi)}; n={v(r.procedencia_n,0)})", "Ajustada": f"{pc(aj[t][0])} ({pc(aj[t][1])}–{pc(aj[t][2])})" if t in aj else "–", "Êxito entre ajuizadas (24+ meses)": f"{pc(r.exito_ajuizada)} a {pc(r.limite_sup)}", "Dias até tutela / sentença": f"{v(r.dias_tutela,0)} / {v(r.dias_sentenca,0)}"}) for t, r in tt.iterrows()])
cif = Ee["cif"]; med = X["medicamentos"]; ped = X["pedidos"]; pj = J("res_tjdft_reavaliacao.json") if (D4 / "res_tjdft_reavaliacao.json").exists() else None
RB = J("res_robustez_stf.json"); RS, RT = RB["sentença"], RB["tutela"]; r3 = lambda a: rc(a[:3]) if a else "–"; hs = [k[9:].upper() for k, z in RS.items() if k.startswith("tribunal") and z and z[2] < 1]; nhs = sum(1 for k, z in RS.items() if k.startswith("tribunal") and z)
errata = P["vies_classe"]; rng_ = lambda s: f"{pc(min(s))} a {pc(max(s))}"
r1 = f"""# Projeto Atlas, Fase IV: probabilidade de obter um medicamento na Justiça
Coleta em 23/12/2026. Estudo observacional. "Êxito" é decisão judicial favorável registrada, **não** entrega do medicamento: nenhuma base pública permite observar a entrega.

## Resposta curta
1. **Não há um único número.** Nos {int((T.ramo=='Estadual').sum())} tribunais estaduais com amostra, entre as ações ajuizadas há 24 meses ou mais, **{pc(Ee['exito_ajuizada'])} têm sentença favorável registrada**. Em outros {pc(Ee['sem_resultado'])}, não há resultado identificável, então o máximo possível é {pc(Ee['limite_sup'])}.
2. **Entre as ações que chegam a sentença de mérito, a taxa é bem maior:** {g(Ee,'procedencia')} na Justiça Estadual e {g(F,'procedencia')} na Federal.
3. **A primeira decisão importa muito.** A tutela é concedida em {pc(Ee['tutela_concedida'])} dos casos estaduais em que é decidida, em mediana {v(Ee['dias_tutela'],0)} dias após o ajuizamento. Com tutela concedida, {pc(ST['sim']['p'])} das sentenças são favoráveis; com tutela negada, {pc(ST['nao']['p'])}.
4. **O tribunal continua associado ao resultado depois dos ajustes possíveis**, mas a **vara** pesa tanto ou mais. Na Justiça Estadual, a razão de chances mediana ajustada é {v(M['procedencia_Estadual']['ajustado']['MOR_tribunal'],2)} entre tribunais e {v(M['procedencia_Estadual']['ajustado']['MOR_vara'],2)} entre varas do mesmo tribunal. Os dados não permitem dizer se a causa é o critério dos juízes ou diferenças não observadas entre os casos.
5. **Não há estimativa nacional única.** {"Falta amostra por processo de " + ", ".join(falt) + "; para esses, só há contagens agregadas." if falt else "Os 33 tribunais têm amostra."} As janelas de ajuizamento também diferem entre tribunais.

## 1. Probabilidades, cada uma com seu denominador
| Probabilidade | Denominador | Estadual | Federal |
|---|---|---|---|
| Tutela decidida | ações | {g(Ee,'tutela_decidida')} | {g(F,'tutela_decidida')} |
| Tutela concedida, total ou parcial | ações com tutela decidida | {g(Ee,'tutela_concedida')} | {g(F,'tutela_concedida')} |
| Sentença favorável, total ou parcial | sentenças de mérito | {g(Ee,'procedencia')} | {g(F,'procedencia')} |
| Sentença totalmente favorável | sentenças de mérito | {g(Ee,'proced_integral')} | {g(F,'proced_integral')} |
| Sentença favorável registrada | ações com 24+ meses | {g(Ee,'exito_ajuizada')} | {g(F,'exito_ajuizada')} |
| Tutela **ou** sentença favorável | ações com 24+ meses | {g(Ee,'algum_deferimento')} | {g(F,'algum_deferimento')} |
| Extinção sem exame do mérito | ações com 24+ meses | {g(Ee,'sem_merito')} | {g(F,'sem_merito')} |
| Morte ou ação intransmissível | ações com 24+ meses | {g(Ee,'obito')} | {g(F,'obito')} |
| Reforma de sentença favorável | recursos julgados, mesmo número | {g(Ee,'reforma_favoravel')} | {g(F,'reforma_favoravel')} |
| Reforma de sentença desfavorável | recursos julgados, mesmo número | {g(Ee,'reforma_desfavoravel')} | {g(F,'reforma_desfavoravel')} |

Os recursos são os de mesmo número (apelação e recurso inominado); agravos têm número próprio. "Morte" usa dois códigos de extinção e é um mínimo.

![Incidência](../figuras/f4_03_incidencia.png)

Na Justiça Estadual, a chance acumulada de sentença favorável é de {pc(cif['180']['1'])} em 6 meses, {pc(cif['365']['1'])} em 1 ano, {pc(cif['730']['1'])} em 2 anos e {pc(cif['1095']['1'])} em 3 anos.

**Êxito definitivo** não foi estimado: o trânsito em julgado é registrado de forma muito desigual entre tribunais.

## 2. Diferenças entre tribunais
![Mapa](../figuras/f4_01_mapa.png)

{tab(TB)}

O intervalo na coluna "Êxito entre ajuizadas" vai do resultado registrado ao máximo possível. Ele mede **ignorância**, não erro amostral.

![Tribunais](../figuras/f4_02_tribunais.png)

### A jurisdição é um fator independente?
| Desfecho | Variação entre tribunais (MOR) | Entre varas do mesmo tribunal (MOR) |
|---|---|---|
| Sentença, sem ajuste | {v(mp['nulo']['MOR_tribunal'],2)} | {v(mp['nulo']['MOR_vara'],2)} |
| Sentença, ajustada | {v(mp['ajustado']['MOR_tribunal'],2)} | {v(mp['ajustado']['MOR_vara'],2)} |
| Sentença, ajustada, só Justiça Estadual | {v(M['procedencia_Estadual']['ajustado']['MOR_tribunal'],2)} | {v(M['procedencia_Estadual']['ajustado']['MOR_vara'],2)} |
| Sentença, ajustada, só Justiça Federal | {v(M['procedencia_Federal']['ajustado']['MOR_tribunal'],2)} | {v(M['procedencia_Federal']['ajustado']['MOR_vara'],2)} |
| Tutela, sem ajuste | {v(mt['nulo']['MOR_tribunal'],2)} | {v(mt['nulo']['MOR_vara'],2)} |
| Tutela, ajustada | {v(mt['ajustado']['MOR_tribunal'],2)} | {v(mt['ajustado']['MOR_vara'],2)} |

**Como ler.** A razão de chances mediana (MOR) compara dois casos com as mesmas características observadas em dois tribunais, ou varas, sorteados. MOR 1 significa que o lugar não importa. Em simulação, o método subestima um pouco a variação entre varas.

Nas decisões com texto, em que é possível ajustar também por medicamento, câncer, doença rara, parecer do NatJus e posição da CONITEC, a MOR entre tribunais passa de {v(m1['MOR'],2)} para {v(m4['MOR'],2)}. A diferença diminui, mas não desaparece (p < 0,001). **Parte da diferença bruta entre tribunais vem de casos, épocas e pareceres diferentes.**

O que falta controlar: gravidade, qualidade do laudo, custo do pedido e representação por advogado. O DataJud não informa nenhum deles.

### Segunda fonte: os 33 tribunais
Contagens completas do DataJud, ações ajuizadas em 2022–2024. Excluem execuções, o que tende a **subestimar** a taxa; no TRF5 e no TRF2 a diferença é grande por isso. Nos {RA['comuns']} tribunais com as duas fontes, a ordem é parecida (correlação de postos {v(RA['rho'],2)}), e a amostra fica em média {v(100*RA['dif_media'],1)} pontos acima.

{tab(pd.DataFrame([dict(Tribunal=t.upper(), **{"Ações": v(r.ajuizadas,0), "Sentenças de mérito": v(r.merito,0), "Favoráveis": f"{pc(r.procedencia_agr)} ({pc(max(0,r.lo))}–{pc(min(1,r.hi))})" if r.merito >= 30 else "poucos casos", "Tutela concedida": pc(r.tutela_agr) if r.merito >= 30 else "–"}) for t, r in AG.sort_values("procedencia_agr", ascending=False).iterrows()]))}

### Quando o "tribunal" é uma vara
Em alguns tribunais, uma só vara concentra os casos. A tabela mostra onde ela tem 25% ou mais das sentenças da amostra.

| Tribunal | Fatia da maior vara | Favoráveis nela | Favoráveis nas demais |
|---|---|---|---|
{chr(10).join(f"| {t.upper()} | {pc(z['fatia'])} | {dw(z['maior'])} | {dw(z['demais'])} |" for t, z in sorted(P['concentracao'].items(), key=lambda q: -q[1]['fatia']) if z['fatia'] >= .25)}

No Acre, a taxa baixa vem sobretudo de uma unidade. Isso pode refletir o critério do juízo, o tipo de caso que ela recebe ou uma triagem prévia; os dados não separam as três hipóteses.

## 3. Mesmo medicamento, tribunais diferentes
![Medicamentos](../figuras/f4_06_medicamentos.png)

Restringindo a casos com um só medicamento identificado e ajustando por medicamento, ano, câncer e parecer, a MOR entre tribunais é {v(X['mesmo_medicamento']['MOR'],2)} (n={v(X['mesmo_medicamento']['n'],0)}). Diferenças com p < 0,05 aparecem em poucos medicamentos: {", ".join(f"{m.lower()} (p={v(z['p_heterogeneidade_mediana'],3)})" for m, z in med.items() if z.get('p_heterogeneidade_mediana', 1) < .05) or "nenhum"}. Com {sum('p_heterogeneidade_mediana' in z for z in med.values())} testes, algum resultado assim é esperado por acaso.

| Medicamento prioritário | Decisões | Concessão | Tribunais |
|---|---|---|---|
{chr(10).join(f"| {m.capitalize()} | {z['n']} | {t4(z['taxa']) if z['taxa'] and z['n'] >= 10 else 'amostra insuficiente'} | {len(z['tribunais'])} |" for m, z in ped.items())}

Para eculizumabe, mepolizumabe, nusinersena, onasemnogeno e moduladores de CFTR, **não há decisões suficientes para comparar tribunais**.

## 4. NatJus e magistrados
![NatJus](../figuras/f4_05_natjus.png)

| Situação do parecer no texto | Concessão |
|---|---|
| Favorável | {t4(N['fav'])} |
| Desfavorável | {t4(N['desf'])} |
| Citado, conclusão não identificada | {t4(N['indef'])} |
| Sem menção | {t4(N['sem_mencao'])} |

- Diferença absoluta: {pc(N['dif'][0])} ({pc(N['dif'][1])}–{pc(N['dif'][2])}).
- Risco relativo: {rc(N['RR'])}. Razão de chances: {rc(N['RC'])}.
- Concordância entre parecer e decisão: {pc(N['concordancia'])}.
- Ajustado por tribunal, ano, medicamento e doença, o parecer desfavorável reduz as chances (RC {rc(X['efeitos']["C(nat, Treatment('sem menção'))[T.desfavoravel]"])}), e o favorável quase não muda em relação a "sem menção" (RC {rc(X['efeitos']["C(nat, Treatment('sem menção'))[T.favoravel]"])}).

**Viés reconhecido.** Só vemos pareceres que o juiz decidiu citar. Um parecer ignorado aparece como "sem menção", o que provavelmente infla a concordância.

## 5. Depois dos Temas 6 e 1234
![Série](../figuras/f4_04_serie.png)

| Análise | Tendência anterior (por ano) | Degrau em 19/09/2024 | Mudança de tendência (por ano) |
|---|---|---|---|
{chr(10).join(f"| Processos: {k} (n={v(z['n'],0)}) | {rc(z['t'])} | {rc(z['pos'])} | {rc(z['t:pos'])} |" for k, z in I.items() if z)}
{chr(10).join(f"| Acórdãos: {k.replace('_', ' ')} | {rc(z['tendencia_pre'])} | {rc(z['degrau'])} | {rc(z['mudanca_tendencia'])} |" for k, z in X['its'].items())}

Valores são razões de chances; abaixo de 1 indica menos concessões. Nos placebos, a data é falsa: um efeito ali enfraquece o resultado real.

**Robustez do degrau (processos)**

| Teste | Sentença | Tutela |
|---|---|---|
{chr(10).join(f"| {k} | {r3(RS[k])} | {r3(RT[k])} |" for k in ("real, janela 6 meses", "real, janela 12 meses", "real, janela 24 meses", "tendência própria por tribunal", "sem 60 dias em torno da data", "só ajuizadas antes", "só Estadual", "só Federal"))}
| Datas falsas com queda igual ou maior, janela de 6 meses | {RS['resumo']['posicao_real']} de {RS['resumo']['falsas_n']} | {RT['resumo']['posicao_real']} de {RT['resumo']['falsas_n']} |

**Leitura: indício, não prova.** As concessões já caíam antes. Nas sentenças há uma queda adicional em torno de setembro de 2024, que se mantém ao retirar qualquer um dos 12 maiores tribunais da amostra. Porém, algumas datas falsas produzem quedas parecidas, e o efeito varia muito: é nítido em {len(hs)} de {nhs} tribunais testados ({", ".join(hs)}). **Não atribuímos a mudança às decisões do STF**: na mesma época mudaram as regras de competência, que alteram quais casos ficam em cada tribunal.

| Menção no texto | Até 18/09/2024 | Depois |
|---|---|---|
{chr(10).join(f"| {n} | {pc(X['mencoes'][k][0])} | {pc(X['mencoes'][k][1])} |" for k, n in (("natjus","NatJus"),("conitec","CONITEC"),("evidencia","Evidência científica"),("tema6","Tema 6"),("tema1234","Tema 1234"),("custo_efetividade","Custo-efetividade"),("impacto_orcamentario","Impacto orçamentário")))}

## 6. Economia
- **O preço não se associa à concessão.** A cada aumento de 10 vezes no preço unitário, RC {rc(E['m_preco'][0]['lpreco'])} ({v(E['m_preco'][1],0)} decisões, {E['m_preco'][2]} medicamentos).
- **Câncer se associa a mais concessões:** RC {rc(E['m_preco'][0]['oncologico'])}.
- **Medicamento só com decisões desfavoráveis da CONITEC na data:** concessão de {t4(E['contra_conitec']['0'])} antes e {t4(E['contra_conitec']['1'])} depois de 19/09/2024.
- **RCEI:** RC {rc(E['m_rcei'][0]['lrcei']) if E['m_rcei'] else '–'} por aumento de 10 vezes. A RCEI é do medicamento, não da indicação do pedido, e o sinal pode refletir gravidade.
- **Existência de genérico ou similar:** RC {rc(E['m_preco_tudo'][0].get('generico'))}, com a mesma cautela.

**Exposição financeira: não estimada.** Exigiria dose, duração e entrega, que as bases não trazem. O arquivo `medicamento_economia.csv` traz o valor mediano de uma compra pública por medicamento, só como referência de escala.
"""
r2 = f"""# Fase IV: metodologia, validação e lacunas

## 1. Matriz de cobertura
{tab(MC)}

STJ: amostra da Fase III, dominada por competência e honorários. STF: portal recusa acesso automático.

## 2. Bases
- **Processos (DataJud):** {v(P['n_processos'],0)} ações de {P['tribunais']} tribunais, 1º grau e juizados, com recursos de mesmo número. Amostra aleatória por tribunal e janela, ponderada. O número do processo foi trocado por um código irreversível sem a chave local.
- **Decisões com texto:** {v(X['corpus']['total'],0)} documentos de {len({k.split()[0] for k in nt})} tribunais, {v(X['corpus']['merito'],0)} sobre medicamento contra o SUS. A busca limita a 60 documentos por trimestre em cada tribunal e **não é amostra aleatória**.

## 3. Validação dos códigos do DataJud
Cada código foi conferido na tabela oficial do CNJ, com a hierarquia. Seis foram corrigidos; por exemplo, 12255 é "redistribuição", não reforma. Coerência interna: com tutela concedida, {pc(ST['sim']['p'])} das sentenças são favoráveis; com tutela negada, {pc(ST['nao']['p'])}.

**Código contra texto.** {VC['processos']} processos aparecem nas duas bases, ligados pelo pseudônimo:

| Comparação | Concordância |
|---|---|
{chr(10).join(f"| {k} | {z[0]}/{z[1]} |" for k, z in VC['comparacoes'].items())}

A maioria é de poucos tribunais ({", ".join(f"{t.upper()} {n}" for t, n in VC['por_trib'].items())}). Tutela e tribunais sem jurisprudência aberta não puderam ser conferidos assim.

## 4. Validação do classificador de textos
Três amostras lidas às cegas por um só leitor, 190 decisões. As duas primeiras revelaram erros e viraram desenvolvimento; a terceira, inédita, mede a versão final.

| Amostra C | Resultado |
|---|---|
| Previsto "concedido" | {V['vp_concedido'][0]}/{V['vp_concedido'][1]} corretos |
| Previsto "negado" | {V['vp_negado'][0]}/{V['vp_negado'][1]} corretos |
| Sem classe | {V['sem_classe_concedido'][0]}/{V['sem_classe_concedido'][1]} eram concessões |

Esses erros entram em todos os intervalos por imputação múltipla. A imputação ignora parecer e medicamento, o que tende a **aproximar os grupos** e subestimar associações.

{f'''## 5. Os 28% não classificados do TJDFT
Dos {v(pj["n_antigos"],0)} acórdãos sem classe na Fase III, as regras novas classificam {v(pj["agora"],0)}; destes, {pc(pj["conc"])} são concessões, contra {pc(pj["conc_classificados"])} nos que já tinham classe. A taxa do TJDFT vai de {pc(pj["taxa_f3"])} (Fase III) para {pc(pj["taxa_f4"][0])} ({pc(pj["taxa_f4"][1])}–{pc(pj["taxa_f4"][2])}). Limites extremos, com todos os sem classe negados ou concedidos: {pc(pj["piso"])} a {pc(pj["teto"])}. {pj["leitura"]}''' if pj else ''}

## 6. Errata da Fase III
As séries do DataJud da Fase III excluíam ações na classe "cumprimento de sentença". É para lá que migram as ações ganhas. O efeito, medido aqui:

| Justiça | Com todas as classes | Excluindo cumprimento |
|---|---|---|
| Estadual | {dw(errata['Estadual']['todas'])} | {dw(errata['Estadual']['sem_execucao'])} |
| Federal | {dw(errata['Federal']['todas'])} | {dw(errata['Federal']['sem_execucao'])} |

A Fase III **subestimou** a procedência, mais na Justiça Federal. A Fase III segue congelada; use os números daqui.

## 7. Resultados negativos e impossibilidades
- Entrega do medicamento, êxito definitivo e exposição financeira: não estimáveis com dados públicos.
- Preço não associado à concessão.
- Medicamentos ultrarraros: decisões insuficientes para comparar tribunais.
- Gravidade, laudo, custo do pedido e advocacia privada: ausentes das bases.
- Um processo não é um paciente: ações coletivas reúnem vários, e um paciente pode ter várias ações.

## 8. Limitações principais
- A classificação do assunto pelo cartório varia entre tribunais; ações sem o assunto "medicamento" não entram.
- Tribunais só com ajuizamentos de 2022 não são plenamente comparáveis aos demais, mesmo com ajuste por ano.
- Acórdãos são casos recorridos. A proporção de acórdãos favoráveis **não** é a chance de quem ajuíza.
- O mascaramento de nomes é automático e falha em alguns casos. Não redistribua os textos.
"""
lai = f"""# Minutas de pedidos de acesso à informação (Lei 12.527/2011)
Rascunhos para você revisar e enviar. Nenhum foi enviado. Nenhum pede dados que identifiquem pacientes.

## 1. CNJ: notas técnicas do e-NatJus
Solicito, em formato aberto (CSV ou JSON), a base de notas técnicas do e-NatJus desde 2019, sem dados pessoais, com: identificador da nota, data, tribunal, UF, tecnologia, princípio ativo, CID, conclusão (favorável ou não), existência de evidência, registro na Anvisa, situação na CONITEC e indicação de urgência. Se possível, um código que permita saber se há decisão posterior no processo, sem o número. Caso haja restrição, peço os totais por tecnologia, CID, conclusão, UF e ano.

## 2. CNJ: qualidade do DataJud
Solicito, por tribunal e ano, para os assuntos 12484, 11884, 10069 e 12492 a 12496: (a) número de processos distintos ajuizados, julgados e baixados; (b) percentual com movimento de mérito registrado; (c) data da última carga; (d) notas sobre mudanças de classificação que afetem a série.

## 3. Secretarias estaduais de saúde
Solicito, desde 2019, sem dados pessoais, os itens fornecidos por decisão judicial: mês da decisão, mês da **primeira entrega**, medicamento, apresentação, quantidade, valor pago, tipo de decisão (tutela ou sentença), justiça de origem e motivo de encerramento (fim do tratamento, revogação, óbito, outro). Peço também o número de ordens judiciais recebidas e cumpridas por ano, e o prazo mediano de cumprimento.

## 4. Ministério da Saúde
Solicito, desde 2019: (a) ordens judiciais de medicamentos recebidas, cumpridas e pendentes, por ano e princípio ativo; (b) prazo entre intimação e entrega; (c) ressarcimentos a estados e municípios com base no Tema 1234, por ano, UF e medicamento.

## 5. Tribunais sem jurisprudência acessível por máquina
Para {", ".join(t.upper() for t in ("tjsp","tjmg","tjrj","tjce","tjal","tjgo","tjse","tjpe","tjpb","tjap","tjro","tjto"))} e TRFs. Solicito, em formato aberto, as ementas e decisões de 1º e 2º graus de 2019 em diante nos assuntos de fornecimento de medicamento pelo SUS, com nomes suprimidos, contendo: data, órgão julgador, classe, resultado e texto. Alternativamente, a indicação de uma API ou rotina autorizada de consulta em lote.

## 6. Defensorias Públicas
Solicito, desde 2019, por ano e comarca: ações de medicamento contra o SUS propostas, pedidos resolvidos sem ação, tutelas obtidas e casos com entrega confirmada.
"""
dic = """# Dicionário de dados, Fase IV
| Arquivo (fase4/data) | Unidade | Conteúdo |
|---|---|---|
| processos.parquet | processo | Tutela, sentença, recurso, encerramento, prazos, peso amostral |
| decisoes.parquet | decisão | Resultado, evidências usadas, NatJus, CONITEC, menções, medicamentos |
| decisoes_analise.parquet, decisoes_economia.csv | decisão | Versões analíticas; economia só com um medicamento identificado |
| prob_tribunal.csv, incidencia_tribunal.csv | tribunal | Probabilidades com IC e n; incidência acumulada |
| serie_processos.csv, mencoes_tribunal_semestre.csv | período | Séries |
| matriz_cobertura.csv | tribunal | Fontes, período, qualidade |
| medicamento_economia.csv | medicamento | Decisões, preço, valor mediano de compra, taxa |
| mapa_movimentos.json, tpu_movimentos.json | código | Uso na análise; nome e hierarquia oficiais |
| validacao_*.csv, res_*.json | – | Validações e resultados |
| manifesto_fase4.csv | arquivo | URL, SHA-256, data |

| Variável | Definição |
|---|---|
| peso | Processos representados por cada processo da amostra |
| tut1 | Primeira decisão de tutela antes da sentença: sim, parcial, nao |
| sent | Primeira sentença de mérito: proc, parc, improc |
| g2 | Primeiro resultado de recurso de mesmo número |
| obito | Extinção por morte ou ação intransmissível |
| exec_autonoma | Execução sem fase de conhecimento registrada; fora da análise |
| acesso | Resultado para o paciente após a decisão; vazio = não classificado |
| via | Evidências que sustentam a classificação |
| pbar | Probabilidade média de concessão após a imputação |
"""
CSS = "body{max-width:940px;margin:2rem auto;padding:0 1rem;font:16px/1.6 system-ui,sans-serif;color:#191919}table{border-collapse:collapse;font-size:.84rem;display:block;overflow-x:auto}td,th{border:1px solid #ddd;padding:.35rem .55rem;text-align:left}img{max-width:100%}h2{margin-top:2.2rem}"
for n, t in (("01_probabilidade_e_jurisdicao", r1), ("02_metodologia_validacao_lacunas", r2), ("03_minutas_lai", lai), ("04_dicionario", dic)):
    (F4 / "relatorios" / f"{n}.md").write_text(t); h = markdown.markdown(t, extensions=["tables", "sane_lists"]); h = re.sub(r'src="\.\./(figuras/[^"]+)"', lambda k: 'src="data:image/png;base64,' + base64.b64encode((F4 / k.group(1)).read_bytes()).decode() + '"', h); (F4 / "relatorios" / f"{n}.html").write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Atlas IV – {n}</title><style>{CSS}</style>{h}</html>')
