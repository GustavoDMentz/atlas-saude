"""Gabarito do lote B (leitura manual do resumo executivo e compêndio, feita antes de ver a extração) x valores extraídos.
Um valor numérico acerta se coincide (±1%) com QUALQUER cenário reportado; [] = o relatório não traz o parâmetro no resumo/compêndio."""
import json, pandas as pd
from comum import *
F, D = "favoravel", "desfavoravel"; mi = 1e6
G = { # id: (rcei_qaly, rcei_avg, io5a, io1a, horizonte_ae, rec_inicial)   None = não julgado
"e50cc72c37": ([], [], [], [], None, None), "c3d46836f5": ([], [], [], [], None, D), "d9df591bc0": ([], [], [], [], None, None), "9cdf97a375": ([], [], [], [], None, None), "5010bbabdd": ([], [], [], [], None, None), "3cef4ac206": ([], [], [], [], None, F),
"f82b09b6d9": ([], [], [], [-.6*mi], None, None), "db986f776e": ([], [2599], [], [101755], "10", None), "7b4ef75696": ([], [], [], [], None, None), "c945519923": ([], [], [], [], None, None),
"968ef3fe55": ([], [85987], [], [], None, None), "fe15c5161d": ([1547110, 6388640], [], [40*mi, 266e3], [], None, None), "b756aca364": ([], [52775.13, 40478], [674*mi, 252*mi], [103.63*mi, 18.6*mi], "6|30", D),
"5a35901c5d": ([], [], [], [], "10|20", None), "93f7ade772": ([21525, 26537.94], [], [8850080120, 1539144368, 738096682, 1110650183, 193156553, 92628225, 51937164, 100396518], [], None, F),
"340383f4ce": ([2401312.64, 2534873.52], [], [197249738.34, 224968284.47, 98624869.17, 67490485.34, 65209976.69, 48026685.8], [], "vida_toda", D), "90c826bde4": ([304246.05, 35560.62, 44000], [], [-7111803.71, -23087989.95, 106*mi], [-27308583.83], "30", D),
"870456618e": ([1580752.23, 551274, 1745304.41], [1549120.03], [592270679.72, 698879402.07, 783574109.27, 384683979.48], [], "vida_toda", D), "58a5cfd01b": ([4183998.35], [], [944*mi], [154*mi, 234076979.15, 153858178.64], None, D),
"2ade7c87ef": ([], [], [8303232.52], [1459945.08], None, F), "23ad4ed7b5": ([], [], [10.6*mi, 10.1*mi, 81*mi, 81119077.48, 82211968.36], [1525807.36, 1607737.6], None, D), "0ef7a83e2e": ([], [], [764*mi, -377*mi, 863.8*mi, -276.1*mi, -320.9*mi], [62*mi, -30.6*mi], None, F),
"3751821ce2": ([111000, 177000, 119077, 156022], [112000], [88*mi, 78*mi, 102*mi], [10*mi], None, D), "716d8018c9": ([11227, 121855], [], [10.3*mi, 146.2*mi, 309.3*mi, -1.1*mi, 732e3, 2.15*mi], [], "2", None), "d9052b96de": ([], [], [36.4*mi, 60.4*mi, 143*mi, 688*mi], [2.3*mi, 6.9*mi], None, F)}
A = pd.read_csv(DADOS / "relatorios_parametros.csv").set_index("id"); L = []
for i, g in G.items():
    for k, ref in zip(("rcei_qaly", "rcei_avg", "io5a", "io1a"), g):
        x = A.at[i, k]; x = None if (pd.isna(x) or A.at[i, k + "_nivel"] == 4) else x
        r = ("VN" if x is None else "FP") if not ref else "FN" if x is None else "VP" if any(abs(x - v) <= abs(v) * .01 for v in ref) else "ERRO"
        L.append((i, k, r, x, str(ref)[:70]))
    if g[4]: x = A.at[i, "horizonte_ae"]; x = None if pd.isna(x) else str(x).replace(".0", ""); L.append((i, "horizonte_ae", "FN" if x is None else "VP" if x in g[4].split("|") else "ERRO", x, g[4]))
    if g[5]: x = A.at[i, "rec_inicial_pdf"]; x = None if pd.isna(x) else x; L.append((i, "rec_inicial", "FN" if x is None else "VP" if x == g[5] else "ERRO", x, g[5]))
v = pd.DataFrame(L, columns=["id", "parametro", "resultado", "extraido", "referencia"]); v.to_csv(DADOS / "validacao_manual_loteB.csv", index=False)
t = v.groupby(["parametro", "resultado"]).size().unstack(fill_value=0).reindex(columns=["VP", "ERRO", "FP", "FN", "VN"], fill_value=0); t["precisao"] = t.VP / (t.VP + t.ERRO + t.FP); t["sensibilidade"] = t.VP / (t.VP + t.ERRO + t.FN); t.round(2).to_csv(DADOS / "validacao_manual_resumo.csv"); print(t.round(2).to_string()); print(v[~v.resultado.isin(["VP", "VN"])].to_string())
