"""Massa de antipsicóticos comprada pelo Ministério e concentração ESPERADA no esgoto bruto (conta, não medição)."""
import sys, re, json
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R.parent/"fase10/src"))
from c10 import *
POP, LITROS = 213e6, 144
# fração eliminada sem alteração: mínimo, central, máximo. Centrais: quetiapina <1% e olanzapina 7% (bulas FDA); clozapina "traços" -> 2% é suposição. Extremos são suposições.
F = {"quetiapina": (.002, .01, .05), "clozapina": (.005, .02, .10), "olanzapina": (.05, .07, .15)}
d = con(F10/"atlas.duckdb", ro=True).sql("""select k.ano, a.chave substancia, k.descricao, sum(k.qtd) unidades from compras.aquisicoes_unicas k join mestre.dim_ativo a using(id_ativo)
  where comprador='Ministério da Saúde' and tipo_valor='compra homologada' and a.chave in ('quetiapina','olanzapina','clozapina') group by all order by 2,1,3""").df()
d["mg"] = d.descricao.str.extract(r"DOSAGEM: (\d+) MG")[0].astype(float); assert d.mg.notna().all()
d["kg"] = d.unidades*d.mg/1e6; d.to_csv(R/"data/massa_comprada.csv", index=False)
m = d[d.ano == 2025].groupby("substancia").kg.sum(); r = np.random.default_rng(1); n = 200_000; o = []
for s, (a, c, b) in F.items():
    sim = m[s]*1e12*r.uniform(.7, 1, n)*r.triangular(a, c, b, n)/POP/365/r.uniform(100, 200, n); q = np.percentile(sim, [5, 95])
    o.append(dict(substancia=s, kg_2025=round(m[s]), fracao_central=c, fracao_min=a, fracao_max=b, central_ng_l=round(m[s]*1e12*c/POP/365/LITROS, 1), p5_ng_l=round(q[0], 1), p95_ng_l=round(q[1], 1)))
o = pd.DataFrame(o); o.to_csv(R/"data/esgoto_estimado.csv", index=False); print(o.to_string()); print(d.groupby("substancia").kg.sum(), d.kg.sum())
