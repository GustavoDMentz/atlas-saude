"""Taxas de SP e RS com a amostra trimestral; mesmas regras de código e fórmulas da Fase IV (importadas, só leitura)."""
import sys, importlib.util, warnings; warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True; sys.path.insert(0, "/mnt/dados_linux/projetos/atlas/fase4/src")
import c4; from c4 import *; import pandas as pd, numpy as np
c4.D4 = D = pathlib.Path(__file__).resolve().parents[1] / "data"      # antes de importar: nada é gravado na fase4
def mod(n, f): s = importlib.util.spec_from_file_location(n, F4 / "src" / f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b, pr = mod("b4", "04_base.py"), mod("p7", "07_probabilidades.py")
L, fs = [], sorted(pathlib.Path("/mnt/dados_linux/datasets/atlas/fase4b/bruto/processos_trimestral").glob("*.gz")); C = []
for f in fs:
    o = json.loads(gzip.decompress(f.read_bytes())); G, V = {}, {}
    for y in o["g2"]: G.setdefault(y["pid"], []).append(y)
    for x in o["g1"]:
        if x["pid"] in V: V[x["pid"]]["mov"] = V[x["pid"]]["mov"] + x["mov"]
        else: V[x["pid"]] = x
    L += [{**b.linha(o, x, G), "mes": o["mes"]} for x in V.values()]; C.append(dict(trib=o["trib"], ano=o["ano"], mes=o["mes"], total=o["total"], amostra=len(V), g2_ok=o["g2_ok"], parcial=o["parcial"]))
C = pd.DataFrame(C); C.to_csv(D / "cobertura_trimestral.csv", index=False)
d = pd.DataFrame(L).drop_duplicates(["trib", "pid"]).reset_index(drop=True)
for a, c in (("dias_tut", "tut_data"), ("dias_sent", "sent_data")): d[a] = [(x - y).days if x and y else np.nan for x, y in zip(d[c], d.aj)]
for c in ("classe", "org", "ibge"): d[c] = pd.to_numeric(d[c], errors="coerce")
for c in d.columns:
    if d[c].map(lambda v: isinstance(v, dt.date)).any(): d[c] = pd.to_datetime(d[c])
d.to_parquet(D / "processos.parquet", index=False); d = pr.base()
K = ["tutela_decidida", "tutela_concedida", "procedencia", "exito_ajuizada", "sem_merito", "sem_resultado", "reforma_favoravel", "reforma_desfavoravel"]
R = []
for (t, a), g in [((t, "todos"), g) for t, g in d.groupby("trib")] + list(d.groupby(["trib", "ano"])):
    v = pr.linha(g); R.append(dict(trib=t, ano=a, processos=len(g), **{k + s: v[k + s] for k in K for s in ("", "_lo", "_hi", "_n")}, dias_sentenca=v["dias_sentenca"]))
R = pd.DataFrame(R); R.round(4).to_csv(D / "taxas.csv", index=False)
print(C.groupby(["trib", "ano"]).agg(trimestres=("mes", "size"), total=("total", "sum"), amostra=("amostra", "sum"), falha_g2=("g2_ok", lambda s: (~s).sum())).to_string())
for k in K: R[k] = [f"{p:.0%} ({l:.0%}-{h:.0%}) n{n:.0f}" if n else "-" for p, l, h, n in zip(R[k], R[k + "_lo"], R[k + "_hi"], R[k + "_n"])]
print(R[["trib", "ano", "processos"] + K].to_string(index=False)); x = d[d.mer]
for t, g in x.groupby("trib"): v = g.org.value_counts(); print(t, "sentenças", len(g), "varas", len(v), "maior vara", f"{v.iloc[0]/len(g):.0%}")
