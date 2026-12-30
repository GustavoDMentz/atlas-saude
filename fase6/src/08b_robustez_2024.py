"""Robustez da interação RCEI x período (set/2024) nas decisões judiciais: tendência, oncologia, instância, retirada de fármacos e tribunais, datas falsas."""
import warnings; warnings.filterwarnings("ignore")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open("08_analises.py").read().split("# --- curva por preço")[0], "08", "exec"))
q = q.merge(pd.read_parquet(D4/"decisoes_analise.parquet", columns=["trib","pid","med1","oncologico","raro"]).drop_duplicates(["trib","pid","med1"]), on=["trib","pid","med1"], how="left"); q["tt"] = (q.data - pd.Timestamp("2024-10-01")).dt.days / 365; O = {}
def it(nm, fm, x, k="lr:pos24"):
    try: v = lg(fm, x); O[nm] = dict(**v[k], n=v["n"]); print(nm, v["n"], {a: round(b, 3) for a, b in v[k].items()})
    except Exception as e: print(nm, "não estimável", type(e).__name__)
B = "y ~ lr*pos24 + C(trib)"; it("base", B, q); it("+ oncologia e raras x período", B + " + oncologico*pos24 + raro*pos24", q); it("+ tendência linear", B + " + tt", q); it("lr x tendência junto", B + " + tt + lr:tt", q)
for i, g in q.groupby("inst"): it("inst " + str(i), B, g[g.groupby("trib").y.transform("nunique") == 2])
for c in ("med1", "trib"):
    L = [lg(B, q[q[c] != v])["lr:pos24"] for v in q[c].value_counts().head(12).index]; O["retirando " + c] = dict(min=min(x["rc"] for x in L), max=max(x["rc"] for x in L), pior_hi=max(x["hi"] for x in L)); print("retirando", c, O["retirando " + c])
F = {}
for m in pd.date_range("2021-06-01", "2023-12-01", freq="3MS"):
    x = q[q.data < "2024-09-01"].assign(f=lambda z: (z.data >= m).astype(int))
    if x.f.mean() > .15 and x.f.mean() < .85: F[str(m)[:7]] = lg("y ~ lr*f + C(trib)", x[x.groupby("trib").y.transform("nunique") == 2])["lr:f"]
O["datas falsas"] = {k: [round(v["rc"], 2), round(v["p"], 3)] for k, v in F.items()}; print(O["datas falsas"]); json.dump(O, open(D6/"res_robustez_2024.json", "w"), ensure_ascii=False, indent=1)
