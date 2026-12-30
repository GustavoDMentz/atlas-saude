"""Agregados mensais por tribunal: processos de 1º grau/juizado sobre medicamentos no SUS, desfechos registrados e atributos. Só contagens."""
from dj import *
TR = ["trf1","trf2","trf3","trf4","trf5","trf6"] + ["tj" + u for u in "ac al am ap ba ce dft es go ma mg ms mt pa pb pe pi pr rj rn ro rr rs sc se sp to".split()]
MED = [12484, 11884, 10069, 12492, 12493, 12494, 12495, 12496]  # 12484: medicamentos, SUS (TPU atual); 11884 e 10069: códigos anteriores (10069 inclui tratamento hospitalar); 12492-12496: subcódigos usados sozinhos por alguns tribunais desde ~2022
MOV = dict(tutela_sim=[332, 339, 889, 892], tutela_nao=[785, 792], tutela_parcial=[888, 348], procedente=[219], proc_parcial=[221], improcedente=[220], sem_merito=[454, 456, 457, 458, 459, 461, 463, 465, 218], incompetencia=[941], homolog_acordo=[466])
ATR = dict(nao_padronizado=[12495], padronizado=[12494], com_registro=[12492], sem_registro=[12493], oncologico=[12496])
meses = [(y, m) for y in range(2014, 2027) for m in range(1, 13)]
def faixa(y, m):
    y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1)
    # dois formatos: data real e 'aaaammddhhmmss' gravado como milissegundos
    return {"bool": {"should": [{"range": {"dataAjuizamento": {"gte": f"{y}-{m:02d}-01T00:00:00.000Z", "lt": f"{y2}-{m2:02d}-01T00:00:00.000Z", "format": "strict_date_time"}}}, {"range": {"dataAjuizamento": {"gte": str(y * 10**10 + m * 10**8), "lt": str(y2 * 10**10 + m2 * 10**8), "format": "epoch_millis"}}}], "minimum_should_match": 1}}
SUB = {k: {"filter": {"terms": {"movimentos.codigo": v}}} for k, v in MOV.items()} | {k: {"filter": {"terms": {"assuntos.codigo": v}}} for k, v in ATR.items()}
def corpo(anos): return {"query": {"bool": {"filter": [{"terms": {"assuntos.codigo": MED}}, {"terms": {"grau.keyword": ["G1", "JE"]}}], "must_not": [{"terms": {"classe.codigo": [156, 12078, 157, 12246, 1111, 1114, 1116, 261, 335, 355]}}]}}, "aggs": {"mes": {"filters": {"filters": {f"{y}-{m:02d}": faixa(y, m) for y, m in meses if y in anos}}, "aggs": SUB}}}
def um(t):
    return t, [bool(agg(t, corpo(a), f"m2_{a[0]}_{a[-1]}", 175)) for a in ([2022, 2023, 2024], [2025, 2026], [2019, 2020, 2021], [2015, 2016, 2017, 2018])]
ORD = "trf4 trf3 trf1 trf2 trf5 trf6 tjmg tjrs tjsp tjpr tjsc tjrj tjgo tjba tjpe tjce tjdft tjes tjmt tjms tjma tjpa tjpb tjrn tjpi tjal tjam tjse tjto tjro tjac tjap tjrr".split()
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(um, ORD): print(r, flush=True)
