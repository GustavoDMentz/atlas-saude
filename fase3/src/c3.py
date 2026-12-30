"""Fase III: caminhos, manifesto e downloads (reaproveita o padrão da Fase II)."""
import sys, csv, hashlib, time, threading, datetime as dt, pathlib, re, unicodedata, json, gzip
from concurrent.futures import ThreadPoolExecutor
import requests
F3 = pathlib.Path(__file__).resolve().parents[1]; F1 = F3.parent; F2 = F1 / "fase2"; D3, D2 = F3 / "data", F2 / "data"; ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase3"); BR = ACV / "bruto"; MAN = D3 / "manifesto_fase3.csv"
UA = {"User-Agent": "Mozilla/5.0 (compatible; pesquisa-academica-ATS/1.0)"}; _t = threading.Lock()
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
def registrar(fonte, url, p):
    novo = not MAN.exists()
    with _t, open(MAN, "a", newline="") as f:
        w = csv.writer(f); novo and w.writerow(["fonte", "url", "arquivo", "sha256", "bytes", "coletado_em"]); w.writerow([fonte, url, str(p.relative_to(ACV)), hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
def baixar(fonte, url, nome, magia=None):
    p = BR / fonte / nome; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return p
    for k in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=(15, 100))
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(10 * (k + 1)); continue
            if r.status_code != 200 or (magia and not r.content.startswith(magia)): return None
            p.write_bytes(r.content); registrar(fonte, url, p); return p
        except requests.RequestException: time.sleep(5 * (k + 1))
    return None
