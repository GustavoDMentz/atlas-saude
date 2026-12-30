"""Calendário: escolhe por medicamento a patente que hoje mais limita concorrência entre as famílias consultadas. NÃO é parecer de liberdade de operação: só famílias-semente foram vistas."""
from c3 import *; import pandas as pd
p = pd.read_csv(D3 / "patentes_br.csv", parse_dates=["vencimento", "vencimento_antes_adi"]); ent = json.load(open(D3 / "entrada_independente.json"))
def tipo(t):
    t = sa(t)
    if re.search(r"formul|stable|estave|composicao farmac|pharmaceutical composition|crystal|salt|sal ", t) and not re.search(r"antibod|anticorp", t): return "formulação/sólido"
    if re.search(r"\buse\b|\buso|treat|tratar|tratamento|method of|metodo", t): return "uso/método"
    if re.search(r"dna|construct|prepara|process", t): return "processo/meio"
    return "molécula/composição"
p["tipo"] = p.titulo.fillna("").map(tipo); p.to_csv(D3 / "patentes_br_tipadas.csv", index=False); L = []
for m, g in p.groupby("medicamento"):
    v = g[g.situacao.eq("concedida em vigor (presumida)")]; pend = g[g.situacao.isin(["pendente", "indeferida (recurso)"])]; fim = g[g.situacao.isin(["vencida (prazo)", "extinta", "concessão anulada pelo INPI"])]; aus = g[g.situacao.eq("página ausente")]
    if len(v): k = v.sort_values("vencimento").iloc[-1]; prim = v.sort_values("vencimento").iloc[0]; st = "protegido"
    elif len(fim) : k = fim.sort_values("vencimento").iloc[-1]; prim = k; st = "livre nas famílias consultadas" + (" (há pedido em recurso)" if len(pend) else "")
    elif len(pend): k = pend.sort_values("vencimento").iloc[-1]; prim = k; st = "sem patente concedida; pedido em recurso"
    elif len(aus) == len(g): L.append(dict(medicamento=m, estado="não lido")); continue
    else: k = g.iloc[0]; prim = k; st = "sem patente concedida"
    e = ent.get(m, {}); L.append(dict(medicamento=m, estado=st, vencimento_chave=k.vencimento, documento=k.documento, tipo=k.tipo, primeira_a_vencer=prim.vencimento, base=k.base_vencimento, confianca=k.confianca, antes_adi5529=k.vencimento_antes_adi, nulidade_ou_acao=bool(k.nulidade_admin or k.acao_judicial), entrada_observada=e.get("entrada"), concorrente=e.get("quem"), n_br=len(g), n_nao_lidas=len(aus)))
sem = sorted(set(pd.read_csv(D3 / "patentes_sementes.csv").medicamento) - set(p.medicamento)); L += [dict(medicamento=m, estado="nenhum membro brasileiro nas famílias consultadas") for m in sem]
c = pd.DataFrame(L).sort_values("vencimento_chave"); ex = {"trastuzumabe entansina": r"trastuzumab.*entansin", "trastuzumabe deruxtecana": "deruxtecan", "paliperidona palmitato": "paliperidona", "onasemnogeno": "onasemnogen", "eltrombopague": "eltrombopag", "delandistrogeno": "delandistrogen", "ivacaftor": r"^ivacaftor", "burosumabe": "burosumab"}
c["regex"] = c.medicamento.map(lambda m: ex.get(m, "^" + sa(m)[:-1])); LT = pd.read_csv(D3 / "litigios_patentes.csv", on_bad_lines="error").set_index("medicamento").quem_moveu; c["nulidade_ou_acao"] = c.medicamento.map(LT); c["projetar"] = c.estado.str.startswith(("protegido", "livre")) & c.vencimento_chave.notna() & (c.vencimento_chave < "2035-07-01") ; c.to_csv(D3 / "calendario_patentes.csv", index=False)
q = c[c.entrada_observada.notna() & c.vencimento_chave.notna()].copy(); q["def"] = ((pd.to_datetime(q.entrada_observada + "-01") - q.vencimento_chave).dt.days / 365.25).round(2); print(q[["medicamento", "vencimento_chave", "entrada_observada", "def"]].to_string()); d = q[q["def"] > 0]["def"].tolist(); json.dump(d, open(D3 / "defasagens.json", "w")); print("defasagens", d)
a = p[p.vencimento_antes_adi.notna() & (p.vencimento_antes_adi > p.vencimento)]; a = a.drop_duplicates("br"); cut = ((a.vencimento_antes_adi - a.vencimento).dt.days / 365.25); print("ADI 5529:", len(a), "patentes; anos cortados mediana", cut.median().round(1), "min", cut.min().round(1), "max", cut.max().round(1)); json.dump(dict(n=len(a), mediana=float(cut.median()), minimo=float(cut.min()), maximo=float(cut.max())), open(D3 / "res_adi.json", "w")); print(c[["medicamento", "estado", "vencimento_chave", "tipo", "confianca", "entrada_observada", "n_br", "n_nao_lidas", "projetar"]].to_string())
