"""Relatórios anuais (10-K/20-F) na SEC: texto integral para receitas por produto, royalties e aquisições. Cada 10-K traz 3 anos; por isso de 3 em 3."""
from c9 import *; import html
CIK = dict(vertex=875320, biomarin=1048477, sarepta=873303, biogen=875045, ionis=874015, alnylam=1178670, msd=310158, bms=14272, amgen=318154, pfizer=78003, ptc=1070081, ultragenyx=1515673, regeneron=872589, novartis=1114448, astrazeneca=901832, gsk=1131399, takeda=1395064, alexion=899866)
def txt(b):
    s = b.decode("utf-8", "ignore"); s = re.sub(r"(?is)<ix:header>.*?</ix:header>|<(script|style).*?</\1>", " ", s); s = re.sub(r"(?i)</(tr|p|div|h\d)>|<br[^>]*>", "\n", s); s = html.unescape(re.sub(r"<[^>]+>", " ", s)); s = re.sub(r"[ \t\xa0]+", " ", s); return re.sub(r"\n\s*\n+", "\n", s)
def emp(e):
    c = CIK[e]; p = baixar("sec_sub", f"https://data.sec.gov/submissions/CIK{c:010d}.json", f"{e}.json")
    if not p: return
    J = json.load(open(p)); R = [J["filings"]["recent"]]
    for x in J["filings"].get("files", []):
        q = baixar("sec_sub", "https://data.sec.gov/submissions/"+x["name"], x["name"]); R += [json.load(open(q))] if q else []
    F = {}
    for r in R:
        for f, a, d, n in zip(r["form"], r["accessionNumber"], r["reportDate"], r["primaryDocument"]):
            if f in ("10-K","20-F","10-K405") and d: F[int(d[:4])] = (a, n)
    ys = sorted(F, reverse=True); alvo = ys[:1]
    while alvo and alvo[-1] - 3 in F and alvo[-1] - 3 >= 2009: alvo.append(alvo[-1] - 3)
    if e == "alexion": alvo = [y for y in (2020, 2017, 2014, 2011) if y in F]
    for y in alvo:
        o = BR/"sec_txt"/f"{e}_{y}.txt.gz"; o.parent.mkdir(exist_ok=True)
        if o.exists(): continue
        a, n = F[y]; q = baixar("sec_doc", f"https://www.sec.gov/Archives/edgar/data/{c}/{a.replace('-','')}/{n}", f"{e}_{y}.htm", t=120)
        if q: gzip.open(o, "wt").write(txt(q.read_bytes())); q.unlink(); print(e, y, flush=True)
with ThreadPoolExecutor(2) as x: list(x.map(emp, CIK))
print("FIM")
