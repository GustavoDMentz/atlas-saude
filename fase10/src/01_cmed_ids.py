"""Relê as listas originais da CMED e guarda, por lista, GGREM x EAN (1 a 3) x registro x substância. Um processo por lista."""
from c10 import *; from concurrent.futures import ProcessPoolExecutor; import warnings; warnings.filterwarnings("ignore")
nz = lambda s: re.sub(r"[^a-z0-9]+", " ", sa(s).lower()).strip()
C = dict(substancia=r"^(principio ativo|substancia)", cnpj=r"^cnpj", laboratorio=r"^(laboratorio|razao)", ggrem=r"ggrem", registro=r"^registro", ean1=r"^ean ?1?$|^ean 1|^codigo ean|^cod.*barra", ean2=r"^ean ?2", ean3=r"^ean ?3", produto=r"^produto", apresentacao=r"^apr?e?s", classe=r"^classe", tipo=r"^tipo de produto", regime=r"^regime", hosp=r"^restricao", tarja=r"^tarja")
def ler(x):
    p = AC/"fase2/bruto/cmed"/x[0]; d = max(pd.read_excel(p, header=None, dtype=str, engine="calamine", sheet_name=None).values(), key=len)
    h = next(i for i in range(120) if sum(bool(re.search(r"^(pf|pmvg)c? ?\d", nz(v))) for v in d.iloc[i]) >= 4); c = [nz(v) for v in d.iloc[h]]; b = d.iloc[h+1:]
    r = pd.DataFrame({k: b.iloc[:, next(i for i, v in enumerate(c) if re.search(rx, v))] if any(re.search(rx, v) for v in c) else None for k, rx in C.items()}); r["lista"] = x[1]
    r = r[r.ggrem.notna()]; return r.astype("string"), x[0], [k for k in C if not any(re.search(C[k], v) for v in c)]
if __name__ == "__main__":
    L = [(x["arquivo"], f"{x['periodo']}-{'04' if x['ordem']==0 else '10'}") for x in json.load(open(RA/"fase2/data/cmed_indice.json"))] + [("pmvg_vigente.bin","2026-12")]
    P = []
    with ProcessPoolExecutor(2) as ex:
        for r, a, f in ex.map(ler, L): P.append(r); print(a, len(r), "faltam:", f, flush=True)
    d = pd.concat(P, ignore_index=True)
    for c in ("ggrem","registro","cnpj","ean1","ean2","ean3"): d[c] = d[c].map(lambda v: dig(str(v).split(".")[0]) if c.startswith("ean") else dig(v)).replace("", None)
    d["registro"] = d.registro.where(d.registro.str.len() >= 9).str.zfill(13); d.to_parquet(D10/"cmed_identificadores.parquet", index=False)
    print(len(d), {c: round(d[c].notna().mean(), 3) for c in d}); print("ggrem", d.ggrem.nunique(), "registro", d.registro.nunique(), "ean", d.ean1.nunique(), "subst", d.substancia.nunique())
