"""Extrai das bases do HD as tabelas pequenas que alimentam os gráficos do README. Depois disso, 01_graficos.py roda num clone. Nada novo é estimado: são contagens e recortes das fases."""
import sys, json, collections, pathlib, warnings; warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[2]; D = R/"leiame/data"; sys.path.insert(0, str(R/"artigo_judicializacao/src")); sys.dont_write_bytecode = True
from cj import *; import duckdb
W = lambda y, p: 100*float(np.average(np.asarray(y, float), weights=p))
# 1. contornos das UFs: segmentos que aparecem uma só vez dentro do Estado
MALHA = pathlib.Path("/mnt/dados_linux/projetos/projeto-federa/raw/ibge/malha/municipios_qualidade_minima.geojson")
COD = dict(zip([11,12,13,14,15,16,17,21,22,23,24,25,26,27,28,29,31,32,33,35,41,42,43,50,51,52,53], "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split())); S = collections.defaultdict(collections.Counter)
for f in json.loads(MALHA.read_text())["features"]:
    g = f["geometry"]; u = COD[int(f["properties"]["codarea"][:2])]
    for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
        for an in p:
            q = [(round(a[0], 4), round(a[1], 4)) for a in an]
            for a, b in zip(q, q[1:]):
                if a != b: S[u][(min(a, b), max(a, b))] += 1
O = {}
for u, c in S.items():
    V = collections.defaultdict(set)
    for (a, b), n in c.items():
        if n == 1: V[a].add(b); V[b].add(a)
    L = []
    while V:
        a = next(iter(V)); an = [a]
        while V.get(a):
            b = V[a].pop(); V[b].discard(a); V.pop(a) if not V[a] else None; V.pop(b) if b in V and not V[b] else None; an.append(b); a = b
        V.pop(a, None)
        if len(an) > 8: L.append(an)
    O[u] = L
(D/"ufs.json").write_text(json.dumps(O))
# 2. liminares por trimestre de ajuizamento, Justiça Estadual
d = pr.base(); d["k"] = np.floor(((d.aj.dt.year-2024)*12+d.aj.dt.month-9-(d.aj.dt.day < 20))/3); e = d[(d.ramo == "Estadual")&d.k.between(-12, 6)]; dec = e.dias_tut.between(0, 90)
pd.DataFrame([dict(k=int(k), n=len(g), decididas=W(dec[g.index], g.peso), entre_decididas=W(g.tut_ok[dec[g.index]], g.peso[dec[g.index]]), entre_todas=W(g.tut_ok&dec[g.index], g.peso)) for k, g in e.groupby("k")]).round(2).to_csv(D/"liminares_trimestre.csv", index=False)
# 3. por tribunal estadual: liminares decididas nos 12 meses antes e depois do STF
b = base("liminar"); b = b[~b.fed&b.k.between(-4, 7)]; L = []
for t, g in b.groupby("trib"):
    a, z = g[g.pos == 0], g[g.pos == 1]
    if min(len(a), len(z)) >= 50: L.append(dict(trib=t, antes=W(a.y, a.peso), n_antes=len(a), depois=W(z.y, z.peso), n_depois=len(z)))
pd.DataFrame(L).round(1).to_csv(D/"tribunais_antes_depois.csv", index=False)
# 4. recusados pela CONITEC e concedidos
c = duckdb.connect(str(R/"fase10/atlas.duckdb"), read_only=True)
c.sql("""with h as (select distinct a.id_ativo, c.data_publicacao dt, c.decisao_positiva pos from saude.conitec_ativo a join saude.conitec c using(linha_planilha) where a.id_ativo is not null and a.status in('confirmado','provável') and c.decisao_positiva is not null and c.universo_acesso),
 m as (select uid, any_value(id_ativo) id_ativo from saude.decisao_ativo group by uid having count(*)=1 and any_value(id_ativo) is not null),
 j as (select d.uid, d.y, m.id_ativo, count(h.dt) filter(h.dt<=d.data) n, coalesce(bool_or(h.pos) filter(h.dt<=d.data),false) pos from saude.decisoes d join m using(uid) left join h using(id_ativo) where d.merito_alvo and d.y is not null group by all)
 select a.nome, count(*) decisoes, cast(sum(y) as int) concedidas from j join mestre.dim_ativo a using(id_ativo) where n>0 and not pos group by 1 order by 3 desc, 1 limit 12""").df().to_csv(D/"recusados_concedidos.csv", index=False)
# 5. QALY: um valor por avaliação (só razão e decisão)
c.sql("select cast(round(rcei_real) as bigint) rcei_real, decisao_positiva from saude.avaliacoes_qaly where not dup and rcei_real>0 and tipo='Medicamento' and decisao_positiva is not null").df().to_csv(D/"qaly.csv", index=False)
# 6. acervo por ano
c.sql("select ano, count(*) filter(fonte='BPS') bps, count(*) filter(fonte<>'BPS') compras_gov from compras.aquisicoes group by 1 order by 1").df().to_csv(D/"compras_ano.csv", index=False)
print({u: len(v) for u, v in O.items()}); [print(f.name, f.stat().st_size, "\n", f.read_text()[:420]) for f in sorted(D.glob("*.csv"))]; print((D/"ufs.json").stat().st_size)
