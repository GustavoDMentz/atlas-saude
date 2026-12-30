# Projeto Atlas

**Quanto custam os remédios no Brasil, quem paga, quem decide e o que a Justiça manda comprar.**

O SUS precisa escolher quais remédios oferecer e por quanto comprá-los. Quem recebe um "não" pode ir à Justiça. Este projeto junta dados públicos dos dois lados, compras e decisões, para responder: quanto se paga, por que o preço varia, quem consegue o tratamento e quanto isso custa?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g01_mapa_acoes.png">
  <img src="leiame/g01_mapa_acoes.png" alt="Mapa do Brasil com ações novas por medicamento a cada 100 mil habitantes ao ano. Rio Grande do Sul tem 196, Mato Grosso do Sul 124, Santa Catarina 94, Minas Gerais 65. São Paulo tem 27, Bahia 12 e Amazonas 2. A média do país é 39.">
</picture>

*Ações novas pedindo remédio, média anual de 2023 a 2025. Onde se mora muda muito a chance de o caso chegar à Justiça: [veja por quê](#4-onde-se-processa-mais).*

| Quero… | Vá para |
|:---|:---|
| Entender em 5 minutos | [As respostas curtas](#as-respostas-curtas), logo abaixo |
| Saber o que resiste e o que não resiste | [Revisão adversarial](revisao/README.md): 14 premissas do próprio Atlas atacadas com testes |
| Ler um texto completo | [Relatórios por fase](#relatórios-por-fase) e [levantamentos](#levantamentos) |
| Usar os dados | [Guia da base integrada](fase10/README.md) e [como usar](#como-usar-os-dados) |
| Citar um número | [Erratas](#erratas-leia-antes-de-citar) primeiro |

> **Antes de citar.** Este é um projeto pessoal, movido por curiosidade. Os textos são rascunhos, sem revisão por pares nem conferência independente. Quase todos os achados são associações, não provas de causa, e nada aqui mostra irregularidade de comprador, empresa, juiz ou tribunal.

**Nesta página:** [Respostas curtas](#as-respostas-curtas) · [Caminho do remédio](#1-o-caminho-de-um-remédio-no-sus) · [CONITEC](#2-como-a-conitec-decide) · [Preços](#3-o-que-faz-o-preço-subir-ou-cair) · [Judicialização](#4-onde-se-processa-mais) · [Chance de ganhar](#5-qual-a-chance-de-conseguir) · [Gasto](#6-quanto-a-justiça-custa-ao-sus) · [Doenças raras](#7-quem-fica-sem-tratamento) · [Curiosidades](#8-curiosidades-do-caminho) · [Sem resposta](#o-que-o-atlas-não-responde) · [Glossário](#glossário)

## O acervo em números

| 953 mil | 522 mil | 188 mil | 12 mil | 1.308 | 324 | 27 |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| registros de compra de medicamentos, 2010 a 2026 | registros de licitação, 2022 a 2026 | processos judiciais, amostra de 33 tribunais | decisões analisadas pelo texto, 11 tribunais | recomendações da CONITEC desde 2012 | avaliações de custo-efetividade | NatJus comparados |

## As respostas curtas

| Pergunta | Resposta | Firmeza |
|:---|:---|:---|
| Concorrência baixa o preço? | **Sim.** No terceiro ano, a queda média é de 43%; no remédio típico, de 29% | Alta na direção, média no tamanho |
| Por que tantos pregões ficam sem vencedor? | **Referência baixa pesa muito.** Abaixo do preço recente, 37% dos itens fracassam; acima, 13% | Alta, para comprimidos e cápsulas |
| Os remédios ficaram mais caros? | **Em geral, não.** Em dez anos, a apresentação típica caiu 17%, descontada a inflação. Alguns dispararam | Boa para os itens comparados; os compradores mudaram |
| Comprar em grande quantidade barateia? | **Pouco.** Dobrar o volume se associa a 4,5% de redução | Associação |
| O Ministério paga menos que os outros? | **Sim,** cerca de 6% a 7%, sem contar atas de preço | Associação; o imposto não explica tudo |
| Ficou mais difícil conseguir remédio na Justiça? | **Sim.** Nas ações estaduais, decisão favorável em um ano foi de 63% para 42% | Alta na queda; a causa não está provada |
| A queda foi maior em remédios fora da lista do SUS? | **Provavelmente,** 6 pontos a mais | Média: depende do rótulo do processo |
| A Justiça segue a CONITEC? | **Não parece.** Concede 63% dos pedidos de remédios que ela só recusou, igual aos nunca avaliados | Associação, em 11 tribunais |
| A CONITEC olha para o custo por QALY? | **Cada vez mais,** de forma gradual | A mudança é firme; ligá-la à regra de 2022 não é |
| Quanto custa a judicialização? | **Perto de R$ 7,5 bilhões em 2024,** só em remédios | Estimativa: dez Estados quase não registram |
| E até 2050? | **Ninguém sabe.** Os cenários vão de R$ 114 a 331 bilhões | Simulação |

## 1. O caminho de um remédio no SUS

```mermaid
flowchart LR
    A["Anvisa<br/>autoriza a venda"] --> B["CMED<br/>fixa o preço máximo"]
    B --> C{"CONITEC<br/>vale a pena<br/>para o SUS?"}
    C -->|"sim"| D["Ministério, Estados<br/>e municípios compram"]
    C -->|"não, ou ainda<br/>não avaliou"| E["Paciente pode<br/>ir à Justiça"]
    E --> F{"Juiz, com ou sem<br/>nota do NatJus"}
    F -->|"concede"| G["Compra por<br/>ordem judicial"]
    D --> H["Paciente"]
    G --> H
```

Cada etapa deixa um rastro público, e o Atlas junta esses rastros. O último passo, a entrega ao paciente, **não aparece em nenhuma base**: tudo aqui para na compra ou na decisão.

## 2. Como a CONITEC decide

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g10_conitec.png">
  <img src="leiame/g10_conitec.png" alt="Decisões favoráveis da CONITEC: 74% quando o pedido vem de dentro do governo e 44% quando vem de fora. Depois da consulta pública, 28% das recomendações iniciais contrárias terminam favoráveis e 2% das favoráveis terminam contrárias.">
</picture>

- **Um "não" inicial é reversível; um "sim" quase nunca cai.** De 2024 a 2026, a virada para o "sim" chegou a 42% dos casos. Os dados não mostram o motivo.
- **O Ministério quase sempre segue a CONITEC:** divergiu em 2 de 1.308 linhas.
- **Prazo:** 38% dos processos passaram de 270 dias; em 2026, 67%.
- **Quem pede não é comparável.** Demandas internas já passam por uma triagem no governo antes do protocolo.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g12_qaly.png">
  <img src="leiame/g12_qaly.png" alt="Cada ponto é uma avaliação de medicamento, em escala logarítmica de reais por QALY. Os 95 aprovados têm mediana de R$ 111 mil e os 138 recusados, de R$ 351 mil, com muita sobreposição entre os grupos.">
</picture>

**QALY** é um ano de vida com saúde plena. Os recusados custam mais por QALY, mas os dois grupos se misturam: não há um corte automático. A mediana geral fica perto de R$ 180 mil a R$ 200 mil, com incerteza de R$ 136 mil a R$ 273 mil.

<details>
<summary><b>O caso extremo: o risdiplam e os R$ 76 milhões por QALY</b></summary>

Para a atrofia muscular espinhal tipo II, o relatório da CONITEC calcula R$ 75,9 milhões por QALY (cerca de R$ 93 milhões hoje). O modelo dá 9,63 QALYs a quem não recebe o remédio e 9,81 a quem recebe, quase nenhuma diferença, e a própria CONITEC apontou incoerências nele. Para o tipo I, o mesmo remédio sai por R$ 5,1 milhões. **O número diz mais sobre um modelo frágil do que sobre um remédio que "não funciona".** O SUS o incorporou para os dois tipos.

</details>

## 3. O que faz o preço subir ou cair

A lei fixa um teto, mas quem manda no preço é a concorrência:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g06_teto.png">
  <img src="leiame/g06_teto.png" alt="Preço pago como parte do limite legal, por número de fabricantes: 99% com um, 89% com dois, 75% com três, 58% com quatro ou cinco, 43% com seis a dez e 21% com mais de dez.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g04_concorrente.png">
  <img src="leiame/g04_concorrente.png" alt="Diferença frente ao preço esperado, por ano. Após a entrada de um concorrente, o preço cai 24% no primeiro ano, 43% no terceiro e 48% no quinto. Quando o produto só troca de dono, a diferença fica perto de zero.">
</picture>

- **O teste mais convincente é a linha laranja.** Quando o mesmo produto só muda de empresa, sem concorrente novo, o preço não muda.
- **A média engana um pouco.** Alguns remédios despencam e puxam os 43%. No remédio do meio da lista a queda é de 29%, e em 23% deles não houve queda.
- **Patente não explica tudo.** De 26 medicamentos prioritários, 23 não têm concorrente no Brasil, e em 12 deles não localizei patente em vigor. Não localizar não é o mesmo que não existir.

### Quando ninguém quer vender

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g05_pregoes.png">
  <img src="leiame/g05_pregoes.png" alt="À esquerda, itens sem vencedor conforme o preço de referência: 42%, 44% e 32% quando fica abaixo do preço recente, caindo de 21% a 8% quando fica acima. À direita, na segunda tentativa, fracassam de novo 61% dos que repetiram a referência e 29% dos que a subiram mais de 50%.">
</picture>

É o achado que melhor resistiu à revisão. Na mesma licitação e para a mesma formulação, a referência baixa acompanha 17 pontos a mais de fracasso. Também ajuda ter quem venda: com uma só empresa registrada, 41% dos itens ficam sem vencedor; com dez ou mais, 18%.

## 4. Onde se processa mais

O mapa do início mostra um país muito desigual. Descontados idade da população e capacidade de diagnóstico, o Rio Grande do Sul ainda ajuíza 2,8 vezes a média. **O que sobra é a propensão a ir à Justiça,** e os dados não dizem de onde ela vem. Em Santa Catarina, mais da metade das ações corre na Justiça Federal, e a leitura muda conforme se conta ou não essa parte.

## 5. Qual a chance de conseguir

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g02_liminares.png">
  <img src="leiame/g02_liminares.png" alt="Liminares por trimestre de início da ação. Entre as decididas, as favoráveis vão de 86% em setembro de 2021 a 74% em meados de 2024 e 53% em 2026. Entre todas as ações, ficam perto de 52% até meados de 2024 e caem para 30%.">
</picture>

Em setembro de 2024, o STF passou a exigir mais para conceder remédios fora da lista do SUS (Temas 6 e 1234). A queda veio logo depois, mas tudo o que mudou naquele mês coincide, então **isso não prova a causa**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g03_tribunais.png">
  <img src="leiame/g03_tribunais.png" alt="Liminares favoráveis em 23 tribunais, antes e depois de setembro de 2024. Rio Grande do Sul cai 34 pontos, Ceará 27, São Paulo 23, Minas e Santa Catarina 22. Goiás, Piauí e Pernambuco quase não mudam. Paraíba e Acre sobem.">
</picture>

- **A primeira decisão pesa muito.** Com liminar concedida, 92% das sentenças são favoráveis; com liminar negada, 30%.
- **A vara pesa tanto quanto o tribunal.** Entre varas do mesmo tribunal, a diferença é igual ou maior que entre tribunais. Podem ser critérios ou casos diferentes: não dá para separar.
- **Justiça Federal:** concede menos. Em um ano, a decisão favorável foi de 39% para 18% das ações.

### O que a CONITEC recusou e a Justiça concede

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g11_recusados.png">
  <img src="leiame/g11_recusados.png" alt="Decisões sobre remédios só recusados pela CONITEC: canabidiol, 55% de 204 concedidas; nintedanibe, 65% de 162; rivaroxabana, 67% de 116; pirfenidona, 82% de 71; ocrelizumabe, 62% de 74; bevacizumabe, 80% de 41; hilano, 55% de 55.">
</picture>

O nintedanibe e a pirfenidona são os casos mais claros: a CONITEC recusou os dois no mesmo dia, para a mesma doença do pulmão. No canabidiol, muitos pedidos citam autismo ou dor, que ela não avaliou.

### Quem orienta o juiz

O **NatJus** é o núcleo que escreve notas técnicas para os juízes. As notas não trazem o nome de quem as escreveu; em troca, o tribunal deveria publicar a composição da equipe.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g15_natjus.png">
  <img src="leiame/g15_natjus.png" alt="Tribunais em que localizei informação pública sobre o NatJus, de 27: equipe por profissão, 16; supervisão, 11; formação, 10; experiência prévia, 9; custo, 6; especialização, 5.">
</picture>

No Distrito Federal, decisão e nota concordam em 73% dos casos em que a nota é citada. Parece muito, mas o acaso já daria 51%.

## 6. Quanto a Justiça custa ao SUS

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g09_federal.png">
  <img src="leiame/g09_federal.png" alt="Gasto federal com judicialização, em bilhões de reais de 2026: 1,6 em 2020, 2,3 em 2021, 2,2 em 2022, 2,6 em 2023 e 3,0 em 2024. Ações atendidas: de 2.521 a 4.887.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g07_contratos.png">
  <img src="leiame/g07_contratos.png" alt="Contratos judiciais do Ministério por remédio, em milhões de reais: vosoritida 895, atalureno 771, volanesorsena 279, onasemnogeno 214, inotersena 157, alfagalsidase 143, delandistrogeno 103, patisirana 91, metreleptina 86 e givosirana 84.">
</picture>

- **Muito concentrado:** dez remédios somam 77% do valor.
- **Quase tudo sem aval da CONITEC:** 82% do valor foi para remédios sem decisão favorável na data. Metade desse grupo nunca tinha sido avaliada.
- **Quem paga:** em 2024, cerca de 55% saiu dos Estados, 36% da União e 8% dos municípios, na estimativa que cobre o país.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g08_gasto_uf.png">
  <img src="leiame/g08_gasto_uf.png" alt="Mapa das sentenças pagas na Saúde pelos Estados em 2025, por habitante: Rio Grande do Sul R$ 104, Santa Catarina R$ 95, Rondônia R$ 50, Goiás R$ 47, Paraná R$ 33, Minas Gerais R$ 11. Dez Estados, entre eles São Paulo, Rio de Janeiro e Bahia, quase não registram.">
</picture>

O mapa mostra tanto o gasto quanto a qualidade da contabilidade. Os cerca de R$ 7,5 bilhões nacionais supõem valores para os Estados em cinza.

<details>
<summary><b>E daqui para a frente? Três cenários até 2050</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g13_projecao.png">
  <img src="leiame/g13_projecao.png" alt="Três cenários de gasto anual até 2050. O de estresse sobe de 9 para 21 bilhões por ano e soma 331; o intermediário fica perto de 8 a 9 e soma 193; o conservador cai para 4 e soma 114.">
</picture>

São contas condicionais, não previsões. O cenário intermediário supõe mais tratamentos novos do que se vê hoje: as liminares concedidas em até 90 dias caíram à metade. Por isso o conservador combina melhor com os dados atuais.

</details>

## 7. Quem fica sem tratamento

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g14_doencas.png">
  <img src="leiame/g14_doencas.png" alt="Pacientes em tratamento pelo SUS como parte do esperado: Pompe 8%, hipofosfatemia ligada ao X 14%, MPS I 19%, AME 27%, amiloidose hereditária 31%, Fabry 37%, HPN 38%, MPS II 59%, fibrose cística 64%, hemofilia A 68%, MPS IVA e VI 73%, Gaucher 73%, esclerose múltipla 100%.">
</picture>

- **Depende de onde se mora.** Ajustado à população, o Distrito Federal tem 6 vezes mais pacientes de doenças raras em tratamento que Roraima.
- **Diminuir a distância tem custo limitado:** levar os Estados atrasados ao nível dos mais bem servidos custaria R$ 1,1 bilhão por ano, em 11 doenças. É simulação.
- **A diferença não mede doentes esquecidos.** Inclui quem se trata por plano, por ação judicial ou não precisa do remédio.

## 8. Curiosidades do caminho

### Os remédios que mais somem das licitações

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g17_somem.png">
  <img src="leiame/g17_somem.png" alt="Itens de pregão sem vencedor: colírio anestésico de tetracaína, 95% de 378; petidina, 87% de 603; fenoterol, 86% de 741; rifampicina, 85% de 153; proximetacaína, 84% de 515; cloranfenicol, 82% de 177; ranitidina, 77% de 159; insulina humana, 64% de 1.474. A média é 26%.">
</picture>

- **Muitos quase não têm mais quem venda.** A petidina e o fenoterol perderam fabricantes ou marcas, e na base consultada todos os registros de proximetacaína estão inativos. Se o edital continua pedindo, fracassa de novo.
- **A insulina humana é o caso mais sério entre os muito usados:** 946 fracassos. A referência mediana subiu de R$ 18 para R$ 50 entre 2023 e 2026, e mais da metade dos itens ainda fica sem vencedor.
- **Pregão vazio não prova falta para o paciente.** O hospital pode comprar por outra via ou trocar de remédio, e o Ministério também compra insulina e rifampicina.

### O que mais encareceu e barateou em dez anos

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g18_dez_anos.png">
  <img src="leiame/g18_dez_anos.png" alt="Preço real mediano em 2015-16 e 2025-26. Subiram: sulfato de magnésio, 568%; salbutamol injetável, 396%; mebendazol, 330%; lidocaína em tubete, 185%; digoxina, 118%. Caíram: insulina glargina, 82%; zolpidem, 90%; pregabalina, 91%; rivaroxabana, 97%.">
</picture>

- **A rivaroxabana foi de R$ 10,85 para R$ 0,29 o comprimido.** Na lista de preços da CMED, passou de 1 empresa em 2015 para 27 em 2026.
- **Entre os que subiram, vários perderam vendedores:** o mebendazol foi de 23 empresas para 1, e a digoxina, de 10 para 3. É associação, não prova de causa.
- **A maioria barateou.** Das 648 apresentações comparadas, 439 não subiram acima da inflação. Só entram remédios já comprados em 2015-16, em Estados, municípios e hospitais.

### E mais

- **O remédio que o Ministério mais comprou em unidades** foi o dolutegravir, para HIV: 764 milhões de comprimidos, contando a produção da Fiocruz. Sem ela, a quetiapina, com 569 milhões.
- **Oncológicos na Justiça:** desde 2010, o rituximabe lidera o valor registrado, com R$ 533 milhões. De 2021 em diante a liderança depende de atas do Paraná, que podem ser só tetos.
- **Saúde mental:** só R$ 128 milhões têm pagamento comprovado por remédio, todos em adesivos de nicotina. Dos antipsicóticos, sabe-se o que foi comprado, não o que foi pago.
- **A mesma caixa, dois preços:** em 2025, o Ministério pagou cerca de R$ 22,6 mil por frasco de risdiplam; Estados, por ordem judicial, R$ 47,6 mil.

<details>
<summary><b>E os remédios que vão parar na água?</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g16_agua.png">
  <img src="leiame/g16_agua.png" alt="Maiores concentrações registradas no Brasil, em nanogramas por litro, no manancial e na água tratada. Ácido acetilsalicílico: 15.688 e 5.287. Paracetamol: 2.147 e 454. Trimetoprima: 1.574 e 4.381. Metformina: 203 e 111.">
</picture>

Como dose, é ínfimo: bebendo 2 litros por dia da água tratada com mais paracetamol, levaria cerca de 1.500 anos para somar um comprimido de 500 mg. As preocupações são hormônios, bactérias resistentes e a vida nos rios. Detalhes em [`ambiente`](ambiente/LEIAME.md).

</details>

## O que o Atlas não responde

- **Se o remédio chegou ao paciente** e o que aconteceu com ele depois.
- **Qual remédio está em cada processo.** A base do CNJ não informa, então não dá para ligar um processo a uma compra. Só as 12 mil decisões com texto trazem o nome.
- **Quanto se paga de verdade em alguns casos.** Descontos sigilosos e acordos de risco não são públicos.
- **Se as decisões ficaram melhores ou piores.** Menos concessões não é, por si, bom nem ruim.
- **O gasto real de dez Estados e da maioria das cidades.** Só 140 a 450 compradores municipais aparecem por ano, de 5.570.

## Como o Atlas foi feito

```mermaid
flowchart LR
    subgraph C["Compras e licitações"]
        A1["BPS e Compras.gov"]
        A2["PNCP"]
        A3["CMED"]
    end
    M["Base mestra<br/>de medicamentos<br/>(Fase X)"]
    subgraph S["Economia da saúde"]
        B1["CONITEC e QALY"]
        B2["Decisões e NatJus"]
        B3["Patentes"]
    end
    C --- M --- S
    M --> V["Revisão adversarial:<br/>14 premissas atacadas"]
    V --> R["Erratas e<br/>respostas desta página"]
```

As duas áreas ficam separadas e só se ligam pelo medicamento. **98,9% das compras têm o princípio ativo identificado.** Na leitura de 250 itens confirmados não achei erro, mas quem leu foi quem escreveu as regras.

A coleta, o código, as análises e os textos foram feitos com o apoio do Claude, IA da Anthropic, em dezembro de 2026.

### Relatórios por fase

| Fase | Pergunta | Comece por |
|:---:|:---|:---|
| I | Como a CONITEC decide? | [relatório](relatorios/01_relatorio_cientifico.md) |
| II | Quanto o SUS paga de fato? | [relatório](fase2/relatorios/01_relatorio_cientifico.md) |
| III | O que a Justiça concede, e o que as patentes protegem? | [judicialização](fase3/relatorios/01_judicializacao.md) · [patentes](fase3/relatorios/02_patentes_concorrencia_projecoes.md) |
| IV | Qual a chance de ganhar uma ação? | [probabilidades](fase4/relatorios/01_probabilidade_e_jurisdicao.md) · [33 tribunais](fase4b/relatorios/01_taxas_33_tribunais.md) |
| V | Quanto a judicialização custa? | [executivo](fase5/relatorios/01_executivo.md) |
| VI | Quanto o Estado paga por QALY? | [executivo](fase6/relatorios/01_executivo.md) |
| VII | De onde vem o dinheiro, e até onde vai? | [executivo](fase7/relatorios/01_executivo.md) |
| VIII | Quantos pacientes existem e quantos são tratados? | [executivo](fase8/relatorios/01_executivo.md) |
| IX-A | Quem vende, e como o preço se forma? | [executivo](fase9a/relatorios/01_executivo.md) |
| IX-B | Quanto o Estado consegue negociar? | [executivo](fase9b/relatorios/01_executivo.md) |
| X | Como juntar tudo sem misturar? | [executivo](fase10/relatorios/01_executivo.md) · [guia de uso](fase10/README.md) |

### Levantamentos

| Texto | Tema | Situação |
|:---|:---|:---:|
| [Matriz dos NatJus](natjus_tribunais/relatorio_natjus.md) | Regras, custos e fontes | levantamento |
| [Remédios na água](ambiente/LEIAME.md) | Medições no Brasil e uma estimativa | levantamento |
| [Revisão adversarial](revisao/README.md) | O que resiste no próprio Atlas | concluída |

## Erratas: leia antes de citar

As fases antigas ficam congeladas: o erro não é apagado, e a correção aparece aqui.

| Fase | O que estava errado ou exagerado | O que usar |
|:---:|:---|:---|
| I | Mudança da CONITEC atribuída ao limiar de novembro de 2022 | É gradual; outras datas explicam igualmente bem |
| II | Elevidys de R$ 3,99 bilhões | Era ata de preços; o contrato foi de R$ 102,7 milhões |
| II | Preços caíram 30% desde 2022 | 21% a 27%, para os mesmos itens |
| II a IX-B | 1.049 compras (R$ 2,32 bilhões) contadas em dobro | `compras.aquisicoes_unicas`, na Fase X |
| III | Sentenças favoráveis subestimadas | Taxas da Fase IV |
| V e VII | Custo por paciente usa a mediana de todas as compras; o Ministério paga cerca de metade em quatro remédios | Fase VIII |
| VII e IX-B | R$ 193 bilhões até 2050 como cenário central | O conservador, de R$ 114 bilhões, combina melhor com a queda das concessões |
| IX-B | Concorrente reduz o preço em 37% no terceiro ano | 43% na média e 29% na mediana: 19% das "entradas" eram troca de empresa |
| IX-B | Ministério paga 12% menos | 6% a 7%, sem atas |
| X | "94% das compras confirmadas por duas evidências" | A confirmação é do item de catálogo; só 40% das compras têm registro próprio coerente. Restam 359 compras idênticas, talvez repetidas |

## Como usar os dados

**Só ler:** os relatórios `.md` abrem aqui mesmo. As versões `.html`, com painéis, precisam ser baixadas. As tabelas estão em `data/`, em CSV, e quase toda fase tem um dicionário.

**Consultar a base integrada** (exige os arquivos Parquet, que ficam fora do GitHub):

```python
import duckdb
c = duckdb.connect("fase10/atlas.duckdb", read_only=True)
c.sql("""
    select a.nome, round(sum(k.valor_real) / 1e6) as milhoes
    from compras.aquisicoes_unicas k
    join mestre.dim_ativo a using (id_ativo)
    where k.tipo_valor not like 'ata%' and not k.coincide_com_ata
      and not k.extremo
    group by 1 order by 2 desc limit 10
""")
```

> **Quatro cuidados ao somar valores**
> 1. Use `compras.aquisicoes_unicas`, que já ignora as repetidas entre os dois sistemas.
> 2. Ata de registro de preços é teto, não gasto.
> 3. Exclua os lançamentos com `extremo`: 1% dos registros soma 81% do valor, e uma só compra improvável muda o ranking.
> 4. Compra registrada não prova pagamento nem entrega.

<details>
<summary><b>Refazer as análises e os gráficos</b></summary>

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r fase10/requirements.txt
.venv/bin/python leiame/src/01_graficos.py        # gráficos desta página, só com o que está no repositório
.venv/bin/python -m pytest -q leiame/testes       # confere os números e links desta página
```

Cada fase explica a ordem dos scripts no seu `LEIAME.md`; na Fase X, no `README.md`. As fases precisam dos arquivos brutos: os manifestos em `data/` trazem o endereço e o hash para baixá-los de novo.

</details>

<details>
<summary><b>O que há em cada pasta</b></summary>

| Pasta | Conteúdo |
|:---|:---|
| `src/`, `data/`, `relatorios/`, `figuras/` | Fase I |
| `fase2/` a `fase10/` | Demais fases, com a mesma estrutura |
| `natjus_tribunais/`, `ambiente/` | Levantamentos |
| `revisao/` | Ataque às premissas, com código e saídas |
| `leiame/` | Gráficos desta página, dados e testes |

</details>

<details>
<summary><b>O que ficou fora do repositório, e por quê</b></summary>

| O quê | Por quê |
|:---|:---|
| Arquivos Parquet, brutos e acervo de documentos | Tamanho. Os manifestos trazem endereço e hash |
| `fase10/atlas.duckdb` | É refeito por `fase10/src/06_duckdb.py`, a partir dos Parquet |
| Roteiros de trabalho e rascunhos de texto | Bastidor, sem resultado novo |
| Tabelas por processo ou decisão, nomes de pessoas e a chave dos pseudônimos | Privacidade |

Para conferir este repositório: `sha256sum -c MANIFESTO.sha256`. Os `fase*/data/*_arquivos.sha256` são do projeto original e incluem arquivos que ficaram fora, por isso acusam ausências ou diferenças aqui.

</details>

## Fontes

| Fonte | O que foi usado |
|:---|:---|
| CONITEC | Recomendações, relatórios técnicos e demandas |
| Banco de Preços em Saúde e Compras.gov.br | Compras de medicamentos |
| Portal Nacional de Contratações Públicas | Licitações e contratos |
| CMED e Anvisa | Preços máximos e registros |
| CNJ (DataJud e painel do e-NatJus) e tribunais | Processos, notas técnicas e decisões |
| Tesouro Nacional, Portal da Transparência e Ministério da Saúde | Gasto com sentenças e pagamentos |
| DATASUS e IBGE | Pacientes em tratamento, especialistas, população e inflação |
| INPI, por meio do Google Patents, e relatórios à SEC | Patentes e finanças da indústria |

Coleta em dezembro de 2026. As fontes corrigem dados depois da coleta; cada fase registra data e hash dos arquivos.

## Glossário

| Palavra | O que quer dizer |
|:---|:---|
| **CONITEC** | Comissão que recomenda se o SUS deve oferecer um remédio |
| **CMED** | Órgão que fixa o preço máximo dos remédios |
| **QALY** | Um ano de vida com saúde plena. Permite comparar tratamentos diferentes |
| **Custo por QALY** | Quanto se gasta a mais para ganhar um desses anos |
| **Judicialização** | Pedir o tratamento na Justiça |
| **Liminar** | Decisão provisória, no começo do processo |
| **NatJus** | Núcleo que escreve notas técnicas para orientar juízes |
| **Preço de referência** | Quanto o comprador estima pagar, antes do pregão |
| **Ata de registro de preços** | Acordo que fixa preço e quantidade máxima. Não obriga a comprar |
| **Mediana** | O valor do meio da lista: metade está acima, metade abaixo |
| **Associação** | Duas coisas andam juntas. Não prova que uma causa a outra |
| **Intervalo de 95%** | Faixa compatível com os dados. Quanto mais larga, menor a certeza |
| **Simulação** | Conta hipotética. Vale só com as suposições descritas |

## Como citar

Se usar algo daqui, cite o **Projeto Atlas** e a fonte original dos dados.

## Licença

Use, copie, mude e publique à vontade, inclusive para fins comerciais, **desde que cite o Projeto Atlas**.

| O que | Licença | O que pede |
|:---|:---|:---|
| Código (`src/`, `testes/` e scripts) | [MIT](LICENSE) | Manter o aviso de autoria |
| Textos e gráficos | [CC BY 4.0](LICENSE-TEXTOS.txt) | Citar o projeto |
| Tabelas (pastas `data/`) | [ODbL 1.0](LICENSE-TABELAS.txt) | Citar o projeto e publicar bases derivadas com a mesma licença |

Os dados e trechos das fontes oficiais seguem as condições de cada uma. As concentrações em `ambiente/` vêm de uma [revisão em CC BY 4.0](https://doi.org/10.3390/ijerph182211765), traduzida e reorganizada.
