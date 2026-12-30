"""Vincula nomes de medicamentos das demais bases (CONITEC, decisões, patentes, contratos, indústria, custos) ao id_ativo."""
from c10 import *; from farmaco import *; from rapidfuzz import process, fuzz
A = pd.read_parquet(D10/"dim_ativo.parquet"); ID = A.set_index("chave").id_ativo.to_dict(); S = [x for x in A.chave if " + " not in x]; TK = {}
for x in S:
    for w in x.split():
        if len(w) >= 6: TK.setdefault(w, set()).add(x)
SS = set(S); LS = [x for x in S if len(x) >= 7]
MANUAL = {"imunobiologicos":None,"onasemnogene abeparvovec-xioi":"abeparvoveque onasemnogeno","composicao: associado ao lumacaftor":"ivacaftor + lumacaftor","delandistrogeno moxeparvoveque":"delandistrogeno moxeparvoveque","elexacaftor":"elexacaftor + ivacaftor + tezacaftor","elexacaftor/tezacaftor/ivacaftor":"elexacaftor + ivacaftor + tezacaftor"}
def um(s):
    """nome -> (chave, status, metodo, alternativa)"""
    s0 = str(s).strip().lower()
    if s0 in MANUAL: x = MANUAL[s0]; return (x if x in ID else None), "provável" if x in ID else "não identificado", "revisão de caso (IA)", None
    x = ativos(re.sub(r"\bassociad[oa]s?\b( a[os]?| com)?", "+", sa(s0)).replace("/", "+"))[0]
    if x in ID: return x, "confirmado" if x in SS or " + " in x else "provável", "nome exato", None
    T = [w for w in x.split() if len(w) >= 6]; c = set.intersection(*[TK.get(w, set()) for w in T]) if T and " + " not in x and "vacina" not in x else set(); c = {y for y in c if set(x.split()) <= set(y.split())}
    if len(c) == 1: return next(iter(c)), "provável", "nome abreviado (único correspondente)", None
    if len(c) > 1: return None, "ambíguo", "mais de um correspondente", "; ".join(sorted(c)[:4])
    f = process.extractOne(x, LS, scorer=fuzz.ratio, score_cutoff=90) if len(x) >= 7 else None
    return (f[0], "ambíguo", "texto aproximado", f"{f[1]:.0f}") if f else (None, "não identificado", "sem correspondente", None)
W = {}   # busca de ativos dentro de texto livre (tecnologia da CONITEC)
for x in S:
    if len(x) >= 6 and x not in ("agua","glicose","oxigenio","vacina","insulina","extrato","sangue","plasma","colageno","alcool","carbono"): W.setdefault(tuple(sorted(x.split())), x)
RUIM = re.compile(r"injetavel|concentracao|suspensao|medicamento|quinase|valente|proteina|peptideo|solucao|generico|^tirosina$|^metionina$|^esterase$|^vitamina$|^alfa$|^beta$")
W = {k: v for k, v in W.items() if not RUIM.search(v)}
def texto(s):
    """todos os ativos citados no nome da tecnologia; separa por conectivos e continua procurando depois do primeiro acerto"""
    from itertools import combinations
    u = sa(s).lower()
    if re.search(r"^(?:formula\b|dieta|teste|pesquisa|citometria)|inibidores? de tirosina|isent[ao] de", u): return []
    if "tsh recombinante" in u: return ["alfa tirotropina"]
    P = re.split(r"\+|/(?!m)|;|,|\(|\)|\[|\]|\be\b|\bcom\b|\bassociad\w*\b|\bcombinad\w*\b|\bcombinacao\b|\bou\b|\bpara\b|\bcomo\b|\bem\b|\bversus\b|\s-\s|(?<=tor)-", u); R = []
    for p in P:
        q = [w for w in re.findall(r"[a-z0-9]+", ativo(p)[0])][:9]
        while q:
            h = None
            for n in (4, 3, 2, 1):
                h = next((z for z in combinations(q, n) if tuple(sorted(z)) in W and max(map(len, z)) >= 6), None)
                if h: break
            if not h: break
            R.append(W[tuple(sorted(h))]); q = [w for w in q if w not in h]
        for w in q:
            c = {x for x in TK.get(w, set()) if not RUIM.search(x)} if len(w) >= 8 and "vacina" not in p else set()
            if len(c) == 1: R.append(next(iter(c)))
    return sorted(set(R))
if __name__ == "__main__":
    O = []
    def add(base, nomes):
        for n in sorted({str(x) for x in nomes if isinstance(x, str) and x.strip()}): O.append((base, n, *um(n)))
    d = pd.read_parquet(RA/"fase4/data/decisoes_analise.parquet", columns=["med"]); add("decisoes", d.med.str.split("|").explode())
    for b, f, c in (("contratos_judiciais","fase5/data/contratos_judiciais_itens.csv","farmaco"),("custos_tratamento","fase5/data/custos_tratamento.csv","medicamento"),("patentes","fase3/data/patentes_br.csv","medicamento"),("patentes","fase9a/data/patentes_br_novas.csv","medicamento"),("patentes","fase3/data/calendario_patentes.csv","medicamento"),("industria","fase9a/data/base_ix_b_medicamentos.csv","med"),("compras_med","fase9a/data/prioritarios_valor.csv","med"),("entradas_cmed","fase9b/data/entradas_cmed.csv","s"),("entradas_compras","fase9b/data/entrada_por_substancia.csv","s"),("passivo","fase7/data/passivo_medicamento.csv","medicamento")):
        x = pd.read_csv(RA/f)
        if c in x: add(b, x[c])
        else: print("coluna ausente", f, list(x.columns)[:6])
    o = pd.DataFrame(O, columns=["base","nome","chave","status","metodo","alternativa"]).drop_duplicates(["base","nome"]); o["id_ativo"] = o.chave.map(ID); o.loc[o.status.eq("ambíguo"), "id_ativo"] = None; o.to_parquet(D10/"ponte_nomes.parquet", index=False); print(o.groupby(["base","status"]).size().unstack(fill_value=0).to_string()); print(o[~o.status.isin(["confirmado","provável"]) & ~o.base.eq("entradas_cmed")][["base","nome","chave","metodo","alternativa"]].to_string(max_colwidth=60)); print(o[o.metodo.str.contains("abrev")][["nome","chave"]].drop_duplicates().to_string(index=False))
    r = pd.read_csv(RA/"data/recomendacoes.csv"); r = r[r.tipo.isin(["Medicamento","Produto"])]; X = [texto(z) for z in r.tecnologia]; v = pd.read_csv(RA/"fase2/data/vinculo_conitec_pdm.csv"); r["n_ativos"] = [len(z) for z in X]
    q = r[["linha_planilha","tipo","tecnologia"]].assign(chave=X).explode("chave"); q["id_ativo"] = q.chave.map(ID); vp = v.groupby("linha_planilha").nomePdm.agg(lambda s: {y for z in s for y in ativos(z)[0].split(" + ")})
    q["pdm_fase2"] = q.linha_planilha.map(vp); q["concorda_fase2"] = [None if not isinstance(b, set) else (isinstance(a, str) and any(a == y or set(y.split()) & set(a.split()) for y in b)) for a, b in zip(q.chave, q.pdm_fase2)]
    _ok = q.assign(o=q.concorda_fase2.eq(True)).groupby("linha_planilha").o.transform("any"); q["concorda_fase2"] = [True if o and isinstance(a, str) else z for o, a, z in zip(_ok, q.chave, q.concorda_fase2)]
    q["status"] = ["não identificado" if not isinstance(a, str) else "confirmado" if c is True else "ambíguo" if c is False else "provável" for a, c in zip(q.chave, q.concorda_fase2)]; q["metodo"] = "ativo encontrado no nome da tecnologia; conferido com o vínculo da Fase II"; q["pdm_fase2"] = q.pdm_fase2.map(lambda x: "; ".join(sorted(x)) if isinstance(x, set) else None); q.drop(columns="concorda_fase2").to_parquet(D10/"ponte_conitec.parquet", index=False)
    print(q[q.tipo.eq("Medicamento")].groupby("status").linha_planilha.nunique(), r[r.tipo.eq("Medicamento")].shape); w = q[q.tipo.eq("Medicamento")]; print(w[w.status.eq("ambíguo")][["tecnologia","chave","pdm_fase2"]].head(40).to_string(index=False, max_colwidth=70)); print(w[w.status.eq("não identificado")].tecnologia.head(70).tolist())
