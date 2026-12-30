"""TJDFT: do texto da ementa às variáveis. Lote dev/teste por hash do uuid (50/50). Só ações contra o SUS (exclui planos de saúde e INAS) e recursos de mérito (exclui embargos)."""
from c3 import *; import pandas as pd, glob, importlib
X = importlib.import_module("11_stj_extrair"); N, MARCA, raiz, B = X.N, X.MARCA, X.raiz, X.B
for k in ("tratam", "materi", "conjun", "azul", "drogas", "suplem", "antine", "fracao", "oleo"): [N.pop(q) for q in list(N) if q.startswith(k)]
NEG = r"desprovi|improvi|n[ãa]o provi|nega\w* provimento|negou provimento|negar[- ]lhes? provimento|n[ãa]o acolh|rejeita"; POS = r"(?<!des)(?<!im)(?<!n[ãa]o )provid[oa]s?|dar? (?:integral )?provimento|dar[- ]lhes? (?:parcial )?provimento|deu provimento|parcial(?:mente)? provi"
def nat(s):
    """conclusão atribuída ao NatJus na ementa: favoravel/desfavoravel/indefinida"""
    r = []
    for m in re.finditer(r"nat-?jus|n[úu]cleo de apoio t[ée]cnico|nota t[ée]cnica|parecer t[ée]cnico", s, re.I):
        w = s[max(0, m.start()-170):m.end()+230]
        if re.search(r"desfavor|n[ãa]o (?:foi )?favor|contr[áa]ri[oa]s?|n[ãa]o recomend|n[ãa]o (?:se )?justific|n[ãa]o (?:h[áa]|existem?|demonstr\w+|comprov\w+|corrobor\w+|apont\w+)[^.]{0,60}(?:evid|benef|efic|superior|elemento)|escass|insufici|aus[êe]ncia de (?:evid|comprova)|inconclus|fr[áa]g", w, re.I): r.append("desfavoravel")
        elif re.search(r"favor[áa]vel|favoravelmente|recomend(?:a|ou|ando)|reconhec\w+ (?:a|o|que)|corrobor|atest|confirm|h[áa] evid[êe]ncias|existem evid|justificad[ao]|respald", w, re.I): r.append("favoravel")
    return None if not re.search(r"nat-?jus|nota t[ée]cnica|n[úu]cleo de apoio t", s, re.I) else (r[0] if len(set(r)) == 1 else "desfavoravel" if r.count("desfavoravel") > r.count("favoravel") else "favoravel" if r.count("favoravel") > r.count("desfavoravel") else "indefinida")
def ler(x):
    e = re.sub(r"\s+", " ", x["ementa"]); s = sa(e); d = sa(x["decisao"]); r = {k: bool(re.search(p, e, re.I)) for k, p in B.items()}
    r["plano"] = bool(re.search(r"plano de saude|operadora|autogestao|\binas\b|rol da ans|seguro.saude|agencia nacional de saude suplementar|geap|cassi|unimed|amil|bradesco saude", s)); r["embargos"] = "embargos de declaracao" in s[:260]; r["medicamento"] = bool(re.search(r"medicament|farmac(?:o|os)\b|remedio", s))
    W = set(re.findall(r"[a-z]{6,}", s)); r["medicamentos"] = "|".join(sorted({MARCA.get(w) or N[raiz(w)][1] for w in W if raiz(w) in N or w in MARCA})[:5])
    sim = [m.start() for m in re.finditer(r"julg\w+ (?:parcialmente )?procedente|sentenca de procedencia|(?<!in)deferi\w+ (?:[oa] )?(?:pedido de )?(?:a )?(?:tutela|liminar|antecip)|que determin\w+ (?:ao|o) (?:distrito|fornec|ente|reu)|conden\w+ (?:o|ao) (?:distrito|reu|ente)|que concedeu|obrigacao de fornecer", s)]; nao = [m.start() for m in re.finditer(r"julg\w+ improcedentes?|sentenca de improcedencia|indeferi\w+|deneg\w+ (?:a )?(?:seguranca|tutela)|que negou", s)]
    o = "concedeu" if sim and (not nao or min(sim) < min(nao)) else "negou" if nao else None; res = d if len(d) > 15 else s[:700]
    n, p = bool(re.search(NEG, res, re.I)), bool(re.search(POS, res, re.I)); 
    if not (n or p): res = s[-700:] + s[:700]; n, p = bool(re.search(NEG, res, re.I)), bool(re.search(POS, res, re.I))
    q = "mantida" if n and not p else "reformada" if p and not n else None; r["origem"], r["recurso"] = o, q; a = None
    if re.search(r"(?:requisitos?|pressupostos)[^.]{0,60}(?:nao (?:demonstrad|preenchid|comprovad|atendid|configurad|satisfeit)|ausentes)|(?:nao (?:demonstrad|preenchid|comprovad|atendid)\w*)[^.]{0,40}requisitos|nao faz jus|improcedencia mantida|sentenca de improcedencia mantida|fornecimento indevido", s): a = "negado"
    elif re.search(r"requisitos?[^.]{0,70}(?<!nao )(?:demonstrad|preenchid|comprovad|atendid|satisfeit|presentes)|dever d[eo] (?:estado|distrito federal|fornec\w+)[^.]{0,40}(?:configurad|reconhecid|mantid)|fornecimento devido", s): a = "concedido"
    if a is None:  # sinais de mérito em toda a ementa; decide só com vantagem clara
        ng = len(re.findall(r"nao (?:se )?(?:demonstr|comprov|preench|configur|evidenci|verific|satisf|atend)\w+|ausencia de (?:comprov|recomend|evidenc|probab|demonstr|requisit|urgenc)\w*|nao faz jus|desfavoravel a|nao restou|nao restaram|inexistencia de (?:prova|evidenc|urgenc)\w*|alternativas? terapeuticas? (?:disponive|ofertad|padronizad|nao esgotad)|nao esgot\w+|descabid|impossibilidade de imposicao|tutela[^.]{0,30}(?:indeferid|nao concedid)", s))
        ps = len(re.findall(r"(?<!nao )(?:requisitos? (?:preenchid|comprovad|demonstrad|atendid|satisfeit|presentes)|faz jus|imprescindibilidade (?:comprovad|demonstrad|atestad)\w*|(?:comprovad|demonstrad|evidenciad)[ao]s? (?:a|o|os|as) (?:necessid|imprescind|inefic|requisit|probab|preench)\w*)|e dever d[oe] (?:estado|distrito|poder publico)|tem o dever de (?:prestar|fornecer)|deve (?:ser )?(?:fornec|custea|dispens)\w*|obrigacao d[eo] (?:estado|distrito|fornec)\w*|parecer (?:tecnico )?favoravel|direito a saude[^.]{0,40}prevale|impoe-se (?:ao|a) (?:distrito|estado|fornec|obrig)\w*|compelir o (?:distrito|estado|ente)", s))
        if ps >= ng + 2 or (ps and not ng): a = "concedido"
        elif ng >= ps + 2 or (ng and not ps): a = "negado"
    r["so_processual"] = bool(re.search(r"juizo de retratacao|conflito (?:negativo )?de competencia|incompetencia (?:absoluta )?(?:reconhecid|declarad)|sentenca cassada|preliminar acolhida|honorarios[^.]{0,60}objeto do recurso", s[:900]))
    r["acesso"] = {("concedeu", "mantida"): "concedido", ("concedeu", "reformada"): "negado", ("negou", "mantida"): "negado", ("negou", "reformada"): "concedido"}.get((o, q)) or a; r["acesso_por_requisito"] = a; r["natjus_conclusao"] = nat(e)
    r["conitec_desfavoravel"] = bool(re.search(r"conitec[^.]{0,140}(?:nao (?:recomend|incorpor)|desfavor|contrari|negativ|rejeit)|(?:nao incorpora\w+|decisao desfavoravel|recomendacao (?:desfavoravel|contraria)|nao recomend\w+)[^.]{0,80}conitec", s)); return r
def corpus():
    R = {}
    for f in sorted(glob.glob(str(BR / "tjdft/*.gz"))):
        for x in json.loads(gzip.decompress(open(f, "rb").read()))["registros"]: R[x["uuid"]] = x
    return R
if __name__ == "__main__":
    R = corpus(); L = [dict(uuid=u, acordao=x["acordao"], data=x["data"], orgao=x["orgao"], classe=x["classe"], turma_recursal=x["turma_recursal"], lote="dev" if int(hashlib.sha1(u.encode()).hexdigest(), 16) % 2 else "teste", **ler(x)) for u, x in R.items()]
    d = pd.DataFrame(L); print("acórdãos", len(d)); d = d[d.medicamento & ~d.plano & ~d.embargos & ~d.so_processual]; d["alvo"] = d.medicamento; d.to_csv(D3 / "tjdft_decisoes.csv", index=False); print("SUS, mérito", len(d), d.lote.value_counts().to_dict(), d.data.str[:4].value_counts().sort_index().to_dict()); print(d.acesso.value_counts(dropna=False).to_dict(), d.natjus_conclusao.value_counts(dropna=False).to_dict()); t = d[d.acesso.notna() & d.natjus_conclusao.isin(["favoravel", "desfavoravel"])]; print(pd.crosstab(t.natjus_conclusao, t.acesso)); print(d[d.acesso.notna()].groupby(d.data.str[:4]).acesso.apply(lambda s: (s == "concedido").mean()).round(2).to_dict())
