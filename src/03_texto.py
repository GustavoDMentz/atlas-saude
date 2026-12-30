"""PDF -> texto por página (pdftotext -layout), incremental. Uso: 03_texto.py classe [classe...]
Saídas: acervo/texto/<classe>/<id>.txt.gz (páginas separadas por \\f) e data/indice_textos.csv"""
import sys, gzip, subprocess
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from comum import *
IDX = DADOS / "indice_textos.csv"
def conv(l):
    src = ACERVO / l.arquivo; did = src.name.split("__")[0]
    dst = TEXTO / l.classe / f"{did}.txt.gz"; dst.parent.mkdir(parents=True, exist_ok=True)
    cab = src.open("rb").read(5)
    if not cab.startswith(b"%PDF"): return dict(id=did, classe=l.classe, url=l.url, arquivo=l.arquivo, estado="nao_pdf")
    try: r = subprocess.run(["nice", "pdftotext", "-layout", "-enc", "UTF-8", str(src), "-"], capture_output=True, timeout=120)
    except subprocess.TimeoutExpired: return dict(id=did, classe=l.classe, url=l.url, arquivo=l.arquivo, estado="timeout")
    t = r.stdout.decode("utf8", "replace"); pg = t.split("\f")[:-1]
    with gzip.open(dst, "wt", encoding="utf8", compresslevel=5) as f: f.write(t)
    car = sum(len("".join(p.split())) for p in pg); n = len(pg)
    vazias = sum(len("".join(p.split())) < 50 for p in pg)
    est = "falha" if n == 0 else "sem_texto_ocr" if car / n < 100 else "ok"
    return dict(id=did, classe=l.classe, url=l.url, arquivo=l.arquivo, paginas=n, caracteres=car, paginas_vazias=vazias, estado=est)
m = pd.read_csv(DADOS / "manifesto.csv").dropna(subset=["arquivo"]).drop_duplicates("url", keep="last")
m = m[m.classe.isin(sys.argv[1:])]
ant = pd.read_csv(IDX) if IDX.exists() else pd.DataFrame(columns=["url"])
m = m[~m.url.isin(ant.url)]
with ThreadPoolExecutor(3) as ex: novo = pd.DataFrame(list(ex.map(conv, list(m.itertuples()))))
t = pd.concat([ant, novo]) if len(ant) else novo
if len(t): t.to_csv(IDX, index=False); print(len(novo), "novos;", t.groupby(["classe", "estado"]).size().to_string())
