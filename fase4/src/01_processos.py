"""Amostra aleatória de processos por tribunal e janela de ajuizamento (1º grau e juizados), com os registros de 2º grau/turma recursal do mesmo número.
Grava pseudônimo do número, nunca o número. Todas as classes entram: ações ganhas migram para 'cumprimento de sentença' e excluí-las enviesa a procedência.
Agravo de instrumento tem número próprio e não é ligado aqui. Consultas grandes e poucas: a API demora 20-40 s por consulta, seja qual for o tamanho."""
from c4 import *
from c4 import _t
N = 2000; JAN = [(2023, 2027), (2019, 2023)]; P = BR / "processos_v2"; P.mkdir(parents=True, exist_ok=True)
SRC = ["numeroProcesso", "grau", "classe.codigo", "dataAjuizamento", "orgaoJulgador.codigo", "orgaoJulgador.nome", "orgaoJulgador.codigoMunicipioIBGE", "movimentos.codigo", "movimentos.nome", "movimentos.dataHora", "movimentos.complementosTabelados.codigo", "movimentos.complementosTabelados.valor", "assuntos.codigo", "assuntos.nome", "dataHoraUltimaAtualizacao"]
FORA = {60, 581, 85, 51, 1051, 11383, 12266, 12265, 12287, 12288, 92, 1061, 12282, 12281, 106, 985, 12291, 11010}   # expediente: só a contagem
NOMES = {}
def enxuga(s):
    M, nf = [], 0
    for m in s.get("movimentos") or []:
        c = m.get("codigo"); NOMES.setdefault(str(c), m.get("nome"))
        if c in FORA: nf += 1; continue
        M.append([c, str(m.get("dataHora"))[:10], [[k.get("codigo"), k.get("valor")] for k in m.get("complementosTabelados") or []]])
    o = s.get("orgaoJulgador") or {}; ass = [a for a in (s.get("assuntos") or []) if isinstance(a, dict)]
    for a in ass: NOMES.setdefault("A%s" % a.get("codigo"), a.get("nome"))
    return dict(q=s.get("_q"), pid=pid(s["numeroProcesso"]), grau=s.get("grau"), classe=(s.get("classe") or {}).get("codigo"), aj=str(s.get("dataAjuizamento"))[:19], org=o.get("codigo"), org_nome=o.get("nome"), ibge=o.get("codigoMunicipioIBGE"), ass=[a.get("codigo") for a in ass], atual=str(s.get("dataHoraUltimaAtualizacao"))[:10], mov=sorted(M, key=lambda x: x[1]), n_exped=nf)
GRANDES = {"tjsp", "tjrs", "tjrj", "tjsc", "tjpr", "trf4", "tjmg", "trf1"}   # volume alto: direto por ano
def cel(a):
    (y1, y2), tr = a; f = P / f"{tr}_{y1}.json.gz"
    if f.exists(): return
    def cons(ya, yb, n, tent): return dj(tr, {"size": n, "track_total_hits": True, "_source": SRC, "query": {"function_score": {"query": {"bool": {"filter": [{"terms": {"assuntos.codigo": MED}}, {"terms": {"grau.keyword": ["G1", "JE"]}}, faixa(ya, 1, yb, 1)]}}, "random_score": {"seed": 20261223, "field": "_seq_no"}, "boost_mode": "replace"}}}, n=tent)
    H, part, tot, tk = [], [], 0, 0; j0 = None if tr in GRANDES else cons(y1, y2, N, 2); par = False
    for ya, yb in ([(y1, y2)] if j0 else [(y, y + 1) for y in range(y1, y2)]):   # estrato: janela inteira ou, se o gateway cortar, ano a ano
        j = j0 or cons(ya, yb, N // 4, 4)
        if not j: print(tr, y1, "FALHOU", flush=True); return
        h = [dict(x["_source"], _q=ya) for x in j["hits"]["hits"]]; H += h; tot += j["hits"]["total"]["value"]; tk += j["took"]; par |= bool(j.get("timed_out") or j["_shards"].get("failed")); part.append([ya, yb, j["hits"]["total"]["value"], len(h)])
    nums = sorted({h["numeroProcesso"] for h in H}); R2 = []; ok2 = True; campo = "numeroProcesso"
    for b in range(0, len(nums), 1000):
        k = dj(tr, {"size": 5000, "_source": SRC, "query": {"bool": {"filter": [{"terms": {campo: nums[b:b + 1000]}}, {"terms": {"grau.keyword": ["G2", "TR", "TRU"]}}]}}}); ok2 &= bool(k); R2 += [h["_source"] for h in k["hits"]["hits"]] if k else []
    o = dict(trib=tr, ano=y1, fim=y2 - 1, total=tot, partes=part, parcial=par, g2_ok=ok2, g1=[enxuga(h) for h in H], g2=[enxuga(h) for h in R2]); f.write_bytes(gzip.compress(json.dumps(o, ensure_ascii=False).encode())); registrar("datajud_processos", f"api_publica_{tr}/_search#amostra_{y1}_{y2 - 1}_seed20261223", f)
    print(time.strftime("%H:%M:%S"), tr, y1, "total", tot, "g1", len(H), "g2", len(R2), f"{tk/1000:.0f}s", "ok" if ok2 and not par else "PARCIAL", flush=True)
    q = D4 / "nomes_codigos.json"
    with _t: v = json.loads(q.read_text()) if q.exists() else {}; q.write_text(json.dumps({**v, **dict(NOMES)}, ensure_ascii=False))
if __name__ == "__main__":
    ORD = "tjrr tjap tjac tjto tjdft tjse tjro tjal tjam tjpi tjrn tjpb tjma tjpa tjms tjmt tjes tjce tjpe tjba tjgo trf6 trf5 trf2 trf3 tjsc tjpr tjrj trf1 trf4 tjmg tjrs tjsp".split()
    for volta in range(3):   # repete o que falhou
        with ThreadPoolExecutor(int(os.environ.get("NC", 3))) as ex: list(ex.map(cel, [(y, t) for y in JAN for t in ORD]))
    print("FIM", len(list(P.glob("*.gz"))), "de", len(JAN) * len(ORD), flush=True)
