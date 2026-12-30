"""Centralização, volume, judicial e concorrência. Associações dentro de apresentação x ano (efeitos fixos); erro agrupado por apresentação. Uso: 02_precos.py base | modelos | pares"""
from cb import *; import pandas as pd, numpy as np
PQ = DB/"painel_precos.parquet"
def base():
    c = ["catmat","un_norm","ano","data","qtd","preco_real","valor_real","comprador","regiao","fonte","forma","modalidade","tipo_compra","judicial","g_fab","base_fab","g_forn","nat_forn","med","nome_pdm","classe_teto","uf","extremo"]
    d = pd.read_parquet(D9A/"compras_limpa.parquet", columns=c); d = d[(d.preco_real > 0)&(d.qtd > 0)&~d.extremo].copy()
    d["item"] = d.catmat.astype("int64").astype(str)+"|"+d.un_norm.astype(str); g = d.groupby("item").preco_real; md = g.transform("median")
    d["fora"] = (d.preco_real > 20*md)|(d.preco_real < md/20); d["emb"] = d.classe_teto.astype(str).str.contains("embalagem|3×")
    print("linhas", len(d), "descartadas por preço a mais de 20x da mediana do item", int(d.fora.sum()), "provável embalagem", int(d.emb.sum())); d = d[~d.fora&~d.emb].drop(columns=["fora","emb","extremo","classe_teto"])
    f = d[d.g_fab.notna()&d.base_fab.ne("fornecedor é fabricante")].groupby(["item","ano"]).g_fab.nunique(); d = d.join(f.rename("n_fab"), on=["item","ano"]); v = d.groupby(["item","ano"]).g_forn.nunique(); d = d.join(v.rename("n_forn"), on=["item","ano"])
    d["trim"] = d.data.dt.quarter; d.to_parquet(PQ, index=False)
def dem(X, gs, it=60, tol=1e-7):
    X = X.copy()
    for k in range(it):
        a = X.copy()
        for g, n in gs: 
            for j in range(X.shape[1]): X[:, j] -= (np.bincount(g, X[:, j], n)/np.maximum(np.bincount(g, minlength=n), 1))[g]
        if len(gs) == 1 or np.abs(X-a).max() < tol: break
    return X
def fe(d, xs, fes, cl="item"):
    gs = [(lambda c: (c.astype(np.int64), int(c.max())+1))(d.groupby(f, sort=False).ngroup().values) for f in fes]; keep = np.ones(len(d), bool)
    M = np.column_stack([np.log(d.preco_real.values)]+[d[x].values.astype(float) for x in xs]); W = dem(M, gs); y, X = W[:, 0], W[:, 1:]; ok = (X**2).sum(0) > 1e-3; full = X.shape[1]; X = X[:, ok]; b = np.linalg.solve(X.T@X, X.T@y); u = y-X@b
    c = d.groupby(cl, sort=False).ngroup().values; S = np.column_stack([np.bincount(c, X[:, j]*u) for j in range(X.shape[1])]); B = np.linalg.inv(X.T@X); V = B@(S.T@S)@B; se = np.sqrt(np.diag(V)); bb = np.full(full, np.nan); ss = bb.copy(); bb[ok] = b; ss[ok] = se; return bb, ss, 1-(u@u)/(y@y)
def modelos():
    bl = sys.argv[2]; d = pd.read_parquet(PQ, columns=["item","ano","trim","qtd","preco_real","comprador","regiao","judicial","g_fab","n_fab","forma","modalidade","fonte"]); d["regiao"] = d.regiao.astype(object).fillna("sem região"); d["trim"] = d.trim.fillna(0); d["lq"] = np.log(d.qtd); O = []
    d["ms"] = d.comprador.eq("Ministério da Saúde"); d["est"] = d.comprador.eq("Estadual"); d["fed"] = d.comprador.isin(["Federal","Fiocruz"]); d["ni"] = d.comprador.isin(["Não informado","Privada"]); d["disp"] = d.modalidade.astype(str).str.contains("Dispensa|Direta|Emerg"); d["inex"] = d.modalidade.astype(str).str.contains("Inexig"); d["srp"] = d.forma.eq("SISRP"); d["comp"] = d.fonte.eq("COMPRAS")
    B = ["ms","est","fed","ni","judicial","srp","comp"]; per = {"todos": d.ano > 0, "2010-2016": d.ano <= 2016, "2020-2026": d.ano >= 2020}
    def add(nome, x, xs, fes, k="todos"):
        b, se, r2 = fe(x, xs, fes)
        for n, bb, s in zip(xs, b, se): O.append(dict(modelo=nome, amostra=k, variavel=n, coef=bb, ep=s, lo=bb-1.96*s, hi=bb+1.96*s, n=len(x), itens=x.item.nunique(), r2_dentro=r2))
    for k, m in per.items():
        if (bl == "a") != (k == "todos"): continue
        x = d[m]; add("item×ano", x, B, [["item","ano"]], k); add("item×ano + volume", x, B+["lq"], [["item","ano"]], k)
    if bl == "a": y = d[d.g_fab.notna()]; add("item×ano×fabricante + volume", y, B+["lq"], [["item","ano","g_fab"]]); add("item×ano×trimestre + região + volume", d, B+["lq"], [["item","ano","trim"],["regiao"]])
    if bl == "a": z = d[d.fonte.eq("BPS")]; add("só BPS, com modalidade", z, ["ms","est","fed","ni","judicial","disp","inex","lq"], [["item","ano"]])
    if bl == "b": w = d[~d.judicial&d.n_fab.gt(0)]; w = w.assign(f2=w.n_fab.eq(2), f3=w.n_fab.between(3, 4), f5=w.n_fab.between(5, 9), f10=w.n_fab.ge(10)); add("fabricantes no ano (item + ano + volume)", w, ["f2","f3","f5","f10","lq"], [["item"],["ano"]])
    for a, m in {"1 fabricante": d.n_fab.eq(1), "2 a 3": d.n_fab.between(2, 3), "4 a 9": d.n_fab.between(4, 9), "10 ou mais": d.n_fab.ge(10)}.items(): bl == "b" and add("volume por nº de fabricantes", d[m], B+["lq"], [["item","ano"]], a)
    o = pd.DataFrame(O); o["efeito_pct"] = 100*(np.exp(o.coef)-1); q = o.variavel.eq("lq"); o.loc[q, "efeito_pct"] = 100*(2**o.coef[q]-1); o.to_csv(DB/f"modelos_preco_{bl}.csv", index=False); print(o[o.variavel.isin(["ms","est","judicial","lq","disp","inex","f2","f3","f5","f10"])][["modelo","amostra","variavel","efeito_pct","coef","ep","n"]].round(3).to_string())
def pares():
    d = pd.read_parquet(PQ, columns=["item","ano","qtd","preco_real","valor_real","comprador","judicial","g_fab","n_fab","med","nome_pdm","forma"]); d["ms"] = d.comprador.eq("Ministério da Saúde"); d["est"] = d.comprador.eq("Estadual"); O = []
    wm = lambda g: float((g.preco_real*g.qtd).sum()/g.qtd.sum())
    def par(k, nome):
        x = d[~(d.judicial&~d.ms)]; a = x[x.ms].groupby(k); b = x[~x.ms].groupby(k); A = pd.DataFrame({"p_ms": a.preco_real.median(), "q_ms": a.qtd.sum(), "v_ms": a.valor_real.sum(), "n_ms": a.size()}); B = pd.DataFrame({"p_out": b.preco_real.median(), "q_out": b.qtd.sum(), "v_out": b.valor_real.sum(), "n_out": b.size(), "p25_out": b.preco_real.quantile(.25)})
        p = A.join(B, how="inner").reset_index(); p["r"] = p.p_ms/p.p_out; p["nivel"] = nome; return p
    P = par(["item","ano"], "apresentação×ano"); Q = par(["item","ano","g_fab"], "apresentação×ano×fabricante"); ref = d.drop_duplicates("item").set_index("item")[["nome_pdm","med"]]; P = P.join(ref, on="item"); Q = Q.join(ref, on="item")
    nf = d.groupby(["item","ano"]).n_fab.max(); P = P.join(nf, on=["item","ano"]); pd.concat([P, Q]).to_csv(DB/"pares_centralizado.csv", index=False); rng = np.random.default_rng(9); R = {}
    for n, p in (("apresentação×ano", P), ("mesmo fabricante", Q), ("≥3 compras dos outros", P[P.n_out >= 3]), ("1 fabricante", P[P.n_fab.eq(1)]), ("≥5 fabricantes", P[P.n_fab.ge(5)])):
        l = np.log(p.r); its = p.item.unique(); g = {i: v.values for i, v in l.groupby(p.item)}; bs = [np.median(np.concatenate([g[i] for i in rng.choice(its, len(its))])) for _ in range(400)]; v = p.v_ms
        R[n] = dict(pares=len(p), itens=len(its), mediana=float(np.exp(l.median())), ic=[float(np.exp(z)) for z in np.percentile(bs, [2.5, 97.5])], ms_mais_barato=float((p.r < 1).mean()), valor_ms_bi=float(v.sum()/1e9), custo_a_preco_dos_outros_bi=float((p.q_ms*p.p_out).sum()/1e9), economia_aritmetica_bi=float((p.q_ms*(p.p_out-p.p_ms)).sum()/1e9), economia_p25_bi=float((p.q_ms*(p.p25_out-p.p_ms)).sum()/1e9), se_outros_pagassem_ms_bi=float((p.q_out*(p.p_out-p.p_ms).clip(lower=0)).sum()/1e9), valor_outros_bi=float(p.v_out.sum()/1e9))
    P["mil"] = P.q_ms*(P.p_out-P.p_ms); tp = P.groupby("nome_pdm").mil.sum().sort_values(); R["maiores_a_favor"] = (tp.tail(12)/1e6).round(0).to_dict(); R["maiores_contra"] = (tp.head(8)/1e6).round(0).to_dict()
    a = d[d.med.notna()]; M = []
    for m, g in a.groupby("med"):
        for it, h in g[g.ano >= 2022].groupby("item"):
            x, o = h[h.ms], h[~h.ms]
            if len(x) and len(o) and h.valor_real.sum() > 5e6: M.append(dict(med=m, item=it, ms=wm(x), ms_ultimo=x.sort_values("ano").preco_real.iloc[-1], adm=o[~o.judicial].preco_real.median(), jud=o[o.judicial].preco_real.median(), est=o[o.est].preco_real.median(), n_ms=len(x), n_out=len(o), q_ms=x.qtd.sum(), q_out=o.qtd.sum(), v_ms_mi=x.valor_real.sum()/1e6, v_out_mi=o.valor_real.sum()/1e6))
    M = pd.DataFrame(M); M["razao_adm_ms"] = M.adm/M.ms; M.to_csv(DB/"prioritarios_ms_x_outros.csv", index=False); json.dump(R, open(DB/"res_pares.json","w"), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=0)); print(M.round(2).to_string())
{"base": base, "modelos": modelos, "pares": pares}[sys.argv[1]]()
