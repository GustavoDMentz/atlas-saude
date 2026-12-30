from nj import *
P = "https://pncp.gov.br/pncp-api/v1/orgaos/89522064000166/compras/2026/111/arquivos/"
R = lote([("cnj_diagnostico_natjus_2026","https://www.cnj.jus.br/wp-content/uploads/2026/11/diagnostico-natjus-fonajus-2026-rev6.pdf")]+[(f"rs_pncp_{i:02d}", P+str(i)) for i in range(1, 14)])
for k, p in R.items():
    if p: t = texto(p); print(k, p.name, p.stat().st_size, len(t.split()), "|", re.sub(r"\s+", " ", t[:130]))
