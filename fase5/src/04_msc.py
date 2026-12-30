"""SICONFI, Matriz de Saldos Contábeis (encerramento do exercício): despesa por natureza x função. Guarda só função 10 e natureza com elemento 91 (sentenças), 30, 32 e 39 agregados."""
from c5 import *; from c5 import _t; import pandas as pd
UF = [11,12,13,14,15,16,17,21,22,23,24,25,26,27,28,29,31,32,33,35,41,42,43,50,51,52,53]; O = BR/"msc"; O.mkdir(parents=True, exist_ok=True)
def f(a):
    y, u = a; q = O/f"msc_{u}_{y}.json.gz"
    if q.exists(): return
    L, off = [], 0
    while True:
        for k in range(3):
            try:
                r = requests.get("https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_orcamentaria", headers=UA, timeout=(15, 90), params=dict(id_ente=u, an_referencia=y, me_referencia=12, co_tipo_matriz="MSCC", classe_conta=6, id_tv="ending_balance", offset=off)); j = r.json(); break
            except Exception as e: j = None; time.sleep(3)
        if j is None: print("FALHOU", a, off, flush=True); return
        L += [x for x in j["items"] if str(x.get("funcao")) in ("10", "10.0")]; off += len(j["items"])
        if not j.get("hasMore") or not j["items"]: break
    q.write_bytes(gzip.compress(json.dumps(L).encode()))
    with _t:
        with open(D5/"manifesto_msc.csv", "a") as g: g.write(f"{q.name},{hashlib.sha256(q.read_bytes()).hexdigest()},{off},{len(L)},{dt.datetime.now().isoformat(timespec='seconds')}\n")
    print(a, off, len(L), flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(f, [(y, u) for y in (2024, 2025, 2023, 2022, 2021, 2020, 2019) for u in UF]))
print("FIM")
