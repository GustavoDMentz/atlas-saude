"""Cenários 2027-2035 (Monte Carlo). Base = gasto observado nas bases da Fase II em 2024-2026 (NÃO é o total do SUS). Tudo aqui é PROJEÇÃO, separado do observado."""
from c3 import *; import pandas as pd, numpy as np
rng = np.random.default_rng(20261223); NS = 10000; ANOS = np.arange(2027, 2036)
pt = pd.read_csv(D3 / "calendario_patentes.csv", parse_dates=["vencimento_chave"]); tj = pd.read_csv(D3 / "trajetoria_pos_entrada.csv"); ent = json.load(open(D3 / "entrada_independente.json"))
a = pd.read_parquet(D2 / "aquisicoes.parquet", columns=["descricao", "nome_pdm", "ano", "data", "qtd", "preco_real", "valor_nominal", "valor_suspeito", "uasg", "tipo_compra", "id_compra", "catmat"]); a = a[(a.ano >= 2024) & ~((a.valor_nominal > 1e8) & a.uasg.ne("250005")) & ~(a.valor_suspeito & a.uasg.ne("250005"))]; a["v"] = a.qtd * a.preco_real
c = a.uasg.eq("250005"); a["sem"] = a.data.dt.to_period("Q"); dup = c & a.duplicated(["catmat", "qtd", "preco_real", "sem"]) & (a.v > 2e7) ; print("lotes centralizados repetidos retirados:", int(dup.sum()), round(a[dup].v.sum() / 1e6), "mi"); a = a[~dup]; a["d"] = a.descricao.fillna("").map(sa); meses = 35  # jan/2024 a nov/2026
# trajetórias de razão de preço por ano desde a entrada, reamostradas entre produtos; sem dado -> interpola a mediana
piv = tj[tj.rel.between(0, 7)].pivot_table(index="medicamento", columns="rel", values="razao").reindex(columns=range(8)); piv = piv[piv.notna().sum(axis=1) >= 4]; med = piv.median().interpolate(); piv = piv.apply(lambda r: r.interpolate(limit_direction="both") if r.notna().sum() >= 4 else r, axis=1); print("trajetórias usadas:", list(piv.index)); IDX = np.exp(-0.05)
# defasagem vencimento->concorrente com censura: Weibull por máxima verossimilhança, reamostrando medicamentos; quem ainda não tem concorrente entra como censurado
from scipy.optimize import minimize
HOJE = pd.Timestamp("2026-12-23"); vv = pt[pt.vencimento_chave.notna() & (pt.vencimento_chave < HOJE)].copy(); vv["ev"] = vv.entrada_observada.notna(); fim = pd.to_datetime(vv.entrada_observada + "-01").fillna(HOJE); vv["t"] = ((fim - vv.vencimento_chave).dt.days / 365.25).clip(lower=.05)
def weib(t, e):
    f = lambda p: -np.sum(e * (p[0] - p[1] + (np.exp(p[0]) - 1) * (np.log(t) - p[1])) - np.exp(np.exp(p[0]) * (np.log(t) - p[1]))) + (p[0] ** 2) / (2 * .5 ** 2)   # penalidade fraca: forma perto de 1
    return minimize(f, [0., 2.], method="Nelder-Mead").x
tt, ee = vv.t.values, vv.ev.values.astype(float); PB = []
while len(PB) < 200:
    i = rng.integers(0, len(tt), len(tt))
    if ee[i].sum() >= 1: PB.append(weib(tt[i], ee[i]))
PB = np.array(PB); pc_ = weib(tt, ee); MEDLAG = float(np.exp(pc_[1]) * np.log(2) ** (1 / np.exp(pc_[0]))); print("defasagem: eventos", int(ee.sum()), "censurados", int((1 - ee).sum()), "mediana Weibull", round(MEDLAG, 1), "anos")
def sorteia(dec):  # condicional a ainda não ter entrado após `dec` anos
    q = PB[rng.integers(0, len(PB), NS)]; k, l = np.exp(q[:, 0]), np.exp(q[:, 1]); return l * ((max(dec, 0) / l) ** k - np.log(rng.uniform(size=NS))) ** (1 / k)
R, D = [], []
for r in pt[pt.projetar].itertuples():
    m = a[a.d.str.contains(r.regex, regex=True)]; base = m.v.sum() / meses * 12
    if base < 5e6: continue
    cres = rng.normal(.03, .05, NS)                                    # demanda: +3% a.a. (dp 5 p.p.) - suposição
    lag = sorteia((HOJE - r.vencimento_chave).days / 365.25)
    ini = np.maximum((r.vencimento_chave.year + (r.vencimento_chave.dayofyear / 365)) + lag, 2027.0) if pd.isna(r.entrada_observada) else np.full(NS, pd.Timestamp(r.entrada_observada).year + pd.Timestamp(r.entrada_observada).dayofyear / 365)
    k = rng.integers(0, len(piv), NS); T = piv.values[k]; tot = np.zeros((NS, len(ANOS)))
    for j, y in enumerate(ANOS):
        rel = np.floor(y + .5 - ini).astype(int); rz = np.where(rel < 0, 1.0, T[np.arange(NS), np.clip(rel, 0, 7)]); rz = np.minimum(rz, 1.0); tot[:, j] = base * (1 + cres) ** (y - 2025) * (1 - rz)
    D.append(tot); q = np.percentile(tot.sum(1), [5, 50, 95]) / 1e6; R.append(dict(medicamento=r.medicamento, gasto_anual_base_mi=base / 1e6, vencimento_chave=r.vencimento_chave.date(), economia_2027_35_mi_p5=q[0], mediana=q[1], p95=q[2], share_judicial=float(m[m.tipo_compra.eq("JUDICIAL")].v.sum() / m.v.sum()), share_ms=float(m[m.uasg.eq("250005")].v.sum() / m.v.sum())))
R = pd.DataFrame(R).sort_values("mediana", ascending=False).round(2); R.to_csv(D3 / "projecao_medicamento.csv", index=False); S = np.sum(D, axis=0); an = pd.DataFrame(np.percentile(S, [5, 50, 95], axis=0).T / 1e9, index=ANOS, columns=["p5", "p50", "p95"]).round(3); an.to_csv(D3 / "projecao_ano.csv"); out = dict(base_anual_bi=float(R.gasto_anual_base_mi.sum() / 1e3), economia_total_bi=[float(x) for x in np.percentile(S.sum(1), [5, 50, 95]) / 1e9])
# sensibilidade: um fator por vez, na mediana
def det(lagx=None, piso=None, cresc=.03, atraso=0, tend=0.):
    s = 0; L = MEDLAG if lagx is None else lagx
    for r in pt[pt.projetar].itertuples():
        g = R[R.medicamento == r.medicamento]; 
        if not len(g): continue
        b = float(g.gasto_anual_base_mi.iloc[0]); e = pd.Timestamp(r.entrada_observada) if not pd.isna(r.entrada_observada) else None; i = (e.year + e.dayofyear / 365 if e is not None else max(r.vencimento_chave.year + r.vencimento_chave.dayofyear / 365 + L, 2027)) + (atraso if e is None else 0)
        for y in ANOS:
            k = int(np.floor(y + .5 - i)); rz = 1 if k < 0 else min(1, float(med.iloc[min(k, 7)])); rz = max(rz, piso) if piso and k >= 0 else rz; s += b * (1 + cresc) ** (y - 2025) * max(0, (1 - tend) ** (y - 2026) - rz)
    return round(s / 1e3, 2)
out["sensibilidade_bi"] = {"central (determinístico)": det(), "concorrente entra logo no vencimento": det(lagx=0), "concorrente leva 5 anos": det(lagx=5), "preço nunca cai abaixo de 50%": det(piso=.5), "preço nunca cai abaixo de 30%": det(piso=.3), "demanda estável": det(cresc=0), "demanda +8% a.a.": det(cresc=.08), "2 anos extras de exclusividade": det(atraso=2), "preço já cairia 5% ao ano sem concorrente": det(tend=.05)}; out["defasagem"] = dict(eventos=int(ee.sum()), censurados=int((1 - ee).sum()), mediana_anos=round(MEDLAG, 1))
json.dump(out, open(D3 / "res_projecao.json", "w"), ensure_ascii=False, indent=1); print(R.to_string()); print(an.to_string()); print(json.dumps(out, ensure_ascii=False, indent=1))
