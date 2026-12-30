from c2 import *
B = "https://www.gov.br/saude/pt-br/acesso-a-informacao/banco-de-precos/bases-anuais-compiladas"; us = set()
for s in (0, 15, 30): us |= set(re.findall(r'href="(' + re.escape(B) + r'/registro[^"]+?)/view"', requests.get(f"{B}?b_start:int={s}", headers=UA, timeout=60).text))
it = [("bps_govbr", u + "/@@download/file", u.rsplit("/", 1)[1] + ".bin") for u in sorted(us)]
it += [("bps_s3", f"https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/BPS/csv/{y}_csv.zip", f"{y}_csv.zip") for y in range(2020, 2027)] + [("bps_s3", "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/BPS/Metadados_BPS_07_04_2026.pdf", "metadados.pdf")]
lote(it)
