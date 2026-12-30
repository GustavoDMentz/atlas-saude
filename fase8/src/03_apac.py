"""Pacientes em tratamento no componente especializado (APAC de medicamentos), por doença, residência, idade e sexo. Conta identificadores criptografados distintos no mês; nenhum identificador é gravado."""
from c8 import *; from dbc import ler; import pandas as pd, numpy as np, os, subprocess
from concurrent.futures import ProcessPoolExecutor
G = {"AME 5q":"G120|G121","Fibrose cística":"E84","HPN":"D595","SHUa":"D593|D588","Fabry e Gaucher (E75.2)":"E752","Pompe e glicogenoses":"E740","MPS I":"E760","MPS II":"E761","MPS IV, VI e outras":"E762","Amiloidose (E85)":"E85","Hiperoxalúria (E74.8)":"E748","Neuromielite óptica":"G360","Esclerose múltipla":"G35","Asma":"J45","Dermatite atópica":"L20","Fibrose pulmonar":"J84","Hipertensão pulmonar":"I270|I272","Raquitismo hipofosfatêmico (E83.3)":"E833","Fenilcetonúria":"E700|E701","Homocistinúria e outros aminoácidos":"E72","Imunodeficiências":"D80|D81|D82|D83|D84","Artrite reumatoide":"M05|M06","Doença de Crohn e retocolite":"K50|K51","Psoríase":"L40","Doença falciforme":"D57","Duchenne (G71.0)":"G710","ELA":"G122","Deficiência de GH/hipopituitarismo":"E230","Acromegalia":"E220","Lúpus":"M32","Parkinson":"G20","Esquizofrenia":"F20"}
C = ["AP_CIDPRI","AP_CNSPCN","AP_MUNPCN","AP_UFMUN","AP_COIDADE","AP_NUIDADE","AP_SEXO","AP_PRIPAL","AP_OBITO","AP_MOTSAI","AP_AUTORIZ","AM_PESO"]
def um(p):
    n = p.stem; o = BR.parent/"proc"/"apac"; o.mkdir(parents=True, exist_ok=True); q = o/f"{n}.parquet"
    if q.exists(): return n, -1
    d = ler(p, C); cid = d.AP_CIDPRI.str.decode("latin1").str.strip(); g = pd.Series(None, index=d.index, dtype=object)
    for k, r in G.items(): g[cid.str.match(r)] = k
    tot = d.AP_CNSPCN.nunique(); d["g"], d["cid"] = g, cid; d["pid"] = pd.util.hash_array(d.AP_CNSPCN.values.astype(object)); d = d[d.g.notna()]
    s = lambda c: d[c].str.decode("latin1").str.strip(); u = s("AP_COIDADE"); x = pd.to_numeric(s("AP_NUIDADE"), errors="coerce"); idade = np.where(u.eq("4"), x, np.where(u.eq("5"), x+100, 0))
    r = pd.DataFrame(dict(g=d.g, cid=d.cid, pid=d.pid, mun=s("AP_MUNPCN"), munat=s("AP_UFMUN"), idade=idade, sexo=s("AP_SEXO"), proc=s("AP_PRIPAL"), obito=s("AP_OBITO"), peso=pd.to_numeric(s("AM_PESO"), errors="coerce"), saida=s("AP_MOTSAI"), aut=pd.util.hash_array(d.AP_AUTORIZ.values.astype(object)))); r.attrs = {}; r.drop_duplicates().to_parquet(q); return n, tot, len(d)
if __name__ == "__main__":
    os.nice(10); fim = 0
    with ProcessPoolExecutor(2) as ex:
        while True:      # processa à medida que os downloads chegam
            F = sorted((BR/"apac_am").glob("AM*.dbc"))
            for r in ex.map(um, F):
                if r[1] >= 0: print(r, flush=True)
            if len(F) >= 81 or fim: break
            fim = subprocess.run(["pgrep","-f","01_datasus.py"], capture_output=True).returncode; time.sleep(15)
    print("FIM", len(F))
