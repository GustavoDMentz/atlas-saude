"""Gabarito humano (um leitor, às cegas, sobre trecho do texto) x classificação congelada. C concedido, N negado, X processual/fora do escopo, ? trecho insuficiente."""
from c4 import *; import pandas as pd, math
A = dict(enumerate("C N C C N C X C C C C C C C C N C X C X N C C C C C N C N N ? C C N C ? C ? ? X C C C C C C C C C C C N C N C N C C N N X C C X X C C C C C".split(), 1))
# segunda amostra (inédita, após correção das regras), enriquecida em previstos "negado"
G2 = "C N C C N N C C C C C X X C ? C C N N X N C C C C ? C C C X C N C C N C N X C N C X N ? C C N X X C N N X N ? C X C X X C C C N C N"
G3 = "C X N C X C C X C C N C ? N ? N C X C N N C X X C N C X N C C C N C C N ? C C N ? N C ? X ? N N C N X C N N"   # terceira amostra, regras finais
Cz = dict(enumerate(G3.split(), 1))
Bz = dict(enumerate(G2.split(), 1))
def w(k, n): z = 1.96; p = k / n; a = 1 + z*z/n; c = (p + z*z/2/n)/a; h = z*math.sqrt(p*(1-p)/n + z*z/4/n/n)/a; return f"{k}/{n} = {p:.2f} ({c-h:.2f}-{c+h:.2f})"
def av(letra, G):
    s = pd.read_csv(D4 / f"amostra_teste_{letra}.csv"); d = pd.read_parquet(D4 / "decisoes.parquet").drop_duplicates("uid").set_index("uid"); s["ref"] = [G[i] for i in range(1, len(s) + 1)]; s["pred"] = [d.acesso.get(u) for u in s.uid]; s["via"] = [d.via.get(u) for u in s.uid]; s["mt"] = [bool(d.merito_alvo.get(u)) for u in s.uid]; return s
if __name__ == "__main__":
    s = av("a", A); s.to_csv(D4 / "validacao_a.csv", index=False); v = s[s.ref.isin(["C", "N"])]; m = v[v.pred.notna()]; ok = (m.pred.str[0].str.upper() == m.ref)
    print("acerto", w(int(ok.sum()), len(m)), "| cobertura", w(len(m), len(v)), "| fora do escopo", w(int((s.ref == "X").sum()), int((s.ref != "?").sum()))); print("taxa real", w(int((v.ref == "C").sum()), len(v)), "taxa prevista", w(int((m.pred == "concedido").sum()), len(m))); print(pd.crosstab(v.ref, v.pred.fillna("sem classe"))); print("não classificados reais:", v[v.pred.isna()].ref.value_counts().to_dict()); print(m[~ok].drop(columns="uid").to_string()); print("X classificados como:", s[s.ref == "X"].pred.value_counts(dropna=False).to_dict())
    for nm, GG in (("b", Bz), ("c", Cz)):
        b = av(nm, GG); b.to_csv(D4 / f"validacao_{nm}.csv", index=False); print(f"\n== AMOSTRA {nm.upper()}"); print(pd.crosstab(b.ref, b.pred.fillna("sem classe")))
        m = b[b.ref.isin(["C", "N"]) & b.pred.notna()]; vpC = w(int(((m.pred == "concedido") & (m.ref == "C")).sum()), int((m.pred == "concedido").sum())); vpN = w(int(((m.pred == "negado") & (m.ref == "N")).sum()), int((m.pred == "negado").sum())); print("VP concedido", vpC, "| VP negado", vpN); print(m[m.pred.str[0].str.upper() != m.ref].drop(columns="uid").to_string())
        pc = m[m.pred == "concedido"]; pn = m[m.pred == "negado"]; u = b[b.pred.isna() & b.ref.isin(["C", "N"])]
        json.dump(dict(vp_concedido=[int((pc.ref == "C").sum()), len(pc)], vp_negado=[int((pn.ref == "N").sum()), len(pn)], sem_classe_concedido=[int((u.ref == "C").sum()), len(u)], fora_escopo_prev_negado=[int(((b.pred == "negado") & (b.ref == "X")).sum()), int((b.pred == "negado").sum())], fora_escopo_prev_concedido=[int(((b.pred == "concedido") & (b.ref == "X")).sum()), int((b.pred == "concedido").sum())]), open(D4 / "res_validacao_textos.json", "w"), indent=1); print(open(D4 / "res_validacao_textos.json").read())
