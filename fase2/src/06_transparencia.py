"""Execução da despesa (Portal da Transparência): baixa o mês, guarda só as linhas do Ministério da Saúde (órgão superior 36000) e registra o hash do zip original."""
from c2 import *; import zipfile, io, gzip, pandas as pd
out = BR / "transparencia_ms"; out.mkdir(parents=True, exist_ok=True)
def mes(a):
    q = out / f"{a}_ms.csv.gz"
    if q.exists(): return
    u = f"https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/despesas-execucao/{a}_Despesas.zip"; p = baixar("tmp_transp", u, f"{a}.zip")
    if not p: print("sem", a, flush=True); return
    z = zipfile.ZipFile(p); d = pd.read_csv(z.open(z.namelist()[0]), sep=";", encoding="latin1", dtype=str); d = d[d["Código Órgão Superior"] == "36000"]
    d.to_csv(q, index=False); registrar("transparencia_ms_filtrado", u, q); p.unlink(); print(a, len(d), flush=True)
for y in range(2025, 2013, -1):
    for m in range(12, 0, -1): mes(f"{y}{m:02d}")
