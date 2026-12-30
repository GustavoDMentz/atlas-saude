"""Auditoria: sensibilidade a extremos e amostra de pares para leitura. Uso: sens | amostra"""
import sys; modo = sys.argv[1]; sys.argv = ["x", "nada"]
from cb import *; import pandas as pd, numpy as np
exec(open(pathlib.Path(__file__).parent/"02_precos.py").read().rsplit("{\"base\"", 1)[0])
if modo == "sens":
    d = pd.read_parquet(PQ, columns=["item","ano","qtd","preco_real","comprador","judicial","forma","fonte"]); d["lq"] = np.log(d.qtd); d["ms"] = d.comprador.eq("Ministério da Saúde"); d["srp"] = d.forma.eq("SISRP"); d["comp"] = d.fonte.eq("COMPRAS"); r = d.preco_real/d.groupby(["item","ano"]).preco_real.transform("median"); O = {}
    for n, m in {"central (corte 20x)": r > 0, "corte 5x": r.between(.2, 5), "corte 2x": r.between(.5, 2), "sem atas de registro": ~d.srp, "≥10 compras no item-ano": d.groupby(["item","ano"]).qtd.transform("size") >= 10}.items():
        x = d[m]; b, se, _ = fe(x, ["ms","judicial","srp","comp","lq"], [["item","ano"]]); O[n] = dict(ministerio_pct=100*(np.exp(b[0])-1), judicial_pct=100*(np.exp(b[1])-1), dobrar_volume_pct=100*(2**b[4]-1), n=len(x))
    json.dump(O, open(DB/"res_sensibilidade.json","w"), ensure_ascii=False, indent=1); print(pd.DataFrame(O).T.round(1).to_string())
else:
    p = pd.read_csv(DB/"pares_centralizado.csv"); p = p[p.nivel.str.contains("fabricante")&(p.ano >= 2023)].sample(40, random_state=11); c = pd.read_parquet(D9A/"compras_limpa.parquet", columns=["catmat","un_norm","descricao","unidade","ano","comprador","g_fab","preco_real","marca"]); c["item"] = c.catmat.astype("int64").astype(str)+"|"+c.un_norm.astype(str); L = []
    for r in p.itertuples():
        g = c[(c.item == r.item)&(c.ano == r.ano)&(c.g_fab == r.g_fab)]; a, b = g[g.comprador.eq("Ministério da Saúde")], g[~g.comprador.eq("Ministério da Saúde")]; L.append(dict(item=r.item, ano=r.ano, fab=r.g_fab, desc=str(a.descricao.iloc[0])[:85], un_ms="/".join(a.unidade.astype(str).unique()[:2])[:26], un_out="/".join(b.unidade.astype(str).unique()[:2])[:26], p_ms=r.p_ms, p_out=r.p_out, r=r.r, n_out=r.n_out))
    L = pd.DataFrame(L); L.to_csv(DB/"amostra_auditoria_pares.csv", index=False); print(L.round(2).to_string())
