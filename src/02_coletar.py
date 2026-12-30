"""Coletor retomável. Uso: 02_coletar.py N_CONEXOES classe [classe...]
Grava o original em bruto/<classe>/<sha1 da url>__<nome> e uma linha por URL em data/manifesto.csv."""
import sys, csv, hashlib, threading, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import requests, pandas as pd
from comum import *
MAN = DADOS / "manifesto.csv"
CAMPOS = ["url","classe","arquivo","sha256","bytes","content_type","http_status","last_modified","lastmod_sitemap","coletado_em","erro"]
EXT = {"application/pdf":".pdf","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":".xlsx",
 "application/msword":".doc","application/vnd.openxmlformats-officedocument.wordprocessingml.document":".docx","application/zip":".zip"}
trava, local = threading.Lock(), threading.local()
def baixar(l):
    s = getattr(local, "s", None)
    if s is None: s = local.s = requests.Session(); s.headers["User-Agent"] = UA
    out = dict.fromkeys(CAMPOS, ""); out.update(url=l.url, classe=l.classe, lastmod_sitemap=l.lastmod)
    for t in range(3):
        try:
            r = s.get(l.url + "/@@download/file", timeout=(15, 120))
            ct = r.headers.get("content-type", "").split(";")[0]
            out.update(http_status=r.status_code, content_type=ct, last_modified=r.headers.get("last-modified", ""), erro="")
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(5 * (t + 1)); continue
            if r.status_code == 200 and "html" not in ct:
                n = l.url.rsplit("/", 1)[1][:110]; e = EXT.get(ct, "")
                if e and not n.lower().endswith(e): n += e
                p = BRUTO / l.classe / f"{hashlib.sha1(l.url.encode()).hexdigest()[:10]}__{n}"
                p.parent.mkdir(parents=True, exist_ok=True)
                tmp = p.with_name(p.name + ".part"); tmp.write_bytes(r.content); tmp.rename(p)
                out.update(arquivo=str(p.relative_to(ACERVO)), sha256=hashlib.sha256(r.content).hexdigest(), bytes=len(r.content))
            else: out["erro"] = "nao_e_arquivo"
            break
        except Exception as ex: out["erro"] = type(ex).__name__; time.sleep(3 * (t + 1))
    out["coletado_em"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    with trava:
        novo = not MAN.exists()
        with open(MAN, "a", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, CAMPOS)
            if novo: w.writeheader()
            w.writerow(out)
    return out
if __name__ == "__main__":
    n, classes = int(sys.argv[1]), sys.argv[2:]
    inv = pd.read_csv(DADOS / "inventario_urls.csv")
    feito = set()
    if MAN.exists():
        m = pd.read_csv(MAN); feito = set(m[m.erro.isna() | (m.erro == "nao_e_arquivo")].url)
    inv = inv[inv.classe.isin(classes) & ~inv.url.isin(feito)]
    inv["o"] = inv.classe.map({c: i for i, c in enumerate(classes)}); inv = inv.sort_values("o", kind="stable")
    t0 = time.time(); tot = 0
    with ThreadPoolExecutor(n) as ex:
        for i, o in enumerate(ex.map(baixar, list(inv.itertuples())), 1):
            tot += o["bytes"] or 0
            if i % 100 == 0 or i == len(inv): print(f"{i}/{len(inv)} {tot/1e6:.0f}MB {time.time()-t0:.0f}s", flush=True)
