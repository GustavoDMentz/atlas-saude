"""Documentos primários sobre gasto judicial."""
from c5 import *
C = "https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/cssf/apresentacoes-em-eventos/eventos-2025/02-12-2025-audiencia-publica-medicina-baseada-em-evidencias-no-contexto-da-judicializacao-da-saude-no-brasil/"
U = {"ipea_td3119.pdf": "https://repositorio.ipea.gov.br/server/api/core/bitstreams/5b9ba3b4-4bd4-4871-9247-02454de1eced/content",
"ms_senado_20250910.pdf": "https://www25.senado.leg.br/documents/137784508/140435888/10-09-2025+-+Alexandre_Padilha.pdf/5c45dc4d-e139-4779-9260-75e6e4ac9f4a",
"ms_camara_20251202.pdf": C + "ministerio-da-saude/view", "agu_camara_20251202.pdf": C + "advocacia-geral-da-uniao/view",
"cmed_air_judicial.pdf": "https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/cmed/Regulacao/RelatriodeAIRPreosdedemandasjudiciais.pdf/@@display-file/file",
"rs_tesouro_judicializacao.pdf": "https://tesouro.fazenda.rs.gov.br/download/20240711074041relatorio_final_da_pesquisa_judicializacao_de_medicamentos.pdf",
"sp_resumo_2025.pdf": "https://www.saude.sp.gov.br/resources/instituto-de-saude/homepage/pdfs/mestrado-profissional/resumoexecutivo_alexandre2025_5.pdf",
"es_metodologia.pdf": "https://seger.es.gov.br/Media/Seger/SUDEM/METODOLOGIA%20DE%20ANÁLISE%20DE%20INFORMAÇÕES%20EM%20COMPRAS%20REALIZADAS%20POR%20FORÇA%20DE%20DECISÃO%20JUDICIAL%20-%20CEAPPGG-ES.pdf",
"cnj_15anos_fonajus.pdf": "https://www.cnj.jus.br/wp-content/uploads/2026/06/15-anos-fonajus.pdf",
"pr_sesa_20250507.html": "https://www.saude.pr.gov.br/Noticia/Saude-promove-capacitacao-para-aprimorar-processos-de-judicializacao",
"ms_djud.html": "https://www.gov.br/saude/pt-br/se/djud", "tcu_2017.html": "https://portal.tcu.gov.br/imprensa/noticias/aumentam-os-gastos-publicos-com-judicializacao-da-saude",
"medicinasa_lai.html": "https://medicinasa.com.br/judicializacao-custos/", "medicinasa_dez.html": "https://medicinasa.com.br/judicializacao-medicamentos-caros/", "jbr_27bi.html": "https://jornaldebrasilia.com.br/noticias/brasil/ministerio-saude-paga-r-27-bilhoes-com-medicamentos-judicializados-e-teme-explosao-de-custos/"}
with ThreadPoolExecutor(5) as ex: R = list(ex.map(lambda k: baixar("documentos", U[k], k, magic=b"%PDF" if k.endswith("pdf") else None), U))
import subprocess
for p in R:
    if not p: continue
    t = p.with_suffix(".txt")
    if p.suffix == ".pdf": subprocess.run(["pdftotext", "-layout", str(p), str(t)])
    else: import html; t.write_text(re.sub(r"\s*\n\s*", "\n", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", p.read_text(errors="replace"))))))
    print(p.name, p.stat().st_size, len(t.read_text(errors="replace")), flush=True)
