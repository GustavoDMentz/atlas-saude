# Poder de negociação do Estado: preços, concorrência e projeções

*Projeto Atlas, Fase IX-B. Classes: OBS observado, EST estimado, SIM simulado sob premissas.*

## 1. Dados
- **Compras registradas de 2010 a 2026** (BPS e Compras.gov.br), limpas na IX-A: 912.124 linhas após excluir preço de embalagem e valores a mais de 20 vezes da mediana do item. Faltam 2017 a 2019.
- **Licitações da Lei 14.133**, classe medicamentos: 508.937 itens de 2022 a 2026, novos nesta fase. Trazem valor estimado, resultado e situação.
- **CMED de 2011 a 2026:** datas de entrada de cada grupo por substância.
- **Fases V a IX-A:** QALY, projeções, patentes e preços internacionais, sem alteração.

## 2. Centralização e volume (EST)
|Modelo|Ministério|Judicial|Dobrar o volume|
|---|---|---|---|
|Mesmo item e ano|-21,7%|23,3%|—|
|+ volume|-12,4%|12,6%|-4,5%|
|+ mesmo fabricante|-15,6%|5,7%|-3,6%|
|+ trimestre e região|-11,6%|16,5%|-4,3%|
|Só BPS, com modalidade|-6,6%|13,6%|-4,3%|

- **46% da vantagem do Ministério some ao controlar o volume.** O resto pode ser negociação, imposto, seleção de itens ou condições de entrega; os dados não separam.
- **Estados pagam o mesmo que municípios** depois do volume (1,6%).
- **Dispensa** sai 10,0% mais cara e **inexigibilidade**, 11,2%, no BPS.
- **O prêmio judicial depende da concorrência:** 39,2% com dez ou mais fabricantes e -8,0% com um só. Onde há monopólio, o desconto obrigatório (CAP) pode explicar o sinal negativo.

### Desconto por volume e concorrência
|Fabricantes|Dobrar o volume|Ministério|
|---|---|---|
|1 fabricante|-2,7%|-19,7%|
|2 a 3|-4,1%|-16,3%|
|4 a 9|-4,6%|-3,4%|
|10 ou mais|-4,8%|-1,7%|

Com um só fabricante, comprar mais rende menos, mas comprar pelo Ministério rende mais: 20%. É o padrão esperado quando quem negocia é um comprador grande e único, mas não o prova.

### Pares do mesmo item e ano (OBS)
|Comparação|Pares|Ministério ÷ demais|IC 95%|Ministério mais barato|
|---|---|---|---|---|
|apresentação×ano|1.398|0,88|0,85 a 0,90|73%|
|mesmo fabricante|856|0,92|0,89 a 0,94|71%|
|≥3 compras dos outros|1.215|0,89|0,86 a 0,91|73%|
|1 fabricante|530|0,83|0,81 a 0,86|86%|
|≥5 fabricantes|402|0,96|0,93 a 0,99|58%|

O Ministério gastou R$ 27 bi nesses itens. Aos preços dos demais, teria gasto R$ 61 bi. **Essa diferença é um teto aritmético:** as compras dos demais são pequenas, e ninguém compraria milhões de unidades àquele preço. Secuquinumabe, tofacitinibe e upadacitinibe puxam o número.

![Ministério](../figuras/ministerio.png)

- **Elexacaftor, nusinersena, risdiplam e alfagalsidase:** os demais pagam de 1,7 a 2,2 vezes o preço do Ministério, com mesma unidade e fabricante. Confirma a Fase VIII.
- **Imposto:** com ICMS de 12% só para os demais, a razão mediana vai a 1,00; com 17%, a 1,06. O registro não diz se o preço inclui imposto.

## 3. Licitações (OBS)
|Fabricantes|Itens|Deserto|Fracassado|Desconto mediano sobre o estimado|
|---|---|---|---|---|
|1 fabricante|33.040|18%|24%|9%|
|2 a 3|48.990|17%|22%|15%|
|4 a 9|115.962|11%|18%|25%|
|10 ou mais|208.436|5%|12%|32%|

- **Por modalidade:** pregão fecha 27% abaixo do estimado; dispensa, 1%; inexigibilidade, zero em 99% dos itens.
- **O desconto depende da estimativa** feita pelo próprio órgão. Desconto grande pode ser estimativa alta.
- **Falha repetida:** após falhar, o item falha de novo em 52%; após dar certo, em 17%. Isso pode ser característica do item, não efeito da falha.
- **Fragmentação:** para o mesmo volume anual, dobrar o número de compras se associa a preço 5,1% maior.
- **Concorrência de vendedores não é concorrência de fabricantes:** entre compradores recorrentes, 31% do valor tem vários vendedores do mesmo fabricante.
- **Não há indício de fraude nessa análise**, nem ela foi desenhada para isso.

## 4. Entrada de concorrentes (EST)
![Entrada](../figuras/entrada.png)

- **Antes da entrada, o preço não se movia** (entre -1,9% e 1,3%). Isso favorece ler a queda como efeito, sem provar.
- **Número de concorrentes:** -7% com o primeiro, -30% com o segundo e -67% com três ou mais. São médias de períodos e substâncias diferentes; mais concorrentes também significa mais tempo.
- **Biológicos:** -51% no terceiro ano, com intervalo de -64% a -29% e poucas substâncias.
- **Do registro à primeira venda pública:** mediana de 0,4 ano. O entrante cobra 12% menos que o pioneiro.
- **Em 64 de 199 substâncias a queda foi menor que 5%** entre o segundo e o quinto ano.
- **Volume:** já subia no ano anterior à entrada; não dá para atribuir o aumento à concorrência.
- **Alternativa terapêutica e centralização** não têm data única por medicamento; não estimei evento para elas.

## 5. Poder de mercado
- **Concentração:** ir de mercado disperso a monopólio se associa a preço 9% maior, com volume e número de vendedores controlados.
- **Vendedores:** dobrar o número deles, a 7% menor.
- **Monopólio bilateral:** em 71 apresentações, um só fabricante vende ao menos 80% ao Ministério. São R$ 28 bi desde 2022. Das 32 com série, só 2 não tiveram queda real de preço.

## 6. Compartilhamento de risco
|País|Tecnologia|Tipo|Situação|Cláusulas documentadas|
|---|---|---|---|---|
|Brasil|onasemnogeno (Zolgensma)|por resultado, pagamento parcelado|vigente (assinado em 03/2025)|40% na infusão e 20% aos 24, 36 e 48 meses, condicionados a resultado; preço = PMVG 0% menos 5,26% (R$ 6.203.205,89); AME tipo I, até 6 meses, sem ventilação invasiva acima de 16 h/dia|
|Brasil|onasemnogeno, ampliação a 6-24 meses|por resultado|proposta analisada; SubAG considerou os desfechos inadequados para AME II e III|mesmo cronograma 40/20/20/20|
|Brasil|delandistrogeno (Elevidys)|por resultado, parcelado|recusado com a não incorporação|75% do valor pago no primeiro ano; acompanhamento de 3 anos; CONITEC: não configura compartilhamento efetivo de risco|
|Brasil|vosoritida (Voxzogo)|financeiro, preço-volume|não recomendado pela SubAG|desconto de 30%, subindo a 32%, 34% e 35% com 400, 650 e 900 pacientes por ano|
|Brasil|ravulizumabe (Ultomiris), SHUa|financeiro, teto de volume|proposto na avaliação|frascos sem custo para até 64 pacientes no 1º ano (acima de 402) e 67 no 2º (acima de 421); desconto de 3,8%|
|Brasil|nusinersena (Spinraza), AME II e III|projeto-piloto, acesso com geração de evidência|instituído em 2019; não achei avaliação final publicada|redução de preço obrigatória, critérios de elegibilidade, reavaliação pela CONITEC em até 3 anos|
|Itália|onasemnogeno|pagamento por resultado|vigente desde 2021|verificações aos 12, 24, 36 e 48 meses; desconto obrigatório não divulgado; lista de € 2.155.124,65|
|Inglaterra|nusinersena|acesso gerenciado com coleta de dados|2019 a 2026; depois, recomendação definitiva (TA1162)|critérios de início e parada, coleta de dados, desconto confidencial|
|Estados Unidos|terapias gênicas para anemia falciforme (CMS)|por resultado e por volume|vigente; 34 agências Medicaid|descontos garantidos e reembolso se a terapia falhar; percentuais não divulgados|

Simulação do contrato vigente do Zolgensma (SIM; falhas são cenários):

|Falha|Deixa de pagar|
|---|---|
|falha 2%/ano|4%|
|falha 5%/ano|9%|
|falha 10%/ano|16%|
|falha 20%/ano|29%|

Só por parcelar, sem falha alguma e com desconto de 5% ao ano, o valor presente cai 8%. Na proposta do Elevidys, 75% seria pago no primeiro ano; a CONITEC a considerou inadequada, entre outros motivos por isso.

## 7. Estratégias de compra (SIM)
Base: R$ 11,5 bi por ano registrados fora do Ministério e da Fiocruz, 2023 a 2026.

|Estratégia|R$ mi por ano|% da base|Gasto com referência|Tipo|
|---|---|---|---|---|
|2. Preço do Ministério (aritmética)|678|5,9%|36%|aritmética|
|2b. Preço do Ministério, mesmo fabricante (precedente)|367|3,2%|18%|negociável, há precedente|
|3. Consórcio estadual (volume)|339|3,0%|100%|plausível|
|3b. Compra nacional conjunta (volume)|931|8,1%|100%|plausível|
|4. Centralização + volume (modelo)|2.637|22,9%|100%|hipotética|
|5. Quartil inferior, compras de porte comparável|911|7,9%|84%|aritmética|
|5b. Decil inferior, compras de porte comparável|954|8,3%|61%|aritmética|

- **A troca só ocorre quando o preço de referência é menor.** Trocar sempre reduz a economia: o quartil inferior cai para R$ 518 mi.
- **Menor preço de lista estrangeiro (6):** o Ministério já paga menos em 12 de 21 medicamentos. Igualar os demais casos economizaria R$ 149 mi por ano no Ministério e R$ 422 mi nos outros compradores, 74% em pembrolizumabe e nivolumabe. Lista não é preço líquido.
- **Preço compatível com o QALY (7), hipotético:** nos 19 medicamentos com modelo, chegar a R$ 120 mil/QALY exigiria cortar 72% do gasto de R$ 5,3 bi por ano; a R$ 500 mil, 38%. O Zolgensma entra com economia zero, porque nenhum preço o levaria a esses valores. Nada indica que os fabricantes aceitariam.
- **Teto de despesa:** limitar a expansão ao gasto atual evitaria R$ 22 bi até 2050, mas transfere ao fabricante ou ao paciente o que passar do teto.
- **Capacidade produtiva** e abastecimento não têm dado público por fabricante. Entram só como atraso de 1 a 8 anos na entrada.

### Potencial com concorrência, por situação de patente
|Situação|Gasto por ano, R$ mi|Economia, R$ mi (10% a 50%)|
|---|---|---|
|indefinido|1.510|151 a 755|
|já há concorrente|2.733|273 a 1.367|
|só após o vencimento|3.433|343 a 1.716|
|tecnicamente plausível agora|3.031|303 a 1.515|

|Medicamento|Patente|Gasto por ano, R$ mi|Economia central (31%)|
|---|---|---|---|
|Nusinersena|sem patente localizada|659|204|
|Nivolumabe|sem patente localizada|313|97|
|Pertuzumabe|vencida ou livre|308|96|
|Burosumabe|sem patente localizada|205|64|
|Brentuximabe|sem patente localizada|184|57|
|Galsulfase|sem patente localizada|171|53|
|Secuquinumabe|vencida ou livre|164|51|
|Vedolizumabe|vencida ou livre|155|48|
|Daratumumabe|vencida ou livre|153|47|
|Mepolizumabe|sem patente localizada|124|38|

"Sem patente localizada" não é "sem patente": a busca não cobriu todas as famílias.

## 8. Custo por QALY
- **Fora do Ministério, o custo por QALY é 16% maior** na mediana de 15 medicamentos.
- **Ao preço do Ministério, 0 de 19 ficam abaixo de R$ 120 mil** e 7 abaixo de R$ 500 mil, que é só um cenário. Com queda de 37%, 4 de 22 atingiriam R$ 120 mil.
- **Zolgensma não chega a R$ 120 mil nem de graça:** os outros custos do modelo já passam disso.

|Medicamento|Fidelidade|Demais, R$ mil/QALY|Ministério|Com concorrentes|
|---|---|---|---|---|
|Alfagalsidase|A2|398|258|164|
|Blinatumomabe|A1|247|202|129|
|Brentuximabe vedotina|C|494|600|381|
|Burosumabe|C|2.441|2.104|1.335|
|Durvalumabe|A2|225|212|131|
|Elexacaftor/tezacaftor/ivacaftor|A1|1.315|632|415|
|Inebilizumabe|A2|1.075|998|649|
|Nivolumabe|A1|427|352|223|
|Nusinersena|C|7.560|3.742|2.374|
|Olaparibe|A1|189|182|114|
|Patisirana|C|1.793|1.364|866|
|Pembrolizumabe|C|426|422|267|
|Riociguate|C|879|845|536|
|Risdiplam|C|9.425|4.736|3.005|
|Vosoritida|C|1.428|1.336|848|

A1 e A2 são reconstruções; C é aproximação.

## 9. Expansão sob orçamento constante (SIM)
|Redução|Economia, R$ mi por ano|Tratamentos a mais|Doenças em que cobre a lacuna|
|---|---|---|---|
|5%|246|414|0 de 11|
|10%|492|875|2 de 11|
|renegociação, 5 anos no ritmo observado|921|1.815|6 de 11|
|concorrência (−31%)|1.524|3.538|10 de 11|
|sair do preço descentralizado|1.440|5.974|6 de 11|

- **A lacuna até o percentil 75 é de 1.699 pacientes.** Redução média de 18% pagaria a expansão; para a referência epidemiológica, seriam 32%.
- **Na última linha**, a economia só existe para quem hoje paga o preço descentralizado.
- **Nada garante que o recurso poupado volte para a mesma política.**

## 10. Projeções até 2050 (SIM)
![Projeção](../figuras/projecao.png)

### Judicialização nacional
|Cenário|2030|2035|2040|2050 (5% a 95%)|Valor presente a 5%|
|---|---|---|---|---|---|
|Fase VII, intermediário|32|70|109|193 (154 a 245)|112|
|Preço do Ministério, com precedente|32|69|106|189 (151 a 239)|110|
|Compra conjunta (volume)|31|68|104|185 (148 a 235)|108|
|Centralização + volume (modelo)|29|62|95|169 (134 a 215)|99|
|Renegociação contínua|31|64|95|163 (129 a 211)|97|
|Concorrência adicional|32|68|104|181 (144 a 231)|107|
|Conjunto conservador|32|69|107|189 (151 a 240)|110|
|Conjunto intermediário|31|65|98|172 (136 a 219)|101|
|Conjunto otimista|27|55|79|134 (105 a 174)|81|

### Onze doenças raras
|Cenário|2030|2035|2040|2050|
|---|---|---|---|---|
|Ministério, cobertura atual|20|44|69|118|
|Descentralizado, cobertura atual|31|71|110|188|
|Renegociação|18|36|52|85 (71 a 101)|
|Concorrência|20|42|62|97 (87 a 107)|
|Renegociação + concorrência|18|34|48|71 (58 a 85)|
|Expansão ao p75|21|50|80|140|
|Expansão ao p75, preço descentralizado|33|79|127|223|
|Expansão ao p75 + volume|21|50|79|139|
|Expansão + renegociação + concorrência|19|38|54|83 (68 a 100)|
|Permanência: saída 50% maior|18|37|55|90|
|Permanência: saída 50% menor|22|53|88|166|
|Expansão com teto no gasto atual|20|44|69|118|

- **Os R$ 95 bi da Fase VIII** viram R$ 118 bi sem a concorrência que ela supunha, e R$ 188 bi se tudo fosse comprado ao preço dos demais.
- **O que mais pesa na incerteza da economia:** o tamanho futuro do próprio gasto (correlação 0,76) e o ritmo de renegociação (-0,54).
- **Linhas sem intervalo** são contas determinísticas; não atribuí distribuição a elas.
- **Desconto real de 0%, 3%, 5% e 7%** está em `res_projecoes.json`.
