"""Liga recomendações ao painel de demandas por data (|dif| <= 45 dias) e nome/indicação. Saída: data/ligacao_demandas.csv"""
import re, unicodedata, pandas as pd
from comum import *
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
STOP = set("para com dos das tratamento pacientes adultos uso doenca cloridrato acetato sodico teste sistema procedimento".split())
tk = lambda s: {w[:7] for w in re.findall(r"[a-z0-9]{4,}", sa(s)) if w not in STOP}
r = pd.read_csv(DADOS / "recomendacoes.csv", parse_dates=["data_publicacao"]); d = pd.read_csv(DADOS / "demandas.csv", parse_dates=["data_decisao"])
r = r[r.tipo != "Protocolos e Diretrizes"]; d = d.dropna(subset=["data_decisao"])
dt_ = [(x.linha_planilha, x.data_decisao, tk(x.tecnologia), tk(x.indicacao)) for x in d.itertuples()]; L = []
for a in r.itertuples():
    A, I = tk(a.tecnologia), tk(a.indicacao); c = []
    for l, dd, T, J in dt_:
        k = abs((dd - a.data_publicacao).days)
        if k > 45 or not A or not T: continue
        e = len(A & T) / min(len(A), len(T)); j = len(I & J) / max(1, min(len(I), len(J)))
        if e >= .5: c.append((e + .6 * j - k / 200, l, k, round(e, 2), round(j, 2)))
    if c: s = max(c); L.append(dict(linha_planilha=a.linha_planilha, linha_demanda=s[1], dif_dias=s[2], esc_nome=s[3], esc_indicacao=s[4], candidatos=len(c)))
L = pd.DataFrame(L); L.to_csv(DADOS / "ligacao_demandas.csv", index=False)
x = r.merge(L, how="left", on="linha_planilha").merge(d[["linha_planilha","status","origem","tecnologia"]].rename(columns={"linha_planilha":"linha_demanda","tecnologia":"tec_d"}), how="left", on="linha_demanda")
print("ligadas", x.linha_demanda.notna().mean().round(3)); print(L.dif_dias.describe().round(1).to_dict())
y = x.dropna(subset=["status"]); neg = y.status.str.contains("não incorp|não exclus"); print("concordância de direção:", (neg != y.decisao_positiva).mean().round(3))
print(y[neg == y.decisao_positiva][["linha_planilha","tecnologia","tec_d","decisao_ms","status","dif_dias","esc_indicacao"]].head(12).to_string())
print(x[x.linha_demanda.isna()].groupby("ano").size().to_dict())
