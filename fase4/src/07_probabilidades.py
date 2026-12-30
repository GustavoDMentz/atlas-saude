"""Probabilidades por processo (amostra DataJud ponderada). Cada taxa traz seu denominador. Processos pendentes entram como censurados na incidência acumulada (Aalen-Johansen)."""
from c4 import *; import pandas as pd, numpy as np, statsmodels.api as sm, warnings; warnings.filterwarnings("ignore")
UFR = dict(N="ac am ap pa ro rr to", NE="al ba ce ma pb pe pi rn se", CO="dft go ms mt", SE="es mg rj sp", S="pr rs sc"); REG = {"tj" + u: r for r, us in UFR.items() for u in us.split()}
FIM = pd.Timestamp("2026-12-23"); STF = pd.Timestamp("2024-09-19"); rng = np.random.default_rng(4)
def base():
    d = pd.read_parquet(D4 / "processos.parquet"); n0 = len(d); d = d[~d.exec_autonoma & d.aj.notna()].copy(); d["ramo"] = np.where(d.trib.str.startswith("trf"), "Federal", "Estadual"); d["regiao"] = d.trib.map(REG).fillna("JF"); d["aa"] = d.aj.dt.year; d["peso"] = d.peso.fillna(1)
    d["suc"] = d.sent.isin(["proc", "parc"]); d["mer"] = d.sent.notna(); d["seg"] = (FIM - d.aj).dt.days; d["tut_dec"] = d.tut1.notna(); d["tut_ok"] = d.tut1.isin(["sim", "parcial"]) ; print("processos", n0, "->", len(d), "sem execuções autônomas"); return d
def w(y, p):
    """proporção ponderada, IC 95% de Wilson com n efetivo"""
    y, p = np.asarray(y, float), np.asarray(p, float); n = len(y)
    if n == 0: return dict(p=np.nan, lo=np.nan, hi=np.nan, n=0)
    q = (y * p).sum() / p.sum(); ne = p.sum() ** 2 / (p ** 2).sum(); z = 1.96; a = 1 + z*z/ne; c = (q + z*z/2/ne)/a; h = z*np.sqrt(q*(1-q)/ne + z*z/4/ne/ne)/a; return dict(p=q, lo=c-h, hi=c+h, n=n)
def linha(g):
    r = {}; c = g[g.seg >= 730]   # ao menos 24 meses de observação
    def add(k, y, m): v = w(y[m], g.peso[m]); r.update({k: v["p"], k + "_lo": v["lo"], k + "_hi": v["hi"], k + "_n": v["n"]})
    add("tutela_decidida", g.tut_dec, slice(None) if False else g.index); m = g.index[g.tut_dec]; add("tutela_concedida", g.tut_ok, m); m = g.index[g.mer]; add("procedencia", g.suc, m); add("proced_integral", g.sent.eq("proc"), m)
    m = c.index; add("exito_ajuizada", g.suc, m); add("sem_merito", g.sem_merito.notna() & ~g.mer, m); add("acordo", g.acordo.notna() & ~g.mer, m); add("obito", g.obito.notna(), m); add("sem_resultado", ~g.mer & g.sem_merito.isna() & g.acordo.isna(), m); add("algum_deferimento", g.suc | g.tut_alguma, m)
    r["limite_inf"], r["limite_sup"] = r["exito_ajuizada"], r["exito_ajuizada"] + r["sem_resultado"]
    for nm, s in (("reforma_favoravel", ["proc", "parc"]), ("reforma_desfavoravel", ["improc"])): m = g.index[g.sent.isin(s) & g.g2.isin(["g2_prov", "g2_parc", "g2_nao"])]; add(nm, g.g2.isin(["g2_prov"] if s[0] == "proc" else ["g2_prov", "g2_parc"]), m)
    r["dias_tutela"] = g.dias_tut[(g.dias_tut >= 0)].median(); r["dias_sentenca"] = g.dias_sent[(g.dias_sent >= 0)].median(); r["n"] = len(g); return pd.Series(r)
def cif(g, H=(180, 365, 730, 1095)):
    """incidência acumulada: 1 êxito, 2 improcedência, 3 extinção sem mérito/acordo; censura na última atualização"""
    t1 = g.sent_data; ex = g[["sem_merito", "acordo"]].min(axis=1); ev = np.where(g.mer & (t1 <= ex.fillna(FIM + pd.Timedelta(days=1))), np.where(g.suc, 1, 2), np.where(ex.notna(), 3, 0)); fim = pd.Series(np.where(ev == 3, ex, np.where(ev > 0, t1, g.atual.clip(upper=FIM).fillna(FIM))), index=g.index)
    fim = pd.to_datetime(fim); t = (fim - g.aj).dt.days.clip(lower=0).values; p = g.peso.values; o = np.argsort(t); t, ev, p = t[o], ev[o], p[o]; R = p[::-1].cumsum()[::-1]; S = 1.0; F = {1: 0., 2: 0., 3: 0.}; out = {}; H = list(H); u, ini = np.unique(t, return_index=True); ini = np.append(ini, len(t))
    for i, x in enumerate(u):
        while H and x > H[0]: out[H.pop(0)] = dict(F)
        a, b = ini[i], ini[i + 1]; r = R[a]; dd = {k: p[a:b][ev[a:b] == k].sum() for k in F}
        for k in F: F[k] += S * dd[k] / r
        S *= 1 - sum(dd.values()) / r
    for h in H: out[h] = dict(F)
    return out
if __name__ == "__main__":
    d = base(); T = d.groupby("trib").apply(linha, include_groups=False); T["cobertura_total"] = d.drop_duplicates(["trib", "ano"]).groupby("trib").total_celula.sum(); T["ramo"] = ["Federal" if t.startswith("trf") else "Estadual" for t in T.index]; T["regiao"] = [REG.get(t, "JF") for t in T.index]; T.round(4).to_csv(D4 / "prob_tribunal.csv")
    R = {"n_processos": len(d), "tribunais": int(d.trib.nunique())}
    for k, m in (("Brasil", d.index), ("Estadual", d.index[d.ramo == "Estadual"]), ("Federal", d.index[d.ramo == "Federal"])): x = d.loc[m]; R[k] = {a: (None if b != b else round(float(b), 4)) for a, b in linha(x).items()}; R[k]["cif"] = {str(h): {str(a): round(b, 3) for a, b in v.items()} for h, v in cif(x).items()}
    for r, g in d.groupby("regiao"): R["reg_" + r] = {a: (None if b != b else round(float(b), 4)) for a, b in linha(g).items()}
    C = {t: cif(g) for t, g in d.groupby("trib")}; pd.DataFrame({t: {f"{n}_{h}": v[h][k] for h in v for k, n in ((1, "exito"), (2, "improc"), (3, "sem_merito"))} for t, v in C.items()}).T.round(3).to_csv(D4 / "incidencia_tribunal.csv")
    # concentração: peso da maior vara e taxa sem ela
    cv = {}
    for t, x in d[d.mer].groupby("trib"):
        if len(x) < 40: continue
        o = x.org.value_counts(); a = x.org == o.index[0]; cv[t] = dict(fatia=round(float(o.iloc[0] / len(x)), 3), maior=w(x.suc[a], x.peso[a]), demais=w(x.suc[~a], x.peso[~a]), varas=int(len(o)))
    R["concentracao"] = cv
    # tutela x sentença
    x = d[d.mer & d.tut_dec]; R["sentenca_por_tutela"] = {k: w(x.suc[x.tut1 == k], x.peso[x.tut1 == k]) for k in ("sim", "parcial", "nao")}
    # viés de classe (errata da Fase III)
    EX = {156, 12078, 157, 12246, 1111, 1114, 1116}; m = d[d.mer]; R["vies_classe"] = {r: dict(todas=w(g.suc, g.peso), sem_execucao=w(g.suc[~g.classe.isin(EX)], g.peso[~g.classe.isin(EX)])) for r, g in m.groupby("ramo")}
    json.dump(R, open(D4 / "res_prob.json", "w"), indent=1, default=float, ensure_ascii=False)
    print(T[["n", "tutela_concedida", "procedencia", "procedencia_lo", "procedencia_hi", "exito_ajuizada", "sem_merito", "obito", "sem_resultado", "reforma_favoravel", "reforma_desfavoravel", "dias_tutela", "dias_sentenca"]].round(2).to_string()); print(json.dumps({k: R[k] for k in ("Estadual", "sentenca_por_tutela", "vies_classe")}, default=float)[:2500])
