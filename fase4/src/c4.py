"""Fase IV: caminhos, manifesto, DataJud por processo (pseudonimizado)."""
import sys, csv, hashlib, hmac, secrets, time, threading, datetime as dt, pathlib, re, json, gzip, unicodedata, os
from concurrent.futures import ThreadPoolExecutor
import requests
F4 = pathlib.Path(__file__).resolve().parents[1]; F1 = F4.parent; F2, F3 = F1 / "fase2", F1 / "fase3"; D1, D2, D3, D4 = F1 / "data", F2 / "data", F3 / "data", F4 / "data"
ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase4"); BR = ACV / "bruto"; MAN = D4 / "manifesto_fase4.csv"
UA = {"User-Agent": "Mozilla/5.0 (compatible; pesquisa-academica-ATS/1.0)"}; _t = threading.Lock()
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
def registrar(fonte, url, p):
    with _t:
        novo = not MAN.exists()
        with open(MAN, "a", newline="") as f:
            w = csv.writer(f); novo and w.writerow(["fonte", "url", "arquivo", "sha256", "bytes", "coletado_em"]); w.writerow([fonte, url, str(p.relative_to(ACV)), hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
_S = ACV / ".sal"
if not _S.exists(): _S.write_text(secrets.token_hex(16)); os.chmod(_S, 0o600)
_s = _S.read_text().encode()
pid = lambda n: hmac.new(_s, re.sub(r"\D", "", str(n)).encode(), "sha256").hexdigest()[:20]   # pseudônimo do nº do processo
TR = ["trf1", "trf2", "trf3", "trf4", "trf5", "trf6"] + ["tj" + u for u in "ac al am ap ba ce dft es go ma mg ms mt pa pb pe pi pr rj rn ro rr rs sc se sp to".split()]
MED = [12484, 11884, 10069, 12492, 12493, 12494, 12495, 12496]
_k = None
def chave():
    global _k
    with _t:
        if _k is None: _k = re.search(r"APIKey\s+([A-Za-z0-9+/_-]{30,}={0,2})", re.sub(r"<[^>]+>", "", requests.get("https://datajud-wiki.cnj.jus.br/api-publica/acesso/", headers=UA, timeout=40).text)).group(1)
    return _k
def dj(trib, corpo, t=170, n=4):
    u = f"https://api-publica.datajud.cnj.jus.br/api_publica_{trib}/_search"
    for k in range(n):
        try:
            r = requests.post(u, headers={**UA, "Authorization": "APIKey " + chave(), "Content-Type": "application/json"}, json=corpo, timeout=(20, t))
            if r.status_code == 200: return r.json()
            print(trib, r.status_code, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", r.text))[:60], flush=True)
            if r.status_code in (400, 401, 403, 404): return None
        except requests.RequestException as e: print(trib, type(e).__name__, flush=True)
        time.sleep(8 * (k + 1))
def faixa(y1, m1, y2, m2):
    """[y1-m1, y2-m2) nos dois formatos: data real e 'aaaammddhhmmss' gravado como milissegundos."""
    return {"bool": {"should": [{"range": {"dataAjuizamento": {"gte": f"{y1}-{m1:02d}-01T00:00:00.000Z", "lt": f"{y2}-{m2:02d}-01T00:00:00.000Z", "format": "strict_date_time"}}}, {"range": {"dataAjuizamento": {"gte": str(y1 * 10**10 + m1 * 10**8), "lt": str(y2 * 10**10 + m2 * 10**8), "format": "epoch_millis"}}}], "minimum_should_match": 1}}
