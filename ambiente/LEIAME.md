# Atlas, remédios na água
O que já foi medido de medicamentos em águas brasileiras e uma estimativa própria para três antipsicóticos. Levantamento de curiosidade, feito em 29/12/2026: **a busca não foi sistemática**.

![Máximos por remédio](figuras/maximos_brasil.png)

## O que os dados mostram
- **44 substâncias** em manancial e água tratada (41 fármacos e hormônios e 3 insumos industriais), transcritas de uma revisão de 2021. São **máximos registrados, não valores típicos**, vindos de poucos estudos.
- **15 dependem de um só estudo brasileiro**, entre elas ácido acetilsalicílico (12 dados no manancial e 6 na água tratada), prednisona e betametasona.
- **Em 10, o máximo da água tratada supera o do manancial.** Pode ser local ou data diferente, ou erro de medição; não indica que o tratamento acrescente remédio.
- **Estimativa no esgoto bruto** (só compras do Ministério em 2025): quetiapina 15 ng/L (7 a 53), clozapina 12 (6 a 42), olanzapina 4 (2 a 7). É conta, não medição, e provavelmente subestima.

## Tabelas (`data/`)
| Arquivo | Conteúdo |
|---|---|
| `concentracoes_brasil.csv` | Tabela 1 da revisão, uma linha por substância e tipo de água, com a faixa original |
| `resumo_por_substancia.csv` | Manancial e água tratada lado a lado, com alertas |
| `outros_estudos.csv` | Amazônia, Campinas, Curitiba, Sinos, Santa Maria, Verona e La Paz; `como_li` diz se vi texto, resumo ou só trecho |
| `massa_comprada.csv` | Unidades e quilos de quetiapina, clozapina e olanzapina comprados pelo Ministério, 2021 a 2025 |
| `esgoto_estimado.csv` | Concentração esperada e premissas |
| `manifesto.csv` | URL, data e SHA-256 dos originais |

`situacao`: *detectado*; *não detectado* (só há limite de detecção); *sem dado*; *ilegível na fonte* (naproxeno na água tratada, impresso como "372.632.00"; não corrigi).

## Premissas da estimativa
- 213 milhões de habitantes, 144 L de esgoto por pessoa ao dia (80% do consumo médio de água), todo o comprado distribuído pelo país.
- Eliminado sem alteração: quetiapina menos de 1% (usei 1%) e olanzapina 7%, das bulas americanas; clozapina "traços", suposto 2%.
- Faixa: 5% a 95% de uma simulação com 70% a 100% de uso, 100 a 200 L por pessoa e frações extremas supostas por mim. Metabólitos, farmácias, estados, municípios e descarte ficam fora.

## Limites
- Os valores da Amazônia vêm de trecho de busca: o site do artigo bloqueou o acesso automático.
- Não encontrei estudo que cruze concentração com cobertura de esgoto por município.

## Refazer
`src/01_revisao.py`, `src/02_esgoto.py` (requer `fase10/atlas.duckdb`), `src/03_figura.py`; testes em `testes/`.

## Fonte principal
*Occurrence of Pharmaceuticals and Endocrine Disrupting Compounds in Brazilian Water and the Risks They May Represent to Human Health*, IJERPH, 2021, [doi 10.3390/ijerph182211765](https://doi.org/10.3390/ijerph182211765), CC BY 4.0. Tabela traduzida e reorganizada.
