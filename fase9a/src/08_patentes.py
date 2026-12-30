"""Patentes brasileiras dos medicamentos não lidos na Fase III. Reusa as funções de leitura da Fase III; downloads e saídas só na Fase IX-A."""
import sys, importlib, time; from c9 import *; import pandas as pd
sys.path.insert(0, str(RA/"fase3/src")); m5 = importlib.import_module("05_patentes_br"); m = m5.m
def pagina(doc):
    p = baixar("gpatents", f"https://patents.google.com/patent/{doc}/en", doc+".html", t=40, n=1); time.sleep(.8)
    return p.read_text("utf-8", "ignore") if p else None
S = {"durvalumabe":"WO2011066389A1","blinatumomabe":"WO1999054440A1","inebilizumabe":"WO2008031056A2","lumasirana":"WO2016057893A1","patisirana":"WO2010147992A1 WO2016033326A2","vutrisirana":"WO2013075035A1","alfagalsidase":"WO1998011206A2","galsulfase":"WO2004064750A2","elosulfase":"WO2010148253A2","alfacerliponase":"WO2012122042A2 WO2013096899A2","atalureno":"WO2004091502A2","olaparibe":"WO2004080976A1 WO2010041051A1","aflibercepte":"WO2000075319A1 WO2007112675A2","tafamidis":"WO2004056315A1 WO2013038351A1","mepolizumabe":"WO1996021000A2 WO2016040007A1","burosumabe":"WO2010056893A1","vosoritida":"WO2010135541A2 WO2009067639A2","nusinersena":"WO2010120820A1 WO2010148249A1"}
def um(kv):
    d, l = kv; L = []
    for s in l.split():
        h = pagina(s)
        if not h: L.append(dict(medicamento=d, semente=s, situacao="página não obtida")); continue
        w = m.ler(h); G = {}; [G.setdefault(m5.base(x), []).append(x) for x in m5.familia(h)]
        if not G: L.append(dict(medicamento=d, semente=s, titulo_semente=w.get("titulo"), titular=w.get("titular"), deposito=w.get("deposito"), situacao="sem membro brasileiro na família")); print(d, s, "sem BR |", str(w.get("titulo"))[:90], flush=True)
        for b, docs in G.items():
            esc = sorted(docs, key=lambda x: ("B8" in x, "B1" in x, "A2" in x))[-1]; hb = pagina(esc)
            if not hb: L.append(dict(medicamento=d, semente=s, titulo_semente=w.get("titulo"), br=b, documento=esc, situacao="página não obtida")); continue
            x = m.ler(hb); st, ve, ba, co, gr, ul, ju = m5.situacao(x["eventos"], x["deposito"]); L.append(dict(medicamento=d, semente=s, titulo_semente=w.get("titulo"), br=b, documento=esc, titulo=x["titulo"], titular=x["titular"], deposito=x["deposito"], concessao=gr, situacao=st, vencimento=ve, base_vencimento=ba, confianca=co, ultimos_despachos=ul, acao_judicial=ju, vencimento_antes_adi=m5.EXTRA.get("vencimento_antes_adi"))); print(d, s, esc, st, ve, co, "|", str(x["titulo"])[:70], "| sem:", str(w.get("titulo"))[:60], flush=True)
    return L
with ThreadPoolExecutor(2) as x: R = [r for l in x.map(um, S.items()) for r in l]
pd.DataFrame(R).to_csv(D9/"patentes_br_novas.csv", index=False); print("FIM")
