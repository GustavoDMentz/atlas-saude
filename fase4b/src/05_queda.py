"""Queda das concessões em SP e RS: série trimestral ponderada por data de AJUIZAMENTO, com o mesmo tempo de observação, e ajuste por composição e vara. Descritivo, sem atribuição causal."""
import sys, importlib.util, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; sys.path.insert(0, "/mnt/dados_linux/projetos/atlas/fase4/src")
import c4; from c4 import *; import pandas as pd, numpy as np, statsmodels.formula.api as smf
c4.D4 = D = pathlib.Path(__file__).resolve().parents[1] / "data"
s = importlib.util.spec_from_file_location("p7", F4 / "src/07_probabilidades.py"); pr = importlib.util.module_from_spec(s); s.loader.exec_module(pr)
d = pr.base(); d = d[d.trib.isin(["tjrs", "tjsp"])].copy(); d["tri"] = d.aj.dt.to_period("Q").astype(str); f = lambda v: f"{v['p']:.0%} ({v['lo']:.0%}-{v['hi']:.0%}) {v['n']}" if v["n"] else "-"
d["t90"] = d.tut_dec & d.dias_tut.between(0, 90); d["s365"] = d.mer & d.dias_sent.between(0, 365); R = []
for (t, q), g in d.groupby(["trib", "tri"]):
    a, b = g[g.t90 & (g.seg >= 90)], g[g.s365 & (g.seg >= 365)]
    R.append(dict(trib=t, tri=q, n=len(g), lim90=f(pr.w(a.tut_ok, a.peso)), sent365=f(pr.w(b.suc, b.peso)), je=round(np.average(g.grau == "JE", weights=g.peso), 2), nao_padron=round(np.average(g.nao_padron, weights=g.peso), 2), onco=round(np.average(g.onco, weights=g.peso), 2), classe436=round(np.average(g.classe == 436, weights=g.peso), 2)))
R = pd.DataFrame(R); R.to_csv(D / "queda_trimestral.csv", index=False); print(R.to_string(index=False))
d["per"] = np.select([d.aj < "2023-01-01", d.aj < "2024-01-01", d.aj < "2024-09-19", d.aj < "2025-07-01"], ["a19_22", "b23", "c24_pre", "d_set24_jun25"], "e_jul25_")
for t, g in d.groupby("trib"):
    for y, m in (("tut_ok", g.t90 & (g.seg >= 90)), ("suc", g.s365 & (g.seg >= 365))):
        x = g[m].copy(); x["y"] = x[y].astype(float); x = x[x.org.map(x.org.value_counts()) >= 5]
        for n, fm in (("bruto", "y~C(per, Treatment('c24_pre'))"), ("composição", "y~C(per, Treatment('c24_pre'))+nao_padron+padron+onco+trat_hosp+menor+C(grau)"), ("composição+vara", "y~C(per, Treatment('c24_pre'))+nao_padron+padron+onco+trat_hosp+menor+C(grau)+C(org)")):
            r = smf.wls(fm, x, weights=x.peso).fit(cov_type="cluster", cov_kwds={"groups": x.org.values}); print(t, y, n, len(x), {k.split("T.")[1][:-1]: f"{r.params[k]*100:+.0f} ({r.conf_int().loc[k, 0]*100:+.0f};{r.conf_int().loc[k, 1]*100:+.0f})" for k in r.params.index if "per" in k})
# mês da DECISÃO liminar (até 90 dias do ajuizamento) e datas falsas: maior queda entre 6 meses antes e 6 depois em qualquer mês fora da janela real
print("\npor mês da decisão liminar"); M = {}
for t, g in d[d.t90].groupby("trib"):
    g = g.assign(mm=g.tut_data.dt.to_period("M")); g = g[(g.tut_data >= "2019-07-01") & (g.tut_data < "2026-10-01")]; x = g[g.mm >= "2024-03"]; x = x[x.mm <= "2025-06"]
    print(t, {str(m): f"{pr.w(k.tut_ok, k.peso)['p']:.0%} n{len(k)}" for m, k in x.groupby("mm")}); D6 = {}
    for m in pd.period_range("2020-01", "2026-03", freq="M"):
        a, b = g[(g.mm < m) & (g.mm >= m - 6)], g[(g.mm >= m) & (g.mm < m + 6)]
        if min(len(a), len(b)) >= 60: D6[str(m)] = pr.w(b.tut_ok, b.peso)["p"] - pr.w(a.tut_ok, a.peso)["p"]
    s = pd.Series(D6).sort_values(); fora = s[[not "2024-04" <= i <= "2025-04" for i in s.index]]; print(t, "maiores quedas:", s.head(4).round(2).to_dict(), "| out/2024:", round(D6.get("2024-10", np.nan), 2), "| pior data falsa:", fora.head(1).round(2).to_dict(), "de", len(fora))
