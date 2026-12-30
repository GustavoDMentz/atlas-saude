"""Auditoria do conjunto inteiro por verificações independentes do vinculador. Cada bloco grava data/aud_*.csv"""
from c10 import *; from farmaco import *; import sys
from rapidfuzz import process, fuzz
c = con(F10/"atlas.duckdb", ro=True); q = lambda s: c.execute(s).fetchdf(); o = sys.argv[1]; P = str(RA)
PAL = lambda s: set(re.findall(r"[a-z0-9]{4,}", sa(s).lower()))
if o == "componentes":   # nome de ativo conhecido presente na descrição mas fora do vínculo, e o inverso
    k = q("select catmat,descricao,nome_pdm,k.id_ativo,a.chave,k.status_ativo,k.n_compras from mestre.ponte_catmat k left join mestre.dim_ativo a using(id_ativo) where n_compras>0 and k.id_ativo is not null")
    A = q("select chave from mestre.dim_ativo where (em_cmed or em_anvisa) and n_componentes=1").chave; IGN = set("agua acido humana humano extrato oleo tipo vitamina solucao vacina alfa beta gama insulina glicose cloreto sodio calcio magnesio potassio zinco ferro alcool etilico glicerol propilenoglicol sorbitol lactose sacarose aroma metila isento sabor parabeno manitol lactato fosfato leve seco folha liquido adsorvida conjugada lipossomal peguilada base simples composta algodao hidroxido suspensao complexo especialmente manipulado manipulada".split()) | SALT | METT | {"valproato","colecalciferol"}
    W = {}; [W.setdefault(w, set()).add(x) for x in A for w in x.split() if len(w) >= 6 and w not in IGN and len(x.split()) <= 2]; R = []
    for r in k.itertuples():
        t = PAL(re.sub(r"EXCETO.*|ISENTO.*|S/ ?\w+|SEM \w+", " ", sa(r.descricao).upper())); u = set(re.findall(r"[a-z0-9]+", r.chave)); f = {w for w in t if w in W and w not in u and not any(fuzz.ratio(w, z) >= 80 for z in u)}; inv = [z for z in u if len(z) >= 6 and z not in IGN and z not in t and not any(fuzz.ratio(z, y) >= 80 for y in t)]
        if f or inv: R.append((r.catmat, r.descricao[:170], r.chave, r.status_ativo, "; ".join(sorted(f)), "; ".join(inv), r.n_compras))
    d = pd.DataFrame(R, columns=["catmat","descricao","chave","status","falta_no_vinculo","sobra_no_vinculo","n"]).sort_values("n", ascending=False); d.to_csv(D10/"aud_componentes.csv", index=False); print(len(k), "itens;", len(d), "sinalizados;", d.n.sum()); [print(int(r.n), "|", r.descricao[:120], "=>", r.chave[:60], "| FALTA", r.falta_no_vinculo, "| SOBRA", r.sobra_no_vinculo) for r in d.itertuples()]
elif o == "registro":   # concentração e forma do produto registrado na própria compra x as do catálogo
    d = q("""select k.catmat, any_value(p.descricao) descricao, any_value(p.conc) conc, any_value(p.forma_usada) forma, any_value(p.status_formulacao) st, m.conc rconc, m.forma rforma, count(*) n from compras.aquisicoes k join mestre.ponte_catmat p using(catmat) join (select registro, any_value(conc) conc, any_value(forma) forma from mestre.dim_apresentacao group by 1 having count(distinct conc)<=1 and count(distinct forma)<=1) m on m.registro=k.registro13 where k.coerencia_registro='coerente' group by all""")
    d.to_parquet(D10/"aud_registro.parquet", index=False); v = d[d.conc.notna() & d.rconc.notna()]; w = d[d.forma.notna() & d.rforma.notna()]; print("concentração igual", round(v[v.conc == v.rconc].n.sum()/v.n.sum(), 4), "compras", v.n.sum(), "| forma igual", round(w[w.forma == w.rforma].n.sum()/w.n.sum(), 4), w.n.sum())
    for s, g in v.groupby("st"): print("  conc", s[:45], round(g[g.conc == g.rconc].n.sum()/g.n.sum(), 4), g.n.sum())
    for s, g in w.groupby("st"): print("  forma", s[:45], round(g[g.forma == g.rforma].n.sum()/g.n.sum(), 4), g.n.sum())
    z = v[v.conc != v.rconc]; t = v.groupby("catmat").n.sum(); z = z.assign(tot=z.catmat.map(t)); z["p"] = z.n/z.tot; z = z.sort_values("n", ascending=False).drop_duplicates("catmat"); z.to_csv(D10/"aud_concentracao.csv", index=False); print("CONC divergente dominante (>50%):", (z.p > .5).sum()); [print(int(r.n), f"{r.p:.2f}", "|", r.descricao[:95], "|", r.conc, "<>", r.rconc) for r in z[z.p > .3].head(110).itertuples()]
    z = w[w.forma != w.rforma]; t = w.groupby("catmat").n.sum(); z = z.assign(tot=z.catmat.map(t)); z["p"] = z.n/z.tot; z = z.sort_values("n", ascending=False).drop_duplicates("catmat"); z.to_csv(D10/"aud_forma.csv", index=False); print("FORMA divergente dominante:", (z.p > .5).sum()); print(w[w.forma != w.rforma].groupby(["forma","rforma"]).n.sum().sort_values(ascending=False).head(22).to_string()); [print(int(r.n), f"{r.p:.2f}", "|", r.descricao[:95], "|", r.forma, "<>", r.rforma) for r in z[z.p > .5].head(60).itertuples()]

elif o == "fusoes":   # nomes brutos diferentes que caíram na mesma chave (fusão indevida?)
    a = q("select distinct substancia n, id_ativo from mestre.dim_apresentacao"); b = pd.read_parquet(D10/"fonte_anvisa.parquet", columns=["pa","chave"]).dropna().drop_duplicates(); ID = q("select chave,id_ativo from mestre.dim_ativo").set_index("chave").id_ativo; b["id_ativo"] = b.chave.map(ID); b = b.rename(columns={"pa":"n"})[["n","id_ativo"]]; k = q("select distinct componentes n, k.id_ativo from (select catmat, componentes from '"+str(D10)+"/fonte_catmat.parquet') f join mestre.ponte_catmat k using(catmat) where n_compras>0 and k.status_ativo in ('confirmado','provável')")
    x = pd.concat([a, b, k]).dropna(); ch = q("select id_ativo,chave from mestre.dim_ativo").set_index("id_ativo").chave; ST = set(HID.split("|")) | PAR | set("mono di tri hidratado hidratada idratado idratada monoidratado monoidratada anidro anidra".split()); x["r"] = x.n.map(lambda s: " ".join(sorted({w for w in re.findall(r"[a-z0-9]{3,}", sa(s).lower()) if w not in SALT and w not in METT and w not in PAR and not re.search(r"h?idrat", w)}))); g = x.groupby("id_ativo").r.agg(lambda s: sorted(set(s))); g = g[g.map(len) > 1]; print(len(g), "chaves com mais de um nome bruto sem sais")
    n = q("select id_ativo,sum(n_compras) n from mestre.ponte_catmat group by 1").set_index("id_ativo").n; L = [(int(n.get(i, 0) or 0), ch[i], v) for i, v in g.items() if " + " not in ch[i]]; [print(a, "|", b, "<=", " / ".join(v)[:230]) for a, b, v in sorted(L, key=lambda z: -z[0])]
elif o == "separacoes":   # chaves parecidas mantidas separadas (sinônimo ou grafia não unificada?)
    d = q("select a.chave, a.em_cmed, a.em_anvisa, coalesce(sum(k.n_compras),0) n from mestre.dim_ativo a left join mestre.ponte_catmat k using(id_ativo) where a.n_componentes=1 group by all"); C = d.chave.tolist(); N = d.set_index("chave").n.to_dict(); F = set(d[d.em_cmed | d.em_anvisa].chave); R = set()
    M = process.cdist(C, C, scorer=fuzz.ratio, score_cutoff=86, workers=3, dtype="uint8")
    import numpy as np
    for i, j in zip(*np.nonzero(M)):
        if i < j: R.add((C[i], C[j], int(M[i, j])))
    for x in C:
        t = set(x.split())
        if len(t) > 1:
            for y in t:
                if y in N and len(y) > 5: R.add((y, x, 0))
    R = [r for r in R if N[r[0]]+N[r[1]] > 0]; print(len(R)); [print(int(N[a]), int(N[b]), s, "|", a, "~", b) for a, b, s in sorted(R, key=lambda r: -min(N[r[0]], N[r[1]])*1e6-N[r[0]]-N[r[1]])]
