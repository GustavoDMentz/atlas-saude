# Revisão adversarial do Atlas
29/12/2026. Testes novos para tentar derrubar as conclusões, sem alterar as fases congeladas. Código em `src/`, saída de cada teste em `data/*.txt`. Feita pela mesma IA que produziu o Atlas: **não substitui revisão independente**.

## Veredito
| # | Premissa atacada | Ataque | Resultado | Veredito |
|---|---|---|---|---|
| 1 | As concessões judiciais caíram após set/2024 | Contar por ação ajuizada, não só entre as decididas; 1 ano de prazo; só processos atualizados; sem incompetência; datas falsas | Estadual: favoráveis em 1 ano de 63% para 42% das ações. Federal: 39% para 18%. Improcedências em 1 ano, na Estadual: 6% para 12% | **Sustenta-se, e é maior do que o Atlas dizia** |
| 2 | "78% para 57%" resume a queda | Pesos e denominador | Pedidos decididos em 90 dias também caíram (70% para 56%), o que o texto não mostrava. RS, MG e SP pesam 54%. Na mesma vara, com ajustes e pesos equilibrados entre tribunais, −14 pontos; tribunal mediano, −13 | **Correto, mas incompleto** |
| 3 | A queda foi maior nos não padronizados (−6,3 p.p.) | Retirar cada tribunal, sem pesos, datas falsas, troca de rótulo | De −5,7 a −7,2 retirando um tribunal; 7 datas falsas sem efeito; −6,1 onde o rótulo é estável. Mas os "não padronizados" passaram de 23–29% para 29–34% das ações, e no pior caso bastaria 5% de rótulo trocado para anular o efeito | **Provável, não firme** |
| 4 | Concorrente novo reduz o preço em 43% no 3º ano | Peso igual, itens fechados, sem 2017–2019, período de entrada | Média de −42% a −45% nos recortes novos (−38% a −59% nos do artigo, conforme o tipo de entrada e o filtro). A **mediana entre substâncias é −29%**, e 23% delas não caíram. Um estimador mais simples dá −26% | **Direção firme; "43%" exagera o caso típico** |
| 5 | Referência baixa anda com pregão sem vencedor | Preço de mercado alternativo, sem erro de unidade, mesma licitação e mesma formulação, segunda tentativa | 17 pontos a mais na mesma licitação e formulação. Depois de fracassar, repetir a referência falha 61%; subi-la mais de 50% falha 29% | **Sustenta-se com folga; é o achado mais forte** |
| 6 | O Ministério paga 12% menos | Atas e imposto | Sem atas, cerca de 6% a 7%. Aparece também nos medicamentos isentos de ICMS (−7%; IC 95% −35% a −1%), então o imposto não explica tudo | **Existe, mas perto da metade do divulgado** |
| 7 | Preços caíram 30% em termos reais, 2022–2026 | Mesmo item; mesmo comprador e item | −21% e −27%. Concentrada em 2024–2026; parte é só preço nominal parado diante da inflação | **Direção firme; tamanho menor** |
| 8 | A CONITEC passou a seguir o custo por QALY **após o limiar de nov/2022** | Mover a data de corte | Cortes entre 2020 e 2023 funcionam igual; tendência gradual explica tão bem quanto (p = 0,002) | **A mudança existe; ligá-la ao limiar não se sustenta** |
| 9 | Mediana de R$ 180 mil por QALY | Outros recortes e reamostragem | R$ 193 a 199 mil sem as exclusões da Fase VI; IC 95% R$ 136 a 273 mil. As 83 razões não conferidas têm mediana de R$ 107 mil; as com conta conferida, R$ 199 mil ou mais | **Ordem de grandeza correta; faltava a incerteza** |
| 10 | Judicialização custará R$ 193 bi até 2050 (intermediário) | Comparar as entradas supostas com as observadas | O cenário supõe entradas de 75% a 105% do nível de reposição. As concessões em 90 dias caíram à metade (33,9 mil para 17,2 mil em 12 meses); em 1 ano, para cerca de 55% | **Não se sustenta como cenário central.** O conservador, R$ 114 (89 a 144) bi, combina melhor com os dados de hoje |
| 11 | As decisões seguem o NatJus em 73% dos casos | Descontar o acaso | O acaso já daria 51%; kappa de 0,45, concordância moderada. Só vale para casos com parecer citado na ementa, em um tribunal | **Correto, mas soa mais forte do que é** |
| 12 | 94% das compras com princípio ativo confirmado por duas evidências | Conferir compra a compra | A confirmação é do **item de catálogo**. Só 40% das compras têm registro próprio coerente. Onde há registro, 2% divergem | **Vínculo bom; descrição enganosa** |
| 13 | Dá para ranquear remédios pelo valor somado | Extremos, concentração e repetição | 1% dos registros soma 81% do valor. Lançamentos improváveis entram na soma, como R$ 1,19 bi de gosserrelina em uma compra da Bahia. Restam 359 registros idênticos na mesma fonte (R$ 0,33 bi) | **Só com filtro de extremos, e com cautela** |
| 14 | A diferença de gasto entre estados vem da propensão a ajuizar (62%) | Ler o próprio intervalo | 14 estados, IC 95% de 21% a 131%; o custo por ação vai de −90% a 79% | **Não identificável com esses dados** (o próprio relatório já alerta em parte) |

## Limites que nenhum teste resolve
- **Causa do item 1:** tudo o que ocorreu em setembro de 2024 coincide com o STF. Não há país ou tribunal de comparação.
- **Entrega ao paciente** e **remédio de cada processo** não existem nos dados públicos usados.
- **Cobertura municipal:** só 140 a 450 compradores municipais por ano desde 2020, ante 5.570 municípios.
- **Gasto judicial nacional (R$ 7,5 bi em 2024):** dez estados quase não registram, SP e RJ entre eles. Para eles, o valor é suposto.

## GitHub e HD
- Os arquivos comuns são idênticos. Só faltam no GitHub os excluídos por tamanho ou privacidade.
- O exemplo de consulta do README somava lançamentos extremos e punha o trastuzumabe em primeiro. Com o filtro, o primeiro é o dolutegravir. Corrigido.

## O que continua errado nas fases congeladas
Os itens 2, 4, 6, 7, 8, 10, 12 e 13 valem para os relatórios antigos, que não foram reescritos. As 359 repetições ainda estão na Fase X.

## Para refazer
Os scripts leem os Parquet e parte do código dos rascunhos de artigo, que ficam fora do GitHub. Num clone, valem como registro do método; as saídas estão em `data/`.
