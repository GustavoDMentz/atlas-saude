"""Catálogo CATMAT classe 6505 (medicamentos) pela API do Compras.gov.br. Cada página fica salva em bruto/compras_catalogo."""
from c2 import *; import json, pandas as pd
A = "https://dadosabertos.compras.gov.br/modulo-material/4_consultarItemMaterial?codigoClasse=6505&tamanhoPagina=500&pagina="
def pag(k): p = baixar("compras_catalogo", A + str(k), f"6505_{k:04d}.json", (b"{",)); return json.loads(p.read_bytes()) if p else None
j = pag(1); n = j["totalPaginas"]; print({k: v for k, v in j.items() if k != "resultado"})
with ThreadPoolExecutor(3) as ex: R = [j] + list(ex.map(pag, range(2, n + 1)))
d = pd.DataFrame([x for r in R if r for x in r["resultado"]]); d.to_csv(D2 / "catmat_6505.csv.gz", index=False); print(len(d), d.codigoPdm.nunique(), "falhas", sum(r is None for r in R))
