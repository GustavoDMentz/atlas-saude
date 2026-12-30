"""Relatórios com RCEI/QALY conhecida (Fase I) e sem trio: (T) totais por braço na mesma tabela; (S) ΔQALY declarado em frase -> ΔC reconstruído. Origem de cada componente fica marcada."""
from c6 import *; import pandas as pd, numpy as np
b = pd.read_csv(D6/"base_candidata.csv"); ok = set(b[b.classe.str[0].isin(["A","B"])].id); r = pd.read_csv(D1/"relatorios_parametros.csv"); r = r[r.rcei_qaly.notna() & ~r.id.isin(ok)]; L = []
D = r"(\d{1,2}[.,]\d{1,5})"; FR = [rf"(?i){D}\s*(?:anos? de vida ajustad\w+ (?:pel|por)\w* qualidade|QALYs?|AVAQs?)\s*(?:incrementa\w+|ganhos?|adiciona\w+)", rf"(?i)(?:ganho|efetividade|benef[íi]cio|utilidade|increment\w+)[^.;R$%]{{0,60}}?(?:incremental)?[^.;R$%]{{0,40}}?(?:de|=|:)\s*\+?{D}\s*(?:QALYs?|AVAQs?|anos? de vida ajustad)", rf"(?i)(?:QALYs?|AVAQs?)\s*incrementa\w+[^.;R$%\d]{{0,40}}{D}"]
for x in r.itertuples():
    pg = paginas(x.id); R = x.rcei_qaly; ach = None; cand = [i for i in range(len(pg)) if re.search(r"(?i)QALY|AVAQ|ajustad", pg[i])]
    alvo = [i for i in cand if any(abs(t["v"]/R-1) < 5e-4 for t in tokens(pg[i]))]
    for i in sorted(set(alvo) | {j for i in alvo for j in (i-1, i+1) if j in cand}):          # T: linhas com custo e QALY totais
        por = {}
        for t in tokens(pg[i]): por.setdefault(t["l"], []).append(t)
        P = [(l, c["v"], q["v"], q["d"]) for l, T in por.items() for c in T if c["v"] >= 100 for q in T if q["d"] >= 2 and 0 < q["v"] <= 60 and not q["rs"]]
        for a in P:
            for z in P:
                if a[0] == z[0] or abs(a[0]-z[0]) > 8 or a[2] <= z[2]: continue
                dq, dc = a[2]-z[2], a[1]-z[1]; tol = min(.03, 10**-a[3]/dq)
                if dq < 3*10**-a[3]: continue
                if dc and abs(dc/dq/R-1) <= tol and (ach is None or tol < ach[-1]): ach = ("T: totais por braço", i+1, dc, dq, R, a[1], z[1], a[2], z[2], tol)
    if not ach and False:   # modo S desativado: a validação 1 mostrou que não prova o mesmo cenário
        for i in sorted(cand, key=lambda i: (i not in alvo, abs(i+1-x.rcei_qaly_pagina))):
            if abs(i+1-x.rcei_qaly_pagina) > 12 and i not in alvo: continue
            t = re.sub(r"\s+", " ", pg[i]); pos = [m.start() for m in NUM.finditer(t) if not m.group(5) and abs(numero(m.group(4))[0]/R-1) < 5e-4]; V = [numero(m.group(1))[0] for f in FR for m in re.finditer(f, t) if any(abs(m.start()-q) < 350 for q in pos)]; V = [v for v in V if 0 < v <= 30]
            if V and len(set(V)) == 1: ach = ("S: ΔQALY em frase, ΔC reconstruído", i+1, V[0]*R, V[0], R, np.nan, np.nan, np.nan, np.nan, np.nan); break
    if ach: L.append(dict(zip(["origem","pagina","dc","dq","rcei","c1","c0","q1","q0","tol"], ach), id=x.id))
d = pd.DataFrame(L); d.to_csv(D6/"reconstruidos.csv", index=False); print(len(r), "sem trio;", d.origem.value_counts().to_dict()); print(d.sample(min(22, len(d)), random_state=5)[["id","origem","pagina","dc","dq","rcei","c1","c0","q1","q0"]].round(3).to_string())
