"""Listas PMVG (governo) da CMED: 1ª e 7ª planilha de cada período abril-março, mais a vigente."""
from c2 import *; import json
P = "https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/cmed/precos"; h = requests.get(P + "/anos-anteriores", headers=UA, timeout=90).text
i = [m.start() for m in re.finditer(r"2\)\s*(?:<[^>]+>|\s|&nbsp;)*Pre[çc]os", h)]; print("início da seção governo:", i, [re.sub(r"<[^>]+>", " ", h[k:k+300])[:120] for k in i]); s = h[i[0]: i[1] if len(i) > 1 else None]
per = list(re.finditer(r"Per[íi]odo de\s*(?:<[^>]+>|\s|&nbsp;)*abril/(\d\d)", s)); it, idx = [], []
for a, b in zip(per, per[1:] + [None]):
    bl = s[a.end(): b.start() if b else len(s)]; bl = re.split(r"3\)\s*(?:<[^>]+>|\s)*[A-Z]", bl)[0]
    x = [u for u, t in re.findall(r'<a[^>]+href="([^"]+@@download/file[^"]*)"[^>]*>(.*?)</a>', bl, re.S) if "XLS" in re.sub(r"<[^>]+>", "", t).upper()]
    for k in sorted({0, min(6, len(x) - 1)}) if x else []: n = f"pmvg_20{a.group(1)}_{k:02d}.bin"; u = x[k] if x[k].startswith("http") else "https://www.gov.br/" + x[k].lstrip("/"); it.append(("cmed", u, n)); idx.append(dict(arquivo=n, periodo=2000 + int(a.group(1)), ordem=k, n_listas=len(x), url=u))
v = re.search(r'href="([^"]*lista_pmvg[^"]*)"', requests.get(P, headers=UA, timeout=60).text)
if v: it.append(("cmed", "https://www.gov.br" + v.group(1), "pmvg_vigente.bin"))
json.dump(idx, open(D2 / "cmed_indice.json", "w"), indent=1); print(len(it), [(d["periodo"], d["n_listas"]) for d in idx if d["ordem"] == 0]); lote(it, 2)
