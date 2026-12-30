# Atlas, Fase IV: probabilidade de concessão e desigualdades entre jurisdições
Comece por `relatorios/01_probabilidade_e_jurisdicao.html`. Métodos, validação, matriz de cobertura e errata da Fase III em `02`; minutas de LAI em `03`; dicionário em `04`.

Coleta (`src/`): 01 processos do DataJud, 02 jurisprudência, 03 tabela oficial de movimentos. Retomam do ponto em que pararam. O DataJud responde em 20–60 s e recusa consultas em horário de pico: use `NC=2`.
Análise: `./rodar_analises.sh` refaz tudo a partir do acervo, em cerca de 3 minutos.
Gabarito das validações em `06_validar.py`. Fases I a III são só lidas.
Acervo em `/mnt/dados_linux/datasets/atlas/fase4/bruto`. O arquivo `.sal` é a chave dos pseudônimos: não compartilhe. Não redistribua os textos.
A pasta `bruto/jurisprudencia` é uma primeira coleta, substituída por `jurisprudencia_v2`.
