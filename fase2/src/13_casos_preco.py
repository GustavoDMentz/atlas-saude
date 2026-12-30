"""Monta candidatos: preço proposto no compêndio econômico (Fase I) x compras posteriores do mesmo princípio ativo. Saída: data/casos_preco_candidatos.csv para codificação manual."""
from c2 import *; import pandas as pd, gzip
r = pd.read_csv(F1 / "data/base_analitica.csv", low_memory=False)[["linha_planilha", "id", "ano", "tecnologia", "indicacao", "decisao_positiva", "acao", "data_publicacao"]]; v = pd.read_csv(D2 / "vinculo_conitec_pdm.csv"); v = v[v.alvo & v.decisao_ms.isin(["Incorporar", "Ampliar"])]
x = v.merge(r, on="linha_planilha", suffixes=("", "_r")).dropna(subset=["id"]); x = x[x.ano >= 2020]; a = pd.read_parquet(D2 / "aquisicoes.parquet", columns=["pdm", "data", "preco", "qtd", "un_norm", "descricao", "uasg", "fonte", "tipo_compra", "valor_suspeito"]); a = a[~a.valor_suspeito & (a.data >= "2020-01-01")]; L = []
for z in x.drop_duplicates(["id", "codigoPdm"]).itertuples():
    t = re.sub(r"\s+", " ", gzip.open(F1 / f"acervo/texto/relatorio_final/{z.id}.txt.gz", "rt").read()); m = [q for q in re.finditer(r"(?i)pre[çc]o (?:final )?(?:da tecnologia )?propost[oa] (?:para|pel)", t)]
    if not m: continue
    m = [q for q in m if "R$" in t[q.end():q.end()+220]]; 
    if not m: continue
    c = [q for q in m if re.search(r"(?i)CMED", t[max(0, q.start()-400):q.end()+500])]; q = (c or m)[-1]; dp = a[(a.pdm == z.codigoPdm) & (a.data >= z.data_publicacao)]; ce = dp[dp.uasg == "250005"]
    if len(dp) < 1: continue
    f = lambda d: "; ".join(f"{k[0][:42]}/{k[1][:18]}: n={len(g)} med={g.preco.median():.2f} [{g.preco.min():.2f}-{g.preco.max():.2f}] {g.data.min():%Y-%m}" for k, g in sorted(d.groupby(["descricao", "un_norm"]), key=lambda s: -len(s[1]))[:3])
    L.append(dict(id=z.id, linha=z.linha_planilha, pdm=z.codigoPdm, tecnologia=z.tecnologia[:40], publicacao=str(z.data_publicacao)[:10], trecho=t[q.start():q.end()+230], central=f(ce), outras=f(dp[dp.uasg != "250005"])))
d = pd.DataFrame(L); d.to_csv(D2 / "casos_preco_candidatos.csv", index=False); print(len(d), (d.central != "").sum())
for i in d[d.central != ""].itertuples(): print(f"#{i.Index} {i.id} {i.tecnologia} {i.publicacao}\n  T: {i.trecho}\n  C: {i.central}\n  O: {i.outras}")
