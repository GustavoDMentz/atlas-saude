"""Cenários distintos por relatório e escolha do caso-base. Prioridade: RCEI já identificada como do relatório na Fase I (resumo/seção econômica); depois pontos de coerência e posição."""
from c6 import *; import pandas as pd, numpy as np
d = pd.read_csv(D6/"trios_todos.csv.gz"); r = pd.read_csv(D1/"relatorios_parametros.csv").set_index("id")
d["k"] = d.id+"|"+d.dc.abs().round(0).astype(str)+"|"+d.dq.abs().round(4).astype(str)
g = d.sort_values(["pontos","erro"], ascending=[False,True]).groupby("k", as_index=False).first(); g["n_pag"] = g.k.map(d.groupby("k").pagina.nunique())
# QALY x anos de vida: mesmo ΔC com dois ΔQ no mesmo relatório e texto com anos de vida
g["pares_dc"] = g.groupby(["id", g.dc.abs().round(0)]).dq.transform("size")
def desfecho(x):
    ls = paginas(x.id)[x.pagina-1].split("\n"); a = max(0, min(x.lq, x.lc, x.lx)-10); H = ls[a:max(x.lq, x.lx)+1]; lin = sa(ls[int(x.lx)])
    if re.search(r"rcei.{0,25}(av\b|avg|ly\b|anos? de vida(?! aj))", lin) and not re.search(r"qaly|avaq", lin): return "AV"
    if re.search(r"qaly|avaq", sa(ls[int(x.lx)])+sa(ls[int(x.lq)])) and not re.search(r"\bav\b|avg\b|\blyg?\b|anos? de vida ganh", sa(ls[int(x.lx)])+sa(ls[int(x.lq)])): return "QALY"
    best = None                                             # cabeçalho mais próximo, em coluna, do ΔQ
    for l in H:
        for m in re.finditer(r"(?i)qaly|avaq|anos? de vida(?!\s+ajust)|\bAVG\b|\bLYG?\b|\bAV\b", l):
            e = abs((m.start()+m.end())/2 - x.cq); 
            if best is None or e < best[0]: best = (e, "QALY" if re.search(r"(?i)qaly|avaq", m.group(0)) else "AV")
    return best[1] if best and best[0] < 25 else ("QALY" if not x.ctx_av else "ambíguo")
g["desfecho"] = [desfecho(x) for x in g.itertuples()]
g["f1"] = g.id.map(r.rcei_qaly); g["f1_exp"] = g.id.map(r.rcei_qaly_explicita); g["bate_f1"] = (g.rcei.abs()/g.f1-1).abs() < .0006
rec0 = pd.read_csv(D1/"base_relatorios_analise.csv", low_memory=False).drop_duplicates("id").set_index("id").tecnologia
PARE = set("tratamento associado associada terapia sistema teste vacina cirurgia uso para com acetato cloridrato sodica sodico humana combinacao monoterapia primeira linha analise implante procedimento injetavel associacao base sequenciamento adesivo solucao inibidores reposicao enzimatica".split())
def raizes(i): return [w[:7] for w in re.findall(r"[a-z]{5,}", sa(rec0.get(i, ""))) if w not in PARE]
def extra(x):
    """nome da tecnologia na linha/vizinhança; moeda estrangeira; razão média"""
    ls = paginas(x.id)[x.pagina-1].split("\n"); a, b = int(min(x.lq, x.lc, x.lx)), int(max(x.lq, x.lc, x.lx)); viz = sa(" ".join(ls[max(0, a-2):b+2])); lin = sa(" ".join(ls[a:b+1])); amp = sa(" ".join(ls[max(0, a-9):b+3])); R = raizes(x.id)
    nome = 2 if any(w in lin for w in R) else 1 if any(w in viz for w in R) else 0; inc = bool(re.search(r"increment(al|o)|diferenca|∆|Δ", lin))
    estr = bool(re.search(r"can\$|us\$|u\$|£|€|libras|dolares|euros", amp)); n = len(tokens(ls[int(x.lq)])) if x.linhas == 0 else 9
    media = x.linhas == 0 and n <= 3 and not x.tot_q and not x.tot_c and not inc
    return nome, inc, estr, media
E_ = [extra(x) for x in g.itertuples()]; g["nome_linha"], g["linha_inc"], g["estrangeiro"], g["media"] = zip(*E_)
g["cen_alt"] = [bool(re.search(r"^\s*cen[áa]rio\s*\d|cen[áa]rio (alternativo|otimista|pessimista)", l, re.I)) for l in g.linha_rcei]
# mesmo ΔQ e quase o mesmo ΔC: fica o que é diferença de totais e tem menor erro
g = g.sort_values(["tot_c","erro"], ascending=[False,True]); g["_c"] = (np.log(g.dc.abs())/.03).round(); g = g.drop_duplicates(["id","pagina","lq","dq","_c"]).drop(columns="_c")
g["rank"] = g.bate_f1*12 - g.cen_alt*8 + g.nome_linha*3 + g.pontos + g.n_pag.clip(upper=3) + g.desfecho.map({"QALY": 4, "ambíguo": 0, "AV": -30}) - (g.pares_dc > 1)*0 - (g.pagina/500) + g.nome_linha*4 + g.linha_inc*4 - g.estrangeiro*30 - g.media*30 + (g.tot_q | g.tot_c)*3
b = g.sort_values("rank", ascending=False).groupby("id", as_index=False).first(); b["n_cenarios"] = b.id.map(g[g.desfecho != "AV"].groupby("id").size())
b["classe"] = np.where(b.bate_f1 & (b.desfecho == "QALY") & ~b.media & ~b.estrangeiro, "A: trio confere com a RCEI da Fase I", np.where((b.pontos >= 6) & (b.desfecho == "QALY") & (b.tot_q | b.tot_c | b.linha_inc | (b.nome_linha == 2)), "B: trio coerente em tabela", "C: fraco"))
# mesmo valor impresso junto a "incremental" e nunca junto a "RCEI": é ΔC, não razão
rm = b.linha_rcei.map(sa).str.contains(r"^\W*(?:incremental|diferenca)\b") & ~b.linha_rcei.map(sa).str.contains("rce|razao|qaly") & (b.pontos < 5); b.loc[rm | b.media | b.estrangeiro, "classe"] = "C: fraco"
g.drop(columns=["k"]).to_csv(D6/"cenarios.csv", index=False); b.drop(columns=["k"]).to_csv(D6/"base_candidata.csv", index=False)
print(len(g), g.desfecho.value_counts().to_dict()); print(b.classe.value_counts().to_dict()); q = r[r.rcei_qaly.notna()]; print("RCEI Fase I:", len(q), "sem trio:", int((~q.index.isin(b[b.classe.str[0].isin(["A","B"])].id)).sum()))
