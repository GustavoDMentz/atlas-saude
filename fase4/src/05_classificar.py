"""Acórdãos e sentenças de 11 tribunais -> resultado para o paciente. Três evidências independentes: (a) decisão de origem x resultado do recurso; (b) quem recorreu x resultado; (c) sinais de mérito no texto.
Lote dev/teste 50/50 por hash. Só SUS e pedido de medicamento; plano de saúde, embargos de declaração e questões só processuais ficam de fora e são contados."""
from texto4 import *; import glob, pandas as pd, numpy as np
T3 = importlib.import_module("13_tjdft_extrair"); nat = T3.nat
def norm(t): return re.sub(r"\s+", " ", sa(t))
NEGR = r"\b(?:desprovid|improvid|nao[- ]provid|nao provimento|desprovimento|improvimento|nega\w* (?:se )?(?:lhes? )?(?:o )?provimento|negando[- ]lhes? provimento|sentenca (?:integralmente |totalmente )?(?:mantida|confirmada)|decisao (?:agravada |recorrida |monocratica )?(?:mantida|confirmada)|decisum mantido|manutencao da (?:sentenca|decisao))"
PARR = r"(?:parcialmente provid|parcial provimento|provid\w+ (?:em parte|parcialmente)|provimento parcial|provimento em parte|parcialmente reformada|reforma parcial|reformada em parte)"
POSR = r"(?:recurso (?:(?!nao|des|im)\w+ ){0,4}provid|(?<!nao )(?<!des)(?<!im)\bprovid[oa]s?\b|(?:da|dar|deu|dando|dou|deram)[- ](?:se )?(?:lhes? )?(?:integral |total )?provimento|sentenca reformada|decisao (?:agravada )?reformada|decisum reformado|seguranca concedida)"
def recurso(s):
    """último sinal dispositivo do cabeçalho (ementa) e do fim; parcial > desprovido > provido quando no mesmo trecho"""
    for z in (s[:1900], s[-1700:], s):
        c = [(m.start(), k) for k, p in (("parcial", PARR), ("mantida", NEGR), ("reformada", POSR)) for m in re.finditer(p, z)]
        c = [x for x in c if not (x[1] == "reformada" and any(y[1] == "parcial" and abs(y[0] - x[0]) < 45 for y in c))]
        if c:
            q = [k for _, k in sorted(c)]; v = {k: q.count(k) for k in set(q)}
            if len(v) == 1: return q[0]
            t = max(v.values()); top = [k for k in v if v[k] == t]; return top[0] if len(top) == 1 else q[-1]
def origem(s):
    sim = [m.start() for m in re.finditer(r"julg\w+ (?:parcialmente )?procedentes?|sentenca (?:de |que julgou )?(?:parcial(?:mente)? )?proceden\w+|procedencia (?:do pedido |parcial )?na origem|(?<!in)deferi\w+ (?:[ao]s? )?(?:pedido (?:de |liminar)?)?(?:a )?(?:tutela|liminar|antecip|medida)|concess\w+ d[ae] (?:tutela|liminar|seguranca|medida)|(?:tutela|liminar)[^.]{0,30}(?<!in)(?<!nao )deferida|que determin\w+ (?:ao|a|o)s? (?:distrito|fornec|ente|reu|estado|municip|uniao)|conden\w+ (?:o|a|ao|os) (?:distrito|reu|ente|estado|municip|uniao)|concedeu a (?:seguranca|tutela|liminar)|obrigacao de fornecer imposta", s)]
    nao = [m.start() for m in re.finditer(r"julg\w+ improcedentes?|sentenca (?:de |que julgou )?improceden\w+|improcedencia na origem|indeferi\w+ (?:[ao]s? )?(?:pedido (?:de |liminar)?)?(?:a )?(?:tutela|liminar|antecip|medida|fornec)|(?:tutela|liminar|decisao)[^.]{0,40}indeferi\w+|indeferimento (?:d[ao] )?(?:tutela|liminar|pedido|na origem)|deneg\w+ (?:d?a )?(?:seguranca|tutela|ordem)|\bneg(?:ou|ada|ando|ativa d[ea]) (?:a |o |de )?(?:tutela|liminar|pedido|antecipacao)|(?:tutela|liminar)[^.]{0,40}(?:negad|nao concedid|nao deferid)|pretensao (?:inicial )?(?:rejeitad|desacolhid)", s)]
    return "concedeu" if sim and (not nao or min(sim) < min(nao)) else "negou" if nao else None
TESE_ENTE = r"(?:inclusao|integracao|participacao|chamamento|litisconsorcio)[^.]{0,40}uniao|uniao[^.]{0,30}polo passivo|remessa[^.]{0,30}justica federal|ilegitimidade passiva|reserva do possivel|separacao dos poderes|solidariedade|responsabilidade solidaria|direcionamento da obrigacao|remessa necessaria|reexame necessario|multa (?:diaria|cominatoria)|dilacao do prazo|prazo (?:exiguo|para cumprimento)"
def direto(s):
    """mandado de segurança originário e juízo de retratação: resultado declarado, sem recurso"""
    z = s[:1500] + " " + s[-1300:]
    if re.search(r"mandado de seguranca", s[:1500]) and not re.search(r"apelacao|agravo de instrumento", s[:500]):
        if re.search(r"deneg\w+ (?:d?a )?(?:seguranca|ordem)|(?:seguranca|ordem) denegada", z): return "negado"
        if re.search(r"conce(?:d\w+|ssao) (?:parcial\w* |em parte )?(?:d?a )?(?:seguranca|ordem)|(?:seguranca|ordem) (?:parcialmente )?concedida", z): return "concedido"
    if re.search(r"juizo de retratacao", s[:900]) and re.search(r"retratacao (?:refutad|nao exercid|negativ)|nao exercicio|manutencao do acordao|acordao mantido|inaplicabilidade", z): return {"concedeu": "concedido", "negou": "negado"}.get(origem(s))
def merito(s):
    ng = len(re.findall(r"nao (?:se )?(?:demonstr|comprov|preench|configur|evidenci|verific|satisf|atend)\w+|ausencia de (?:comprov|evidenc|probab|demonstr|requisit|urgenc)\w*|requisitos (?:\w+ ){0,3}(?:nao (?:preenchid|demonstrad|comprovad|atendid|configurad)|ausentes)|nao faz jus|nao restou|nao restaram|inexistencia de (?:prova|evidenc|urgenc)\w*|impossibilidade de (?:fornec|concess|imposicao)|tutela[^.]{0,30}(?:indeferid|revogad|nao concedid)", s))
    ps = len(re.findall(r"(?<!nao )(?:requisitos? (?:\w+ ){0,3}(?:preenchid|comprovad|demonstrad|atendid|satisfeit|presentes|configurad|evidenciad)|faz jus|imprescindibilidade (?:comprovad|demonstrad|atestad)\w*)|necessidade (?:\w+ )?(?:comprovad|demonstrad|evidenciad)|dever d[oe]s? (?:estado|distrito|poder publico|municip|ente|fornec)\w*|obrigacao (?:solidaria )?d[eo]s? (?:estado|distrito|fornec|ente|municip)\w*|obrigatoriedade de fornec|direito (?:liquido e certo|ao fornec|ao medic)|impoe-se (?:ao|a) (?:distrito|estado|fornec|obrig|municip)\w*|dever constitucional", s))
    return "concedido" if ps >= ng + 2 or (ps and not ng) else "negado" if ng >= ps + 2 or (ng and not ps) else None
def sentenca(s):
    z = s[-5200:]; c = [(m.start(), k) for k, p in (("negado", r"julgo (?:totalmente )?improcedentes?|denego a seguranca|rejeito o pedido"), ("concedido", r"julgo (?:totalmente |parcialmente |em parte )?procedentes?|concedo a seguranca|acolho (?:em parte |parcialmente )?o pedido"), ("sem mérito", r"(?:julgo )?extint\w+[^.]{0,60}sem (?:resolucao|julgamento|apreciacao) d[oe] merito|sem resolucao d[oe] merito")) for m in re.finditer(p, z)]
    if not c: c = [(m.start(), k) for k, p in (("negado", r"julgo (?:totalmente )?improcedentes?"), ("concedido", r"julgo (?:totalmente |parcialmente |em parte )?procedentes?")) for m in re.finditer(p, s)]
    return sorted(c)[0][1] if c else None
def ler(t, inst, rec=None, nota=None):
    s = norm(t); cab = s[:2600]; r = {k: bool(re.search(p, t, re.I)) for k, p in B.items()}; r["rec"] = rec or recorrente(t)
    r["medicamento"] = bool(re.search(r"medicament|farmac(?:o|os)\b|remedio|insulina|canabidiol", s)); pl = len(re.findall(r"plano de saude|operadora|autogestao|rol da ans|seguro.saude|saude suplementar|\bgeap\b|\bcassi\b|unimed|\bamil\b|hapvida|bradesco saude|beneficiari[oa] do plano", s)); r["plano"] = pl >= 2 or (pl >= 1 and "sus" not in re.findall(r"\bsus\b", s)) or bool(re.search(r"9\.656|\bans\b|contrato de (?:plano|seguro)", s) and not re.search(r"\bsus\b|sistema unico", s))
    r["publico"] = bool(re.search(r"\bsus\b|sistema unico|\bestado d[eoa]\b|municipio|poder publico|fazenda publica|distrito federal|ente publico|entes? federa|uniao", s)); r["pedido_med"] = bool(re.search(r"(?:fornec|dispens|conced|concess|custe|obten|aquisi|disponibiliz)\w*[^.]{0,80}(?:medic|farmac|remedi|insulin|canabidiol)|(?:medicament|farmac)\w*[^.]{0,60}(?:fornec|incorporad|padronizad|registr|rename|alto custo)", s[:4000] if inst != "G1" else s)); r["indeniz"] = bool(re.search(r"dano moral|danos morais|acidente de transito", s[:900])) and not re.search(r"obrigacao de fazer|tutela|\bsus\b", s[:1500])
    r["embargos"] = inst != "G1" and bool(re.search(r"embargos de declaracao", s[:500]) or re.search(r"embargos (?:de declaracao )?(?:conhecidos e )?(?:rejeitad|acolhid|desprovid)|rejeitar os embargos", s[:1500] + s[-700:])); r["criminal"] = bool(re.search(r"habeas corpus|apelacao criminal|trafico de drogas|execucao penal", cab)); r["consumo"] = bool(re.search(r"falsifica|codigo de defesa do consumidor|fornecimento de (?:agua|energia)|licitacao|pregao|icms|improbidade|concurso publico", cab)) and not re.search(r"fornecimento de medicament", cab)
    r["so_processual"] = bool(re.search(r"conflito (?:negativo )?de competencia|(?:declinio|declinacao) d[ae] competencia|competencia da justica federal|incompetencia (?:absoluta )?(?:reconhecid|declarad)|sentenca (?:cassada|anulada|desconstituida)|perda (?:superveniente )?do objeto|recurso prejudicado|recurso nao conhecid|extincao do processo sem resolucao|cumprimento de sentenca|honorarios (?:advocaticios |sucumbenciais |de sucumbencia ){0,2}(?:\.|-|–|devidos|em favor)|bloqueio de (?:valores|verba)|sequestro de|astreintes|execucao de multa", cab[:1300]))
    if inst == "G1":
        a = sentenca(s); r |= dict(origem=None, recurso=None, a_orig=None, a_rec=None, a_mer=None, acesso=a, via="sentença" if a else None)
    else:
        o, q, m = origem(s), recurso(s), merito(s); r["origem"], r["recurso"] = o, q
        fraco = False
        if r["rec"] is None and re.search(TESE_ENTE, s[:3000]) and not re.search(r"(?:recurso|apelo|apelacao|agravo|insurgencia|irresignacao) d[ao] (?:parte )?(?:autora?|requerente|paciente|impetrante|agravante)", s): r["rec"], fraco = "ente", True
        a1 = {("concedeu", "mantida"): "concedido", ("concedeu", "parcial"): "concedido", ("concedeu", "reformada"): "negado", ("negou", "mantida"): "negado", ("negou", "reformada"): "concedido", ("negou", "parcial"): "concedido"}.get((o, q))
        a2 = {("ente", "mantida"): "concedido", ("ente", "parcial"): "concedido", ("ente", "reformada"): "negado", ("paciente", "mantida"): "negado", ("paciente", "reformada"): "concedido", ("paciente", "parcial"): "concedido"}.get((r["rec"], q))
        a0 = direto(s); a2 = None if fraco and (a1 or m or q == "reformada") else a2; v = [a0] if a0 else [x for x in (a1, a2, m) if x]; n = {x: v.count(x) for x in set(v)}
        if not v: a = None
        elif len(n) == 1: a = v[0]
        elif len(v) == 3: a = max(n, key=n.get)
        else:
            hN = bool(re.search(r"(?:requisitos?|pressupostos)[^.]{0,60}(?:nao (?:\w+ )?(?:preenchid|demonstrad|comprovad|atendid|satisfeit)|ausentes)|nao preenchimento|inobservancia dos requisitos|improcedencia (?:do pedido )?(?:mantida|que se impoe)|sentenca de improcedencia (?:mantida|confirmada)|parecer (?:tecnico )?desfavoravel|nota tecnica desfavoravel", cab))
            hS = bool(re.search(r"(?:requisitos?|pressupostos)(?: \w+){0,8} (?<!nao )(?:preenchid|demonstrad|comprovad|atendid|satisfeit|presentes|cumprid)|dever d[eo]s? (?:estado|fornec|ente|poder publico)|necessidade (?:\w+ )?comprovada|imprescindibilidade (?:\w+ ){0,3}(?:demonstrad|comprovad)|fornecimento devido", cab))
            a = "negado" if hN and not hS else "concedido" if hS and not hN else None
        r |= dict(a_orig=a1, a_rec=a2, a_mer=m, acesso=a, via="direto" if a0 else "+".join(k for k, x in (("origem", a1), ("recorrente", a2), ("mérito", m)) if x and x == a) if a else None)
    r["tutela"] = bool(re.search(r"tutela (?:de urgencia|antecipada|provisoria|recursal)|liminar|antecipacao d[eao]s? (?:efeitos d[ao] )?tutela|agravo de instrumento", cab)); r["merito_julg"] = not r["tutela"] or bool(re.search(r"apelacao|recurso inominado|remessa necessaria", cab[:700])) or inst == "G1"
    e = re.sub(r"\s+", " ", t); r["natjus_conclusao"] = nat(e); r["conitec_desfavoravel"] = bool(re.search(r"conitec[^.]{0,140}(?:nao (?:recomend|incorpor)|desfavor|contrari|negativ|rejeit)|(?:nao incorpora\w+|decisao desfavoravel|recomendacao (?:desfavoravel|contraria)|nao recomend\w+)[^.]{0,80}conitec", s))
    r["alegou_nao_incorporado"] = bool(re.search(r"nao (?:incorporad|padronizad|constante|previst\w+ (?:na|nas|em) (?:lista|rename)|inclu\w+ (?:na|nas|em) )|fora d[ao]s? (?:lista|rename)", s)); r["oncologico"] = bool(re.search(r"cancer|neoplas|carcinom|oncolog|melanoma|mielom|leucem|linfom|tumor", s)); r["raro"] = bool(re.search(r"doenca rara|atrofia muscular espinhal|\bame\b tipo|fibrose cistica|hemoglobinuria|mucopolissac|duchenne|fabry|gaucher|pompe|esclerose lateral|fibrose pulmonar", s)); r["of_label"] = bool(re.search(r"off[- ]label", s)); return r
def corpus():
    for f in sorted(glob.glob(str(BR / "jurisprudencia_v2/*/*.gz"))):
        o = json.loads(gzip.decompress(open(f, "rb").read()))
        for i, x in enumerate(o["registros"]): yield dict(uid=hashlib.sha1((o["trib"] + x["texto"][:3000] + str(x["data"])).encode()).hexdigest()[:16], trib=o["trib"], tot_tri=o["total"], n_tri=len(o["registros"]), ini=o["ini"], **{k: x.get(k) for k in ("pid", "data", "classe", "inst", "med", "rec", "rep")}, texto=x["texto"])
    for u, x in T3.corpus().items(): t = f"{x['ementa']} {x['decisao']}"; yield dict(uid=u, trib="tjdft", tot_tri=None, n_tri=None, ini=None, pid=None, data=x["data"], classe=str(x["classe"]), inst="TR" if str(x["turma_recursal"]).lower() == "true" else "G2", med=meds(t), rec=recorrente(t), rep=repres(t), texto=t)
def uma(x): return {**{k: v for k, v in x.items() if k not in ("texto", "rec", "med")}, "med": "|".join(x["med"] or []), "lote": "dev" if int(hashlib.sha1(x["uid"].encode()).hexdigest(), 16) % 2 else "teste", **ler(x["texto"], x["inst"], x["rec"])}
if __name__ == "__main__":
    from multiprocessing import Pool
    V, X_ = set(), []
    for x in corpus():
        if x["uid"] not in V and len(x["texto"]) >= 150: V.add(x["uid"]); X_.append(x)
    with Pool(4) as pool: L = list(pool.imap(uma, X_, chunksize=200))
    d = pd.DataFrame(L); d["alvo"] = d.medicamento & d.publico & d.pedido_med & ~d.indeniz & ~d.plano & ~d.embargos & ~d.criminal & ~d.consumo; d["merito_alvo"] = d.alvo & ~d.so_processual; d.to_parquet(D4 / "decisoes.parquet", index=False)
    print(len(d), "documentos"); g = d.groupby(["trib", "inst"]); print(pd.DataFrame(dict(n=g.size(), alvo=g.alvo.sum(), merito=g.merito_alvo.sum())).join(d[d.merito_alvo].groupby(["trib", "inst"]).acesso.agg(classif=lambda s: s.notna().mean(), conced=lambda s: (s.dropna() == "concedido").mean())).round(2).to_string()); print(d[d.merito_alvo].via.value_counts(dropna=False).to_dict())
