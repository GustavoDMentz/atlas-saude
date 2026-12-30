"""Pagamentos do Ministério da Saúde por favorecido (CGU, mensal). Baixa um zip por vez, guarda só o órgão superior 36000 e a soma; o zip original tem hash no manifesto e é descartado."""
from c9 import *; import zipfile, pandas as pd
O = BR/"favorecidos_ms"; O.mkdir(parents=True, exist_ok=True)
def um(a):
    q = O/f"{a}.csv.gz"
    if q.exists(): return
    p = baixar("tmp_fav", f"https://portaldatransparencia.gov.br/download-de-dados/despesas-favorecidos/{a}", f"{a}.zip", t=180, magic=b"PK")
    if not p: print("sem", a, flush=True); return False
    z = zipfile.ZipFile(p); L = []
    for d in pd.read_csv(z.open(z.namelist()[0]), sep=";", encoding="latin1", dtype=str, chunksize=80000): L.append(d[d["Código Órgão Superior"] == "36000"])
    d = pd.concat(L); d.to_csv(q, index=False); p.unlink(); print(a, len(d), flush=True)
M = [f"{y}{m:02d}" for y in range(2026, 2013, -1) for m in range(12, 0, -1) if f"{y}{m:02d}" < "202612"]
falhas = 0
for a in M:  # uma conexão, com pausa; duas recusas seguidas encerram
    if (O/f"{a}.csv.gz").exists(): continue
    falhas = falhas + 1 if um(a) is False else 0
    if falhas == 2: print("PAROU: portal recusando"); break
    time.sleep(6)
print("FIM")
