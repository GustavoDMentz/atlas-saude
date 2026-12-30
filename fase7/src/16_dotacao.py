"""Etapa 2b: quem ganhou e quem perdeu dotação na saúde de cada estado (classe 5): inicial x atualizada, por grupo. Associação contábil (classe C/D), não origem comprovada."""
from c7 import *; import pandas as pd
UF = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(), "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split())); L = []; N0 = []
for z in sorted((BR/"msc").glob("c5_*.gz")):
    _, e, p = z.name.split(".")[0].split("_")
    for ct, fu, sf, nd, fo, nc, po, v in json.loads(gzip.open(z).read())["d"]:
        if not fu.startswith("10") or ct.startswith("52213"): continue          # 52213 repete os créditos por origem
        s = v*(1 if nc == "D" else -1); g = "sentenças" if nd[4:6]=="91" else "investimentos" if nd[:1]=="4" else "pessoal" if nd[:1]=="3" and nd[1:2]=="1" else "assist. farmacêutica" if sf=="303" else "atenção básica" if sf=="301" else "vigilância" if sf in ("304","305") else "hospitalar" if sf=="302" else "outros"
        if ct.startswith("52211"): N0.append((UF[e], int(p[:4]), s*(nd[4:6] in ("00","")), s))   # estados que não detalham por elemento saem da tabela
        L.append((UF[e], int(p[:4]), g, ct.startswith("5221101") or ct.startswith("5221102"), s))
d = pd.DataFrame(L, columns="uf ano grupo ini v".split()); t = d.groupby(["uf","ano","grupo"]).apply(lambda x: pd.Series(dict(inicial=x.v[x.ini].sum()/1e6, atual=x.v.sum()/1e6)), include_groups=False).reset_index(); t["var"] = t.atual-t.inicial; t.to_csv(D7/"dotacao_estados.csv", index=False)
j = t[t.grupo.eq("sentenças")].set_index(["uf","ano"]); det = {k: v for k, v in pd.DataFrame(N0, columns=["uf","ano","sem","tot"]).groupby(["uf","ano"])[["sem","tot"]].sum().pipe(lambda x: x["sem"]/x["tot"]).items()}; j = j[[det.get(k, 1) < .5 for k in j.index]]; T = t.groupby(["uf","ano"])[["inicial","atual","var"]].sum(); r = j[["inicial","atual","var"]].join(T["var"].rename("var_total")); neg = t[(t["var"] < 0)&t.grupo.ne("sentenças")].groupby(["uf","ano"]).apply(lambda x: "; ".join(f"{a} {b:.0f}" for a, b in x.sort_values("var")[["grupo","var"]].head(3).values), include_groups=False).rename("perderam"); r = r.join(neg); r.to_csv(D7/"dotacao_sentencas_estados.csv"); print(r[(r.atual > 20)|(r["var"].abs() > 20)].round(0).to_string())
