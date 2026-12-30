"""Compras centralizadas do Ministério da Saúde (UASG 250005, DLOG): dispensas/inexigibilidades e pregões do SIASG legado (2010-2022) e contratos (2012-2026)."""
from c2 import *; import json, gzip, pandas as pd
A = "https://dadosabertos.compras.gov.br/"
def pags(tag, url):
    out, k, n = [], 1, 1
    while k <= n:
        q = BR / "ms_centralizado" / f"{tag}_{k:03d}.json.gz"; q.parent.mkdir(parents=True, exist_ok=True)
        if q.exists(): j = json.loads(gzip.decompress(q.read_bytes()))
        else:
            j = None
            for t in range(4):
                try:
                    r = requests.get(url + f"&pagina={k}", headers=UA, timeout=(15, 170))
                    if r.status_code == 200 and r.content[:1] == b"{": j = r.json(); q.write_bytes(gzip.compress(r.content)); registrar("ms_centralizado", url + f"&pagina={k}", q, r); break
                    if r.status_code == 404: break
                except requests.RequestException: pass
                time.sleep(8 * (t + 1))
            if j is None: print("FALHA", tag, k, flush=True); break
        out += j.get("resultado") or []; n = j.get("totalPaginas") or 1; k += 1
    return out
T = [("disp", f"{y}", A + f"modulo-legado/6_consultarCompraItensSemLicitacao?tamanhoPagina=500&co_uasg=250005&dt_ano_aviso_licitacao={y}") for y in range(2010, 2023)]
T += [("cont", f"{y}", A + f"modulo-contratos/1_consultarContratos?tamanhoPagina=500&codigoOrgao=36000&codigoUnidadeGestora=250005&dataVigenciaInicialMin={y}-01-01&dataVigenciaInicialMax={y}-12-31") for y in range(2012, 2027)]
T += [("preg", f"{y}{m:02d}", A + f"modulo-legado/4_consultarItensPregoes?tamanhoPagina=500&co_uasg=250005&dt_hom_inicial={y}-{m:02d}-01&dt_hom_final={y}-{m+2:02d}-{30 if m in (4,7) else 31}") for y in range(2010, 2023) for m in (1, 4, 7, 10)]
with ThreadPoolExecutor(3) as ex: R = list(ex.map(lambda t: (t[0], t[1], pags(f"{t[0]}_{t[1]}", t[2])), T))
for g in ("disp", "cont", "preg"):
    d = pd.DataFrame([dict(x, _periodo=p) for k, p, l in R if k == g for x in l])
    print(g, len(d), {p: len(l) for k, p, l in R if k == g}, flush=True)
    if len(d): d.astype({c: "string" for c in d.columns if d[c].dtype == object}).to_parquet(D2 / f"ms_{g}.parquet", index=False)
