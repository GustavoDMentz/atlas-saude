"""Base de compras 2010-2026 limpa, com fornecedor, fabricante, grupo e medicamento prioritário. Valor aqui é HOMOLOGADO/REGISTRADO, não pago."""
from c9 import *; from g9 import *; import pandas as pd, numpy as np
c = ['nome_pdm','descricao','catmat','substancia','fabricante','laboratorio','marca','fornecedor','cnpj_fornecedor','esfera','uf','regiao','ano','data','qtd','preco','preco_real','valor_nominal','valor_real','fonte','modalidade','modalidade_cod','forma','tipo_compra','valor_suspeito','n_ref','mediana_ref','unidade','un_norm','n_unid','instituicao','cnpj_inst','orgao_cod','uasg','id_compra','id_item','judicial_texto','razao_teto','teto_un','comparavel_cmed','fator_ipca']
d = pd.read_parquet(D2/"aquisicoes.parquet", columns=c); n0 = len(d); v0 = d.valor_real.sum()
for _c in ("instituicao","esfera","uasg","forma","tipo_compra","fornecedor","fabricante","marca","laboratorio","substancia","cnpj_fornecedor"): d[_c] = d[_c].astype(object).where(d[_c].notna(), None)
d["valor_suspeito"] = d.valor_suspeito.fillna(False).astype(bool)
et = pd.read_parquet(D2/"aquisicoes_teto.parquet", columns=["classe_teto"]); d["classe_teto"] = et.classe_teto.values
d = d[d.ano.between(2010, 2026)]; E = {"linhas_originais": n0, "valor_original_bi": v0/1e9}
E["preco_suspeito_bi"] = d[d.valor_suspeito].valor_real.sum()/1e9; d = d[~d.valor_suspeito].copy()
d["comprador"] = np.where(d.uasg.astype(str).isin(["250005","250110"]) | d.instituicao.str.contains("DEPARTAMENTO DE LOG", na=False), "Ministério da Saúde", np.where(d.fonte.eq("COMPRAS") & d.instituicao.str.contains("INSTITUTO DE TECNOLOGIA EM", na=False), "Fiocruz", np.where(d.esfera.eq("FEDERAL") & d.instituicao.str.contains("MINISTERIO DA SAUDE", na=False), "Ministério da Saúde", d.esfera.fillna("").replace("", "Não informado").str.capitalize())))
cen = d.comprador.isin(["Ministério da Saúde", "Fiocruz"])
# quantidade implausível: acima de 100x o percentil 90 do mesmo item entre compradores não centrais e valor > R$ 5 mi
q90 = d[~cen].groupby("catmat").qtd.agg(q90=lambda s: s.quantile(.9), nq="size"); d = d.join(q90, on="catmat")
rm = ~cen & (d.valor_real > 5e6) & (d.qtd > 100*d.q90) & (d.nq >= 10)
rm |= ~cen & (d.valor_real > 3e8) & (d.qtd > 20*d.q90) & ~d.esfera.eq("ESTADUAL")
E["qtd_implausivel_n"], E["qtd_implausivel_bi"] = int(rm.sum()), d[rm].valor_real.sum()/1e9
d[rm].sort_values("valor_real", ascending=False)[["ano","fonte","nome_pdm","fornecedor","instituicao","qtd","q90","preco","valor_real"]].to_csv(D9/"excluidos_quantidade.csv", index=False)
d["extremo"] = ~cen & (d.valor_real > 1e8) & (d.qtd > 20*d.q90)
d = d[~rm]; k = ["data","catmat","cnpj_fornecedor","instituicao","qtd","preco"]; dp = d.duplicated(k) & d.valor_real.gt(1e6); E["duplicatas_exatas_n"], E["duplicatas_exatas_bi"] = int(dp.sum()), d[dp].valor_real.sum()/1e9; d = d[~dp]
dm = d.uasg.notna() & d.valor_real.gt(5e7) & d.duplicated(["ano","catmat","cnpj_fornecedor","qtd","preco"]); E["repetidas_ms_n"], E["repetidas_ms_bi"] = int(dm.sum()), d[dm].valor_real.sum()/1e9; d = d[~dm]  # mesma ata lançada duas vezes (Elevidys)
E["extremos_n"], E["extremos_bi"] = int(d.extremo.sum()), d[d.extremo].valor_real.sum()/1e9
t = (d.nome_pdm.fillna("") + " " + d.descricao.fillna("") + " " + d.marca.fillna("")).map(sa)
d["med"] = None
for m, (r, g, pl) in PR.items(): d.loc[t.str.contains(r), "med"] = m
gf = d.fornecedor.map(grupo); d["g_forn"], d["nat_forn"] = [x[0] for x in gf], [x[1] for x in gf]
d["raiz"] = d.cnpj_fornecedor.astype(str).str.zfill(14).str[:8]; ov = d.raiz.map(RAIZ); d["g_forn"] = ov.str[0].fillna(d.g_forn); d["nat_forn"] = ov.str[1].fillna(d.nat_forn); d["g_forn"] = d.g_forn.fillna("raiz " + d.raiz); d["nat_forn"] = d.nat_forn.fillna("D?")
fb = d.fabricante.where(~d.fabricante.fillna("").str.contains("(?i)informad|^$")).map(grupo); fm = d.marca.map(grupo); fl = d.laboratorio.map(grupo)
cm = pd.read_parquet(D2/"cmed_precos.parquet", columns=["substancia","laboratorio","data_lista"]).drop_duplicates(); cm = cm[cm.data_lista.dt.year >= 2015]
cm["g"] = [grupo(x)[0] or x for x in cm.laboratorio]; cm["s"] = cm.substancia.fillna("").map(sa); u = cm.groupby("s").g.agg(lambda x: x.unique()[0] if x.nunique() == 1 else None).dropna()
uni = d.substancia.fillna("").map(sa).map(u)
G1 = pd.Series([x[0] for x in fb], d.index); G2 = pd.Series([x[0] if x[1] in ("F","P") else None for x in fm], d.index); G4 = d.g_forn.where(d.nat_forn.isin(["F","P"]))
G0 = d.med.map({m: x[1] for m, x in PR.items()}); mult = d.med.isin(["eculizumabe","aflibercepte","olaparibe","alfagalsidase"]); G0 = G0.where(~mult | G1.isna())
G5 = d.fabricante.where(~d.fabricante.fillna("").str.contains("(?i)informad|^$")).str.upper().str.strip()
d["g_fab"] = None; d["base_fab"] = None
for s, b in ((G0,"tecnologia do medicamento"),(G1,"fabricante declarado"),(G2,"marca"),(G4,"fornecedor é fabricante"),(uni,"laboratório único na CMED"),(G5,"fabricante sem grupo")):
    w = d.g_fab.isna() & s.notna(); d.loc[w, "g_fab"] = s[w]; d.loc[w, "base_fab"] = b
d["judicial"] = d.tipo_compra.eq("JUDICIAL").fillna(False).astype(bool)  # judicial_texto é texto na base da Fase II
d["tipo_valor"] = np.where(d.forma.eq("SISRP"), "ata de registro de preços (teto)", "compra registrada"); d.loc[d.fonte.eq("COMPRAS") & d.forma.eq("SISPP"), "tipo_valor"] = "compra homologada"
E.update(linhas_finais=len(d), valor_final_bi=d.valor_real.sum()/1e9, cobertura_fabricante_valor=float(d[d.g_fab.notna()].valor_real.sum()/d.valor_real.sum()))
d.drop(columns=["q90","nq","valor_suspeito"]).to_parquet(D9/"compras_limpa.parquet", index=False); json.dump(E, open(D9/"res_limpeza.json","w"), ensure_ascii=False, indent=1, default=float); print(E)
