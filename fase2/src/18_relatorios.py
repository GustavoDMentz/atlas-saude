"""Relatórios da Fase II. Números vêm de res_*.json e tab_*.csv."""
from c2 import *; import pandas as pd, json, base64, markdown
J = lambda n: json.load(open(D2 / n)); P, C, X = J("res_precos.json"), J("res_conitec_judicial.json"), J("res_extra.json"); T = lambda n: pd.read_csv(D2 / n)
v = lambda x, c=1: f"{x:,.{c}f}".replace(",", "_").replace(".", ",").replace("_", "."); pc = lambda x, c=0: v(100 * x, c) + "%"
def tab(d): return "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * d.shape[1] + "\n" + "\n".join("| " + " | ".join(map(str, l)) + " |" for l in d.values)
ef = lambda d: f"{v(d['efeito_pct'])}% ({v(d['inf'])} a {v(d['sup'])})"
p = T("proposto_x_pago.csv"); c = p[p.n_central > 0]; o = p[p.n_descentral >= 5]; r = T("rcei_recalculada.csv"); s = C["ms_judicial_situacao"]; js = C["ms_judicial_ano"]; pj = C["jud_pos_incorp"]; pl = {x["ano"]: x for x in C["plano_judicial"] if x["Plano Orçamentário"].startswith("ATENDIMENTO")}
# impacto previsto x compras centralizadas: leitura manual dos relatórios (R$ milhões nominais)
b = pd.DataFrame([["Elexacaftor/tezacaftor/ivacaftor", "243 no 1º ano; 1.110 em 5 anos", "1.139 (2024); 1.323 (2025)", "Inclui eventual ampliação posterior de faixa etária"], ["Implante de etonogestrel", "44 em 5 anos (31 a 65)", "245 (2025)", "Dois relatórios, públicos distintos; 1,8 milhão de unidades"], ["Burosumabe (crianças)", "65 a 197 em 5 anos", "144 (2022); 724 (2024)", "Compra pode incluir adultos por via judicial"], ["Alfagalsidase", "212 a 583 em 5 anos", "222 (2024)", "Contrato pode cobrir mais de um ano"], ["Nirsevimabe (prematuros e comorbidades)", "59 no 1º ano; 267 em 5 anos", "381 (2025)", "300 mil doses; escopo final pode ser maior"], ["Tafamidis 61 mg", "8 no 1º ano; 294 em 5 anos", "191 (2025); 72 (2026)", "Compra começou no ano seguinte à portaria"], ["Romosozumabe", "518 a 537 em 5 anos", "207 (2024)", "Compatível com a previsão"]], columns=["Tecnologia", "Impacto incremental previsto (R$ mi)", "Compra centralizada homologada (R$ mi)", "Ressalva"]); b.to_csv(D2 / "impacto_x_compra.csv", index=False)
n = lambda x: v(x, 0) if x == x else "–"
cient = f"""# Projeto Atlas, Fase II: a economia real das aquisições
Coleta em 23/12/2026. Estudo observacional e exploratório. As associações não provam causa, e as compras aqui reunidas **não representam o total do SUS**.

## Síntese
1. **O preço oferecido na CONITEC se confirma na compra centralizada, mas não fora dela.** Em {len(c)} apresentações, o maior lote do Ministério saiu por {v(c.rz_central_maior_lote.median(),2)}× o preço oferecido (mediana). Outros compradores pagaram {v(o.rz_descentral_mediana.median(),2)}× (n={len(o)}).
2. **A custo-efetividade aprovada depende de comprar àquele preço.** Olaparibe e blinatumomabe foram aprovados com RCEI de R$ 104 mil e R$ 156 mil por QALY; ao preço observado depois, ficariam em torno de R$ 173 mil e R$ 190 mil. As compras de olaparibe são lotes pequenos; o preço oferecido ainda não apareceu em nenhuma compra registrada.
3. **A judicialização do Ministério ocorreu sobretudo antes da avaliação.** De R$ {v(C['ms_judicial_total_real']/1e9)} bi em compras justificadas por ação judicial (2010–2021, reais de 2026), {pc(s['antes da 1ª decisão']['share'])} foram de medicamentos ainda sem decisão. Dez princípios ativos somam {pc(C['ms_judicial_top10_share'])} do valor.
4. **A grande maioria dos registros respeita o teto da CMED:** {pc(P['teto_geral']['dentro do teto (±5%)'])} dos {v(P['teto_n'],0)} comparáveis. A parcela entre 1,05× e 3× o teto caiu de 15% em 2017 para 3% em 2026.
5. **Os preços reais caíram cerca de 30% de 2022 a 2026**, em duas fontes separadas, e de forma parecida para medicamentos aprovados e recusados pela CONITEC.

Não há aqui evidência de desperdício ou sobrepreço generalizado. Há diferenças grandes entre canais de compra, cujas causas estes dados não identificam.

## 1. Fontes
| Fonte | Conteúdo usado | Período | Limite principal |
|---|---|---|---|
| BPS | {v(1161866,0)} registros lidos; 851 mil de medicamentos desde 2009 | 1997–2026 | Autodeclarado; quase só municípios após 2020 |
| Compras.gov.br, preços | {v(146542,0)} itens de 385 princípios avaliados pela CONITEC | fim de 2021–2026 | Só princípios vinculados |
| SIASG legado, unidade 250005 | 10.988 dispensas e inexigibilidades | 2010–2022 | Pregões não coletados (serviço lento demais) |
| Contratos do Ministério | 3.157 contratos | 2013–2026 | Sem preço unitário |
| CMED (PF e PMVG) | 33 listas, 785 mil linhas | 2011–2026 | Duas listas por ano |
| Portal da Transparência | Execução do Ministério da Saúde | 2024–2025 | O portal passou a exigir CAPTCHA; coleta encerrada |
| PNCP | Avaliado e não coletado | – | Compras federais já chegam pelo Compras.gov.br |

**Tipos de valor.** *Regulado*: CMED. *Proposto*: relatório da CONITEC. *Homologado ou registrado*: BPS e Compras.gov.br. *Empenhado, liquidado e pago*: só Portal da Transparência. Homologado não é pago, e quantidade comprada não é paciente tratado.

## 2. Preços praticados
- **Dispersão:** para o mesmo CATMAT, unidade e ano, o percentil 90 é {v(P['dispersao']['mediana_p90p10'],1)}× o percentil 10 (mediana de {v(P['dispersao']['celulas'],0)} grupos). É maior em itens abaixo de R$ 1 ({v(P['dispersao_faixa']['<R$1']['median'],1)}×) que acima de R$ 100 ({v(P['dispersao_faixa']['>R$100']['median'],1)}×).
- **Volume:** a cada aumento de 10% na quantidade, o preço é cerca de {v(-(1.1**P['fe_volume']['lq']['coef']-1)*100,1)}% menor.

Diferença de preço para o mesmo item, unidade e ano (efeitos fixos, IC 95% agrupado por CATMAT):

| Comparação | Diferença |
|---|---|
| Nordeste vs. Sudeste | {ef(P['fe_regiao']['Nordeste'])} |
| Norte vs. Sudeste | {ef(P['fe_regiao']['Norte'])} |
| Centro-Oeste vs. Sudeste | {ef(P['fe_regiao']['Centro-Oeste'])} |
| Sul vs. Sudeste | {ef(P['fe_regiao']['Sul'])} |
| Ministério centralizado vs. municípios, mesmo volume | {ef(P['fe_esfera_vol']['ms_centralizada'])} |
| Dispensa vs. pregão, mesmo volume | {ef(P['fe_modalidade']['dispensa'])} |
| Judicial vs. administrativa (BPS) | {ef(P['fe_judicial']['judicial'])} |
| Judicial vs. administrativa, mesmo volume | {ef(P['fe_judicial_vol']['judicial'])} |

As regiões já estão ajustadas pelo volume. Frete, ICMS, prazo de pagamento e urgência não são observados.

![Índice](../figuras/f2_01_indice.png)

**Tendência.** A queda de 2022 a 2026 é de {pc(-X['queda_2022_26_bps'])} no BPS e {pc(-X['queda_2022_26_compras'])} no Compras.gov.br. O índice não pondera por valor.

**Teto da CMED.** {pc(P['teto_geral']['acima do teto (1,05–3×)'],1)} dos registros ficam entre 1,05× e 3× o teto; {pc(P['teto_geral']['provável preço da embalagem'],1)} parecem preço da caixa lançado como unidade; {pc(P['teto_geral']['acima de 3× (não explicado)'],1)} passam de 3× sem explicação. O excedente nominal equivale a {pc(P['excedente_share_comparavel'],1)} do valor comparável. Compras de até 100 unidades superam o teto em {pc(P['teto_qtd']['≤100']['acima'])} dos casos; acima de 10 mil, em {pc(P['teto_qtd']['>10.000']['acima'])}. Superar o teto calculado **não prova infração**: há ICMS, data da ata e possíveis erros de registro.
![Teto](../figuras/f2_05_teto.png)

**Concorrência.** Dobrar o número de fabricantes de um item associa-se a preço {v((1-2**P.get('x',C['concorrencia_fabricantes']['x']['coef']))*100,1)}% menor. Cinco anos após a entrada do primeiro genérico ou biossimilar, o preço real era {v(100-C['entrada_generico']['5.0']['indice'],0)}% menor, sem grupo de comparação e num período de queda geral.

## 3. Da CONITEC à compra
![Proposto e pago](../figuras/f2_02_proposto_pago.png)

No maior lote centralizado, {int(c.rz_central_maior_lote.between(.9,1.1).sum())} de {len(c)} apresentações ficaram a ±10% do preço oferecido, {int((c.rz_central_maior_lote<.9).sum())} abaixo e {int((c.rz_central_maior_lote>1.1).sum())} acima. Vários dos casos acima são lotes pequenos (romiplostim, mepolizumabe, durvalumabe), compatíveis com atendimento pontual ou judicial. O crizotinibe foi comprado a 4,7× o oferecido mesmo com 11.700 unidades, sem explicação nos dados.

Fora do Ministério, {int((o.rz_descentral_mediana>1.1).sum())} de {len(o)} apresentações custaram mais de 10% acima do oferecido. A proposta costuma ser condicionada à compra centralizada ou importação direta, então a diferença não indica irregularidade.

**Preço antes e depois da decisão.** A trajetória é quase igual com decisão favorável ou desfavorável, o que não apoia a ideia de que a incorporação, por si, derrube o preço médio de mercado.
![Evento](../figuras/f2_04_evento.png)

### RCEI ao preço observado
Só foram usados relatórios que publicam a RCEI em dois preços com o mesmo modelo, o que permite calcular a reta preço–RCEI. Valores em R$ por QALY.

{tab(pd.DataFrame([[x.caso, x.decisao, n(x.rcei_2), n(x.rcei_central), n(x.rcei_outras), n(x.limiar)] for x in r.itertuples()], columns=['Caso','Decisão','RCEI ao preço oferecido','Ao preço do Ministério','Ao preço de outros (mediana)','Limiar de referência']))}

Premissas: custo linear no preço, demais parâmetros do relatório inalterados, valores nominais, sem descontos sigilosos. As compras centrais de olaparibe são lotes pequenos, e não a oferta regular prevista; edaravona tem só 2 compras. No nivolumabe, a primeira coluna usa o preço de referência do relatório com 1% de redução, pois não houve oferta equivalente.

### Impacto previsto e compras
{tab(b)}

O previsto é **incremental** e o comprado é **bruto e homologado**, então a comparação serve para apontar casos a investigar, não para medir erro de previsão. Ainda assim, no elexacaftor e no etonogestrel, um único ano se aproxima ou supera o previsto para cinco.

## 4. Judicialização
![Judicial](../figuras/f2_03_judicial.png)

- **Evolução:** de R$ {v(js['2010']['real_mi'],0)} mi em 2010 para o pico de R$ {v(js['2016']['real_mi']/1000,1)} bi em 2016.
- **Concentração:** {', '.join(f"{x['nome'].capitalize()} ({pc(x['share'])})" for x in C['ms_judicial_top'][:5])}.
- **Maior custo unitário:** nusinersena, cerca de R$ 362 mil por frasco (mediana, reais de 2026).
- **Tecnologias recusadas:** só {pc(s['só desfavoráveis e fora de PCDT']['share']+s['só desfavoráveis, mas em PCDT']['share'],1)} do valor judicial do Ministério era de itens que só tinham decisões desfavoráveis.
- **Depois da aprovação:** em {pj['caiu']} de {pj['n']} medicamentos, o gasto judicial médio caiu, somando R$ {v(pj['antes_mi']/1000,2)} bi antes e R$ {v(pj['depois_mi']/1000,2)} bi depois por ano. Mudança no registro das compras também pode explicar parte da queda.
- **Outros compradores:** compras judiciais são {pc(C['share_judicial_por_situacao']['só desfavoráveis e fora de PCDT'])} dos registros de medicamentos recusados e fora de PCDT, contra {pc(C['share_judicial_por_situacao']['com decisão favorável'])} dos aprovados.
- **Execução:** o plano "atendimento de sentenças judiciais" do Ministério teve R$ {v(pl['2024']['Valor Empenhado (R$)'],2)} bi empenhados e R$ {v(pl['2024']['Valor Pago (R$)'],2)} bi pagos em 2024; em 2025, R$ {v(pl['2025']['Valor Empenhado (R$)'],2)} bi e R$ {v(pl['2025']['Valor Pago (R$)'],2)} bi.

**Compartilhamento de risco.** O acordo do onasemnogene (Zolgensma) foi anunciado em março de 2025, com pagamento condicionado ao desempenho ([Agência Gov](https://agenciagov.ebc.com.br/noticias/202503/ministerio-da-saude-viabiliza-tratamento-inovador-no-sus-para-criancas-com-ame-pela-primeira-vez-sera-ofertada-uma-terapia-genica-na-rede-publica)). Segundo o [Futuro da Saúde](https://futurodasaude.com.br/zolgensma-compartilhamento-de-risco/), os termos estão sob sigilo. No acervo consta o contrato 00236/2025, de R$ 2,39 bi com a Novartis; o objeto não descreve condições, e o valor global não equivale a gasto. Não foi possível avaliar resultados.

## 5. Limites
- O BPS é declaratório, muda de composição entre anos e perdeu a marca "judicial" em parte dos registros de 2020–2023.
- {C['grandes_nao_verificados']['n']} registros acima de R$ 100 mi fora do Ministério somam R$ {v(C['grandes_nao_verificados']['bi'],0)} bi, com quantidades implausíveis. Foram excluídos das somas.
- O vínculo CONITEC–compra é por princípio ativo, não por indicação.
- Muitas comparações foram feitas; os intervalos não têm ajuste para isso.
Ver `02_validacao_qualidade.md`.
"""
q = f"""# Validação e qualidade, Fase II
## Vínculos conferidos por leitura
Amostras sorteadas (sementes 77 e 78) e lidas uma a uma. Um único leitor, sem segundo avaliador.

| Vínculo | Corretos | Precisão | IC 95% (Wilson) | Cobertura |
|---|---|---|---|---|
| Compra–CMED (fármaco, dose, unidades por embalagem) | 60/60 | 100% | 94–100% | {pc(P['teto_n']/P['n'])} das compras |
| CONITEC–CATMAT, princípio ativo | 58/60 | 97% | 89–99% | 744 de 804 recomendações |
| CONITEC–CATMAT, mesma tecnologia exata | 51/60 | 85% | 74–92% | idem |

Os dois erros (micofenolato de sódio com citrato de sódio; hidróxido com acetato de alumínio) foram corrigidos depois da medição. Os outros sete são componentes de associações ou outra forma farmacêutica.

## Problemas encontrados nas fontes
| Problema | Evidência | Tratamento |
|---|---|---|
| Marca "judicial" apagada no BPS de dados abertos | 2020: 4.283 compras judiciais na planilha antiga, 0 na nova | 12.340 marcas recuperadas por chave exata; o que não pôde ser verificado virou desconhecido |
| Quantidades impossíveis | 2,2 milhões de seringas em um hospital; 250 milhões de frascos em um município pequeno | {C['grandes_nao_verificados']['n']} registros fora das somas |
| Preços fora de escala | {pc(P['suspeitos'],1)} dos registros a mais de 10× da mediana, com {pc(P['valor_suspeitos_share'])} do valor declarado | Excluídos das análises de preço e valor |
| Preço da caixa lançado como unidade | {pc(P['teto_geral']['provável preço da embalagem'],1)} dos comparáveis | Classe própria |
| Duplicidade entre sistemas | 4.272 itens do Compras.gov.br já no BPS; 5.939 repetidos no BPS | Removidos |
| Dispensas repetidas na API | 32.474 linhas, 10.988 itens únicos | Só itens únicos |

## Fontes não obtidas
- **Portal da Transparência antes de 2024:** passou a exigir CAPTCHA, que não foi contornado.
- **Pregões do Ministério antes de 2021:** o serviço não respondeu em tempo útil. O preço centralizado anterior a 2021 vem só de dispensas.
- **PNCP e contratos na íntegra:** não coletados.

## Escolhas que afetam resultados
- Teto com ICMS de 18% para todos: em estados com alíquota diferente, a classificação perto do limite pode mudar.
- PMVG aplicado a compras judiciais e a itens com CAP; PF nas demais. Com o mesmo teto (PF), {pc(P['teto_pf_comum']['JUDICIAL']['acima'],1)} das judiciais e {pc(P['teto_pf_comum']['ADMINISTRATIVA']['acima'],1)} das administrativas passam de 1,05×.
- Excluir preços a mais de 10× da mediana reduz a dispersão medida.
- "Sem decisão da CONITEC" inclui medicamentos antigos, já fornecidos antes de 2012.
- Todos os arquivos da Fase I continuam idênticos (`data/fase1_arquivos.sha256`).
"""
prop = """# Propostas de investigação, Fase II
1. **Por que estados e municípios não acessam o preço oferecido na CONITEC?** Comparar atas com e sem adesão estadual, ICMS e importação direta. É o achado com maior consequência prática.
2. **Cláusula de preço.** Acompanhar todas as incorporações desde 2022 e medir em quantas o preço oferecido foi contratado, quando e em que volume.
3. **RCEI realizada.** Pedir os modelos dos relatórios por Lei de Acesso à Informação e recalcular sistematicamente ao preço contratado.
4. **Previsto e realizado com pacientes.** Juntar SIA/SUS (APAC) às compras de elexacaftor, etonogestrel, burosumabe e nirsevimabe para separar preço, população e difusão.
5. **Avaliar antes de judicializar.** Testar se a avaliação antecipada de medicamentos muito judicializados reduz gasto, com séries por medicamento e grupo de comparação.
6. **O que derrubou os preços após 2022?** Decompor em genéricos, câmbio, composição e concorrência, ponderando por valor.
7. **Diferença regional.** Repetir o cálculo com ICMS por estado, frete e porte do município.
8. **Compartilhamento de risco.** Solicitar dados agregados do acordo do onasemnogene: pacientes, marcos atingidos e pagamentos retidos.
9. **Qualidade do BPS.** Regras automáticas de alerta no cadastro (unidade, quantidade, teto) e publicação de versões com histórico.
"""
dic = """# Dicionário de dados, Fase II
| Arquivo (fase2/data) | Unidade | Conteúdo |
|---|---|---|
| manifesto_fase2.csv | arquivo baixado | Fonte, URL, SHA-256, bytes, data |
| bps_unificado.parquet | compra declarada | BPS 1997–2026 em esquema único |
| compras_unificado.parquet | item homologado | Preços do Compras.gov.br |
| cmed_precos.parquet | apresentação × lista | PF e PMVG por embalagem e por unidade |
| **aquisicoes.parquet** | compra | Base longitudinal: BPS + Compras.gov.br, sem duplicatas, com CMED |
| aquisicoes_teto.parquet | compra, mesma ordem | Validação do vínculo e classe em relação ao teto |
| vinculo_conitec_pdm.csv | recomendação × princípio | Vínculo CONITEC–CATMAT |
| proposto_x_pago.csv | apresentação | Preço oferecido e preços homologados |
| rcei_recalculada.csv, impacto_x_compra.csv | caso | Reconstruções e comparação de impacto |
| tab_*.csv, res_*.json | – | Resultados |

| Variável (aquisicoes) | Definição |
|---|---|
| fonte | BPS ou COMPRAS |
| catmat, pdm, nome_pdm | Item e princípio ativo no catálogo federal |
| preco, qtd | Preço unitário nominal e quantidade comprada |
| preco_real, fator_ipca | Reais de nov/2026 |
| un_norm, tipo_unid | Unidade padronizada; forma (comprimido) ou recipiente (frasco, ampola) |
| tipo_compra | Administrativa ou judicial; vazio = desconhecida. No COMPRAS vem de busca por texto no objeto |
| tipo_origem, marca_verificada | Marca original e se foi conferida na planilha antiga (2020–2022) |
| registro, apresentacao, n_unid | Registro Anvisa, apresentação e unidades por embalagem na CMED |
| teto_un, teto_tipo, razao_teto | Teto por unidade, PF ou PMVG, e preço ÷ teto |
| valor_suspeito | Preço a mais de 10× da mediana do item em 3 anos (n≥5) ou valor acima de R$ 5 bi |
| uasg | Unidade compradora; 250005 = compra centralizada do Ministério |

Classes de teto: dentro (até 1,05×); acima (1,05–3×); provável preço da embalagem; acima de 3× não explicado; não comparável.
"""
CSS = "body{max-width:880px;margin:2rem auto;padding:0 1rem;font:16px/1.6 system-ui,sans-serif;color:#191919}table{border-collapse:collapse;font-size:.88rem;display:block;overflow-x:auto}td,th{border:1px solid #ddd;padding:.35rem .6rem;text-align:left}img{max-width:100%}h2{margin-top:2.2rem}code{background:#f3f3f3;padding:0 .25em}"
for nome, t in (("01_relatorio_cientifico", cient), ("02_validacao_qualidade", q), ("03_propostas", prop), ("04_dicionario", dic)):
    (F2 / "relatorios" / f"{nome}.md").write_text(t); h = markdown.markdown(t, extensions=["tables", "sane_lists"]); h = re.sub(r'src="\.\./(figuras/[^"]+)"', lambda k: 'src="data:image/png;base64,' + base64.b64encode((F2 / k.group(1)).read_bytes()).decode() + '"', h); (F2 / "relatorios" / f"{nome}.html").write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Atlas II – {nome}</title><style>{CSS}</style>{h}</html>')
