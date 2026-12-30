"""Etapa 2: estados e capitais. Fonte de recursos, subfunção e poder das sentenças; dotação inicial x final por grupo; fora da Saúde; série até 2026."""
from c7 import *; import pandas as pd
UF = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(), "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split())); L = []
for z in sorted((BR/"msc").glob("*.gz")):
    c, e, p = z.name.split(".")[0].split("_"); J = json.loads(gzip.open(z).read())
    for ct, fu, sf, nd, fo, nc, po, v in J["d"]: L.append((c, e, int(p[:4]), int(p[4:]), ct, fu, sf, nd, fo, po, v*(1 if nc == ("D" if c == "c5" else "C") else -1)))
d = pd.DataFrame(L, columns="cl ente ano mes conta fu sf nd fo po v".split()); d["uf"] = d.ente.map(UF).fillna(d.ente); print(d.groupby(["cl","ano","mes"]).ente.nunique().to_string())
x = d[d.cl.eq("c6")&d.conta.str.startswith("6221304")]; s = x[x.nd.str[4:6].eq("91")]      # pago
S = s[s.fu.str.startswith("10")]; O = s[~s.fu.str.startswith("10")]
t = pd.DataFrame({"saude": x[x.fu.str.startswith("10")].groupby(["uf","ano","mes"]).v.sum(), "sent_saude": S.groupby(["uf","ano","mes"]).v.sum(), "sent_fora": O.groupby(["uf","ano","mes"]).v.sum()}).fillna(0).div(1e6).round(1).reset_index(); t.to_csv(D7/"estados_capitais_sentencas.csv", index=False)
y = t[t.uf.isin(UF.values())]; print(y[y.mes.eq(12)&y.ano.eq(2024)].sort_values("sent_saude", ascending=False).to_string()); print("CAPITAIS"); print(t[~t.uf.isin(UF.values())].sort_values("sent_saude", ascending=False).to_string()); print(y[y.mes.eq(10)].pivot_table(index="uf", columns="ano", values="sent_saude").round(0).to_string())
# fonte de recursos (Fase V tem fonte nos arquivos de 2023-25)
F = []
for z in sorted(pathlib.Path("/mnt/dados_linux/datasets/atlas/fase5/bruto/msc").glob("*.gz")):
    _, u, a = z.name.split(".")[0].split("_")
    for r in json.loads(gzip.open(z).read()):
        n = str(r["natureza_despesa"])
        if str(r["conta_contabil"]).startswith("6221304") and n[:2]=="33": F.append((UF[u], int(a), str(r["fonte_recursos"]), str(r["subfuncao"]), n[2:4], n[4:6], r["valor"]*(1 if r["natureza_conta"]=="C" else -1)))
f = pd.DataFrame(F, columns="uf ano fo sf mod el v".split()); g = f[f.el.eq("91")]; f["f3"] = f.fo.str[-3:]; g = f[f.el.eq("91")]
nome = {"500":"recursos próprios (impostos)","501":"outros não vinculados","600":"SUS federal, custeio","621":"SUS estadual","659":"outros vinculados à saúde"}; w = g.groupby(["ano","f3"]).v.sum().unstack(0).div(1e6).round(0).sort_values(2025, ascending=False).head(8); w["nome"] = w.index.map(nome); print(w.to_string())
g.groupby(["uf","ano","f3","sf"]).v.sum().reset_index().to_csv(D7/"sentencas_estados_fonte.csv", index=False)
print(g[g.ano.eq(2025)].groupby("sf").v.sum().div(1e6).round(0).sort_values(ascending=False).head(6).to_dict())
# medicamentos: elementos 30/32 na subfunção 303 como registro alternativo
q = f[f.ano.eq(2025)&f.sf.eq("303")].groupby(["uf","el"]).v.sum().unstack(fill_value=0).div(1e6).round(0); print(q[[c for c in ("30","32","91","39","41","92","93") if c in q]].to_string())
# dotação: classe 5 inicial (522110) x adicional/redução (52212, 52213, 52219)
k = d[d.cl.eq("c5")]; print(k.conta.str[:7].value_counts().head(14).to_dict())
