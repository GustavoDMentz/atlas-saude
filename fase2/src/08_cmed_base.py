"""CMED -> data/cmed_precos.parquet: PF e PMVG por apresentação e por UNIDADE, com o nº de unidades lido do texto da apresentação."""
from c2 import *; import pandas as pd, json, warnings, importlib; warnings.filterwarnings("ignore")
numero = importlib.import_module("07_bps_base").numero
norm = lambda s: re.sub(r"[^a-z0-9%]+", " ", sa(s)).strip()
SOL = r"\b(?:COM|CAP|DRG|DRAG|COMP|PAS|PAST|CP|SUP|OVL|ADES|ENV|SACH|SAC|FLAC|TABL|GOM|GRAN|GLOB|IMPL)\b"; REC = r"(?:AMP|FA|F/A|SER|CARP|CAN|BOLS|FR|BG|TB|FLAC|EST|BOMB|REFIL|TUB|INAL|SIST|ENV|SACH|SAC|CAR|POTE|PT|DISP|CT)"
def unidades(a):
    """-> (n, tipo). tipo 'forma' = unidade farmacotécnica (comprimido...); 'recipiente' = ampola, frasco, seringa...; None = não interpretado"""
    if not isinstance(a, str): return None, None
    t = re.sub(r"\s+", " ", sa(a).upper()); t = re.sub(r"\((?:EMB|HOSP|FRAC|\w+ ?\w*)\)", "", t).strip()
    m = re.search(r"\bX\s*(\d{1,4})(?:\s*(?:X\s*(\d{1,3}))?)\s*(?:COM|CAP|DRG|" + SOL + r"|UN\b|\(|$|\+)?\s*$", t)
    liq = re.search(r"\b(?:ML|L|G|MG|MCG|DOSES|ACION\w*|GOTAS|M L)\b\s*(?:\(.*)?$", t); hd = t.split(" CT ")[0].split(" CX ")[0]
    bl = re.search(r"\b(?:CT|CX|EMB)\s+(\d{1,4})\s+(?:BL|STR|ENV)\b", t)
    if bl and m and not liq and int(bl.group(1)) > 1: return int(bl.group(1)) * int(m.group(1)), "forma"  # 250 blisters x 2
    if m and not liq and re.search(SOL, hd): return int(m.group(1)) * (int(m.group(2)) if m.group(2) else 1), "forma"
    k = re.search(rf"\b(?:CT|CX|CJ|EMB|KIT|BL)\s+(\d{{1,4}})\s+(?:\w+\s+)?{REC}\b", t) or re.search(rf"\b(\d{{1,4}})\s+{REC}\b(?!\s*(?:PLAS|VD)?\s*DIL)", t.split(hd)[-1] if hd != t else t)
    if k: return int(k.group(1)), "recipiente"
    if m and not liq: return int(m.group(1)), "forma"
    if re.search(rf"\b{REC}\b", t): return 1, "recipiente"
    return None, None
C = dict(substancia=r"^(principio ativo|substancia)", laboratorio=r"^(laboratorio|razao)", ggrem=r"ggrem", registro=r"^registro", produto=r"^produto", apresentacao=r"^apr?e?s", classe=r"^classe", tipo=r"^tipo de produto", pf0=r"^pf ?0 ?%?$", pf18=r"^pf ?18 ?%?$", pmvg0=r"^pmvgc? ?0 ?%?$", pmvg18=r"^pmvg ?18 ?%?$", cap=r"^cap$")
def ler(p, data):
    d = max(pd.read_excel(p, header=None, dtype=str, engine="calamine", sheet_name=None).values(), key=len)
    h = next(i for i in range(120) if sum(bool(re.search(r"^(pf|pmvg)c? ?\d", norm(x))) for x in d.iloc[i]) >= 4); c = [norm(x) for x in d.iloc[h]]; b = d.iloc[h+1:]
    r = pd.DataFrame({k: b.iloc[:, next(i for i, x in enumerate(c) if re.search(rx, x))] if any(re.search(rx, x) for x in c) else None for k, rx in C.items()}); r["data_lista"] = data; return r
if __name__ == "__main__":
    P = []
    for x in json.load(open(D2 / "cmed_indice.json")):
        dt_ = pd.Timestamp(x["periodo"], 4, 1) if x["ordem"] == 0 else pd.Timestamp(x["periodo"], 10, 1); r = ler(BR / "cmed" / x["arquivo"], dt_); P.append(r); print(x["arquivo"], len(r), "pmvg18", round(r.pmvg18.notna().mean(), 2), flush=True)
    P.append(ler(BR / "cmed/pmvg_vigente.bin", pd.Timestamp(2026, 12, 1))); d = pd.concat(P, ignore_index=True)
    for c in ("pf0", "pf18", "pmvg0", "pmvg18"): d[c] = numero(d[c]).where(lambda s: s > 0)
    d["ggrem"] = d.ggrem.astype(str).str.replace(r"\D", "", regex=True); d["registro"] = d.registro.astype(str).str.replace(r"\D", "", regex=True).where(lambda s: s.str.len() >= 9)
    g = d.dropna(subset=["registro"]).drop_duplicates("ggrem").set_index("ggrem").registro; d["registro"] = d.registro.fillna(d.ggrem.map(g)); d["registro"] = d.registro.str.zfill(13)
    ap = d.apresentacao.drop_duplicates(); u = {a: unidades(a) for a in ap}; d["n_unid"] = d.apresentacao.map(lambda a: u.get(a, (None, None))[0]).astype(float); d["tipo_unid"] = d.apresentacao.map(lambda a: u.get(a, (None, None))[1])
    d["cap"] = d.cap.astype(str).map(sa).str.strip().eq("sim"); d = d[d.pf18.notna() | d.pf0.notna()]
    for c in ("pf0", "pf18", "pmvg0", "pmvg18"): d[c + "_un"] = d[c] / d.n_unid.where(d.n_unid > 0)
    d.to_parquet(D2 / "cmed_precos.parquet", index=False); print(len(d), "registro", d.registro.notna().mean().round(3), "unidade lida", d.n_unid.notna().mean().round(3)); print(d.drop_duplicates("apresentacao").sample(28, random_state=3)[["apresentacao", "n_unid", "tipo_unid"]].to_string(max_colwidth=90)); print("não lidas:", d[d.n_unid.isna()].apresentacao.drop_duplicates().sample(12, random_state=1).tolist())
