"""Prêmio de preço judicial: mesma apresentação (CATMAT+unidade), BPS+Compras, 2012-2026. Efeitos fixos progressivos; erros agrupados por apresentação. Associação, não causa."""
from c5 import *; import pandas as pd, numpy as np
a = pd.read_parquet(D2/"aquisicoes.parquet", columns="fonte ano data chave catmat uf esfera modalidade tipo_compra cnpj_fornecedor cnpj_fabricante cnpj_inst uasg qtd preco preco_real valor_nominal valor_suspeito".split())
a = a[a.tipo_compra.notna() & ~a.valor_suspeito & (a.qtd > 0) & (a.preco_real > 0) & (a.ano >= 2012) & (a.fonte == "BPS")].copy(); a["y"] = np.log(a.preco_real); a["lq"] = np.log(a.qtd); a["jud"] = a.tipo_compra.eq("JUDICIAL").astype(float); a["direta"] = a.modalidade.fillna("").str.contains("Dispensa|Inexig|Direta|Emerg").astype(float)
a["tri"] = a.data.dt.to_period("Q").astype(str); a["inst"] = a.cnpj_inst.fillna(a.uasg)
nf = a.groupby(["chave","ano"]).cnpj_fornecedor.nunique().rename("nf"); a = a.join(nf, on=["chave","ano"])
def fe(d, X, ef):
    for e in ef: d = d[d.groupby(e).y.transform("size") > 1]
    W = d[["y"]+X].astype(float).copy(); C = [d.groupby(e).ngroup().values for e in ef]
    for _ in range(25 if len(ef) > 1 else 1):
        for k in C: W -= W.groupby(k).transform("mean")
    A = W[X].values; b = np.linalg.solve(A.T@A, A.T@W.y.values); u = W.y.values-A@b; k = pd.factorize(d.chave)[0]; S = np.zeros((k.max()+1, len(X))); np.add.at(S, k, A*u[:,None]); B = np.linalg.inv(A.T@A); se = np.sqrt(np.diag(B@(S.T@S)@B))
    return dict(premio=np.expm1(b[0]), lo=np.expm1(b[0]-1.96*se[0]), hi=np.expm1(b[0]+1.96*se[0]), n=len(d), jud=int(d.jud.sum()))
R = {"apresentação + ano": fe(a,["jud"],[["chave","ano"]]), "+ volume": fe(a,["jud","lq"],[["chave","ano"]]), "+ volume e trimestre": fe(a,["jud","lq"],[["chave","tri"]]), "+ volume, compra direta": fe(a,["jud","lq","direta"],[["chave","ano"]]),
 "+ volume, UF": fe(a,["jud","lq"],[["chave","ano","uf"]]), "+ volume, mesmo fornecedor": fe(a[a.cnpj_fornecedor.notna()],["jud","lq"],[["chave","ano","cnpj_fornecedor"]]), "+ volume, mesmo fabricante": fe(a[a.cnpj_fabricante.notna()],["jud","lq"],[["chave","ano","cnpj_fabricante"]]), "+ volume, mesma instituição compradora": fe(a,["jud","lq"],[["chave","ano","inst"]]), "1 fornecedor no ano, + volume": fe(a[a.nf==1],["jud","lq"],[["chave","ano"]]), "5+ fornecedores, + volume": fe(a[a.nf>=5],["jud","lq"],[["chave","ano"]]), "preço real acima de R$ 500/un, + volume": fe(a[a.groupby("chave").preco_real.transform("median")>500],["jud","lq"],[["chave","ano"]]), "até R$ 10/un, + volume": fe(a[a.groupby("chave").preco_real.transform("median")<10],["jud","lq"],[["chave","ano"]]), "2012-2018, + volume": fe(a[a.ano<2019],["jud","lq"],[["chave","ano"]]), "2024-2026, + volume": fe(a[a.ano>=2024],["jud","lq"],[["chave","ano"]])}
r = pd.DataFrame(R).T; r.to_csv(D5/"premio_preco.csv"); print(r.round(3).to_string())
# contrafactual: mesma apresentação-ano ao preço mediano administrativo e ao p10 administrativo; só pares com 3+ compras administrativas
z = a[(a.ano >= 2020) & ~(a.valor_nominal > 1e8)]; m = z[z.jud==0].groupby(["chave","ano"]).preco_real.agg(med="median", p25=lambda s: s.quantile(.25), n="size"); j = z[z.jud==1].join(m, on=["chave","ano"]); t = (j.preco_real*j.qtd).sum(); k = j[j.n>=3]; tt = (k.preco_real*k.qtd).sum()
C = dict(gasto_judicial_bps_2020_26_mi=t/1e6, com_comparador_mi=tt/1e6, diferenca_liquida_mediana=1-(k.med*k.qtd).sum()/tt, so_quando_mais_barato=1-(np.minimum(k.med,k.preco_real)*k.qtd).sum()/tt, quartil_inferior=1-(np.minimum(k.p25,k.preco_real)*k.qtd).sum()/tt); json.dump(C, open(D5/"contrafactual_preco.json","w"), indent=1); print(C)
