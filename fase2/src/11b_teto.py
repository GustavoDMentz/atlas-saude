"""Valida o vínculo CMED por nome e dose e classifica preço x teto. Saída: data/aquisicoes_teto.parquet (mesma ordem de linhas de aquisicoes.parquet)."""
from c2 import *; import pandas as pd, numpy as np
# --- coerência de dose entre CATMAT e apresentação CMED (valida o registro informado) e classe do excedente
def doses(s):
    s = sa(s).replace(",", "."); s = re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "", s); r = set()
    for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(mg|mcg|g|ui|%|meq)?", s):
        v = float(n); r.add(round(v, 4)); 
        if u == "g": r.add(round(v * 1000, 4))
        if u == "mcg": r.add(round(v / 1000, 4))
        if u == "%": r.add(round(v * 10, 4))
    return r
d = pd.read_parquet(D2 / "aquisicoes.parquet", columns=["descricao", "apresentacao", "substancia", "razao_teto", "n_unid", "comparavel_cmed"]); d["linha"] = np.arange(len(d)); k = d[["descricao", "apresentacao", "substancia"]].dropna().drop_duplicates()
def coer(a, p, s):
    x, y = doses(a.split(",", 1)[1] if "," in a else a), doses(re.split(r"\b(?:CT|CX|FR|BL|FA|AMP)\b", p)[0]); dose = bool(x & y) if x and y else None
    t = {w[:6] for w in re.findall(r"[a-z]{5,}", sa(s))}; nome = any(w in sa(a) for w in t) if t else None; return dose, nome
r = [coer(*v) for v in k.values]; k["dose_ok"] = [z[0] for z in r]; k["nome_ok"] = [z[1] for z in r]; d = d.merge(k, how="left", on=["descricao", "apresentacao", "substancia"])
d["vinculo_cmed_ok"] = d.comparavel_cmed & d.nome_ok.eq(True) & ~d.dose_ok.eq(False)
rz, cx = d.razao_teto, d.razao_teto / d.n_unid
d["classe_teto"] = np.select([~d.vinculo_cmed_ok | rz.isna(), rz <= 1.05, (rz > 3) & (d.n_unid >= 4) & cx.between(.1, 1.3), rz <= 3], ["não comparável", "dentro do teto (±5%)", "provável preço da embalagem", "acima do teto (1,05–3×)"], "acima de 3× (não explicado)")
d[["linha", "nome_ok", "dose_ok", "vinculo_cmed_ok", "classe_teto"]].astype({"nome_ok": "boolean", "dose_ok": "boolean", "classe_teto": "category"}).to_parquet(D2 / "aquisicoes_teto.parquet", index=False)
c = d[d.comparavel_cmed]; print("comparáveis", len(c), "nome coerente", round(float(c.nome_ok.eq(True).mean()), 3), "dose divergente", round(float(c.dose_ok.eq(False).mean()), 3), "vínculo ok", round(float(c.vinculo_cmed_ok.mean()), 3)); print(d[d.vinculo_cmed_ok].classe_teto.value_counts(normalize=True).round(4).to_string())
