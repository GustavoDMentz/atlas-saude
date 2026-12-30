"""Volume de ações (contagem total do CNJ, não amostra) e queda além da tendência anterior, por tribunal."""
import pandas as pd, numpy as np, json, pathlib
D = pathlib.Path(__file__).resolve().parents[1] / "data"; c = pd.read_csv(D / "cobertura_trimestral.csv"); v = c.pivot_table(index="trib", columns="ano", values="total", aggfunc="sum").fillna(0)
v["var_23_25"] = v[2025] / v[2023] - 1; v.round(3).to_csv(D / "volume_tribunal.csv"); T = v.drop(columns="var_23_25"); T["ramo"] = ["Federal" if t[:3] == "trf" else "Estadual" for t in T.index]; print(T.groupby("ramo").sum().astype(int).to_string()); print(T.drop(columns="ramo").sum().astype(int).to_dict()); print("sem SP e RS", T.drop(index=["tjsp", "tjrs"]).drop(columns="ramo").sum().astype(int).to_dict())
r = pd.read_csv(D / "antes_depois.csv"); k = 1.40 / 1.58     # anos entre os pontos médios: pré->pós e 2022->pré
r["alem"] = r.aj - k * r.tend; r["alem_ep"] = np.sqrt(r.aj_ep ** 2 + (k * r.tend_ep) ** 2); r["alem_lo"], r["alem_hi"] = r.alem - 1.96 * r.alem_ep, r.alem + 1.96 * r.alem_ep; r.round(4).to_csv(D / "antes_depois.csv", index=False)
for nm, g in r.groupby("des"):
    q = g.dropna(subset=["alem"]); print(nm, "estimáveis", len(q), "| queda ajustada significativa", int((q.aj + 1.96 * q.aj_ep < 0).sum()), "| além da tendência:", q[q.alem_hi < 0].trib.tolist(), "| subida além:", q[q.alem_lo > 0].trib.tolist())
    e, s = q.alem.values, q.alem_ep.values ** 2; w = 1 / s; m = (w * e).sum() / w.sum(); Q = (w * (e - m) ** 2).sum(); t2 = max(0, (Q - len(e) + 1) / (w.sum() - (w ** 2).sum() / w.sum())); w = 1 / (s + t2); m = (w * e).sum() / w.sum(); se = w.sum() ** -.5; print("  síntese além da tendência", round(m, 3), round(m - 1.96 * se, 3), round(m + 1.96 * se, 3))
    x = g[g.pos_n >= 100]; print("  amplitude pós", x.sort_values("pos")[["trib", "pos", "pos_n"]].round(2).values.tolist())
