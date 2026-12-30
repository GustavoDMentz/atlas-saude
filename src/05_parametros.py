"""Aplica extrator.py aos relatórios finais. Saída: data/parametros_ocorrencias.csv.gz (formato longo, uma linha por ocorrência)."""
import gzip
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from comum import *
from extrator import extrair
def f(a):
    did, c = a
    with gzip.open(TEXTO / c / f"{did}.txt.gz", "rt", encoding="utf8") as h: pg = h.read().split("\f")[:-1]
    r = extrair(pg)
    for x in r: x["id"] = did
    return r
if __name__ == "__main__":
    i = pd.read_csv(DADOS / "indice_textos.csv"); i = i[(i.classe == "relatorio_final") & (i.estado == "ok")]
    with ProcessPoolExecutor(3) as ex: d = pd.DataFrame([x for r in ex.map(f, zip(i.id, i.classe), chunksize=8) for x in r])
    d = d[["id"] + [c for c in d.columns if c != "id"]]
    d.to_csv(DADOS / "parametros_ocorrencias.csv.gz", index=False)
    print(len(i), "docs", len(d), "ocorrências"); print(d.groupby("parametro").id.agg(["size", "nunique"]).to_string())
