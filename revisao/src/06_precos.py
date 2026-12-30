"""Ataques aos achados de preço: entrada de concorrente, Ministério x demais (ICMS), volume, queda real 2022-2026."""
import sys; sys.path.insert(0, "artigo_piloto/src"); sys.argv = ["x"]
from ca import *; import duckdb, warnings; warnings.filterwarnings("ignore")
modo = "e"
src = (AP/"src/02_evento.py").read_text().split("w = cel(adm)")[0].replace("modo = sys.argv[1]", "modo=''"); exec(src)
def med(w, lim=(3, 3), por="item"):
    e, _ = ajuste(w); m = ~np.isnan(e)&w.rel.between(*lim).values; r = e[m]
    if por == "s": r = pd.Series(r).groupby(w.s[m].values).mean()
    return 100*(np.exp(np.mean(r))-1), len(np.unique(w.s[m]))
w = cel(adm); print("A. efeito no ano 3 | base:", med(w)); print("   média por substância (peso igual):", med(w, por="s")); e, _ = ajuste(w); m = ~np.isnan(e)&(w.rel == 3).values; r = pd.Series(e[m]).groupby(w.s[m].values).mean(); print("   mediana entre substâncias:", round(100*(np.exp(r.median())-1), 1), "| com queda:", round(100*(r < 0).mean()), "% de", len(r))
k = w[m].assign(e=e[m]); sh = k.s.value_counts(normalize=True); print("   concentração: 5 substâncias somam", round(100*sh.head(5).sum()), "% das células do ano 3")
# mesmo comprador-item
a = adm.copy(); cols = set(a.columns); print("   anos do efeito:", w[m].ano.value_counts().sort_index().to_dict())
g = w[~w.ano.between(2017, 2019)]; print("   sem 2017-2019:", med(g)); print("   só entradas até 2016:", med(w[w.a2.isna()|(w.a2 <= 2016)]), " a partir de 2018:", med(w[w.a2.isna()|(w.a2 >= 2018)]))
b2 = w[w.a2.isna()|w.s.isin(w[(w.rel < 0)].s.unique())]; print("   com pré-período observado:", med(b2)); n = w[w.a2.notna()].groupby("s").rel.agg(["min","max"]); print("   substâncias tratadas:", len(n), "com pré e com ano>=3:", int(((n["min"] < 0)&(n["max"] >= 3)).sum()))
# composição: painel fechado de itens presentes antes e no ano 3
it = w[w.rel == 3].item.unique(); it2 = w[w.item.isin(it)&(w.rel < 0)].item.unique(); f = w[w.a2.isna()|w.item.isin(it2)]; print("   só itens vistos antes E no ano 3:", med(f))
z = pd.read_csv("artigo_piloto/data/evento_robusto.csv"); print(z[z.chave.astype(str).eq("3")][["amostra","efeito_pct","lo","hi","substancias"]].round(1).to_string(index=False))
