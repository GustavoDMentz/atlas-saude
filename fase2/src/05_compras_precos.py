"""Preços homologados (SIASG/Compras.gov.br) por PDM vinculado à CONITEC. Uma página por arquivo .json.gz; retoma do que falta."""
from c2 import *; import json, gzip, pandas as pd, sys
A = "https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial?tipo=codigoPdm&tamanhoPagina=500&codigo={}&pagina={}"
def pag(p, k):
    q = BR / "compras_precos" / f"{p}_{k:04d}.json.gz"; q.parent.mkdir(parents=True, exist_ok=True); u = A.format(p, k)
    if q.exists():
        with gzip.open(q) as f: return json.load(f)
    for t in range(5):
        try:
            r = requests.get(u, headers=UA, timeout=(15, 120))
            if r.status_code == 200 and r.content[:1] == b"{": q.write_bytes(gzip.compress(r.content, 6)); registrar("compras_precos", u, q, r); return r.json()
            if r.status_code == 404: return None
        except requests.RequestException: pass
        time.sleep(10 * (t + 1))
    print("FALHA", p, k, flush=True)
def um(p):
    j = pag(p, 1); n = j["totalPaginas"] if j else 0
    for k in range(2, n + 1): pag(p, k)
    return p, n, j["totalRegistros"] if j else 0
v = pd.read_csv(D2 / "vinculo_conitec_pdm.csv", dtype={"codigoPdm": str}); v = v[v.alvo]; ps = v.groupby("codigoPdm").ano.max().sort_values(ascending=False).index.tolist(); t0 = time.time(); R = []
with ThreadPoolExecutor(3) as ex:
    for i, r in enumerate(ex.map(um, ps), 1):
        R.append(r)
        if i % 20 == 0 or i == len(ps): print(f"{i}/{len(ps)} pdms, {sum(x[2] for x in R)} registros, {time.time()-t0:.0f}s", flush=True)
pd.DataFrame(R, columns=["codigoPdm", "paginas", "registros"]).to_csv(D2 / "compras_cobertura.csv", index=False)
