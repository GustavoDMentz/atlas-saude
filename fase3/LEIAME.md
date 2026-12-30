# Atlas, Fase III: judicialização e exclusividade farmacêutica
Comece por `relatorios/01_judicializacao.html` e `relatorios/02_patentes_concorrencia_projecoes.html`. Limites e validação em `03`, dicionário em `04`. Originais em `/mnt/dados_linux/datasets/atlas/fase3/bruto`, com SHA-256 em `data/manifesto_fase3.csv`.

Execução em `fase3/src` com o Python de `../../.venv`. Coleta: 01, 02, 03, 04, 07, 12. Extração: 05, 11, 13. Análise: 06, 08, 09, 10, 15, 16, 18, 17, 14. Saída: 19, 20. O 17 precede o 14.
Codificação manual: `data/litigios_patentes.csv`, `data/cronologia_juridica.csv`, gabarito em `15_validar_juridico.py`, leitura do painel do e-NatJus.
Google Patents limita o acesso: 11 medicamentos ficaram sem leitura. Para completar, rode 04 e 05 com `PAUSA=12` ou mais em outro dia, depois 17, 14, 19 e 20.
Fases I e II são só lidas. Os textos de decisões foram mascarados; não os redistribua sem nova revisão.
