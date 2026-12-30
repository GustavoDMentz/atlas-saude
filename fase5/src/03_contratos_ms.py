"""Contratos e itens do Departamento de Logística do MS (UASG 250005), por trimestre. Página a página, com cache."""
from c5 import *
B = "https://dadosabertos.compras.gov.br/modulo-contratos/"
def tri(a):
    mod, y, q = a; m = 3 * q + 1; ini = f"{y}-{m:02d}-01"; fim = (dt.date(y + (m > 9), (m + 2) % 12 + 1, 1) - dt.timedelta(1)).isoformat(); pg = 1
    while True:
        p = baixar("contratos_ms", B + mod, f"{mod[:1]}_{y}q{q+1}_p{pg}.json", dict(pagina=pg, tamanhoPagina=500, codigoOrgao=36000, codigoUnidadeGestora=250005, dataVigenciaInicialMin=ini, dataVigenciaInicialMax=fim), t=90, n=4)
        if not p: print("FALHOU", a, pg, flush=True); return
        j = json.loads(p.read_text())
        if j["paginasRestantes"] <= 0: print("ok", a, j["totalRegistros"], flush=True); return
        pg += 1
with ThreadPoolExecutor(2) as ex: list(ex.map(tri, [(m, y, q) for y in range(2026, 2016, -1) for q in range(4) for m in ("1_consultarContratos", "2_consultarContratosItem")]))
print("FIM")
