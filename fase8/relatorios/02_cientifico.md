# Atlas, Fase VIII: relatório científico
Reais de 2026. **Observado:** registro administrativo. **Estimado:** epidemiologia aplicada à população. **Suposto:** premissa declarada.

## Perguntas obrigatórias
| Pergunta | Resposta | Natureza |
|---|---|---|
| Quanto da diferença de gasto judicial vem da idade da população? | Quase nada: 2% (-2% a 10%) da variação entre 14 estados | Estimado |
| Quanto vem da capacidade de diagnóstico? | 2% (-11% a 13%) do gasto. Já nas doenças raras tratadas, especialistas e hemofilia respondem por 27 dos 87 pontos explicados | Associação |
| E do acesso administrativo e judicial? | Propensão a ajuizar: 62% (21% a 131%) do gasto; 68% se incluídas as ações federais. Concessão: 9% (-5% a 53%) | Associação; propensão é o que sobra das ações |
| Onde a diferença entre esperado e registrado é maior? | Pompe (8%), Hipofosfatemia ligada ao X (14%), MPS I (19%), AME 5q (27%) do esperado em tratamento | Estimado, faixa ampla |
| Quanto custaria ampliar o acesso? | R$ 0,41 bi por ano se os estados abaixo chegassem à mediana; R$ 1,1 bi no percentil 75; R$ 1,4 bi no 90 | Simulação |
| O que muda até 2050? | De R$ 95 (89 a 100) bi para R$ 112 (105 a 118) bi no percentil 75 | Projeção condicional |
| Quanto fica sem explicação? | 30% da diferença nas ações por habitante; 66% ao prever estados deixados de fora | Estimado |

## 1. Esperado e registrado
Pacientes com medicamento do componente especializado em agosto ou setembro de 2026, contados por identificador criptografado:

| Doença | Registrados | Esperado (faixa) | Registrado ÷ esperado | Parâmetro |
|---|---|---|---|---|
| AME 5q | 879 | 3.213 (2.142 a 4.284) | 27% | literatura, não relida: prevalência; ao nascer 1/13.908 em SP (R, 194.714 triados) |
| Duchenne | sem código próprio | 5.582 (4.158 a 7.276) | – | lido: 5,37 por 100 mil homens (CONITEC); faixa suposta |
| Fibrose cística | 4.538 | 7.069 (5.998 a 10.711) | 64% | lido: 5.930 no registro nacional em 2023 é o central; alto supõe sub-registro |
| Acondroplasia | sem código próprio | 7.069 (5.355 a 8.568) | – | lido: 1 em 25 a 30 mil nascidos (CONITEC); sobrevida quase normal |
| HPN | 652 | 1.714 (900 a 3.427) | 38% | lido: 1 em 237 mil no SUS (CONITEC 1.134); alto de registro britânico (L) |
| SHUa | sem código próprio | 878 (578 a 1.178) | – | lido: CONITEC |
| Fabry | 337 | 921 (450 a 1.821) | 37% | lido: 0,21 a 0,85 por 100 mil; 853 diagnosticados em 2017 |
| Gaucher | 785 | 1.071 (750 a 2.142) | 73% | literatura, não relida: literatura |
| Pompe | 88 | 1.071 (536 a 2.142) | 8% | literatura, não relida: literatura; nascimento cerca de 1/40 mil |
| MPS I | 107 | 575 (363 a 665) | 19% | lido: 0,95 por 100 mil nascidos (CONITEC) |
| MPS II | 171 | 290 (181 a 484) | 59% | literatura, não relida: literatura brasileira |
| MPS IVA e VI | 354 | 484 (302 a 665) | 73% | literatura, não relida: literatura; 153 MPS IVA diagnosticados até 2015 (R) |
| Amiloidose hereditária | 992 | 3.213 (1.928 a 5.141) | 31% | lido: 1/100 mil (ABPAR) a 2,33/100 mil (CONITEC) |
| Hiperoxalúria primária | sem código próprio | 428 (214 a 643) | – | literatura, não relida: literatura |
| Neuromielite óptica | sem código próprio | 3.290 (627 a 7.050) | – | lido: 0,39 a 4,52 por 100 mil (CONITEC) |
| Hipofosfatemia ligada ao X | 148 | 1.071 (428 a 1.928) | 14% | lido: 5 por milhão (CONITEC) |
| Esclerose múltipla | 25.632 | 25.705 (18.636 a 40.272) | 100% | literatura, não relida: 8,7 a 18,8 por 100 mil; muito maior no Sul |
| Hemofilia A | 12.151 | 17.774 (13.513 a 21.828) | 68% | literatura, não relida: 17,1 por 100 mil homens |

![Esperado e registrado](../figuras/f8_01_esperado_registrado.png)

**A diferença não é o número de não diagnosticados.** Ela mistura quem não tem diagnóstico, não é elegível, trata-se por plano ou ação judicial, recebe por outro canal ou não retirou o remédio naquele mês. Exemplos: o Paraná quase não registra AME nem fibrose cística nesse sistema, e a nusinersena foi comprada para cinco vezes mais pacientes do que os registrados (seção 6). Hemofilia usa o cadastro nacional. Duchenne, SHUa, neuromielite e acondroplasia não têm tratamento de alto custo registrado aqui.

**Classificação das diferenças:** AME, sub-registro mensal e canal; fibrose cística, canal e critérios (o registro nacional tinha 5.930 pessoas em 2023); HPN, Fabry e Pompe, possível subdiagnóstico e inelegibilidade; MPS, efeito fundador plausível no Nordeste (Pernambuco, Paraíba e Rio Grande do Norte acima do esperado); amiloidose, distribuição ligada à ascendência portuguesa.

## 2. Capacidade de diagnóstico
| Região | Doenças raras tratadas (Brasil = 1) | Hemofilia A por 100 mil homens | Geneticistas no SUS por milhão | Neurologistas no SUS por 100 mil | Distância média ao centro, km |
|---|---|---|---|---|---|
| Centro-Oeste | 0,86 | 11,6 | 2,01 | 3,9 | 212 |
| Nordeste | 0,80 | 11,7 | 1,05 | 3,4 | 168 |
| Norte | 0,39 | 10,9 | 0,53 | 2,4 | 805 |
| Sudeste | 1,17 | 11,5 | 1,77 | 5,1 | 64 |
| Sul | 1,33 | 12,7 | 2,25 | 4,9 | 102 |

- **Centros:** 50 serviços habilitados em doenças raras, em 17 estados; 7% da população mora a mais de 500 km de um. Distância em linha reta, não tempo de viagem.
- **Hemofilia como termômetro:** a doença é genética e tem frequência quase uniforme, então a taxa registrada indica capacidade de encontrar casos. Vai de 7,3 (TO) a 21,7 (DF). O Distrito Federal é inflado por quem vem de fora.
- **Municípios:** a cada duplicação da distância, a taxa de tratamento muda -7% dentro do mesmo estado (IC 95%: -14% a 1%).
- O cadastro mostra vínculo profissional, não consulta realizada. Laboratórios moleculares não foram contados.

## 3. Por que os estados gastam diferente
**Identidade:** gasto por habitante = idade × diagnóstico × propensão a ajuizar × concessão × gasto por ação favorável.

| Estado | Gasto relativo | Idade | Diagnóstico | Propensão | Concessão | Gasto por ação |
|---|---|---|---|---|---|---|
| RS | 2,35 | 1,10 | 1,16 | 3,26 | 1,07 | 0,53 |
| SC | 2,02 | 1,00 | 0,87 | 1,17 | 0,92 | 2,16 |
| RO | 1,09 | 0,92 | 0,69 | 0,57 | 0,87 | 3,44 |
| GO | 1,04 | 0,96 | 0,83 | 0,43 | 1,03 | 2,94 |
| AP | 0,92 | 0,79 | 0,85 | 0,30 | 0,85 | 5,41 |
| ES | 0,84 | 1,02 | 1,47 | 0,36 | 0,89 | 1,75 |
| PB | 0,76 | 0,99 | 1,19 | 0,94 | 0,87 | 0,79 |
| PR | 0,74 | 1,02 | 1,18 | 0,16 | 0,85 | 4,41 |
| RN | 0,73 | 0,99 | 1,02 | 0,83 | 0,84 | 1,04 |
| DF | 0,55 | 0,95 | 1,86 | 0,07 | 0,87 | 4,84 |
| TO | 0,53 | 0,91 | 0,62 | 0,84 | 0,71 | 1,60 |
| AC | 0,43 | 0,81 | 0,73 | 0,33 | 0,20 | 11,10 |
| PI | 0,15 | 0,97 | 1,04 | 0,23 | 1,05 | 0,62 |
| BA | 0,13 | 0,99 | 0,86 | 0,34 | 0,90 | 0,50 |

![RS e SC](../figuras/f8_02_rs_sc.png)

**Parcela da variação entre estados (intervalo de 90%):** propensão 62% (21% a 131%); gasto por ação 25% (-90% a 79%); concessão 9% (-5% a 53%); diagnóstico 2% (-11% a 13%); idade 2% (-2% a 10%). São só 14 estados: ficaram de fora os que quase não registram sentenças e quatro com quebra contábil em 2025. "Propensão" é o que resta das ações depois de idade e diagnóstico; inclui cultura jurídica, oferta administrativa e registro.

**Com as ações federais incluídas** (no Sul, o estado muitas vezes também é réu nelas):

| Estado | Propensão | Gasto por ação |
|---|---|---|
| RS | 2,84 | 0,61 |
| SC | 2,00 | 1,26 |
| PR | 0,36 | 1,99 |
| TO | 1,47 | 0,91 |
| PB | 0,83 | 0,90 |
| ES | 0,33 | 1,91 |
| GO | 0,33 | 3,92 |

A verdade está entre as duas versões, porque não se sabe quanto o estado paga nas ações federais.

![Ações](../figuras/f8_04_acoes.png)

**Regressões com os 27 estados (parcelas de Shapley do R²):**

| Resultado | n | R² | R² do acaso (p95) | R² fora da amostra | Idade | Renda e educação | Diagnóstico | Advogados | Plano |
|---|---|---|---|---|---|---|---|---|---|
| ações por 100 mil hab. | 27 | 0,70 | 0,48 | 0,34 | 0,17 | 0,22 | 0,17 | 0,08 | 0,05 |
| ações na Justiça Estadual por 100 mil | 27 | 0,63 | 0,48 | 0,29 | 0,23 | 0,15 | 0,19 | 0,03 | 0,04 |
| gasto judicial por hab. (estados que registram) | 14 | 0,45 | 0,83 | -7,21 | 0,02 | 0,16 | 0,17 | 0,06 | 0,04 |
| doenças raras tratadas | 27 | 0,87 | 0,49 | 0,74 | 0,18 | 0,17 | 0,27 | 0,08 | 0,16 |
| concessão (sentença, antes) | 27 | 0,27 | 0,51 | -0,30 | 0,08 | 0,04 | 0,07 | 0,04 | 0,04 |
| concessão (sentença, depois) | 27 | 0,14 | 0,50 | -0,85 | 0,03 | 0,02 | 0,07 | 0,01 | 0,01 |

- R² fora da amostra negativo significa que o modelo prevê pior que a média: **gasto e concessão não são explicados por esses indicadores.**
- O modelo prevê 78 ações por 100 mil no Rio Grande do Sul; há 196. Em Santa Catarina, 39 contra 94.
- As variáveis andam juntas (inflação de variância de até 20), então a divisão entre blocos é incerta.
- Há agrupamento espacial nas ações (Moran 0,06, p = 0,02), que some nos resíduos (p = 0,84).

## 4. Dez hipóteses para RS e SC
| Hipótese | RS | SC |
|---|---|---|
| 1. População mais velha | Fraca: fator 1,10 | Rejeitada: 1,00 |
| 2. Mais diagnóstico | Fraca: 1,16 | Rejeitada: 0,87 |
| 3. Mais advogados | Compatível: 909 por 100 mil, contra 708 no país | Fraca: 669 |
| 4. Maior propensão a ajuizar | **Principal: 3,3 vezes** | **Principal com as ações federais: 2,0 vezes**; só com as estaduais, 1,2 |
| 5. Maior concessão | Pequena: 1,07; caiu muito depois de 2024 | Rejeitada: 0,92 |
| 6 e 7. Tratamento mais caro ou mais longo | Rejeitada: 0,53 | Entre 1,3 e 2,2 vezes, conforme a conta (custo e duração não se separam) |
| 8. Contabilidade | Possível | Possível: lança na subfunção hospitalar |
| 9. Menor oferta administrativa | Sem apoio: doenças raras tratadas em 1,28 da média | Sem apoio: 1,41 |
| 10. Doença mais frequente | Só esclerose múltipla e fibrose cística; efeito pequeno | Idem |

## 5. Permanência em tratamento, medida
Pacientes de setembro de 2025 procurados em agosto e setembro de 2026, em 25 estados:

| Doença ou medicamento | Pacientes em 2025 | Saíram em 12 meses (IC 95%) | Entradas em 12 meses | Variação do total |
|---|---|---|---|---|
| AME 5q | 447 | 15% (12% a 19%) | 241 | 15% |
| Fibrose cística | 2.662 | 7% (7% a 8%) | 565 | -4% |
| HPN | 405 | 10% (7% a 13%) | 116 | 16% |
| Fabry | 42 | 7% (2% a 19%) | 175 | 360% |
| Gaucher | 542 | 9% (7% a 12%) | 93 | 1% |
| Pompe | 47 | 6% (2% a 17%) | 27 | 38% |
| MPS I | 65 | 12% (6% a 22%) | 20 | 9% |
| MPS II | 107 | 9% (5% a 16%) | 24 | 7% |
| MPS IVA e VI | 257 | 5% (3% a 8%) | 60 | 9% |
| Amiloidose hereditária | 633 | 23% (20% a 27%) | 224 | 1% |
| Esclerose múltipla | 14.387 | 14% (13% a 15%) | 3.355 | 1% |
| Hipertensão pulmonar | 2.777 | 14% (13% a 15%) | 980 | 14% |
| Artrite reumatoide | 127.789 | 14% (14% a 14%) | 41.143 | 4% |
| Asma | 157.983 | 22% (22% a 22%) | 73.048 | 14% |
| Dermatite atópica | 1.118 | 61% (58% a 64%) | 1.383 | 42% |
| Risdiplam (AME) | 300 | 11% (8% a 15%) | 183 | 27% |
| Nusinersena (AME) | 147 | 31% (24% a 38%) | 72 | -7% |
| Modulador tríplice (FC) | 524 | 34% (30% a 38%) | 398 | 10% |
| Eculizumabe (HPN) | 405 | 10% (7% a 13%) | 116 | 16% |

"Sair" inclui morte, interrupção, falha na retirada por dois meses, mudança de estado para SP ou GO e troca de canal. É, portanto, um **teto** para o abandono. SP e GO ficaram de fora porque o identificador vem corrompido. As entradas de Fabry refletem o início da distribuição do medicamento. A saída alta do modulador varia muito entre estados, o que sugere falha de entrega ou de registro, não abandono.

## 6. Gasto por doença
| Doença | Custo por paciente-ano (R$ mil) | Tratados | Gasto atual (R$ mi) | Elegíveis estimados | Gasto se todos tratados (R$ mi) |
|---|---|---|---|---|---|
| AME 5q | 556 | 1.557 | 866 | 1.887 (1.348 a 2.616) | 1.050 (750 a 1.455) |
| Fibrose cística | 486 | 2.683 | 1.303 | 3.037 (2.131 a 4.268) | 1.475 (1.035 a 2.073) |
| HPN | 1.261 | 652 | 822 | 926 (538 a 1.493) | 1.167 (679 a 1.882) |
| Fabry | 373 | 337 | 126 | 592 (333 a 989) | 221 (124 a 369) |
| Gaucher | 236 | 785 | 185 | 963 (642 a 1.483) | 227 (151 a 350) |
| Pompe | 731 | 88 | 65 | 720 (397 a 1.226) | 526 (290 a 896) |
| MPS I | 497 | 107 | 53 | 412 (301 a 539) | 205 (150 a 268) |
| MPS II | 1.354 | 171 | 232 | 243 (162 a 359) | 329 (219 a 486) |
| MPS IVA e VI | 2.641 | 354 | 935 | 372 (262 a 512) | 983 (691 a 1.352) |
| Amiloidose hereditária | 192 | 992 | 191 | 1.254 (773 a 1.937) | 241 (149 a 372) |
| Hipofosfatemia ligada ao X | 941 | 148 | 140 | 583 (313 a 975) | 549 (294 a 917) |

Custo com a dose de bula, o peso registrado de cada paciente, frascos inteiros e o preço da maior compra recente do Ministério. Em AME e fibrose cística, o total de pacientes vem do volume comprado. **A fração elegível é suposta** (25% a 95%, conforme a doença). Gasto atual das 11 doenças: R$ 4,9 bi por ano; todos os elegíveis: R$ 7,1 (6,1 a 8,2) bi.

| Cobertura dos elegíveis | 10% | 25% | 50% | 75% | 90% | 100% |
|---|---|---|---|---|---|---|
| R$ bi por ano | 0,7 (0,6 a 0,8) | 1,8 (1,5 a 2,1) | 3,6 (3,1 a 4,1) | 5,3 (4,6 a 6,2) | 6,4 (5,5 a 7,4) | 7,1 (6,1 a 8,2) |

![Sensibilidade](../figuras/f8_05_sensibilidade.png)

**Volume comprado contra registro:**

| Medicamento | Pacientes pelo volume | Pacientes no registro | Razão |
|---|---|---|---|
| Nusinersena | 1.003 | 184 | 5,5 |
| Modulador tríplice (FC) | 2.683 | 795 | 3,4 |
| Eculizumabe | 480 | 652 | 0,7 |
| Galsulfase (MPS VI) | 136 | 191 | 0,7 |
| Laronidase (MPS I) | 105 | 107 | 1,0 |
| Idursulfase (MPS II) | 126 | 171 | 0,7 |
| Risdiplam (AME) | 528 | 554 | 1,0 |
| Alfagalsidase (Fabry) | 226 | 337 | 0,7 |

Em seis dos oito, volume e registro são compatíveis. Nusinersena e modulador de fibrose cística foram comprados para muito mais pacientes do que o sistema registra. A causa não é visível: outro canal de entrega, estoque ou registro falho.

**Preço do Ministério contra a mediana de todas as compras:** elexacaftor, 2,3 vezes; nusinersena, 2,0 vezes; risdiplam, 2,1 vezes; alfagalsidase, 2,0 vezes; tafamidis 20 mg, 1,4 vezes; alfa-alglicosidase, 1,5 vezes. As Fases V e VII usaram a mediana geral para esses tratamentos; ao preço federal, o custo por paciente é menor.

## 7. Se o diagnóstico fosse mais igual
| Cenário | Pacientes adicionais | R$ bi por ano | Norte | Nordeste | Sudeste | Sul | Centro-Oeste |
|---|---|---|---|---|---|---|---|
| Mediana dos estados | 670 | 0,41 | 151 | 111 | 65 | 45 | 33 |
| Percentil 75 | 1.699 | 1,10 | 270 | 284 | 321 | 123 | 104 |
| Percentil 90 | 2.302 | 1,40 | 307 | 367 | 440 | 155 | 129 |
| Referência epidemiológica | 3.561 (2.234 a 5.144) | 2,3 (1,5 a 3,4) | – | – | – | – | – |

Regiões em R$ milhões. As taxas dos estados foram suavizadas (Bayes empírico) para não premiar flutuação de números pequenos. O cenário iguala **tratamento**, não diagnóstico: mais diagnósticos não viram automaticamente prescrição. Quase todo esse custo caberia à União, que compra esses medicamentos; infraestrutura e exames não foram estimados.

## 8. Se o acesso judicial fosse igual
Gasto judicial dos 14 estados comparáveis: R$ 3,41 bi por ano.

| Igualando todos à mediana | Gasto (R$ bi) |
|---|---|
| mesma propensão a ajuizar | 2,62 |
| mesma concessão | 3,17 |
| mesmo gasto por ação favorável | 6,66 |
| mesmo diagnóstico | 3,16 |
| tudo igual (mediana) | 2,18 |

Aplicar o gasto por habitante do Rio Grande do Sul aos 14 estados daria R$ 8,0 bi. **Não é projeção:** ignora idade, contabilidade e oferta. Não foi possível dividir essas mudanças entre União, estados e municípios.

## 9. Até 2050
| Cenário | 2030 | 2035 | 2040 | 2050 | VP a 5% | Entradas por ano |
|---|---|---|---|---|---|---|
| cobertura atual | 19 (18 a 20) | 39 (37 a 41) | 58 (54 a 61) | 95 (89 a 100) | 58 (54 a 61) | 991 |
| convergência à mediana | 20 (19 a 20) | 41 (39 a 43) | 61 (57 a 64) | 101 (95 a 107) | 61 (57 a 64) | 1.076 |
| convergência ao p75 | 20 (19 a 21) | 44 (41 a 46) | 67 (63 a 70) | 112 (105 a 118) | 67 (63 a 70) | 1.205 |
| convergência ao p90 | 21 (20 a 21) | 45 (43 a 48) | 69 (65 a 73) | 116 (109 a 123) | 69 (65 a 73) | 1.279 |
| referência epidemiológica | 22 (20 a 23) | 49 (45 a 54) | 76 (69 a 86) | 131 (116 a 148) | 77 (69 a 87) | 1.370 |

R$ bilhões acumulados desde 2027. Valor presente a 0%, 3% e 7% em `res_simulacao.json`.

![Projeção](../figuras/f8_03_projecao.png)

A saída usa a faixa medida, reduzida em até 40% porque parte é interrupção temporária. Preços caem de 10% a 40% em algum momento entre 2 e 8 anos. A mudança chega à meta em 2035. Nascimentos, progressão e troca de remédio não foram modelados um a um.

**Diferença para a Fase VII:** lá, todo o gasto judicial, R$ 193 (157 a 241) bi até 2050, com saída suposta. Aqui, 11 doenças em todas as vias do componente especializado, com saída medida. A saída observada fica dentro da faixa de 5% a 18% usada antes para doenças crônicas. Aquele resultado não foi alterado.

## 10. Triagem neonatal de AME
- **Onde existe:** segundo a Agência Brasil (ago/2026), Distrito Federal, Minas Gerais e Mato Grosso do Sul; o Espírito Santo anunciou em março. O país tem prazo até 2030.
- **Cobertura do teste básico:** cerca de 82% dos nascidos em 2023, segundo o Ministério, com desigualdade entre estados. Não obtive o dado por estado.
- **Frequência:** 1 em 13.908 no estudo de São Paulo (194.714 bebês).
- **Conta:** 2.419.385 nascidos por ano; exame a R$ 79 (36 a 123) mi (**preço suposto**, R$ 15 a 60; sem valor na tabela do SUS); R$ 427 (193 a 701) mil por caso encontrado.
- **Tratar os encontrados:** R$ 620 (481 a 803) mi em dose única ou R$ 102 (84 a 126) mi por ano em uso contínuo. Custos evitados não foram estimados. O diagnóstico precoce pode aumentar o gasto e melhorar o desfecho ao mesmo tempo.

## 11. QALY
| Doença | R$ mil por QALY (Fase VI) | Gasto adicional (R$ mi/ano) | QALYs modelados por ano | Benefício líquido a R$ 120 mil (R$ mi) | Preço compatível com 120 mil |
|---|---|---|---|---|---|
| AME 5q | 1.520 | 184 | 121 | -169 | 8% |
| Fibrose cística | 630 | 172 | 273 | -139 | 19% |
| Fabry | 258 | 95 | 369 | -51 | 47% |
| Amiloidose hereditária | 1.526 | 50 | 33 | -46 | 8% |
| Hipofosfatemia ligada ao X | 2.100 | 409 | 195 | -386 | 6% |
| Pompe | 6.960 | 461 | 66 | -453 | 2% |
| MPS IVA e VI | 7.580 | 47 | 6 | -47 | 2% |

Aproximação: supõe que o custo incremental seja quase todo do medicamento. Preço compatível é a fração do atual. Isso mede custo por resultado, não capacidade de pagar nem equidade, e não serve para excluir pacientes.

## 12. Limites de causalidade
Os dados são de estados, não de pessoas (risco de falácia ecológica). Especialistas podem ser causa ou consequência da demanda. O sistema do CNJ não informa doença nem remédio, por isso não há ações por paciente de cada doença. São 27 observações: intervalos largos são a regra.
