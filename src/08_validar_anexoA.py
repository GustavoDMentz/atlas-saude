"""Validação externa: os valores do Anexo A do relatório oficial de limiares (2022) aparecem entre os extraídos dos PDFs?"""
import pandas as pd, re
from comum import *
from importlib import import_module
import unicodedata
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
ref = pd.read_csv(DADOS / "referencia_anexoA_2022.csv").dropna(subset=["valor"]); o = pd.read_csv(DADOS / "parametros_ocorrencias.csv.gz"); A = pd.read_csv(DADOS / "relatorios_parametros.csv")
x = o[o.parametro == "rcei"]; L = []
for r in ref.itertuples():
    n = re.sub(r"[(?)]", "", sa(r.tecnologia)).split(); chave = next(w for w in n if len(w) > 5)[:9]
    c = A[A.capa.map(sa).str.contains(chave, regex=False) | A.url.str.lower().str.contains(chave[:7], regex=False)]
    y = x[x.id.isin(c.id)]; ok = y[(y.valor_num - r.valor).abs() <= max(1.5, r.valor * .001)]; k = "rcei_" + r.unidade.lower()
    pr = c[k] if k in c else pd.Series(dtype=float)
    L.append(dict(unidade=r.unidade, tecnologia=r.tecnologia[:60], oficial=r.valor, relatorio_no_acervo=len(c) > 0, achado_em_ocorrencias=len(ok) > 0, unidade_ok=ok.unidade.str.startswith(r.unidade).any(), igual_principal=((pr - r.valor).abs() <= max(1.5, r.valor * .001)).any(), principais=list(pr.dropna().round(0))[:5]))
v = pd.DataFrame(L); v.to_csv(DADOS / "validacao_anexoA.csv", index=False); print(v.to_string()); w = v[v.relatorio_no_acervo]
print(len(v), "ref;", len(w), "com relatório;", "recuperados", w.achado_em_ocorrencias.mean().round(2), "unid.", w.unidade_ok.mean().round(2), "principal", w.igual_principal.mean().round(2))
