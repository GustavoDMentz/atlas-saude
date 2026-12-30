"""Regras de extração. Cada ocorrência devolvida guarda página (física do PDF), seção e trecho literal.
Nada é imputado: o que não é encontrado simplesmente não gera linha."""
import re
NUM = r"-?\s?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\s?\d+(?:,\d+)?"
DIN = re.compile(rf"(?P<neg1>[-–−]\s?)?R\$\s*(?P<n>[-–−]?\s?(?:\d{{1,3}}(?:\.\s?\d{{3}})+(?:,\d+)?|\d+(?:[.,]\d+)?))\s*(?P<e>mil\b(?!h)|milh[õoãa]\w*|bilh[õoãa]\w*|mi\b|bi\b)?", re.I)
ESC = {"mil": 1e3, "mi": 1e6, "bi": 1e9}
QALY = r"(?:QALYs?|AVAQs?|anos? de vida ajustados?\s*(?:por|pela|à|a|para)?\s*(?:a\s+)?qualidade)"
AVG = r"(?:AVGs?\b|AV\b|LYG?\b|anos? de vida (?:ganhos?|salvos?|adicion\w+)|anos? de vida\b(?! ajust))"
RC = r"(?:RCEI|custo incremental por (?=QALY|AVAQ|ano)|RCUI|ICER|ICUR|raz[ãa]o (?:de )?(?:custo[- ]*(?:efetividade|utilidade|benef[íi]cio) )?incremental|raz[ãa]o (?:incremental )?(?:de |do )?custo[- ]*(?:efetividade|utilidade)(?: incremental)?|custo[- ]*(?:efetividade|utilidade) incremental)"
LIM = r"(?:limiar(?:es)?|disposi[çc][ãa]o (?:a|à|para|em) pagar|disponibilidade (?:a|à|para) pagar|willingness|WTP|PIB|valor de refer[êe]ncia)"
EXT = {"um":1,"dois":2,"duas":2,"três":3,"tres":3,"quatro":4,"cinco":5,"seis":6,"sete":7,"oito":8,"nove":9,"dez":10,"doze":12,"quinze":15,"vinte":20,"trinta":30,"quarenta":40,"cinquenta":50,"sessenta":60,"setenta":70,"cem":100}
def valor(m):
    s = re.sub(r"\s", "", m.group("n")).replace("–", "-").replace("−", "-")
    neg = s.startswith("-") or bool(m.group("neg1")); s = s.lstrip("-")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s) or "," in s: s = s.replace(".", "").replace(",", ".")
    # "1.5" (ponto decimal) é mantido
    try: v = float(s)
    except ValueError: return None
    e = (m.group("e") or "").lower()
    v *= ESC.get(e, 1e6 if e.startswith("milh") else 1e9 if e.startswith("bilh") else 1)
    return -v if neg else v
SECOES = [("resumo_executivo", r"resumo executivo|sum[áa]rio executivo"), ("compendio", r"comp[êe]ndio econ[ôo]mico"),
 ("rec_final", r"(?:recomenda[çc][ãa]o|delibera[çc][ãa]o) final"),
 ("rec_inicial", r"recomenda[çc][ãa]o (?:preliminar|inicial)(?: da conitec)?|recomenda[çc][ãa]o da conitec|delibera[çc][ãa]o inicial"),
 ("consulta_publica", r"consulta p[úu]blica|contribui[çc][õo]es (?:da|sobre)"),
 ("impacto_orcamentario", r"(?:an[áa]lise d[eo] |avalia[çc][ãa]o d[eo] )?impacto or[çc]ament[áa]rio"),
 ("avaliacao_economica", r"(?:avalia[çc][ãa]o|avalia[çc][õo]es|an[áa]lise|estudos?|evid[êe]ncias?)(?: \w+)? econ[ôo]mic\w+|custo[- ]efetividade|an[áa]lise de custo\S*"),
 ("evidencia_clinica", r"evid[êe]ncias? (?:cl[íi]nicas?|cient[íi]ficas?)|s[íi]ntese d[ae]s? evid[êe]ncias?"),
 ("rec_internacional", r"recomenda[çc][õo]es internacionais|recomenda[çc][õo]es de outras|avalia[çc][ãa]o por outras"),
 ("mht", r"monitoramento do horizonte"), ("implementacao", r"implementa[çc][ãa]o"),
 ("introducao", r"introdu[çc][ãa]o|a doen[çc]a|a tecnologia|aspectos cl[íi]nicos"), ("referencias", r"refer[êe]ncias(?: bibliogr\w+)?"), ("anexo", r"anexos?|ap[êe]ndices?")]
SECRX = [(n, re.compile(rf"^\W*(?:\d{{1,2}}(?:\.\d{{1,2}})*\.?)?\W*(?:{r})", re.I)) for n, r in SECOES]
def cabecalho(l):
    s = l.strip()
    if not s or len(s) > 400 or re.search(r"\.{4,}|\.{2,}\s*\d+$", s): return None
    rot = re.match(r"^([^:.]{4,75}):\s", s + " ")             # rótulo corrido: "Avaliação econômica: ..."
    cab = len(s) < 95 and not re.search(r"[.;,]$", s) and (re.match(r"^\d{1,2}(\.\d{1,2})*\.?\s*[-–]?\s*\D", s) or s.isupper())
    if not (rot or cab): return None
    alvo = rot.group(1) if rot else s
    for n, r in SECRX:
        if r.match(alvo): return n, bool(rot)
def segmentar(paginas):
    """-> lista de (pagina, no_resumo, secao, texto) unindo linhas por seção dentro da página"""
    out, sec, res = [], "preambulo", False
    for i, p in enumerate(paginas, 1):
        buf = []
        for l in p.split("\n"):
            c = cabecalho(l)
            if c:
                if buf: out.append((i, res, sec, buf)); buf = []
                n, rot = c
                if n == "resumo_executivo": res = True
                elif res and not rot and re.match(r"^\W*\d", l.strip()) and n not in ("compendio", "rec_final", "rec_inicial"): res = False
                elif res and n in ("introducao",) and not rot: res = False
                sec = n
            buf.append(l)
        if buf: out.append((i, res, sec, buf))
    return [(i, r, s, re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "-", "\n".join(b))).strip()) for i, r, s, b in out]
def unidade_rc(dep, frase):
    d = dep[:70]
    q, a = re.search(QALY, d, re.I), re.search(AVG, d, re.I)
    if q and (not a or q.start() <= a.start()): return "QALY"
    if a: return "AVG"
    m = re.match(r"\s*(?:reais\s*)?(?:\([^)]{0,40}\)\s*)?(?:/|por|para cada|a cada)\s*([^,.;()]{3,60})", d, re.I)
    if m: return "outro:" + m.group(1).strip().lower()
    q, a = re.search(QALY, frase, re.I), re.search(AVG, frase, re.I)
    return "QALY?" if q and not a else "AVG?" if a and not q else "indef"
MODELOS = {"markov": r"\bmarkov\b", "sobrevida_particionada": r"sobrevida particionada|partitioned survival|parti[çc][ãa]o de sobrevida|[áa]reas? sob (?:a )?curva de sobrevida",
 "arvore_decisao": r"[áa]rvore de decis[ãa]o|modelo de decis[ãa]o anal[íi]tic", "microssimulacao": r"microssimula|simula[çc][ãa]o individual|n[íi]vel individual",
 "eventos_discretos": r"eventos discretos", "dinamico_transmissao": r"modelo din[âa]mico|modelo de transmiss[ãa]o|dynamic transmission"}
TIPOS = {"custo_utilidade": r"custo[- ]*utilidade", "custo_efetividade": r"custo[- ]*efetividade", "custo_minimizacao": r"(?:custo[- ]*minimiza|minimiza[çc][ãa]o (?:de|dos) custo)", "custo_beneficio": r"an[áa]lise de custo[- ]*benef", "custo_consequencia": r"custo[- ]*consequ"}
def direcao(t):
    neg = r"n[ãa]o[- ](?:recomend\w+\s+(?:a |à )?(?:incorpor|amplia)|favor[áa]vel|incorpora|amplia|foi recomendad|recomendar|recomendou|recomenda\b|exclus|exclu)|desfavor|contr[áa]ri\w+ [àa] incorpora|recomenda\w* a n[ãa]o|pela n[ãa]o"
    pos = r"favor[áa]ve\w+ [àa] (?:incorpora|amplia|exclus)|recomenda\w*\s+(?:a|à|pela)\s+(?:\w+\s+)?(?:incorpora|amplia|exclus)|recomendar\s+(?:a\s+)?(?:incorpora|amplia|exclus)|pela (?:incorpora|amplia|exclus)|favoravelmente|recomenda[çc][ãa]o (?:preliminar |inicial )?favor"
    n, p = re.search(neg, t, re.I), re.search(pos, t, re.I)
    if n and (not p or n.start() <= p.start() + 25): return "desfavoravel"
    return "favoravel" if p else None
SEMRS = re.compile(r"(?<![\d$.,])(?<!R\$ )(\d[\d.,]*\s*(?:milh[õo]es|milh[ãa]o|bilh[õo]es|bilh[ãa]o)) de reais", re.I)
H5 = r"(?:cinco|5|05)(?: \(cinco\)| \(5\))? anos|quinqu[êe]nio|acumulad\w+|(?:final|t[ée]rmino) d[eo] (?:5|cinco|quinto)"
H1 = r"primeiro ano|1[ºo°] ano|ano 1\b|1[ºo°]\. ano"
HX = r"(?:segundo|terceiro|quarto|quinto|[2-5][ºo°]) ano|ao ano\b|por ano\b|anua(?:l|is)\b|ano [2-5]\b|em 20\d\d\b"
def horizonte_io(f0, f1):
    """Rótulo temporal mais próximo do valor: depois dele (até o próximo R$), senão antes, senão o único da frase."""
    def ach(t): return sorted([(m.start(), k) for k, r in (("5a", H5), ("1a", H1), ("outro", HX)) for m in re.finditer(r, t, re.I)])
    d = ach(re.split(r"R\$", f1[:90])[0]); a = ach(re.split(r"R\$", f0[-150:])[-1])
    if d: return d[0][1]
    if a: return a[-1][1]
    t = {k for _, k in ach(f0 + f1)}; return t.pop() if len(t) == 1 else "outro"
def extrair(paginas):
    L = []
    def add(par, pg, res, sec, trecho, num=None, txt=None, un=None):
        L.append(dict(parametro=par, pagina=pg, no_resumo=res, secao=sec, valor_num=num, valor_texto=txt, unidade=un, trecho=trecho.strip()[:420]))
    segs = segmentar(paginas)
    for k, (pg, res, sec, t) in enumerate(segs):
        if sec in ("referencias",): continue
        # frase que atravessa a página: anexa o início da próxima se a seção continuar
        if k + 1 < len(segs) and segs[k+1][0] == pg + 1 and segs[k+1][2] == sec and not re.search(r"[.:]\s*$", t): t2 = t + " " + segs[k+1][3][:400]
        else: t2 = t
        t2 = SEMRS.sub(r"R$ \1", t2)
        for m in DIN.finditer(t2):
            if m.start() >= len(t): break
            v = valor(m)
            if v is None: continue
            a, d = t2[max(0, m.start()-220):m.start()], t2[m.end():m.end()+160]
            ini = max(a.rfind(". "), a.rfind("; ")); f0 = a[ini+1:] if ini >= 0 else a
            fim = re.search(r"\.\s+[A-ZÁÉÍÓÚÂÊÔÃÕ]|;", d); f1 = d[:fim.start()] if fim else d
            frase, ctx = f0 + m.group(0) + f1, (t2[max(0, m.start()-200):m.end()+200])
            if re.search(LIM, f0[-110:], re.I) and not re.search(RC, f0[-45:], re.I):
                if re.search(QALY + "|" + AVG + "|limiar", frase, re.I): add("limiar_citado", pg, res, sec, ctx, v, un="QALY" if re.search(QALY, frase, re.I) else "outro")
                continue
            rc = re.search(RC, f0, re.I); imed = re.match(rf"\s*(?:reais\s*)?(?:\([^)]{{0,40}}\)\s*)?(?:/|por|para cada)\s*(?:cada )?(?:1 )?(?:\w+\s)?{QALY}|\s*(?:/|por|para cada)\s*{AVG}", d, re.I)
            if (rc or imed) and sec != "rec_internacional" and v > 0:
                u = unidade_rc(d, frase); ult = [q for q in re.finditer(RC, f0, re.I)]
                dist = len(f0) - ult[-1].end() if ult else 999
                if not imed and (re.search(r"impacto|custo (?:total|m[ée]dio|anual)|economia|acumulad|pre[çc]o|popula[çc][ãa]o", f0[(ult[-1].end() if ult else 0):], re.I) or (dist > 90 and not u.startswith(("QALY", "AVG", "outro")))): pass
                else: add("rcei", pg, res, sec, ctx, v, un="QALY" if imed and re.search(QALY, imed.group(0), re.I) else u); continue
            gasto = re.search(r"(?:custo|gasto|desembolso|or[çc]amento) (?:total|no|atual|anual|de aquisi|m[ée]dio|por|de tratamento|direto|estimado)|desembolso|pre[çc]o|por paciente|por ampola|por frasco|por comprimido", f0[-90:] + "|" + f1[:35], re.I)
            chave = re.search(r"impacto|\bAIO\b|economia|incremento|custo incremental|acr[ée]scimo", frase, re.I)
            if (chave or sec == "impacto_orcamentario") and not gasto and (chave or re.search(H5 + "|" + H1, frase, re.I)):
                if re.search(r"economia|redu[çc][ãa]o|poupan[çc]a", f0[-60:], re.I) and v > 0: v = -v
                add("impacto_orcamentario", pg, res, sec, ctx, v, un=horizonte_io(f0, f1))
        for m in re.finditer(rf"{RC}[^.;]{{0,60}}?\(?\s*R\$\s*/\s*({QALY}|{AVG})[^.;\d]{{0,40}}(\d{{1,3}}(?:\.\d{{3}})+(?:,\d+)?)(?!\d)", t, re.I):  # tabela: 'RCEI (R$/AVAQ) 15.444'
            add("rcei", pg, res, sec, t[max(0,m.start()-120):m.end()+80], float(m.group(2).replace(".", "").replace(",", ".")), un="QALY" if re.match(QALY, m.group(1), re.I) else "AVG")
        for m in re.finditer(rf"{RC}[^.;]{{0,160}}?\b(dominante|domina(?:da|do)|dominada)|\b(dominante|dominad[ao])\b", t, re.I):
            if sec in ("avaliacao_economica", "resumo_executivo", "compendio", "rec_final", "rec_inicial") : add("dominancia", pg, res, sec, t[max(0,m.start()-150):m.end()+120], txt=(m.group(1) or m.group(2)).lower())
        for m in re.finditer(r"horizonte(?: temporal| de tempo| de an[áa]lise| anal[íi]tico)?[^.;]{0,90}?(?:\b(\d{1,3}(?:,\d)?|" + "|".join(EXT) + r")\s*(?:\(\w+\)\s*)?(anos?|meses|m[êe]s|semanas?|dias?)\b|(life\s?-?time|toda (?:a |uma )?vida|tempo de vida|(?:por |para )?(?:a )?vida (?:toda|inteira)|longo da vida|expectativa de vida))", t, re.I):
            x = t[max(0,m.start()-140):m.end()+100]
            if m.group(3): add("horizonte", pg, res, sec, x, txt="vida_toda", un="anos")
            else:
                n = EXT.get(m.group(1).lower()) or float(m.group(1).replace(",", ".")); u = m.group(2).lower()
                add("horizonte", pg, res, sec, x, n / (1 if u.startswith("ano") else 12 if u.startswith("m") else 52 if u.startswith("s") else 365), un="anos")
        for m in re.finditer(r"(?:taxas? (?:anual )?de desconto|desconto (?:anual|de custos|para custos)|foram descontad\w+|descontad\w+ (?:a|à|em)|descont\w+)([^.;]{0,110}?)(\d{1,2}(?:,\d+)?)\s*%", t, re.I):
            x = t[max(0,m.start()-90):m.end()+130]; n = float(m.group(2).replace(",", "."))
            if n <= 12 and re.search(r"taxa|ano|anual|a\.a", m.group(0) + t[m.end():m.end()+25], re.I) and not re.search(r"pre[çc]o|PMVG|CMED|ICMS|PMC|CAP\b", m.group(0) + t[max(0,m.start()-40):m.start()], re.I): add("taxa_desconto", pg, res, sec, x, n, un="%aa")
        for m in re.finditer(r"(?:n[ãa]o (?:foi|foram|houve|se) (?:aplicad\w+ |utilizad\w+ |considerad\w+ |adotad\w+ )?[^.;]{0,30}(?:taxa de )?desconto)", t, re.I): add("sem_desconto", pg, res, sec, t[max(0,m.start()-100):m.end()+120], txt="nao_aplicada")
        for nome, tab in (("modelo", MODELOS), ("tipo_analise", TIPOS)):
            if sec in ("avaliacao_economica", "resumo_executivo", "consulta_publica", "rec_final", "impacto_orcamentario") or nome == "modelo" and sec != "introducao":
                for n, r in tab.items():
                    m = re.search(r, t, re.I)
                    if m: add(nome, pg, res, sec, t[max(0,m.start()-120):m.end()+120], txt=n)
        for n, r in {"psa": r"sensibilidade probabil|probabilistic sensitivity|monte carlo", "dsa": r"sensibilidade (?:determin|univariad)|diagrama de tornado|gr[áa]fico de tornado"}.items():
            m = re.search(r, t, re.I)
            if m: add("sensibilidade", pg, res, sec, t[max(0,m.start()-120):m.end()+120], txt=n)
        for m in re.finditer(r"perspectiva[^.;]{0,60}?\b(SUS|Sistema [ÚU]nico|sociedade|Minist[ée]rio da Sa[úu]de|suplementar|hospital\w*)", t, re.I): add("perspectiva", pg, res, sec, t[max(0,m.start()-60):m.end()+60], txt="SUS" if re.match(r"sus|sistema", m.group(1), re.I) else m.group(1).lower())
        for m in re.finditer(r"(?:certeza|qualidade|confian[çc]a)[^.;:]{0,90}?evid[êe]ncias?[^.;]{0,110}?\b(muito baixa|baixa|moderada|alta)\b", t, re.I): add("certeza_evidencia", pg, res, sec, t[max(0,m.start()-60):m.end()+100], txt=m.group(1).lower())
        if re.search(r"deliber|recomend", t, re.I) and sec in ("rec_inicial", "rec_final", "resumo_executivo"):
            for m in re.finditer(r"[^.]*?(?:deliberaram|deliberou|ratific\w+|emitiu|recomendou|recomendaram|decidiram|decidiu|recomendou-se|encaminh\w+ (?:o tema|a mat[ée]ria)|disponibilizad\w+ em consulta)[^.]*(?:\.[^.]*){0,2}", t, re.I):
                dr = direcao(m.group(0))
                if dr: add("deliberacao", pg, res, sec, m.group(0), txt=dr, un="unanimidade" if re.search(r"un[âa]nim", m.group(0), re.I) else "maioria" if re.search(r"maioria", m.group(0), re.I) else None)
        for m in re.finditer(r"(?:foram|recebid\w+|total de|houve)\D{0,60}?(\d{1,3}(?:\.\d{3})+|\d{1,5})\s+contribui[çc]", t, re.I): add("contribuicoes_cp", pg, res, sec, t[max(0,m.start()-60):m.end()+120], float(m.group(1).replace(".", "")))
    return L
