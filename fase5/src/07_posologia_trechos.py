"""Trechos de posologia nos relatórios finais da CONITEC, com relatório e página, para leitura humana. Não codifica nada sozinho."""
from c5 import *; import glob, sys as s
M = {k: k for k in "eculizumabe onasemnogeno atalureno vosoritida elexacaftor alfagalsidase nusinersena risdiplam burosumabe metreleptina nintedanibe pirfenidona rituximabe dupilumabe omalizumabe ocrelizumabe ranibizumabe ustequinumabe pembrolizumabe canabidiol teriparatida denosumabe riociguate nivolumabe rivaroxabana liraglutida belimumabe lenalidomida abiraterona aflibercepte semaglutida delandistrogeno".split()}
M["alfagalsidase"] = "alfagalsidase|agalsidase"; M["onasemnogeno"] = "onasemnoge"
T = RA/"acervo/texto"; L = []
fs = sorted(glob.glob(str(T/"**/*"), recursive=True)); fs = [f for f in fs if pathlib.Path(f).is_file()]
for f in fs:
    b = open(f, "rb").read(); t = (gzip.decompress(b) if f.endswith("gz") else b).decode("utf8", "replace"); pg = t.split("\f"); cab = sa(" ".join(pg[:3])[:6000])
    for k, r in M.items():
        if not re.search(r, cab): continue
        for i, p in enumerate(pg):
            for m in re.finditer(r"(?i)posologia[^\n]{0,80}[:\n]|esquema posol[óo]gico|dose recomendada", p):
                x = re.sub(r"\s+", " ", p[m.start():m.start() + 650])
                if re.search(r"\d\s*(mg|mcg|µg|vg|UI|mL)", x): L.append((k, pathlib.Path(f).name, i + 1, x)); break
import csv
with open(D5/"posologia_trechos.csv", "w", newline="") as g: w = csv.writer(g); w.writerow(["medicamento", "arquivo", "pagina", "trecho"]); w.writerows(L)
v = {}
for k, f, i, x in L:
    v.setdefault(k, []); 
    if len(v[k]) < 3 and f not in [q[0] for q in v[k]]: v[k].append((f, i, x))
for k in M:
    print("##", k, sum(l[0] == k for l in L))
    for f, i, x in v.get(k, []): print("  -", f[:50], "p", i, x[:430])
