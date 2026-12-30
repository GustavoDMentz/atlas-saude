# Fase IV: metodologia, validação e lacunas

## 1. Matriz de cobertura
| Tribunal | Processos na amostra | Ajuizamento | Sem resultado (24+ meses) | Decisões com texto | Jurisprudência | Avaliação |
|---|---|---|---|---|---|---|
| TRF1 | 383 | só 2022 | 52% | – | sem conexão | parcial |
| TRF2 | 2.257 | 2022–2026 | 15% | – | sem conexão | boa |
| TRF3 | 2.237 | 2022–2026 | 32% | – | aberta, não coletada | boa |
| TRF4 | 1.938 | 2022–2026 | 31% | – | aberta; consulta não funcionou | boa |
| TRF5 | 1.552 | 2023–2026 | 22% | – | sem conexão | boa |
| TRF6 | 2.158 | 2022–2026 | 21% | – | sem conexão | boa |
| TJAC | 380 | 2019–2026 | 8% | 446 | coletada | boa |
| TJAL | 376 | 2023–2026 | 24% | – | CAPTCHA | boa |
| TJAM | 371 | 2019–2026 | 15% | 197 | coletada | boa |
| TJAP | 358 | 2019–2026 | 6% | – | acesso recusado | boa |
| TJBA | 1.949 | 2023–2026 | 32% | 264 | coletada | boa |
| TJCE | 2.333 | 2022–2026 | 13% | – | CAPTCHA | boa |
| TJDFT | 1.140 | 2019–2026 | 6% | 2.488 | coletada | boa |
| TJES | – | – | – | 1.955 | coletada (1º e 2º graus) | só agregada |
| TJGO | 1.766 | 2023–2026 | 10% | – | CAPTCHA | boa |
| TJMA | 1.647 | 2023–2026 | 10% | – | CAPTCHA | boa |
| TJMG | 2.251 | 2022–2026 | 22% | – | CAPTCHA | boa |
| TJMS | 1.499 | 2023–2026 | 26% | 1.511 | coletada | boa |
| TJMT | 1.666 | 2023–2026 | 16% | – | aberta, não coletada | boa |
| TJPA | 1.642 | 2023–2026 | 7% | 689 | coletada | boa |
| TJPB | 1.869 | 2023–2026 | 8% | – | acesso recusado | boa |
| TJPE | 2.351 | 2022–2026 | 16% | – | robots.txt veda | boa |
| TJPI | – | – | – | 877 | coletada | só agregada |
| TJPR | 2.300 | 2022–2026 | 31% | 1.739 | coletada | boa |
| TJRJ | 2.334 | 2022–2026 | 41% | – | CAPTCHA | boa |
| TJRN | 1.733 | 2023–2026 | 8% | – | aberta, não coletada | boa |
| TJRO | 812 | 2023–2026 | 8% | – | bloqueio anti-robô | boa |
| TJRR | 244 | 2019–2026 | 15% | – | não localizada consulta aberta | parcial |
| TJRS | 311 | só 2022 | 17% | 1.340 | coletada | parcial |
| TJSC | 302 | só 2022 | 28% | 629 | coletada | parcial |
| TJSE | – | – | – | – | CAPTCHA e robots.txt | só agregada |
| TJSP | 188 | só 2022 | 16% | – | CAPTCHA | parcial |
| TJTO | 2.249 | 2019–2026 | 20% | – | bloqueio após testes | boa |

STJ: amostra da Fase III, dominada por competência e honorários. STF: portal recusa acesso automático.

## 2. Bases
- **Processos (DataJud):** 42.596 ações de 30 tribunais, 1º grau e juizados, com recursos de mesmo número. Amostra aleatória por tribunal e janela, ponderada. O número do processo foi trocado por um código irreversível sem a chave local.
- **Decisões com texto:** 23.996 documentos de 11 tribunais, 12.135 sobre medicamento contra o SUS. A busca limita a 60 documentos por trimestre em cada tribunal e **não é amostra aleatória**.

## 3. Validação dos códigos do DataJud
Cada código foi conferido na tabela oficial do CNJ, com a hierarquia. Seis foram corrigidos; por exemplo, 12255 é "redistribuição", não reforma. Coerência interna: com tutela concedida, 92% das sentenças são favoráveis; com tutela negada, 30%.

**Código contra texto.** 259 processos aparecem nas duas bases, ligados pelo pseudônimo:

| Comparação | Concordância |
|---|---|
| sentença: código x origem narrada no acórdão | 132/136 |
| recurso: código x texto | 194/212 |

A maioria é de poucos tribunais (TJAC 89, TJPR 74, TJMS 59, TJPA 22, TJSC 11, TJAM 4, TJBA 3, TJRS 1). Tutela e tribunais sem jurisprudência aberta não puderam ser conferidos assim.

## 4. Validação do classificador de textos
Três amostras lidas às cegas por um só leitor, 190 decisões. As duas primeiras revelaram erros e viraram desenvolvimento; a terceira, inédita, mede a versão final.

| Amostra C | Resultado |
|---|---|
| Previsto "concedido" | 14/14 corretos |
| Previsto "negado" | 16/19 corretos |
| Sem classe | 5/6 eram concessões |

Esses erros entram em todos os intervalos por imputação múltipla. A imputação ignora parecer e medicamento, o que tende a **aproximar os grupos** e subestimar associações.

## 5. Os 28% não classificados do TJDFT
Dos 822 acórdãos sem classe na Fase III, as regras novas classificam 525; destes, 86% são concessões, contra 72% nos que já tinham classe. A taxa do TJDFT vai de 65% (Fase III) para 77% (69%–83%). Limites extremos, com todos os sem classe negados ou concedidos: 47% a 75%. A exclusão alterava materialmente a taxa: os casos sem classe não eram uma amostra neutra. Parte da mudança vem também das regras novas e do recorte (só 2019 em diante).

## 6. Errata da Fase III
As séries do DataJud da Fase III excluíam ações na classe "cumprimento de sentença". É para lá que migram as ações ganhas. O efeito, medido aqui:

| Justiça | Com todas as classes | Excluindo cumprimento |
|---|---|---|
| Estadual | 78% (76%–79%; n=15.062) | 75% (73%–77%; n=12.062) |
| Federal | 54% (51%–56%; n=4.316) | 46% (43%–48%; n=3.536) |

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
