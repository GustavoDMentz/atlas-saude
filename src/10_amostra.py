"""Sorteio estratificado por período p/ leitura manual. Lote A = desenvolvimento; lote B = teste (não usado p/ ajustar regras)."""
import pandas as pd, gzip, re, sys
from comum import *
from extrator import segmentar
B = pd.read_csv(DADOS / "base_relatorios_analise.csv").sort_values("id")
arq = DADOS / "amostra_validacao.csv"
if not arq.exists():
    s = pd.concat([g.sample(9, random_state=20261223) for _, g in B.groupby("periodo")]); s["lote"] = ["A" if k % 9 < 4 else "B" for k in range(len(s))]
    s[["id", "lote", "periodo", "ano_pub", "tecnologia", "indicacao", "url"]].to_csv(arq, index=False)
s = pd.read_csv(arq); s = s[s.lote == sys.argv[1]]
if len(sys.argv) > 2: a, b = map(int, sys.argv[2].split(":")); s = s.iloc[a:b]
K = r"R\$|RCEI|RCUI|ICER|horizonte|taxa de desconto|descont|QALY|AVAQ|Markov|limiar|deliber|cinco anos|5 anos|dominan|unanim|economia"
for x in s.itertuples():
    pg = gzip.open(TEXTO / "relatorio_final" / f"{x.id}.txt.gz", "rt", encoding="utf8").read().split("\f"); seg = segmentar(pg); res = any(q[1] for q in seg)
    print(f"\n##### {x.id} {x.ano_pub} | {x.tecnologia[:60]} | {x.indicacao[:70]}"); tot = 0
    for p, r, sec, t in seg:
        if sec in ("referencias", "rec_internacional", "introducao", "mht", "evidencia_clinica", "preambulo") and not (r and re.search("R\\$", t)): continue
        if (res and not (r or sec in ("rec_final", "compendio", "rec_inicial"))): continue
        fr = [f for f in re.split(r"(?<=[.;])\s+(?=[A-ZÁÉÍÓÚÂÊÔ])", t) if re.search(K, f, re.I)]
        if fr and tot < 3600: z = f"[p{p} {sec}] " + " ".join(fr)[:1300]; tot += len(z); print(z)
