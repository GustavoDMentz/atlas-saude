"""Componente farmacêutico do custo: linha com 3 valores (tecnologia, comparador, diferença) cuja diferença fecha, na página do caso-base ou vizinhas, com rótulo de medicamento/tecnologia/aquisição. Aceita só se 0 < D e a tabela contém o ΔC do caso-base."""
from c6 import *; import pandas as pd
x = pd.read_csv(D6/"base_economica.csv"); L = []
ROT = r"medicament|aquisi|farmac|tecnologia|interven|droga|tratamento|reposicao|custo (com|d[oa])"; NAO = r"administra|acompanh|monitor|evento|total|adverso|hospital|consulta|exame|subsequente|progress|suporte|qaly|avaq|anos"
for z in x[x.tipo.eq("Medicamento") | x.tipo.isna()].itertuples():
    pg = paginas(z.id); nome = [w[:6] for w in re.findall(r"[a-z]{6,}", sa(z.tecnologia)) if w not in ("tratamento","associado")]
    for k in (z.pagina, z.pagina+1, z.pagina-1):
        k = int(k)
        if not 1 <= k <= len(pg): continue
        T = tokens(pg[k-1]); ls = pg[k-1].split("\n")
        if not any(abs(abs(t["v"])-abs(z.dc)) <= max(1.01, abs(z.dc)*1e-4) for t in T): continue
        por = {}
        for t in T: por.setdefault(t["l"], []).append(t["v"])
        for l, V in por.items():
            s = sa(ls[l]); V = V[-3:]
            if len(V) < 3 or re.search(NAO, s) or not (re.search(ROT, s) or any(n in s for n in nome)): continue
            a, b, d = V
            if a > 0 and b >= 0 and abs((a-b)-d) <= max(1.01, a*2e-4) and abs(d) <= abs(z.dc)*3: L.append(dict(id=z.id, tecnologia=z.tecnologia, pagina=k, rotulo=re.sub(r"\s+", " ", ls[l]).strip()[:90], farm_tec=a, farm_comp=b, farm_inc=d, dc=z.dc, share=d/z.dc))
d = pd.DataFrame(L).drop_duplicates(["id","farm_inc"]); d.to_csv(D6/"componente_farmaceutico.csv", index=False); print(len(d), d.id.nunique()); print(d[["id","tecnologia","rotulo","farm_inc","dc","share"]].round(2).to_string(max_colwidth=62))
