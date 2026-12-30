"""Fase II: caminhos, manifesto e download com retomada."""
import sys, csv, hashlib, time, threading, datetime as dt, pathlib, re, unicodedata
from concurrent.futures import ThreadPoolExecutor
import requests
F2 = pathlib.Path(__file__).resolve().parents[1]; F1 = F2.parent; D2 = F2 / "data"; ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase2"); BR = ACV / "bruto"; MAN = D2 / "manifesto_fase2.csv"
UA = {"User-Agent": "Mozilla/5.0 (compatible; pesquisa-academica-ATS/1.0)"}; _t = threading.Lock(); CP = ["fonte", "url", "arquivo", "sha256", "bytes", "content_type", "last_modified", "coletado_em"]
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
def registrar(fonte, url, p, r=None):
    h = hashlib.sha256(p.read_bytes()).hexdigest(); novo = not MAN.exists()
    with _t, open(MAN, "a", newline="") as f:
        w = csv.writer(f); novo and w.writerow(CP)
        w.writerow([fonte, url, str(p.relative_to(ACV)), h, p.stat().st_size, r.headers.get("content-type", "") if r is not None else "", r.headers.get("last-modified", "") if r is not None else "", dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
def baixar(fonte, url, nome, magia=(b"PK", b"\xd0\xcf", b"%PDF")):
    p = BR / fonte / nome; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return p
    for k in range(4):
        try:
            with requests.get(url, headers=UA, timeout=(15, 120), stream=True) as r:
                if r.status_code in (429, 500, 502, 503, 504): time.sleep(8 * (k + 1)); continue
                if r.status_code != 200: return None
                q = p.with_name(p.name + ".part")
                with open(q, "wb") as f:
                    for b in r.iter_content(1 << 16): f.write(b)
                if magia and not q.read_bytes()[:8].startswith(magia): q.unlink(); time.sleep(3); continue  # página HTML transitória
                q.rename(p); registrar(fonte, url, p, r); return p
        except requests.RequestException: time.sleep(5 * (k + 1))
    return None
def lote(itens, n=3):
    with ThreadPoolExecutor(n) as ex: r = list(ex.map(lambda a: baixar(*a), itens))
    print(sum(x is not None for x in r), "/", len(itens), "ok; falhas:", [i[2] for i, x in zip(itens, r) if x is None][:20]); return r
