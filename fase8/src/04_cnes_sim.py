"""Especialistas (CNES-PF, out/2026), centros habilitados (HB) e óbitos com menção às doenças (SIM 2024). Profissionais contados uma vez por município e por UF (CPF/CNS criptografado); só agregados são gravados."""
from c8 import *; from dbc import ler; import pandas as pd, os, subprocess
from concurrent.futures import ProcessPoolExecutor
P = BR.parent/"proc"; CBO = {"225175":"geneticista","225112":"neurologista","225185":"hematologista","225121":"oncologista","225127":"pneumologista","225110":"imunologista","225124":"pediatra","225136":"reumatologista","225109":"nefrologista","225135":"dermatologista","225120":"cardiologista","225155":"endocrinologista"}
DO = {"AME":"G120|G121|G128|G129","Neurônio motor (G12.2)":"G122","Distrofia muscular (G71.0)":"G710","Fibrose cística":"E84","HPN":"D595","SHU":"D593","Esfingolipidoses (E75.2)":"E752","Glicogenoses":"E740","MPS":"E76","Amiloidose":"E85","Neuromielite óptica":"G360","Esclerose múltipla":"G35","Hemofilia":"D66|D67","Fibrose pulmonar":"J841","Acondroplasia (Q77.4)":"Q774","Doença falciforme":"D57"}
def pf(p):
    q = P/"pf"/f"{p.stem}.parquet"; q.parent.mkdir(parents=True, exist_ok=True)
    if q.exists(): return
    d = ler(p, ["CODUFMUN","CBO","CPF_PROF","CNS_PROF","HORAOUTR","HORAHOSP","HORA_AMB","PROF_SUS"]); c = d.CBO.str.decode("latin1").str.strip(); med = c.str[:3].eq("225")|c.str[:4].eq("2231"); 
    k = "CPF_PROF" if d.CPF_PROF.nunique() > 100 else "CNS_PROF"; d = d[med]; c = c[med]; d["pid"] = pd.util.hash_array(d[k].values.astype(object)); d["esp"] = c.map(CBO).fillna("outro médico"); d["mun"] = d.CODUFMUN.str.decode("latin1").str[:6]; d["sus"] = d.PROF_SUS.str.decode("latin1").eq("1"); d["h"] = sum(pd.to_numeric(d[x].str.decode("latin1"), errors="coerce").fillna(0) for x in ("HORAOUTR","HORAHOSP","HORA_AMB")); d[["pid","esp","mun","sus","h"]].groupby(["pid","esp","mun","sus"], as_index=False).h.sum().to_parquet(q); return p.stem, len(d), k
def hb(p):
    d = ler(p, ["CNES","CODUFMUN","SGRUPHAB","CMPT_FIM"]); return pd.DataFrame({c: d[c].str.decode("latin1").str.strip() for c in d})
def sim(p):
    q = P/"sim"/f"{p.stem}.parquet"; q.parent.mkdir(parents=True, exist_ok=True)
    if q.exists(): return
    C = ["CODMUNRES","IDADE","SEXO","CAUSABAS","LINHAA","LINHAB","LINHAC","LINHAD","LINHAII"]; d = ler(p, C); s = {c: d[c].str.decode("latin1").str.strip() for c in d}; m = s["CAUSABAS"].copy()
    for c in C[4:]: m = m+"*"+s[c].str.replace("*","",regex=False) if False else m+" "+s[c].str.replace("*"," ",regex=False)
    L = []; i = s["IDADE"]; idade = pd.to_numeric(i.str[1:], errors="coerce").where(i.str[0].eq("4"), 0)
    for k, r in DO.items():
        x = m.str.contains(rf"(?:^| )(?:{r})"); b = s["CAUSABAS"].str.match(r); L.append(pd.DataFrame(dict(doenca=k, mun=s["CODMUNRES"][x].str[:6], idade=idade[x], sexo=s["SEXO"][x], basica=b[x])))
    pd.concat(L).to_parquet(q); return p.stem, len(d)
if __name__ == "__main__":
    os.nice(10); H = pd.concat([hb(p) for p in sorted((BR/"cnes").glob("HB*2610.dbc"))]); H.to_csv(D8/"habilitacoes.csv", index=False)
    with ProcessPoolExecutor(2) as ex:
        while True:
            for r in ex.map(sim, sorted((BR/"sim").glob("DO*.dbc"))): r and print(r, flush=True)
            for r in ex.map(pf, sorted((BR/"cnes").glob("PF*.dbc"))): r and print(r, flush=True)
            n = len(list((BR/"sim").glob("DO*.dbc")))+len(list((BR/"cnes").glob("PF*.dbc")))
            if n >= 54 or subprocess.run(["pgrep","-f","01_datasus.py"], capture_output=True).returncode: break
            time.sleep(20)
    print("FIM", n)
