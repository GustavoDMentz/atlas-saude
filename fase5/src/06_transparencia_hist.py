"""Completa a execução do MS fora de 2024-2025. Um arquivo por vez; lê em blocos; guarda só o órgão superior 36000; hash do zip original no manifesto."""
from c5 import *; import zipfile, pandas as pd
O = BR/"transparencia_ms"; O.mkdir(parents=True, exist_ok=True)
for y in (2023, 2022, 2021, 2020, 2026, 2019, 2018, 2017, 2016, 2015):
    for m in range(12, 0, -1):
        a = f"{y}{m:02d}"; q = O/f"{a}_ms.csv.gz"
        if q.exists() or a == "202612": continue
        u = f"https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/despesas-execucao/{a}_Despesas.zip"; p = baixar("tmp_transp", u, f"{a}.zip", t=240, magic=b"PK")
        if not p: print("sem", a, flush=True); continue
        z = zipfile.ZipFile(p); L = [d[d["Código Órgão Superior"] == "36000"] for d in pd.read_csv(z.open(z.namelist()[0]), sep=";", encoding="latin1", dtype=str, chunksize=60000)]
        d = pd.concat(L); d.to_csv(q, index=False); p.unlink(); print(a, len(d), flush=True)
print("FIM")
