from nj import *
def sec(k, n=2300):
    q = [p for p in AC.glob(k+"*") if p.suffix != ".txt"]
    if not q: print("\n##", k, "AUSENTE"); return
    t = re.sub(r"\s+", " ", texto(q[0])); I = [m.start() for m in re.finditer(r"N[ÚU]CLEO DE APOIO T[ÉE]CNICO D[OE] (?:PODER )?JUDICI[ÁA]RIO", t)] or [m.start() for m in re.finditer(r"(?i)núcleo de apoio técnico", t)]
    if not I: print("\n##", q[0].name, "sem seção; palavras", len(t.split())); return
    rx = re.compile(r"(?i)\d+ m[ée]dic|farmac|comp[õo]e|composto|cedid|conv[êe]nio|quadro pr|credenc"); i = max(I, key=lambda a: len(rx.findall(t[a:a+n]))); print("\n##", q[0].name, "\n", t[i:i+n])
for k in sys.argv[1:]: sec(k)
