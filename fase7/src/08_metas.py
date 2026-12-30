"""Etapa 3a: metas físicas por ação/PO do MS e textos dos gestores que citam judicialização (SIOP, acompanhamento 2019-25)."""
from c7 import *; import pandas as pd
X = BR/"metas/x"; T = []; M = []
def num(s): return pd.to_numeric(s.astype(str).str.strip().str.replace(".","",regex=False).str.replace(",","."), errors="coerce")
for f in sorted(X.glob("*.csv")):
    y = int(re.search(r"20\d\d", f.name)[0]); 
    if "Agendas" in f.name or "Regionaliz" in f.name: continue
    s = ";"
    for d in pd.read_csv(f, sep=s, dtype=str, encoding="latin1", chunksize=40000, on_bad_lines="skip"):
        d = d[d.orgao.eq("36000")]
        if d.empty: continue
        for c in [c for c in d.columns if re.search("coment|texto|resposta|adicional|analise", c)]:
            m = d[c].fillna("").map(sa).str.contains("judicia"); 
            for r in d[m].itertuples(): T.append(dict(ano=y, acao=r.acao, titulo=r.tituloacao, po=getattr(r,"codigo_po",None), po_t=getattr(r,"titulo_po",None), campo=c, pergunta=getattr(r,"desc_pergunta",None), texto=getattr(r,c)))
        if "Perguntas" not in f.name:
            k = [c for c in d.columns if c in ("acao","tituloacao","localizador","codigo_po","titulo_po","descricaoproduto","descricaounidademedida","descricaoproduto_po","descricaounidademedida_po","qtdemetaloa","qtdemetaatual","reprogramadofisico","realizadoloa","realizadorap","metaloaproposta_po","qtdemetaatual_po","realizado_po","dotacaoinicial","autorizado","dotacaoatual","liquidado","dotacaoinicial_po","liquidado_po")]
            e = d[d.acao.isin(["20YE","4705","20AE","4370","4295","20YR","219A","8585"])][k].drop_duplicates(); e["ano"] = y; M.append(e)
t = pd.DataFrame(T).drop_duplicates(["ano","acao","texto"]); t.to_csv(D7/"textos_judicializacao_siop.csv", index=False)
m = pd.concat(M).drop_duplicates(); m.to_csv(D7/"metas_fisicas.csv", index=False)
print(len(t)); print(t.groupby(["ano","acao"]).size().to_string())
for r in t[t.acao.isin(["4705","20AE","20YE","4370","8585"])].sort_values("ano").itertuples():
    for z in list(re.finditer("judicia", sa(r.texto)))[:2]: print(f"[{r.ano} {r.acao}/{r.po} {r.campo}] ...{r.texto[max(0,z.start()-260):z.start()+300]}...\n")
