"""Etapa 2: Matriz de Saldos Contábeis. (a) dotação dos estados (classe 5), (b) execução com elemento 91 em qualquer função, (c) capitais, (d) trimestres 2023-26. Guarda agregados por poder x fonte x função x subfunção x natureza. Retomável."""
from c7 import *; from c7 import _t
O = BR/"msc"; O.mkdir(parents=True, exist_ok=True)
UF = [43,42,41,31,35,52,32,33,25,24,29,26,23,21,15,13,51,50,53,11,12,14,16,17,22,27,28]
CAP = [3550308,3304557,3106200,4314902,4106902,2927408,2304400,2611606,1302603,1501402,5208707,4205407,3205309,2111300,2704302,2408102,2507507,2211001,5103403,5002704,2800308,1100205,1721000,1600303,1200401,1400100]
def f(a):
    ente, y, m, cl = a; q = O/f"c{cl}_{ente}_{y}{m:02d}.json.gz"
    if q.exists(): return
    G, off = {}, 0
    while True:
        j = None
        for k in range(4):
            try:
                r = requests.get("https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_orcamentaria", headers=UA, timeout=(15, 90), params=dict(id_ente=ente, an_referencia=y, me_referencia=m, co_tipo_matriz="MSCC", classe_conta=cl, id_tv="ending_balance", offset=off)); j = r.json(); break
            except Exception: time.sleep(4*(k+1))
        if j is None: print("FALHOU", a, off, flush=True); return
        for x in j["items"]:
            fu, nd, ct = str(x.get("funcao") or ""), str(x.get("natureza_despesa") or ""), str(x["conta_contabil"])
            if not (fu.startswith("10") or nd[4:6] == "91") or not ct.startswith(("5221", "62213", "62211", "62212")): continue
            c = (ct, fu, str(x.get("subfuncao") or ""), nd[:6], str(x.get("fonte_recursos") or ""), x["natureza_conta"], str(x.get("poder_orgao") or "")); G[c] = G.get(c, 0) + x["valor"]
        off += len(j["items"])
        if not j.get("hasMore") or not j["items"]: break
    q.write_bytes(gzip.compress(json.dumps(dict(linhas=off, d=[[*k, v] for k, v in G.items()])).encode()))
    with _t:
        with open(D7/"manifesto_msc.csv", "a") as g: g.write(f"{q.name},{hashlib.sha256(q.read_bytes()).hexdigest()},{off},{dt.datetime.now().isoformat(timespec='seconds')}\n")
    print(a, off, len(G), flush=True)
TOP = [43,42,41,31,52,32,25,24,35,29,51,11]
OUT = [43,42,41,52,32,25,24,29]
A = [(u, 2025, 12, 5) for u in TOP] + [(u, y, 10, 6) for y in (2026, 2025, 2024) for u in OUT] + [(u, 2025, 12, 6) for u in CAP]   # a execução anual de 2023-25 dos 27 estados já está na Fase V; dotação de 2024: 12 estados coletados
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: list(ex.map(f, A))
    print("FIM", len(A), len(list(O.glob("*.gz"))))
