# Atlas, Fase VIII: dicionário de dados
## `base_uf.csv`
Indicadores dos 27 estados. 27 linhas. Colunas: `uf`, `nome`, `pop`, `regiao`, `p60`, `p0_14`, `homens`, `nasc`, `renda`, `gini`, `pib_pc`, `estudo`, `vida`, `plano`, `adv`, `geneticista_sus`, `geneticista`, `neurologista_sus`, `neurologista`, `hematologista_sus`, `hematologista`, `oncologista_sus`, `oncologista`, `pneumologista_sus`, `pneumologista`, `imunologista_sus`, `imunologista`, `reumatologista_sus`, `reumatologista`, `dermatologista_sus`, `dermatologista`, `pediatra_sus`, `pediatra`, `medicos`, `n_geneticista`, `neuro_capital`, `centros_raras`, `triagem_fc`, `dist_raras`, `hemoA`, `hemoB`, `vw`, `hemoA_100k_h`, `acoes_tj`, `acoes_trf`, `acoes`, `acoes_100k`, `conc_pre`, `conc_pos`, `limi_pre`, `limi_pos`, `desp_jud_pc`, `saude_pc`, `registra`.

## `base_uf_modelo.csv`
Idem, com índices do modelo. 27 linhas. Colunas: `uf`, `nome`, `pop`, `regiao`, `p60`, `p0_14`, `homens`, `nasc`, `renda`, `gini`, `pib_pc`, `estudo`, `vida`, `plano`, `adv`, `geneticista_sus`, `geneticista`, `neurologista_sus`, `neurologista`, `hematologista_sus`, `hematologista`, `oncologista_sus`, `oncologista`, `pneumologista_sus`, `pneumologista`, `imunologista_sus`, `imunologista`, `reumatologista_sus`, `reumatologista`, `dermatologista_sus`, `dermatologista`, `pediatra_sus`, `pediatra`, `medicos`, `n_geneticista`, `neuro_capital`, `centros_raras`, `triagem_fc`, `dist_raras`, `hemoA`, `hemoB`, `vw`, `hemoA_100k_h`, `acoes_tj`, `acoes_trf`, `acoes`, `acoes_100k`, `conc_pre`, `conc_pos`, `limi_pre`, `limi_pos`, `desp_jud_pc`, `saude_pc`, `registra`, `trat_raras`, `f_demog`, `f_diag`, `cap_diag`.

## `municipios.csv`
População e distância ao centro de doenças raras. 5571 linhas. Colunas: `codigo_ibge`, `nome`, `uf`, `pop`, `latitude`, `longitude`, `dist_km`.

## `especialistas_mun.csv`
Especialistas do SUS por município. 5570 linhas. Colunas: `mun`, `cardiologista`, `dermatologista`, `endocrinologista`, `geneticista`, `hematologista`, `imunologista`, `nefrologista`, `neurologista`, `oncologista`, `outro médico`, `pediatra`, `pneumologista`, `reumatologista`.

## `centros_raras.csv`
Centros habilitados. 50 linhas. Colunas: `CNES`, `CODUFMUN`, `SGRUPHAB`, `CMPT_FIM`, `g`.

## `tratados_uf.csv`
Pacientes em tratamento por estado. 27 linhas. Colunas: `uf`, `AME 5q`, `Fibrose cística`, `HPN`, `Fabry`, `Gaucher`, `Pompe`, `MPS I`, `MPS II`, `MPS IVA e VI`, `Amiloidose hereditária`, `Esclerose múltipla`, `Neuromielite óptica`, `SHUa`, `Duchenne`, `Hipofosfatemia ligada ao X`, `Hipertensão pulmonar`, `Hemofilia A`.

## `esperado_registrado.csv`
Esperado e registrado, Brasil. 18 linhas. Colunas: `doenca`, `registrados`, `esperado_baixo`, `esperado`, `esperado_alto`, `razao`, `razao_min`, `razao_max`, `taxa_central`, `base`, `origem`, `nota`.

## `esperado_registrado_uf.csv`
Idem, por estado. 432 linhas. Colunas: `doenca`, `uf`, `registrados`, `esperado`, `razao`.

## `permanencia.csv`
Saída e entrada em 12 meses. 23 linhas. Colunas: `doenca`, `estoque_set25`, `estoque_set26`, `saida_12m`, `lo`, `hi`, `entradas_12m`, `entradas_taxa`, `var_estoque`, `ufs`.

## `decomposicao_uf.csv`
Fatores do gasto judicial. 14 linhas. Colunas: `uf`, `gasto_relativo`, `demografia`, `diagnostico`, `propensao_ajuizar`, `concessao`, `gasto_por_acao_favoravel`.

## `exposicao_doenca.csv`
Custo e gasto potencial. 11 linhas. Colunas: `doenca`, `custo_paciente_ano`, `tratados`, `gasto_atual_mi`, `elegiveis_min`, `elegiveis`, `elegiveis_max`, `potencial_mi_min`, `potencial_mi`, `potencial_mi_max`, `adicional_mi_min`, `adicional_mi`, `adicional_mi_max`, `cobertura`, `prob_excede`.

## `convergencia_uf.csv`
Pacientes e gasto adicionais por cenário. 81 linhas. Colunas: `cenario`, `uf`, `pacientes`, `mi`.

## `projecao_doencas.csv`
Projeção anual por cenário. 120 linhas. Colunas: `cenario`, `ano`, `p5`, `p50`, `p95`, `entradas`.

## `fluxo_uf.csv`
Residência e atendimento por estado. 56 linhas. Colunas: `uf`, `ufat`, `n`.

## `obitos_uf.csv`
Óbitos de 2024 com menção à doença. 27 linhas. Colunas: `uf`, `AME`, `Acondroplasia (Q77.4)`, `Amiloidose`, `Distrofia muscular (G71.0)`, `Doença falciforme`, `Esclerose múltipla`, `Esfingolipidoses (E75.2)`, `Fibrose cística`, `Fibrose pulmonar`, `Glicogenoses`, `HPN`, `Hemofilia`, `MPS`, `Neuromielite óptica`, `Neurônio motor (G12.2)`, `SHU`.
