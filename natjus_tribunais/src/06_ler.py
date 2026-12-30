from nj import *
rx = re.compile(r"(?i)(equipe (?:t[ée]cnica|multi|do nat|é|de|atual)|compost[oa] por|composi[çc][ãa]o|cedid|cess[ãa]o|servidor(?:es)? (?:d[oae]|efetiv|ced)|\d+ ?(?:\([\w ]+\) )?(?:m[ée]dic|farmac[êe]ut|enfermeir|odont|nutricion|profission)|credencia|conv[êe]nio|termo de coopera|acordo de coopera|foi (?:criad|institu)|notas t[ée]cnicas (?:emitid|elaborad|produzid)|remunera|capacita|estrutura do nat|dedica[çc][ãa]o exclusiva)")
def ler(ks, mx=12, w=240):
    for k in ks:
        q = [p for p in AC.glob(k+".*") if p.suffix != ".txt"]
        if not q: print("\n##", k, "AUSENTE"); continue
        t = re.sub(r"\s+", " ", texto(q[0])); H = []
        for m in re.finditer(r"(?i)nat[- ]?jus|n[úu]cleo de apoio t[ée]cnico|\bNATS?\b", t):
            j = t[max(0, m.start()-w):m.end()+w]; n = len(rx.findall(j))
            if n: H.append((n, m.start(), j))
        H.sort(key=lambda x: -x[0]); vis = []; print("\n##", k, len(t))
        for n, i, j in H:
            if any(abs(i-v) < 2*w for v in vis): continue
            vis.append(i); print("·", j)
            if len(vis) >= mx: break
if __name__ == "__main__": ler(sys.argv[2:], int(sys.argv[1]))
