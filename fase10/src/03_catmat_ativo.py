"""Vínculo CATMAT -> princípio ativo por duas evidências independentes: (T) texto normalizado do catálogo; (R) registro Anvisa digitado nas compras do BPS."""
from c10 import *; from farmaco import *; from rapidfuzz import process, fuzz
D = str(D10); c = con()
k = pd.read_parquet(D10/"fonte_catmat.parquet"); m = pd.read_parquet(D10/"fonte_cmed.parquet", columns=["registro","registro9","chave","ggrem"]); a = pd.read_parquet(D10/"fonte_anvisa.parquet", columns=["registro9","chave"])
KC, KA = set(m.chave), set(a.chave.dropna()); K = KC | KA
c.register("m9", m.dropna(subset=["registro9"]).groupby("registro9").chave.agg(lambda s: s.mode()[0]).reset_index()); c.register("a9", a.dropna())
r = c.execute(f"""select cast(cast(q.catmat as bigint) as varchar) catmat, coalesce(m9.chave,a9.chave) reg, count(*) n from '{RA}/fase2/data/aquisicoes.parquet' q left join m9 on substr(q.registro,1,9)=m9.registro9 left join a9 on substr(q.registro,1,9)=a9.registro9 where q.registro is not null group by all""").fetchdf()
print("linhas com registro", r.n.sum(), "registro reconhecido", round(r[r.reg.notna()].n.sum()/r.n.sum(), 3)); r = r.dropna().sort_values("n", ascending=False); r["tot"] = r.groupby("catmat").n.transform("sum")
t = r.drop_duplicates("catmat").rename(columns=dict(reg="r_chave", n="r_n", tot="r_tot")); t["r_parc"] = t.r_n/t.r_tot; alt = r[~r.index.isin(t.index)].groupby("catmat").apply(lambda g: "; ".join(f"{x} ({n})" for x, n in zip(g.reg[:3], g.n[:3]))).rename("alternativas_registro")
k = k.merge(t[["catmat","r_chave","r_n","r_tot","r_parc"]], on="catmat", how="left").merge(alt, on="catmat", how="left")
GEN = re.compile(r"^(insulina|vitaminas|.*vitaminas.*|extrato medicinal|multivitaminas|aminoacidos|fitoterapico|vacina|interferona|contraste.*|probiotico|oligoelementos|nutricao.*|.*fator.*coagulacao.*|soro|antigeno|b12.*|medicamento.*|ferro|iii|imunoglobulina|homeopat.*|formula.*|canabinol|enzimas.*|solucao.*|ringer.*|oral reidratacao sais|ferro iii|pulmonar surfactante|insulina.*protamina)$")
def ok(s): return set(s.split(" + "))
L = sorted(x for x in K if len(x) >= 6); st = []
for x in k.itertuples():
    T = x.chave in K; R = isinstance(x.r_chave, str) and x.r_n >= 3 and x.r_parc >= .6; Rf = R and x.r_n >= 10 and x.r_parc >= .8; g = bool(GEN.match(x.chave or ""))
    if g and not Rf: st.append((None, "ambíguo", "nome genérico do catálogo", x.r_chave if R else None, None)); continue
    if isinstance(x.falta, str) and x.falta and not x.completada and not (R and x.chave == x.r_chave): st.append((x.chave if T else None, "ambíguo", "componente citado e não contemplado", x.falta + (f" (registro: {x.r_chave})" if R else ""), None)); continue
    if T and R and x.chave == x.r_chave: st.append((x.chave, "confirmado", "texto + registro", None, 100)); continue
    if T and not R: st.append((x.chave, "provável", "texto exato", x.r_chave if isinstance(x.r_chave, str) else None, 100)); continue
    if R:
        s = fuzz.token_set_ratio(x.chave, x.r_chave); A, B = ok(x.chave), ok(x.r_chave)
        if not T and Rf and (s >= 60 or g): st.append((x.r_chave, "provável", "registro (texto parecido)" if not g else "registro (nome genérico)", x.chave, s)); continue
        if T and Rf and len(A) == len(B) and all(any(set(y.split()) <= set(z.split()) for z in B) for y in A): st.append((x.r_chave, "provável", "registro (pró-fármaco ou origem não informada no catálogo)", x.chave, s)); continue
        if T and (A < B or B < A): st.append((x.chave, "ambíguo", "associação incompleta em uma das fontes", x.r_chave, s)); continue
        if T: st.append((x.chave, "ambíguo", "texto e registro divergem", x.r_chave, s)); continue
        st.append((None, "ambíguo", "texto desconhecido; registro diverge", x.r_chave, s)); continue
    f = process.extractOne(x.chave, L, scorer=fuzz.ratio, score_cutoff=88) if x.chave and len(x.chave) >= 6 else None
    st.append((None, "ambíguo", "texto aproximado", f[0], f[1]) if f else (None, "não identificado", "só no catálogo de compras", None, None))
k[["chave_final","status","metodo","alternativa","similaridade"]] = pd.DataFrame(st, index=k.index)
n = c.execute(f"select cast(cast(catmat as bigint) as varchar) catmat, count(*) n_compras, sum(valor_real) valor from '{RA}/fase9a/data/compras_limpa.parquet' group by 1").fetchdf(); k = k.merge(n, on="catmat", how="left"); k[["n_compras","valor"]] = k[["n_compras","valor"]].fillna(0); k.to_parquet(D10/"tmp_catmat_ativo.parquet", index=False)
u = k[k.n_compras > 0]; g = k.groupby("status").agg(itens=("catmat","size"), linhas=("n_compras","sum"), valor=("valor","sum")); g["pct_linhas"] = (g.linhas/g.linhas.sum()).round(4); g["pct_valor"] = (g.valor/g.valor.sum()).round(4); print(g.to_string()); print(k.groupby(["status","metodo"]).agg(itens=("catmat","size"), linhas=("n_compras","sum")).to_string())
z = k[k.chave.isin(K) & k.r_n.ge(10) & k.r_parc.ge(.8) & ~k.chave.map(lambda x: bool(GEN.match(x or "")))]; print("CONCORDÂNCIA texto x registro:", len(z), round((z.chave == z.r_chave).mean(), 4), "ponderada", round((z.n_compras*(z.chave == z.r_chave)).sum()/z.n_compras.sum(), 4))
if __name__ == "__main__":
    print(k[k.status.eq("ambíguo") & ~k.metodo.eq("nome genérico do catálogo")].sort_values("n_compras", ascending=False).head(24)[["descricao","chave","alternativa","r_n","r_parc","n_compras"]].to_string(index=False, max_colwidth=50)); w = k[k.metodo.eq("texto exato") & k.alternativa.notna() & (k.alternativa != k.chave)]; print("texto exato com registro minoritário diferente:", len(w), w.n_compras.sum())
