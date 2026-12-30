"""Mudou o registro das liminares? Compara códigos de movimento nos 90 dias, antes e depois, nos processos estaduais sem liminar identificada."""
import gzip, json, glob, collections, sys, datetime as dt
from concurrent.futures import ProcessPoolExecutor as P
KN = {332,339,889,892,785,792,347,348,12444,15086,12455}
def um(f):
    o = json.loads(gzip.decompress(open(f,"rb").read())); C = collections.Counter(); N = collections.Counter(); ex = None
    if o["trib"].startswith("trf"): return C, N, ex
    for x in o["g1"]:
        a = str(x.get("aj") or x.get("ajuizamento") or "")[:10].replace("-","")[:8]; ex = ex or {k: (v if k != "mov" else v[:3]) for k, v in x.items()}
        if not a.isdigit() or not ("20230920" <= a < "20250920"): continue
        p = "depois" if a >= "20240920" else "antes"; ms = set(); tem = False
        d0 = dt.date(int(a[:4]), int(a[4:6]), int(a[6:8]))
        for m in x["mov"]:
            c = m[0] if isinstance(m, list) else m.get("c", m.get("codigo")); t = m[1] if isinstance(m, list) else m.get("d", m.get("data")); t = str(t).replace("-","")[:8]
            try: dd = (dt.date(int(t[:4]), int(t[4:6]), int(t[6:8]))-d0).days; c = int(c)
            except Exception: continue
            if 0 <= dd <= 90: ms.add(c)
        dec = bool(ms & {332,339,889,892,785,792}); N[p, dec] += 1
        for c in ms: C[p, dec, c] += 1
    return C, N, ex
if __name__ == "__main__":
    fs = sorted(glob.glob("/mnt/dados_linux/datasets/atlas/fase4b/bruto/processos_trimestral/*.gz")); C = collections.Counter(); N = collections.Counter(); ex = None
    fs = [f for f in fs if any(y in f for y in ("2023","2024","2025"))] or fs
    with P(3) as e:
        for a, b, x in e.map(um, fs, chunksize=8): C.update(a); N.update(b); ex = ex or x
    print(len(fs), str(ex)[:500]); print(N); cs = {c for (_, _, c) in C}
    r = [(100*C["depois", False, c]/max(N["depois", False], 1)-100*C["antes", False, c]/max(N["antes", False], 1), c, C["antes", False, c], C["depois", False, c]) for c in cs]
    print("códigos que mais cresceram entre não decididos (pontos, código, antes, depois)"); [print(round(a, 1), *b) for a, *b in sorted(r, reverse=True)[:18]]; print("que mais caíram"); [print(round(a, 1), *b) for a, *b in sorted(r)[:8]]
    print("todos os casos, códigos de liminar por 100:"); [print(c, round(100*sum(C["antes", d, c] for d in (True, False))/sum(N["antes", d] for d in (True, False)), 2), round(100*sum(C["depois", d, c] for d in (True, False))/sum(N["depois", d] for d in (True, False)), 2)) for c in sorted(KN)]
