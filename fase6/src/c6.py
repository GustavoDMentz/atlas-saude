"""Fase VI: caminhos, leitura de números brasileiros e páginas do corpus. Fases anteriores são só lidas."""
import re, gzip, json, pathlib, unicodedata, sys
sys.dont_write_bytecode = True
F6 = pathlib.Path(__file__).resolve().parents[1]; RA = F6.parent; D6, D1, D2, D3, D4, D5 = F6/"data", RA/"data", RA/"fase2/data", RA/"fase3/data", RA/"fase4/data", RA/"fase5/data"
TX = RA/"acervo/texto/relatorio_final"
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
paginas = lambda i: gzip.open(TX/f"{i}.txt.gz", "rt", errors="replace").read().split("\f")
NUM = re.compile(r"(?<![\w.,/])([-–−]\s?)?(R\$\s*)?([-–−]\s?)?(\d{1,3}(?:[.\s]\d{3})+(?:,\d+)?|\d{1,3}(?:,\d{3})+\.\d+|\d+(?:[.,]\d+)?)(?![\w]|[.,]\d)(\s?%)?")
def numero(t):
    """'1.234,5' -> (1234.5, 1). Devolve valor e casas decimais. '40.000' é milhar; '0.125' é decimal."""
    t = re.sub(r"\s", "", t)
    if re.fullmatch(r"\d{1,3}(,\d{3})+\.\d+", t): return float(t.replace(",", "")), len(t.split(".")[1])
    if "," in t: a, b = t.rsplit(",", 1); return float(a.replace(".", "") + "." + b), len(b)
    if re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", t): return float(t.replace(".", "")), 0
    if "." in t: return float(t), len(t.split(".")[1])
    return float(t), 0
def tokens(pg):
    L = []
    for i, l in enumerate(pg.split("\n")):
        for m in NUM.finditer(l):
            if m.group(5): continue
            try: v, d = numero(m.group(4))
            except ValueError: continue
            L.append(dict(l=i, c=m.start(4), v=-v if m.group(1) or m.group(3) else v, d=d, rs=bool(m.group(2)), t=m.group(4)))
    return L
def trios(pg, jan=14):
    """(ΔC, ΔQ, RCEI) com RCEI = ΔC/ΔQ dentro do arredondamento de ΔQ. Exige proximidade em linhas."""
    T = tokens(pg); Q = [t for t in T if t["d"] >= 1 and 0.0005 <= abs(t["v"]) <= 40 and not t["rs"]]; V = [t for t in T if abs(t["v"]) >= 100 and not (1990 <= t["v"] <= 2040 and t["d"] == 0 and not t["rs"])]; S = []
    for q in Q:
        for c in V:
            if abs(c["l"]-q["l"]) > jan: continue
            r = c["v"]/q["v"]; tol = min(.05, max(.5*10**-q["d"]/abs(q["v"])*1.05, .002))
            for x in V:
                if x is c or abs(x["l"]-q["l"]) > jan or abs(x["l"]-c["l"]) > jan or abs(x["v"]) < 100: continue
                e = abs(abs(x["v"]) - abs(r))/abs(r)
                if e <= tol: S.append(dict(dc=c["v"], dq=q["v"], rcei=x["v"], erro=e, tol=tol, linhas=max(q["l"], c["l"], x["l"])-min(q["l"], c["l"], x["l"]), lq=q["l"], lc=c["l"], lx=x["l"], cq=q["c"], cc=c["c"], cx=x["c"], casas=q["d"], V=V, T=T))
    return S
