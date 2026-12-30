"""Fase IV-b: amostra aleatória TRIMESTRAL de processos (SP e RS), porque as janelas anuais da Fase IV estouravam o limite do CNJ.
Reusa o código da Fase IV só para leitura; grava tudo em fase4b. Total do mês guardado para ponderar a amostra."""
import sys, random, importlib.util
sys.dont_write_bytecode = True; sys.path.insert(0, "/mnt/dados_linux/projetos/atlas/fase4/src")
import c4; from c4 import *
c4.ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase4b"); c4.MAN = pathlib.Path(__file__).resolve().parents[1] / "data/manifesto_fase4b.csv"
P = c4.ACV / "bruto/processos_trimestral"; P.mkdir(parents=True, exist_ok=True)
sp = importlib.util.spec_from_file_location("p1", F4 / "src/01_processos.py"); p1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p1)
N = 300
def cel(a):
    tr, y, m = a; f = P / f"{tr}_{y}{m:02d}.json.gz"
    if f.exists(): return
    y2, m2 = (y, m + 3) if m < 10 else (y + 1, 1); t0 = time.time()
    j = dj(tr, {"size": N, "track_total_hits": True, "_source": p1.SRC, "query": {"function_score": {"query": {"bool": {"filter": [{"terms": {"assuntos.codigo": MED}}, {"terms": {"grau.keyword": ["G1", "JE"]}}, faixa(y, m, y2, m2)]}}, "random_score": {"seed": 20261223, "field": "_seq_no"}, "boost_mode": "replace"}}}, t=90, n=3)
    if not j: print(tr, y, m, "FALHOU", flush=True); return
    H = [x["_source"] for x in j["hits"]["hits"]]; nums = sorted({h["numeroProcesso"] for h in H})
    k = dj(tr, {"size": 1000, "_source": p1.SRC, "query": {"bool": {"filter": [{"terms": {"numeroProcesso": nums}}, {"terms": {"grau.keyword": ["G2", "TR", "TRU"]}}]}}}, t=90, n=8) if nums else {"hits": {"hits": []}}
    o = dict(trib=tr, ano=y, mes=m, total=j["hits"]["total"]["value"], parcial=bool(j.get("timed_out") or j["_shards"].get("failed")), g2_ok=bool(k), g1=[p1.enxuga(h) for h in H], g2=[p1.enxuga(x["_source"]) for x in k["hits"]["hits"]] if k else [])
    tmp = f.with_suffix(".tmp"); tmp.write_bytes(gzip.compress(json.dumps(o, ensure_ascii=False).encode())); tmp.rename(f)
    registrar("datajud_processos", f"api_publica_{tr}/_search#trimestre_{y}{m:02d}_seed20261223", f)
    print(time.strftime("%H:%M:%S"), tr, y, m, "total", o["total"], "g1", len(H), "g2", len(o["g2"]), f"{time.time()-t0:.0f}s", "ok" if k and not o["parcial"] else "PARCIAL", flush=True)
rnd = random.Random(7); fila = []; T0 = time.time()
for anos in (range(2023, 2027), range(2019, 2023)):      # recentes primeiro; trimestres em ordem sorteada
    c = [(y, m) for y in anos for m in (1, 4, 7, 10)]; rnd.shuffle(c); fila += c
def trib(t):      # uma conexão por tribunal; até 4 h de tentativas
    while time.time() - T0 < 4 * 3600 and any(not (P / f"{t}_{y}{m:02d}.json.gz").exists() for y, m in fila):
        for y, m in fila:
            if time.time() - T0 < 4 * 3600: cel((t, y, m))
        time.sleep(30)
with ThreadPoolExecutor(2) as ex: list(ex.map(trib, ("tjsp", "tjrs")))
(c4.MAN.parent / "nomes_codigos.json").write_text(json.dumps(p1.NOMES, ensure_ascii=False))
print("FIM", len(list(P.glob("*.gz"))), "de", 2 * len(fila), flush=True)
