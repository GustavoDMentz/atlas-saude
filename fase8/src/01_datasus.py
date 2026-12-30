"""Baixa DATASUS por FTP (3 conexões): APAC de medicamentos (AM), CNES profissionais (PF) e habilitações (HB), óbitos (DO). Originais preservados; hash no manifesto. Retomável."""
from c8 import *; from c8 import _t; import subprocess
B = "ftp://ftp.datasus.gov.br/dissemin/publicos/"; UF = "AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split()
L = [(f"HB{u}2610.dbc", "CNES/200508_/Dados/HB/", "cnes") for u in UF]+[(f"AM{u}{m}.dbc", "SIASUS/200801_/Dados/", "apac_am") for m in ("2609","2509") for u in UF]+[(f"DO{u}2024.dbc", "SIM/CID10/DORES/", "sim") for u in UF]+[(f"PF{u}2610.dbc", "CNES/200508_/Dados/PF/", "cnes") for u in UF]+[(f"AM{u}{m}.dbc", "SIASUS/200801_/Dados/", "apac_am") for m in ("2608",) for u in UF]
def f(a):
    n, d, k = a; p = BR/k/n; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return
    for t in range(12):
        r = subprocess.run(["curl","-s","-C","-","--connect-timeout","15","-y","20","-Y","3000","-m","900","-o",str(p)+".part",B+d+n])
        if r.returncode == 0 and (q := pathlib.Path(str(p)+".part")).stat().st_size > 300:
            q.rename(p); h = hashlib.sha256(p.read_bytes()).hexdigest()
            with _t:
                novo = not MAN.exists()
                with open(MAN, "a", newline="") as g: w = csv.writer(g); novo and w.writerow(["fonte","url","arquivo","sha256","bytes","coletado_em"]); w.writerow([k, B+d+n, str(p.relative_to(ACV)), h, p.stat().st_size, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
            print("ok", n, p.stat().st_size, flush=True); return
        time.sleep(3)
    print("FALHOU", n, r.returncode, flush=True)
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: list(ex.map(f, L))
    print("FIM", len(L))
