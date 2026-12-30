# Dicionário de dados, Fase III
| Arquivo (fase3/data) | Unidade | Conteúdo |
|---|---|---|
| manifesto_fase3.csv | arquivo | Fonte, URL, SHA-256, data |
| datajud_mensal.csv | tribunal × mês de ajuizamento | Processos de 1º grau e juizados; quantos têm cada movimento |
| datajud_semestre.csv | ramo × semestre | Procedência = (total + parcial) ÷ sentenças de mérito |
| tjdft_decisoes.csv | acórdão | Resultado, NatJus, menções, medicamentos, lote |
| stj_decisoes.csv | decisão | Amostra de dias sorteados |
| natjus_painel.json | total | Leitura do painel do CNJ |
| cronologia_juridica.csv | marco | Data, conteúdo, fonte, verificação |
| robustez76.json, judicial_ms_cronologia.csv | teste, medicamento | Reexame do resultado da Fase II |
| patentes_sementes.csv | publicação | Famílias de partida |
| patentes_br_tipadas.csv | patente brasileira | Situação, prazo, base, confiança, contestação |
| patentes_br_eventos.csv | despacho | Eventos do INPI |
| calendario_patentes.csv | medicamento | Patente mais longa entre as consultadas |
| litigios_patentes.csv | medicamento | Ações sobre a patente, codificadas à mão a partir dos despachos |
| concorrentes_cmed.csv, trajetoria_pos_entrada.csv | medicamento | Entrada de laboratórios e preço |
| projecao_*.csv, res_projecao.json | cenário | Simulação 2027–2035 |

| Variável | Definição |
|---|---|
| acesso (TJDFT) | Resultado para o paciente após o recurso; vazio = não identificado |
| natjus_conclusao | Conclusão do parecer segundo a ementa |
| situacao (patentes) | Pelo último despacho; "em vigor (presumida)" = concedida, dentro do prazo e sem extinção na fonte |
| confianca | alta = prazo publicado pelo INPI; média = estimado, concedida; baixa = estimado, não concedida |
| vencimento_antes_adi | Prazo com o mínimo de 10 anos da concessão, afastado pela ADI 5529 |
| tipo | Classificação automática pelo título; só orientativa |
