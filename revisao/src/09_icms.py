"""A vantagem do Ministério aparece também nos medicamentos isentos de ICMS em compra pública (Convênio 87/02)?"""
import sys, glob, duckdb, pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
fs = sorted(glob.glob("/mnt/dados_linux/datasets/atlas/fase2/bruto/cmed/pmvg_202[2-6]*")); D = []
for f in [f for f in fs if any(k in f for k in ("2024_06","2025_06","2026_00"))]:
    r = None
    for e in ("xlrd", "openpyxl"):
        try: r = pd.read_excel(f, header=None, engine=e, dtype=str); break
        except Exception as x: err = str(x)[:80]
    if r is None: print(f, err); continue
    h = next((i for i in range(min(120, len(r))) if r.iloc[i].astype(str).str.strip().str.upper().str.fullmatch(r"(C[ÓO]DIGO )?GGREM").any()), None); r.columns = [str(x).strip().upper() for x in r.iloc[h]]; r = r.iloc[h+1:]; k = [x for x in r.columns if "CONFAZ" in x or "ICMS 0" in x]; g = [x for x in r.columns if "GGREM" in x][0]; print(f.split("/")[-1], len(r), k); D.append(r[[g]+k].rename(columns={g: "ggrem"}))
i = pd.concat(D).drop_duplicates("ggrem", keep="last"); kc = [x for x in i.columns if "CONFAZ" in x][0]; i["isento"] = i[kc].astype(str).str.lower().str.startswith("s"); print("apresentações isentas", round(100*i.isento.mean(), 1), "%")
c = duckdb.connect("fase10/atlas.duckdb", read_only=True); c.register("i", i[["ggrem", "isento"]])
print(c.sql("describe compras.precos_cmed").df().column_name.tolist())
c.sql("create temp table iso as select id_formulacao, avg(isento::int) iso, count(*) n from (select distinct id_formulacao, ggrem from compras.precos_cmed where id_formulacao is not null) p join i using(ggrem) group by 1")
p = c.sql("""with b as (select catmat||'|'||un_norm item, id_formulacao, ano, comprador, preco_real p, tipo_valor, g_fab from compras.aquisicoes_unicas where preco_real>0 and not extremo and not judicial and alerta is null)
, m as (select item, id_formulacao, ano, exp(avg(ln(p))) pm, bool_and(tipo_valor like 'ata%') ata from b where comprador='Ministério da Saúde' group by all), o as (select item, ano, median(p) po, count(*) n from b where comprador in('Estadual','Municipal','Federal') group by all)
select m.*, o.po, o.n, iso.iso from m join o using(item,ano) left join iso using(id_formulacao) where o.n>=5""").df(); p["l"] = np.log(p.pm/p.po); p["g"] = np.select([p.iso >= .9, p.iso <= .1, p.iso.notna()], ["isento", "tributado", "misto"], "sem vínculo"); rng = np.random.default_rng(1)
def r(z):
    ids = z.item.unique(); G = {k: v.l.values for k, v in z.groupby("item")}; B = [np.median(np.concatenate([G[a] for a in rng.choice(ids, len(ids))])) for _ in range(800)] if len(ids) > 4 else [np.nan]; return pd.Series(dict(pares=len(z), itens=len(ids), dif=100*(np.exp(z.l.median())-1), lo=100*(np.exp(np.percentile(B, 2.5))-1), hi=100*(np.exp(np.percentile(B, 97.5))-1)))
print("todas as compras do MS"); print(p.groupby("g").apply(r).round(1)); print("sem atas"); print(p[~p.ata].groupby("g").apply(r).round(1))
