"""Base mestra: ativo -> formulação -> apresentação (GGREM) -> produto (registro). Pontes de identificadores com status, método e alternativa."""
from c10 import *; from farmaco import *; import collections
m = pd.read_parquet(D10/"fonte_cmed.parquet"); a = pd.read_parquet(D10/"fonte_anvisa.parquet"); k = pd.read_parquet(D10/"tmp_catmat_ativo.parquet"); t = pd.read_parquet(D10/"fonte_atc.parquet")
KC, KA = set(m.chave) - {""}, set(a.chave.dropna()) - {""}; k["chave_uso"] = k.chave_final.where(k.chave_final.notna(), k.chave.where(k.status.eq("não identificado")))
KP = set(k.chave_uso.dropna()) - {""}; KX = {y for x in KC | KA | KP for y in x.split(" + ")}; A = pd.DataFrame({"chave": sorted(KC | KA | KP | KX)}); A["id_ativo"] = ["A" + hashlib.sha1(x.encode()).hexdigest()[:9] for x in A.chave]; ID = A.set_index("chave").id_ativo
assert A.id_ativo.is_unique
md = lambda s: (lambda v: v.index[0] if len(v) else None)(s.value_counts()); nm = m.groupby("chave").substancia.agg(md); nc = k[k.chave_uso.eq(k.chave)].groupby("chave").nome_pdm.agg(md); na = a.groupby("chave").pa.agg(md)
A["nome"] = A.chave.map(nm).fillna(A.chave.map(na).str.upper()).fillna(A.chave.map(nc)); A["origem_nome"] = ["CMED" if x in KC else "Anvisa" if x in KA else "CATMAT" if x in KP else "só como componente" for x in A.chave]; A["nome"] = A.nome.fillna(A.chave.str.upper()); A["n_componentes"] = A.chave.str.count(r" \+ ") + 1
A["em_cmed"] = A.chave.isin(KC); A["em_anvisa"] = A.chave.isin(KA); A["em_compras"] = A.chave.isin(set(k[k.n_compras > 0].chave_uso.dropna())); A["biologico"] = A.chave.map(a[a.categoria.str.contains("Biol", na=False)].groupby("chave").size()).notna()
g = t[t.atc.str.len().eq(5) & t.parcela.ge(.05) & t.n.ge(3)].sort_values("n", ascending=False).groupby("chave").agg(atc4=("atc","first"), atc4_todos=("atc", "|".join), atc_n=("n","sum")); A = A.merge(g, on="chave", how="left"); A["atc1"] = A.atc4.str[0]; A["atc_multiplo"] = A.atc4_todos.str.contains("|", regex=False)
A["classe_ephmra"] = A.chave.map(m.dropna(subset=["classe_ephmra"]).groupby("chave").classe_ephmra.agg(md)); A["primeira_lista_cmed"] = A.chave.map(m.groupby("chave").primeira_lista.min()); A["primeiro_registro_anvisa"] = A.chave.map(a.groupby("chave").primeiro_ato.min()); A.to_parquet(D10/"dim_ativo.parquet", index=False)
C = A[["id_ativo","chave"]].assign(componente=A.chave.str.split(" + ", regex=False)).explode("componente"); C["id_componente"] = C.componente.map(lambda x: "A" + hashlib.sha1(x.encode()).hexdigest()[:9]); C["componente_tem_ficha"] = C.componente.isin(set(A.chave)); C.drop(columns="chave").to_parquet(D10/"ponte_ativo_componente.parquet", index=False)
def fid(d):
    s = d.id_ativo.fillna("") + "|" + d.ester.fillna("") + "|" + d.conc.fillna("?") + "|" + d.forma.fillna("?"); ok = d.id_ativo.notna() & d.conc.notna() & d.forma.notna(); return s.map(lambda x: "F" + hashlib.sha1(x.encode()).hexdigest()[:10]).where(ok)
m["id_ativo"] = m.chave.map(ID); m["id_formulacao"] = fid(m); k["id_ativo"] = k.chave_uso.map(ID); k["id_formulacao"] = fid(k)
F = pd.concat([m[["id_formulacao","id_ativo","ester","conc","forma","via"]].assign(f="cmed"), k[["id_formulacao","id_ativo","ester","conc","forma","via"]].assign(f="catmat")]).dropna(subset=["id_formulacao"]); FF = F.drop_duplicates("id_formulacao").drop(columns="f"); s = F.groupby("id_formulacao").f.agg(set); FF["em_cmed"] = FF.id_formulacao.map(s).map(lambda x: "cmed" in x); FF["em_catmat"] = FF.id_formulacao.map(s).map(lambda x: "catmat" in x)
FF.to_parquet(D10/"dim_formulacao.parquet", index=False); SC = set(FF[FF.em_cmed].id_formulacao)
# apresentação
az = a.set_index("registro9").chave; m["chave_anvisa"] = m.registro9.map(az)
def cf(x, y): return "sem registro na Anvisa" if not isinstance(y, str) or not y else "confirmado" if x == y else "ambíguo: associação" if set(x.split(" + ")) & set(y.split(" + ")) else "ambíguo: divergente"
m["status_ativo"] = [cf(x, y) for x, y in zip(m.chave, m.chave_anvisa)]; dup = m[m.ean.notna()].groupby("ean").ggrem.transform("nunique"); m["ean_repetido"] = m.ggrem.map(pd.Series(dup.values, index=m[m.ean.notna()].ggrem)).fillna(1).gt(1)
m[["ggrem","registro","registro9","ean","ean_repetido","id_ativo","id_formulacao","status_ativo","substancia","sal","ester","conc","forma","via","n_unid","tipo_unid","volume","produto","laboratorio","cnpj","apresentacao","classe_ephmra","tipo","primeira_lista","ultima_lista","n_listas","n_registros","n_eans"]].to_parquet(D10/"dim_apresentacao.parquet", index=False)
# produto
p = a.assign(fonte="Anvisa"); f = m[m.registro9.notna() & ~m.registro9.isin(set(a.registro9))].groupby("registro9").agg(produto=("produto", md), detentor=("laboratorio", md), cnpj_detentor=("cnpj", lambda s: md(s) if s.notna().any() else None), chave=("chave", md), categoria=("tipo", lambda s: md(s) if s.notna().any() else None)).reset_index().assign(fonte="CMED")
p = pd.concat([p, f], ignore_index=True); p["id_ativo"] = p.chave.map(ID); p["em_cmed"] = p.registro9.isin(set(m.registro9.dropna())); p[["registro9","produto","id_ativo","categoria","classe","detentor","cnpj_detentor","situacao","primeiro_ato","vencimento","em_cmed","fonte"]].to_parquet(D10/"dim_produto.parquet", index=False)
# CATMAT -> formulação: candidatos por texto (ativo, variante, concentração, forma) x formulação do registro digitado nas compras
c = con(); c.register("ap", m[["registro","id_formulacao"]].dropna().groupby("registro").id_formulacao.agg(lambda s: s.iloc[0] if s.nunique() == 1 else None).dropna().reset_index())
rg = c.execute(f"""select cast(cast(q.catmat as bigint) as varchar) catmat, ap.id_formulacao f, count(*) n from '{RA}/fase2/data/aquisicoes.parquet' q join ap on q.registro=ap.registro group by all""").fetchdf(); RG = {a: dict(zip(b.f, b.n)) for a, b in rg.groupby("catmat")}
CF = m.dropna(subset=["id_formulacao"]).drop_duplicates(["id_formulacao","volume"]); CF["ester"] = CF.ester.fillna(""); BY = {a: list(b[["id_formulacao","ester","conc","volume","forma"]].itertuples(index=False)) for a, b in CF.groupby("id_ativo")}; IA = dict(zip(CF.id_formulacao, CF.id_ativo)); FO = dict(zip(CF.id_formulacao, CF.forma)); TX = {x.id_formulacao: f"{x.conc} / {x.forma}" + (f" / {x.ester}" if x.ester else "") for x in CF.itertuples()}
def fm(r):
    """-> id_formulacao, status, método, candidatos, nº de registros coerentes, parcela"""
    if not isinstance(r.id_ativo, str): return None, "sem ativo", None, None, 0, None
    if r.status == "ambíguo": return None, "ambígua", "princípio ativo ambíguo", None, 0, None
    C = {}; e = r.ester or ""
    for f, es, co, vo, fo in BY.get(r.id_ativo, []):
        q = conc_compat(r.conc, co, vo) or (conc_compat(r.conc_alt, co, vo) and "equivalente")
        if q and forma_compat(r.forma, fo, r.descricao, f in RG.get(r.catmat, {})) and (e == es or not e or (set(e.split()) & set(es.split()) and not {"nph","regular"} & set(e.split()) ^ set(es.split()) & {"nph","regular"})): C[f] = (q, e == es, r.forma == fo)
    R = {f: n for f, n in RG.get(r.catmat, {}).items() if IA.get(f) == r.id_ativo}; tot = sum(R.values()); dentro = {f: n for f, n in R.items() if f in C}; sd = sum(dentro.values()); alt = " || ".join(TX[f] for f in sorted(C)[:4]) or None
    if tot >= 3 and C and sd/tot >= .6:
        t = max(dentro, key=dentro.get); return (t, "confirmada", "texto + registro" + ("" if dentro[t]/sd >= .6 else " (várias equivalentes)"), alt, sd, sd/tot)
    if tot >= 10 and max(R.values())/tot >= .8 and not isinstance(r.conc, str): t = max(R, key=R.get); return t, "provável", "só registro (catálogo sem concentração)", TX[t], tot, R[t]/tot
    if tot >= 5 and sd/tot < .4 and isinstance(r.conc, str):
        z = {f: n for f, n in R.items() if razao(r.chave_uso, r.conc, TX[f].split(" / ")[0]) and forma_compat(r.forma, FO[f])}
        if sum(z.values())/tot >= .6: t = max(z, key=z.get); return t, "provável", "registro; concentração em outra base (sal, base ou elemento)", TX[t], tot, sum(z.values())/tot
    if not isinstance(r.conc, str): return None, "não identificada", "catálogo sem concentração", " || ".join(TX[f] for f in sorted(R, key=R.get, reverse=True)[:3]) or None, tot, None
    if tot >= 5 and sd/tot < .4: t = max(R, key=R.get); return None, "ambígua", "registro diverge do texto", TX[t] + (f" (texto: {alt})" if alt else ""), tot, R[t]/tot
    if len(C) == 1: f = next(iter(C)); return f, "provável", "texto, candidata única", None, tot, sd/tot if tot else None
    if len(C) > 1:
        X = [f for f, z in C.items() if z[0] == "igual" and z[1] and z[2]]
        if len(X) == 1: return X[0], "provável", "texto exato entre várias", alt, tot, sd/tot if tot else None
        if len({FO[f] for f in C}) == 1 and all(z[0] == "igual" for z in C.values()): return None, "ambígua", "variante (éster/tipo) não informada", alt, tot, None
        return None, "ambígua", "várias formas possíveis", alt, tot, None
    if not isinstance(r.conc, str): return None, "não identificada", "catálogo sem concentração", None, tot, None
    return (r.id_formulacao, "sem par na CMED", "concentração, forma ou variante sem par", None, tot, None) if isinstance(r.id_formulacao, str) else (None, "sem par na CMED", "concentração, forma ou variante sem par", None, tot, None)
Z = pd.DataFrame([fm(r) for r in k.itertuples()], columns=["id_formulacao","status_formulacao","metodo_formulacao","formulacoes_alternativas","n_registro_formulacao","parcela_formulacao"], index=k.index)
for z in Z: k[z] = Z[z]
k["forma_usada"] = k.id_formulacao.map(FO).fillna(k.forma)
k = k.rename(columns=dict(status="status_ativo", metodo="metodo_ativo", r_chave="ativo_pelo_registro", r_n="n_registro", r_parc="parcela_registro", alternativa="ativo_alternativo")); k[["catmat","pdm","nome_pdm","descricao","id_ativo","status_ativo","metodo_ativo","ativo_alternativo","similaridade","ativo_pelo_registro","n_registro","parcela_registro","alternativas_registro","ester","conc","forma","forma_usada","id_formulacao","status_formulacao","metodo_formulacao","formulacoes_alternativas","n_registro_formulacao","parcela_formulacao","falta","completada","n_compras","valor"]].to_parquet(D10/"ponte_catmat.parquet", index=False)
B = [m[["ggrem","id_ativo","id_formulacao","registro9"]].assign(tipo="GGREM", valor=m.ggrem), m[m.registro.notna()].groupby("registro").agg(id_ativo=("id_ativo", md), id_formulacao=("id_formulacao", lambda s: s.iloc[0] if s.nunique(dropna=False) == 1 else None), registro9=("registro9","first"), ggrem=("ggrem", lambda s: s.iloc[0] if s.nunique() == 1 else None), n=("ggrem","nunique")).reset_index(names="valor").assign(tipo="REGISTRO13"), m[m.ean.notna()].groupby("ean").agg(id_ativo=("id_ativo", md), id_formulacao=("id_formulacao", lambda s: s.iloc[0] if s.nunique(dropna=False) == 1 else None), registro9=("registro9","first"), ggrem=("ggrem", lambda s: s.iloc[0] if s.nunique() == 1 else None), n=("ggrem","nunique")).reset_index(names="valor").assign(tipo="EAN"), p[["registro9","id_ativo"]].assign(tipo="REGISTRO9", valor=p.registro9), k[["catmat","id_ativo","id_formulacao"]].assign(tipo="CATMAT", valor=k.catmat)]
B = pd.concat(B, ignore_index=True)[["tipo","valor","id_ativo","id_formulacao","registro9","ggrem","n"]].rename(columns={"n":"n_ggrem"}); assert not B.duplicated(["tipo","valor"]).any(); B.to_parquet(D10/"ponte_identificadores.parquet", index=False)
print("ativos", len(A), "| com ATC", A.atc4.notna().sum(), "| na CMED", A.em_cmed.sum(), "| formulações", len(FF), "| ambas", (FF.em_cmed & FF.em_catmat).sum(), "| apresentações", len(m), "| produtos", len(p)); print(B.tipo.value_counts().to_dict()); print(m.status_ativo.value_counts(normalize=True).round(3).to_dict(), "EAN repetido", m.ean_repetido.sum())
u = k[k.n_compras > 0]; print(u.groupby("status_formulacao").agg(itens=("catmat","size"), linhas=("n_compras","sum"), valor=("valor","sum")).assign(pl=lambda d: (d.linhas/d.linhas.sum()).round(3), pv=lambda d: (d.valor/d.valor.sum()).round(3)).to_string()); print("ATC nas compras:", round(u[u.id_ativo.isin(A[A.atc4.notna()].id_ativo)].n_compras.sum()/u.n_compras.sum(), 3))
