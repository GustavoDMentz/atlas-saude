"""Consolida ocorrências -> uma linha por relatório (data/relatorios_parametros.csv) e por recomendação (data/base_analitica.csv).
Regra de escolha do valor principal (coluna *_nivel): 1 compêndio > 2 recomendação final/consulta pública > 3 resumo executivo > 4 corpo.
Dentro do nível: mediana inferior dos valores distintos (sempre um valor observado); mínimo e máximo ficam em *_min/*_max
porque muitos relatórios têm vários cenários, subgrupos ou tecnologias e nenhum deles é "o" valor."""
import pandas as pd, numpy as np
from comum import *
o = pd.read_csv(DADOS / "parametros_ocorrencias.csv.gz"); R = pd.read_csv(DADOS / "relatorios.csv").drop_duplicates("id")
ordem = {"muito baixa": 0, "baixa": 1, "moderada": 2, "alta": 3}
def nivel(x, sec_corpo):
    s = pd.Series(4, index=x.index); s[x.no_resumo] = 3
    s[x.secao.isin(["rec_final"]) | (x.no_resumo & x.secao.isin(["consulta_publica"]))] = 2; s[x.secao == "compendio"] = 1
    x = x.assign(nivel=s); return x[(x.nivel < 4) | x.secao.isin(sec_corpo)]
def mediana_inf(y):
    y = y.drop_duplicates("valor_num").sort_values("valor_num"); return y.iloc[(len(y) - 1) // 2]
out = []
for i, g in o.groupby("id"):
    r = {"id": i}; P = lambda p: g[g.parametro == p]
    for un in ("QALY", "AVG"):
        x = P("rcei"); x = x[~x.valor_num.isin([40000, 120000])]  # valores idênticos aos limiares são citação do limiar, não RCEI (correção posterior ao lote B)
        x = x[x.unidade.isin([un, un + "?"])]; x = nivel(x, ["avaliacao_economica", "resumo_executivo", "anexo", "consulta_publica"])
        k = f"rcei_{un.lower()}"
        if len(x):
            n = x.nivel.min(); y = x[x.nivel == n]; y = y[y.unidade == un] if (y.unidade == un).any() else y; e = mediana_inf(y)
            r |= {k: e.valor_num, k+"_nivel": n, k+"_pagina": e.pagina, k+"_explicita": e.unidade == un, k+"_trecho": e.trecho, k+"_n": x.valor_num.nunique()}
            z = y
            r |= {k+"_min": z.valor_num.min(), k+"_max": z.valor_num.max(), k+"_primeiro": x.sort_values("pagina", kind="stable").iloc[0].valor_num}
    r["rcei_outro_desfecho"] = P("rcei").unidade.fillna("").str.startswith("outro").any()
    x = P("impacto_orcamentario")
    r["dominante_resumo"] = bool(((P("dominancia").valor_texto == "dominante") & (P("dominancia").no_resumo | P("dominancia").secao.eq("compendio"))).any())
    if r["dominante_resumo"] and r.get("rcei_qaly_nivel") == 4: r = {a: b for a, b in r.items() if not a.startswith("rcei_qaly")}
    for h, k in (("5a", "io5a"), ("1a", "io1a")):
        y = nivel(x[x.unidade == h], ["impacto_orcamentario"]); y = y[y.valor_num.abs().between(1e4, 1.1e11)]  # plausibilidade: teto do levantamento oficial 2020-24 (~R$ 100 bi)
        if len(y):
            n = y.nivel.min(); y = y[y.nivel == n]; e = mediana_inf(y)
            r |= {k: e.valor_num, k+"_nivel": n, k+"_pagina": e.pagina, k+"_trecho": e.trecho}
    ae = P("horizonte"); ae = ae[ae.secao.isin(["avaliacao_economica"])]
    if len(ae): e = ae.iloc[0]; r["horizonte_ae"] = "vida_toda" if e.valor_texto == "vida_toda" else round(e.valor_num, 2); r["horizonte_pagina"] = e.pagina
    t = P("taxa_desconto"); t = t[t.secao.isin(["avaliacao_economica", "resumo_executivo", "anexo", "compendio"]) & (t.valor_num > 0)]
    if len(t): r["taxa_desconto"] = t.valor_num.mode().iloc[0]; r["taxas_desconto_todas"] = "|".join(map(str, sorted(t.valor_num.unique()))); r["taxa_desconto_pagina"] = t.iloc[0].pagina
    r["sem_desconto_declarado"] = len(P("sem_desconto")) > 0
    for p in ("modelo", "tipo_analise", "sensibilidade"): r[p] = "|".join(sorted(P(p).valor_texto.dropna().unique()))
    l = P("limiar_citado"); l = l[l.valor_num >= 1000]
    if len(l): r["limiares_citados"] = "|".join(f"{v:.0f}" for v in sorted(l.valor_num.unique())); r["limiar_pagina"] = l.iloc[0].pagina
    c = P("certeza_evidencia")
    if len(c): r["certeza_min"] = min(c.valor_texto, key=ordem.get); r["certeza_max"] = max(c.valor_texto, key=ordem.get)
    d = P("deliberacao")
    di = d[(d.secao == "rec_inicial")]; df = d[d.secao == "rec_final"]
    if len(di): r["rec_inicial_pdf"] = di.iloc[0].valor_texto; r["rec_inicial_pagina"] = di.iloc[0].pagina
    if len(df): r["rec_final_pdf"] = df.iloc[0].valor_texto; r["votacao_final"] = df.iloc[0].unidade
    q = P("contribuicoes_cp"); 
    if len(q): r["contribuicoes_cp"] = q.valor_num.max()
    out.append(r)
A = R.merge(pd.DataFrame(out), on="id", how="left"); A.to_csv(DADOS / "relatorios_parametros.csv", index=False)
r = pd.read_csv(DADOS / "recomendacoes.csv").merge(pd.read_csv(DADOS / "ligacao.csv"), on="linha_planilha")
B = r.merge(A.drop(columns=["num_relatorio"]), on="id", how="left"); B["n_linhas_no_relatorio"] = B.groupby("id").id.transform("size")
B.to_csv(DADOS / "base_analitica.csv", index=False); print(A.shape, B.shape)
print(A[~A.pcdt][[c for c in A if c in ("rcei_qaly","rcei_avg","io5a","io1a","horizonte_ae","taxa_desconto","limiares_citados","rec_inicial_pdf","rec_final_pdf","certeza_min","contribuicoes_cp")]].notna().mean().round(2).to_string())
