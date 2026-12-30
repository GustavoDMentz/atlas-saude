# Método, qualidade dos vínculos e limitações

## 1. Como o medicamento é identificado

A base mestra tem quatro níveis, para que cada análise use o que precisa.

| Nível | Registros | Definição |
|---|---|---|
| Princípio ativo | 7.050 | Fração ativa; associação é diferente do componente isolado |
| Formulação | 8.313 | Ativo, éster, concentração e forma |
| Apresentação | 61.605 | Código GGREM da CMED, com EAN e registro |
| Produto | 33.016 | Registro na Anvisa (9 dígitos) |

O vínculo do catálogo de compras (CATMAT) usa duas evidências independentes: o **texto** do item e o **registro da Anvisa** digitado pelos compradores no Banco de Preços em Saúde. "Confirmado" exige que as duas concordem, tanto no ativo quanto na formulação.

## 2. Resultado dos vínculos nas compras

| Princípio ativo | Itens | Compras | % das compras | % do valor |
|---|---|---|---|---|
| confirmado | 2.534 | 893.962 | 93,8% | 82,3% |
| provável | 1.781 | 39.361 | 4,1% | 15,3% |
| ambíguo | 576 | 15.119 | 1,6% | 1,3% |
| não identificado | 310 | 4.908 | 0,5% | 1,1% |

| Formulação | Itens | Compras | % das compras | % do valor |
|---|---|---|---|---|
| confirmada | 2.387 | 876.021 | 91,9% | 79,3% |
| provável | 1.117 | 24.929 | 2,6% | 12,2% |
| ambígua | 228 | 18.874 | 2,0% | 1,5% |
| sem par na CMED | 885 | 15.164 | 1,6% | 2,8% |
| sem ativo | 520 | 10.684 | 1,1% | 1,2% |
| não identificada | 64 | 7.678 | 0,8% | 3,0% |

![Perdas em cada etapa](../figuras/funil.png)

## 3. Como a base foi revisada

A primeira versão foi conferida em só 200 itens. A segunda passou por uma auditoria do conjunto inteiro:

| Camada | Alcance | O que verifica |
|---|---|---|
| Componentes | Todos os itens comprados | Procura na descrição ativos conhecidos fora do vínculo, e o inverso |
| Concentração e forma | 374 mil compras com registro | Compara o catálogo com o produto registrado |
| Fusões | 316 chaves com mais de um nome; lidas as 144 de ativo único | Produtos diferentes agrupados no mesmo ativo |
| Separações | 333 pares de nomes parecidos; lidos os 229 mais comprados | Grafias não unificadas |
| CONITEC | Todas as 804 recomendações de medicamentos | Leitura das associações e dos casos não triviais |
| Decisões e demais bases | 1.046 nomes | Leitura de todos os não triviais |
| Preço | Todos os pares de códigos com a mesma formulação | Diferença acima de 3 vezes indica fusão indevida |

### Erros sistemáticos encontrados e corrigidos

- **Produtos diferentes agrupados:** anfotericina B e doxorrubicina lipossomais com as comuns. O teste de preço denunciou: R$ 2.337 contra R$ 35.
- **Forma errada em associações:** "associada COM" era lido como comprimido.
- **Ésteres ignorados:** benzatina, procaína e outros só eram lidos em um campo da descrição.
- **Concentração total e por ml** não se reconheciam, como 40 mg e 100 mg/ml de enoxaparina.
- **Falsos acertos na CONITEC:** "solução injetável" virava aminofilina; associações perdiam componentes.
- **Grafias não unificadas,** como captoprila e fluorouracil.

### O que mudou

Compras com formulação confirmada ou provável passaram de 77,5% para 94,5%. O princípio ativo mudou em 84 itens (5.158 compras). Outros 84 itens perderam a formulação, porque o vínculo antigo não se sustentava.

## 4. Quão confiáveis são os vínculos

Depois da auditoria, as regras foram congeladas e 467 itens inéditos foram lidos:

| Estrato | Itens lidos | Erros de ativo | IC 95% |
|---|---|---|---|
| Princípio ativo confirmado | 250 | 0 | 0 a 1,5% |
| Princípio ativo provável | 150 | 2 (1,3%) | 0,4 a 4,7% |

Na formulação, houve 0 erros em 228 confirmadas e 4 em 164 prováveis (2,4%), todos de forma. Houve ainda 1 erro de concentração em item sem par. **Todos foram corrigidos depois da leitura;** as taxas acima são as de antes da correção.

| Concordância entre fontes | Casos | Princípio ativo igual |
|---|---|---|
| Texto do catálogo x registro da compra | 1.977 itens | 98,6% |
| CMED x Anvisa pelo mesmo registro | 53.818 | 95,5% |
| Compra a compra: registro x catálogo | 386.461 | 98,0% |

**A leitura foi feita por IA e não é validação humana.** Quem escreveu as regras também leu os casos. As amostras estão em `data/amostra*`, prontas para outro leitor.

## 5. Quem fica de fora é diferente

![Diferença entre vinculados e não vinculados](../figuras/vies.png)

- **Os 5,5% das compras sem formulação são de itens mais caros** e comprados em menor quantidade (diferença padronizada de -0,80 no preço). Estudos de medicamentos especiais devem relatar essa perda.
- **O registro da Anvisa não é preenchido ao acaso:** é menos comum nos municípios (-0,45) e mais comum desde 2021 (0,32).

A versão anterior deste relatório dizia que incluir os vínculos prováveis eliminava o viés de preço. **Isso não vale mais** e foi corrigido.

## 6. Problemas das fontes

| Problema | Dimensão | Tratamento |
|---|---|---|
| Unidade incompatível com a forma | 3.165 compras | Coluna `alerta` em compras.aquisicoes |
| Preço abaixo de 1% do teto | 880 compras | Coluna `alerta` em compras.aquisicoes |
| Preço acima de 10x o teto: provável preço de embalagem | 561 compras | Coluna `alerta` em compras.aquisicoes |
| Mesma compra no BPS e no Compras.gov | 1.049 compras, R$ 2,32 bilhões | Coluna `repetida`; usar compras.aquisicoes_unicas para somar |
| Registro do BPS igual a uma ata de preços | 861 compras, R$ 2,26 bilhões | Coluna `coincide_com_ata`: o valor pode ser teto, não gasto |
| CMED lista associação como componente isolado | 3,1% das apresentações | Marcadas como ambíguas |
| Mesmo EAN em mais de um GGREM | 8.236 apresentações | Sinalizadas; EAN sozinho não identifica |
| Registro digitado de outro medicamento | 7.667 compras | Coluna `coerencia_registro` |
| Licitação com mais de um resultado por item | 522.123 linhas para 508.937 itens | Usar ordem_resultado = 1 |
| Nome genérico no catálogo (vitaminas, extratos) | 406 itens, 0,9% das compras | Não vinculados |
| Mesma formulação em mais de um código CATMAT | 144 formulações | Preço difere 11% na mediana |

**Errata das fases anteriores:** as somas de compras das Fases II a IX-B contam essas repetidas duas vezes. O efeito é de cerca de 1,3% no total, mas chega a ser grande em medicamentos isolados. Essas fases seguem congeladas; para somas novas, use a Fase X.

Seguem valendo as erratas anteriores: Elevidys na Fase II, sentenças favoráveis na Fase III e contagem de fabricantes na IX-B.

## 7. Limitações

- **DCB:** a lista oficial não foi obtida em formato estruturado; a grafia da CMED serve de aproximação.
- **ATC:** vem dos registros do VigiMed, no quarto nível. Está disponível para 96% das compras, mas alguns ativos têm mais de um código. A classe da CMED segue outro sistema.
- **Impostos:** as compras não informam se o preço inclui ICMS.
- **Concentração:** mg/g e mg/ml são tratados na mesma base, o que serve para vincular, não para calcular dose.
- **Equivalências discutíveis:** simeticona e dimeticona; heparina suína e bovina. Pedem revisão de farmacêutico.
- **Preço CMED é teto legal,** não preço de mercado nem custo.

As decisões metodológicas estão em `DECISOES.md`, em ordem cronológica.
