"""Fase IX: caminhos e download com manifesto (URL, hash, data)."""
import csv, hashlib, datetime as dt, pathlib, threading, requests, json, gzip, re, time, unicodedata, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
F9 = pathlib.Path(__file__).resolve().parents[1]; RA = F9.parent; D9 = F9 / "data"; D8, D7, D6, D5, D4b, D4, D3, D2, D1 = RA/"fase8/data", RA/"fase7/data", RA/"fase6/data", RA/"fase5/data", RA/"fase4b/data", RA/"fase4/data", RA/"fase3/data", RA/"fase2/data", RA/"data"
ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase9a"); BR = ACV / "bruto"; B2 = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase2/bruto"); MAN = D9 / "manifesto_fase9a.csv"; _t = threading.Lock()
UA = {"User-Agent": "Mozilla/5.0 (compatible; pesquisa-academica-ATS/1.0)"}
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
def baixar(fonte, url, nome, params=None, t=60, n=2, magic=None):
    p = BR / fonte / nome; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return p
    for k in range(n):
        try:
            r = requests.get(url, headers=UA, params=params, timeout=(15, t))
            if r.status_code == 200 and (magic is None or r.content.startswith(magic)):
                p.write_bytes(r.content)
                with _t:
                    novo = not MAN.exists()
                    with open(MAN, "a", newline="") as f: w = csv.writer(f); novo and w.writerow(["fonte","url","arquivo","sha256","bytes","coletado_em"]); w.writerow([fonte, r.url, str(p.relative_to(ACV)), hashlib.sha256(r.content).hexdigest(), len(r.content), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
                return p
            print("!", nome, r.status_code, r.headers.get("content-type"), r.content[:60], flush=True)
            if r.status_code in (400, 401, 403, 404): return None
        except requests.RequestException as e: print("!", nome, type(e).__name__, flush=True)
        time.sleep(2)
