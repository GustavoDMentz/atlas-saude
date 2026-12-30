"""Coleta nacional uniforme, 2019-2026: os 31 tribunais fora SP e RS. Tribunal pequeno: janela anual (até 600); grande: trimestral (até 300), porque o CNJ corta consultas em ~60 s.
Total de cada janela guardado para ponderar. Janela sem 2º grau obtido não é gravada (será repetida). Retoma de onde parou."""
import sys, random, importlib.util, subprocess, csv as _csv
sys.dont_write_bytecode = True; sys.path.insert(0, "/mnt/dados_linux/projetos/atlas/fase4/src")
import c4; from c4 import *
R4 = pathlib.Path(__file__).resolve().parents[1]; c4.ACV = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase4b"); c4.MAN = R4 / "data/manifesto_fase4b_todos.csv"
P = c4.ACV / "bruto/processos_trimestral"; P.mkdir(parents=True, exist_ok=True)
sp = importlib.util.spec_from_file_location("p1", F4 / "src/01_processos.py"); p1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p1)
VOL = {l[0]: float(l[1]) for l in list(_csv.reader(open(F1 / "fase5/data/acoes_novas_ano.csv")))[1:]}
PRI = ["tjes", "tjsc", "trf1", "tjpi", "tjse"]; OUT = sorted((t for t in TR if t not in PRI + ["tjsp", "tjrs"]), key=lambda t: VOL.get(t, 0))
FALTA = [t for t in TR if t not in VOL]; assert not FALTA, FALTA
def janelas(t, anos): return [(t, y, m, 12 if VOL[t] < 700 else 3) for y in anos for m in ((1,) if VOL[t] < 700 else (1, 4, 7, 10))]
rnd = random.Random(11); fila = []
for G, anos in ((PRI, range(2023, 2027)), (OUT, range(2023, 2027)), (PRI, range(2019, 2023)), (OUT, range(2019, 2023))):
    c = [x for t in G for x in janelas(t, anos)]; rnd.shuffle(c); fila += c
arq = lambda a: P / f"{a[0]}_{a[1]}{a[2]:02d}.json.gz"
# 2a passada de SP: trimestres que o 01 nao obteve ou obteve com fragmentos do indice faltando (total e amostra incompletos)
PARC, OLD = set(), P.parent / "parciais"; OLD.mkdir(exist_ok=True); sp_ = []
for y in (2024, 2025, 2023, 2026, 2022, 2021, 2020, 2019):
    for m in (10, 7, 4, 1):
        a = ("tjsp", y, m, 3); f = arq(a)
        if f.exists():
            if not json.loads(gzip.decompress(f.read_bytes()))["parcial"]: continue
            PARC.add(a)
        sp_.append(a)
fila = [a for a in sp_ if a[1] > 2022] + fila + [a for a in sp_ if a[1] <= 2022]; print("SP a completar", [a[1:3] for a in sp_], flush=True)
feito = lambda a: arq(a).exists() and a not in PARC
def cel(a):
    t, y, m, w = a; f = arq(a)
    if feito(a): return True
    y2, m2 = (y, m + w) if m + w <= 12 else (y + 1, 1); t0 = time.time(); N = 600 if w == 12 else 300
    j = dj(t, {"size": N, "track_total_hits": True, "_source": p1.SRC, "query": {"function_score": {"query": {"bool": {"filter": [{"terms": {"assuntos.codigo": MED}}, {"terms": {"grau.keyword": ["G1", "JE"]}}, faixa(y, m, y2, m2)]}}, "random_score": {"seed": 20261223, "field": "_seq_no"}, "boost_mode": "replace"}}}, t=90, n=2)
    if not j or j.get("timed_out") or j["_shards"].get("failed"): return False
    H = [x["_source"] for x in j["hits"]["hits"]]; nums = sorted({h["numeroProcesso"] for h in H})
    k = dj(t, {"size": 2000, "_source": p1.SRC, "query": {"bool": {"filter": [{"terms": {"numeroProcesso": nums}}, {"terms": {"grau.keyword": ["G2", "TR", "TRU"]}}]}}}, t=90, n=6) if nums else {"hits": {"hits": []}}
    if not k: return False
    o = dict(trib=t, ano=y, mes=m, meses=w, total=j["hits"]["total"]["value"], parcial=False, g2_ok=True, g1=[p1.enxuga(h) for h in H], g2=[p1.enxuga(x["_source"]) for x in k["hits"]["hits"]])
    tmp = f.with_suffix(".tmp"); tmp.write_bytes(gzip.compress(json.dumps(o, ensure_ascii=False).encode()))
    if a in PARC: f.rename(OLD / f.name)          # o arquivo parcial e guardado, nao apagado
    tmp.rename(f); PARC.discard(a); registrar("datajud_processos", f"api_publica_{t}/_search#{y}{m:02d}_{w}m_seed20261223", f)
    print(time.strftime("%d %H:%M:%S"), t, y, m, "total", o["total"], "g1", len(H), "g2", len(o["g2"]), f"{time.time()-t0:.0f}s", flush=True); return True
outro = lambda: subprocess.run(["pgrep", "-f", "src/01_trimestral.py"], capture_output=True).returncode == 0
T0 = time.time(); i = 0; print("janelas", len(fila), flush=True)
def vaga(n):        # 1 conexão enquanto SP e RS ainda usam 2; depois 3 (teto do projeto)
    global i
    while time.time() - T0 < 48 * 3600:
        if n > 0 and outro(): time.sleep(60); continue
        with _tk:
            pend = [a for a in fila if not feito(a) and a not in uso and not (a[0] == 'tjsp' and any(u[0] == 'tjsp' for u in uso))]
            if not pend:
                if all(feito(a) or a in uso for a in fila): return
                a = None
            pend.sort(key=lambda a: tent.get(a, 0) // (8 if a[0] == "tjsp" else 1))
            if pend: a = pend[0]; uso.add(a); tent[a] = tent.get(a, 0) + 1   # sort estável: respeita a prioridade e adia o que falhou
        if a is None: time.sleep(20); continue
        try: cel(a)
        except Exception as e: print("ERRO", a, type(e).__name__, str(e)[:80], flush=True); time.sleep(20)
        finally:
            with _tk: uso.discard(a)
_tk = threading.Lock(); uso, tent = set(), {}
with ThreadPoolExecutor(3) as ex: list(ex.map(vaga, range(3)))
(R4 / "data/nomes_codigos_todos.json").write_text(json.dumps(p1.NOMES, ensure_ascii=False)); print("FIM", sum(feito(a) for a in fila), "de", len(fila), flush=True)
