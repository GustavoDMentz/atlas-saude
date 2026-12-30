"""Famílias de patentes: parte de publicações-semente (WO/US) por medicamento, lê a família no Google Patents e baixa os membros brasileiros, com os despachos do INPI (via INPADOC)."""
from c3 import *; import pandas as pd
SEM = {"eculizumabe": "WO1995029697A1 WO2007106585A1", "ravulizumabe": "WO2015134894A1", "ivacaftor": "WO2006002421A2 WO2010019239A2", "tezacaftor": "WO2010053471A1", "elexacaftor": "WO2018107100A1 WO2019079760A1", "onasemnogeno": "WO2010071832A1 WO2005033321A2 WO2019094253A1", "nusinersena": "WO2010120820A1 WO2010148249A1", "risdiplam": "WO2015173181A1 WO2013119916A2", "vosoritida": "WO2009067639A2", "delandistrogeno": "WO2017181014A1", "trastuzumabe entansina": "WO2001000244A2 WO2005037992A2", "trastuzumabe deruxtecana": "WO2015115091A1 WO2014057687A1", "pertuzumabe": "WO2001000245A2", "nivolumabe": "WO2006121168A1", "pembrolizumabe": "WO2008156712A1 WO2012135408A1", "ustequinumabe": "WO2002012500A2", "dupilumabe": "WO2010053751A1", "emicizumabe": "WO2012067176A1", "eltrombopague": "WO2001089457A2 WO2003098992A1", "burosumabe": "US7883705B2", "nintedanibe": "WO2001027081A1", "secuquinumabe": "WO2006013107A1", "upadacitinibe": "WO2011068881A1", "vedolizumabe": "WO1998006248A2 WO2012151248A2", "brentuximabe": "WO2004010957A2", "inotersena": "WO2011139917A1", "ibrutinibe": "WO2008039218A2", "tofacitinibe": "WO2001042246A2 WO2002096909A1", "daratumumabe": "WO2006099875A1", "risanquizumabe": "US8778346B2", "mepolizumabe": "US5683892A", "tafamidis": "WO2004056315A1", "dolutegravir": "WO2006116764A1", "abemaciclibe": "WO2010075074A1", "dapagliflozina": "WO2003099836A1", "ruxolitinibe": "WO2007070514A1", "ocrelizumabe": "WO2004056312A2", "selexipague": "WO2002088084A1", "semaglutida": "WO2006097537A2", "natalizumabe": "US5840299A", "aflibercepte": "WO2000075319A1", "paliperidona palmitato": "WO1997044039A1 WO2009080651A1", "olaparibe": "WO2004080976A1", "belimumabe": "WO2000050597A2", "omalizumabe": "WO1993004173A1"}
import os; PAUSA = float(os.environ.get("PAUSA", "2"))
T = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip(); parar = False
def pagina(pid):
    """pid ex.: WO2008156712A1. Uma requisição a cada ~2 s; para tudo se o site sinalizar limite."""
    global parar
    p = BR / "gpatents" / f"{pid}.html.gz"; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return gzip.decompress(p.read_bytes()).decode("utf8", "replace")
    if parar: return None
    for lang in ("en", ""):
        u = f"https://patents.google.com/patent/{pid}" + (f"/{lang}" if lang else ""); time.sleep(PAUSA)
        try: r = requests.get(u, headers=UA, timeout=50)
        except requests.RequestException: continue
        if r.status_code == 200 and "itemprop" in r.text: p.write_bytes(gzip.compress(r.content)); registrar("gpatents", u, p); return r.text
        if r.status_code in (403, 429, 503): parar = True; print("LIMITE do site:", r.status_code, pid, flush=True); return None
    print("sem página", pid, flush=True)
def ler(h):
    um = lambda k: (lambda m: T(m.group(1)) if m else None)(re.search(rf'itemprop="{k}"[^>]*>(.*?)<', h, re.S)); ti = re.search(r"<title>(.*?)</title>", h, re.S); ev = [T(x.split(">", 1)[1]) for x in re.findall(r'itemprop="legalEvents".*?</tr>', h, re.S)]
    return dict(titulo=T(ti.group(1)).replace("- Google Patents", "").strip() if ti else None, titular=um("assigneeOriginal"), prioridade=um("priorityDate"), deposito=um("filingDate"), br=sorted(set(re.findall(r"\b(BR(?:PI)?\d{7,13}[A-Z]\d?)\b", h[h.find("family") if "family" in h else 0:]))), eventos=ev)
if __name__ == "__main__":
    W, B = [], []
    for d, l in SEM.items():
        for s in l.split():
            h = pagina(s)
            if not h: W.append(dict(medicamento=d, semente=s, titulo=None)); continue
            x = ler(h); fam = re.search(r'itemprop="(?:docdbFamily|applications)".*', h, re.S); ap = T(h[h.find("Description"):][:6000]) if "Description" in h else ""
            W.append(dict(medicamento=d, semente=s, titulo=x["titulo"], titular=x["titular"], prioridade=x["prioridade"], deposito=x["deposito"], br="|".join(x["br"]))); print(d, s, "|", str(x["titulo"])[:95], "|", x["titular"], "|", x["prioridade"], "| BR:", x["br"], flush=True)
    pd.DataFrame(W).to_csv(D3 / "patentes_sementes.csv", index=False)
