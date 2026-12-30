"""SICONFI: DCA Anexo I-E (despesa por função e subfunção) dos 27 estados, 2015-2025. Saúde (10) e subfunção 303."""
from c5 import *; import pandas as pd
UF = [11,12,13,14,15,16,17,21,22,23,24,25,26,27,28,29,31,32,33,35,41,42,43,50,51,52,53]
def f(a):
    y, u = a; p = baixar("siconfi", "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca", f"dca_IE_{u}_{y}.json", {"an_exercicio": y, "no_anexo": "DCA-Anexo I-E", "id_ente": u})
    return [] if not p else [dict(ano=y, uf=x["uf"], pop=x["populacao"], conta=x["conta"], coluna=x["coluna"], valor=x["valor"]) for x in json.loads(p.read_text())["items"] if re.match(r"(10 -|10\.303)", x["conta"])]
with ThreadPoolExecutor(3) as ex: L = sum(ex.map(f, [(y, u) for y in range(2025, 2014, -1) for u in UF]), [])
d = pd.DataFrame(L); d.to_csv(D5/"siconfi_estados.csv", index=False); print(d.groupby(["ano","conta","coluna"]).agg(n=("uf","nunique"), bi=("valor", lambda s: round(s.sum()/1e9,2))).to_string())
