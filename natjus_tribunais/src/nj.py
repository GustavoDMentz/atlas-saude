"""NatJus: download com manifesto (URL, hash, data) e extração de texto."""
import requests, hashlib, csv, pathlib, datetime as dt, re, html, subprocess, threading, sys; sys.dont_write_bytecode = True
from concurrent.futures import ThreadPoolExecutor
AC = pathlib.Path("/mnt/dados_linux/datasets/atlas/natjus/bruto"); PJ = pathlib.Path(__file__).resolve().parents[1]; MAN = PJ/"data/manifesto.csv"; UA = {"User-Agent": "Mozilla/5.0 (compatible; pesquisa-academica-ATS/1.0)"}; _t = threading.Lock()
def baixar(nome, url, t=60):
    ex = [p for p in AC.glob(nome+".*") if p.suffix != ".txt"]
    if ex: return ex[0]
    try: r = requests.get(url, headers=UA, timeout=(12, t))
    except requests.RequestException as e: print("!", nome, type(e).__name__); return None
    if r.status_code != 200 or len(r.content) < 300: print("!", nome, r.status_code, url[:90]); return None
    c = r.content; suf = ".pdf" if c[:5] == b"%PDF-" else ".zip" if c[:2] == b"PK" else ".json" if c[:1] in b"{[" else ".html"; p = AC/(nome+suf); p.write_bytes(c)
    with _t:
        n = not MAN.exists()
        with open(MAN, "a", newline="") as f: w = csv.writer(f); n and w.writerow(["arquivo","url","sha256","bytes","coletado_em"]); w.writerow([p.name, url, hashlib.sha256(c).hexdigest(), len(c), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
    return p
def texto(p):
    q = p.with_suffix(".txt")
    if not q.exists():
        if p.suffix == ".pdf": subprocess.run(["pdftotext","-layout",str(p),str(q)], stderr=subprocess.DEVNULL)
        else: s = re.sub(r"(?is)<(script|style|nav|footer|header).*?</\1>", " ", p.read_text(errors="ignore")); q.write_text(html.unescape(re.sub(r"[ \t]*\n\s*", "\n", re.sub(r"<[^>]+>", " ", s))))
    return q.read_text(errors="ignore")
def lote(L, n=3):
    with ThreadPoolExecutor(n) as e: return dict(zip([a for a, _ in L], e.map(lambda x: baixar(*x), L)))
