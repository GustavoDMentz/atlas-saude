"""Extrai trios coerentes de todas as páginas que tratam de QALY/AVAQ; mede apoio dos totais (C1-C0=ΔC, Q1-Q0=ΔQ)."""
from c6 import *; import pandas as pd; from multiprocessing import Pool
OK = re.compile(r"(?i)QALY|AVAQ|ajustad[oa]s?\s+(pel|por)[ao]?\s+qualidade"); AV = re.compile(r"(?i)anos? de vida (ganh|salv)|\bAVG\b|\bLYG?\b|\bAV\b(?!A)|anos de vida(?!\s+ajust)")
def doc(f):
    i = f.name[:10]; L = []
    for n, p in enumerate(gzip.open(f, "rt", errors="replace").read().split("\f"), 1):
        if not OK.search(p) or not re.search(r"(?i)increment|RCEI|ICER|raz[ãa]o", p): continue
        ls = p.split("\n")
        for s in trios(p):
            T, V = s.pop("T"), s.pop("V"); q, c = abs(s["dq"]), abs(s["dc"]); qs = [t["v"] for t in T if t["d"] >= 1 and 0 < t["v"] <= 60 and abs(t["l"]-s["lq"]) <= 12]; cs = [t["v"] for t in V if abs(t["l"]-s["lc"]) <= 12]
            s["tot_q"] = any(abs(abs(a-b)-q) <= 1.5*10**-s["casas"] for a in qs for b in qs if a > b and b > 0 and a != q and b != q and abs(a) > q*.0); s["tot_c"] = any(abs(abs(a-b)-c) <= max(1.5, c*2e-4) for a in cs for b in cs if a > b and a != c and b != c)
            a = max(0, min(s["lq"], s["lc"], s["lx"])-8); b = max(s["lq"], s["lc"], s["lx"])+2; ctx = "\n".join(ls[a:b+1]); s["ctx_qaly"], s["ctx_av"] = bool(OK.search(ctx)), bool(AV.search(ctx)); s["ctx_rcei"] = bool(re.search(r"(?i)RCEI|ICER|raz[ãa]o|/ ?QALY|por QALY", ctx)); s["ctx_inc"] = bool(re.search(r"(?i)increment|∆|Δ", ctx)); s["linha_rcei"] = re.sub(r"\s+", " ", ls[s["lx"]])[:220]; L.append(dict(id=i, pagina=n, **s))
    return L
if __name__ == "__main__":
    fs = sorted(TX.glob("*.gz"))
    with Pool(3) as p: R = [x for L in p.imap_unordered(doc, fs, 20) for x in L]
    d = pd.DataFrame(R); d = d[d.ctx_qaly & d.ctx_rcei]; d["pontos"] = (d.linhas == 0)*3 + (d.linhas <= 3)*1 + d.tot_q*2 + d.tot_c*2 + d.ctx_inc*1 + (d.erro < .002)*1 - d.ctx_av*0; d.to_csv(D6/"trios_todos.csv.gz", index=False); print(len(d), d.id.nunique()); print(d.pontos.value_counts().sort_index().to_dict()); print(d[d.pontos >= 5].id.nunique(), d[d.linhas == 0].id.nunique())
