"""Base nacional por processo: linha do tempo de tutela, sentença, recurso e encerramento. Regras de código em data/mapa_movimentos.json (validadas na TPU/SGT).
Unidade = processo (número único). Duplicatas de grau (G1 e JE do mesmo número) são unidas."""
from c4 import *; import glob, pandas as pd, numpy as np
M = dict(tut_sim=[332, 339], tut_parc=[889, 892], tut_nao=[785, 792], tut_rev=[347, 348], def_ger=[12444, 15086], ind_ger=[12455], proc=[219, 442], parc=[221, 450], improc=[220, 446], acordo=[466, 377, 14099],
         sem_merito=[218, 454, 456, 457, 458, 459, 460, 461, 462, 463, 464, 465, 11374, 11375, 11376, 11377, 11378, 11379, 11380, 11381, 11382, 12325], obito=[464, 11380], desist=[463], sem_objeto=[12325], incomp=[941, 371], transito=[848], baixa=[22, 246], g2_prov=[237, 972], g2_parc=[238, 12253], g2_nao=[239, 242, 901, 12252], g2_nconhec=[235, 236, 230], g2_anula=[12254, 11373], ext_exec=[196])
json.dump(M, open(D4 / "mapa_movimentos.json", "w"), indent=0)
EXEC = {156, 12078, 157, 12246, 1111, 1114, 1116, 12231, 15160, 15161}; FIM = dt.date(2026, 12, 23)
def data(s):
    s = str(s); m = re.match(r"(\d{4})-(\d\d)-(\d\d)", s) or re.match(r"(\d{4})(\d\d)(\d\d)", s)
    try: d = dt.date(*map(int, m.groups())); return d if 1995 <= d.year <= 2026 else None
    except Exception: return None
def linha(o, x, G2):
    mv = sorted([(data(m[1]), m[0]) for m in x["mov"] if m[0] and data(m[1])]); aj = data(x["aj"]); r = dict(trib=o["trib"], ano=o["ano"], janela="v2" if o.get("fim") else "2022", total_celula=o["total"], pid=x["pid"], grau=x["grau"], classe=x["classe"], ibge=x["ibge"], org=x["org"], aj=aj, atual=data(x["atual"]), n_mov=len(mv) + (x["n_exped"] or 0), q=x.get("q"))
    tq = {(p[0] if o.get("fim") or p[0] > 12 else p[0]): p[2] / p[3] for p in ((o.get("partes") if o.get("fim") or x.get("q") else None) or [[o["ano"], 0, o["total"], len(o["g1"])]]) if p[3]}; r["peso"] = tq.get(x.get("q") or o["ano"], np.nan)
    if x["ass"]: A = set(x["ass"]); r |= dict(nao_padron=12495 in A, padron=12494 in A, com_reg=12492 in A, sem_reg=12493 in A, onco=12496 in A, trat_hosp=10069 in A and not A & {12484, 11884, 12492, 12493, 12494, 12495, 12496}, menor=bool(A & {11977, 11978, 9964, 10659, 12511, 12507}))
    P = {k: [d for d, c in mv if c in set(v)] for k, v in M.items()}
    s1 = min(P["proc"] + P["parc"] + P["improc"], default=None); cod1 = next((k for k in ("proc", "parc", "improc") if s1 and s1 in P[k]), None); r["sent_data"], r["sent"] = s1, cod1
    ft = lambda L: [d for d in L if s1 is None or d < s1]
    pos = [(d, "sim") for d in ft(P["tut_sim"])] + [(d, "parcial") for d in ft(P["tut_parc"])] + [(d, "nao") for d in ft(P["tut_nao"])]; r["tut_data"], r["tut1"] = min(pos) if pos else (None, None); r["tut_alguma"] = any(k != "nao" for _, k in pos); r["tut_revog"] = bool(P["tut_rev"])
    r["generico"] = "def" if P["def_ger"] else "ind" if P["ind_ger"] else None
    for k in ("acordo", "sem_merito", "obito", "desist", "sem_objeto", "incomp", "transito", "baixa"): r[k] = min(P[k], default=None)
    r["exec_"] = x["classe"] in EXEC or bool(P["ext_exec"]); r["evoluiu"] = 14739 in {c for _, c in mv}; r["exec_autonoma"] = x["classe"] in EXEC and s1 is None and not r["evoluiu"] and not pos
    g = G2.get(x["pid"], []); r["tem_g2"] = bool(g); ev = sorted((data(m[1]), k) for y in g for m in y["mov"] for k in ("g2_prov", "g2_parc", "g2_nao", "g2_nconhec", "g2_anula") if m[0] in M[k] and data(m[1]) and (s1 is None or data(m[1]) >= s1))
    r["g2_data"], r["g2"] = ev[0] if ev else (None, None); r["g2_transito"] = min((data(m[1]) for y in g for m in y["mov"] if m[0] == 848 and data(m[1])), default=None); return r
if __name__ == "__main__":
    L = []
    V2 = sorted(glob.glob(str(BR / "processos_v2/*.gz"))); tem = {pathlib.Path(f).name for f in V2}
    # 1ª coleta (400 por tribunal, ajuizadas em 2022): só onde a janela 2019-2022 não foi obtida, para não contar o mesmo processo duas vezes
    V1 = [f for f in sorted(glob.glob(str(BR / "processos/*.gz"))) if pathlib.Path(f).name.split("_")[0] + "_2019.json.gz" not in tem]
    for f in V2 + V1:
        o = json.loads(gzip.decompress(open(f, "rb").read())); G = {}
        for y in o["g2"]: G.setdefault(y["pid"], []).append(y)
        V = {}
        for x in o["g1"]:
            if x["pid"] in V: V[x["pid"]]["mov"] = V[x["pid"]]["mov"] + x["mov"]
            else: V[x["pid"]] = x
        L += [linha(o, x, G) for x in V.values()]
    d = pd.DataFrame(L).drop_duplicates(["trib", "pid"]).reset_index(drop=True); d["dias_tut"] = [(a - b).days if a and b else np.nan for a, b in zip(d.tut_data, d.aj)]; d["dias_sent"] = [(a - b).days if a and b else np.nan for a, b in zip(d.sent_data, d.aj)]
    d["encerrado"] = d.sent.notna() | d.sem_merito.notna() | d.acordo.notna(); d["desfecho"] = np.select([d.exec_autonoma, d.sent.eq("proc"), d.sent.eq("parc"), d.sent.eq("improc"), d.acordo.notna(), d.sem_merito.notna(), d.incomp.notna() & d.baixa.notna(), d.baixa.notna() | d.transito.notna()], ["execução autônoma", "procedente", "parcial", "improcedente", "acordo", "sem mérito", "remetido (incompetência)", "encerrado, desfecho não identificado"], "sem decisão final registrada")
    for c in ("classe", "org", "ibge"): d[c] = pd.to_numeric(d[c], errors="coerce")
    for c in d.columns:
        if d[c].map(lambda v: isinstance(v, dt.date)).any(): d[c] = pd.to_datetime(d[c])
    d.to_parquet(D4 / "processos.parquet", index=False); print(len(d), d.trib.nunique(), "tribunais"); print(pd.crosstab(d.trib, d.desfecho, normalize="index").round(2).to_string()); print(pd.crosstab(d.tut1, d.sent, normalize="index").round(2).to_string()); print(d.g2.value_counts().to_dict(), pd.crosstab(d.sent, d.g2).to_string()); print(d[["dias_tut", "dias_sent"]].describe().round(0).to_string())
