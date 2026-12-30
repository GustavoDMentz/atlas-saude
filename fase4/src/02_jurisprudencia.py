"""Jurisprudência de tribunais com consulta pública sem CAPTCHA, sem veto em robots.txt e sem bloqueio. Uma conexão por tribunal, com pausa.
Mesma busca em todos ('fornecimento medicamento SUS'), por trimestre 2019-2026, até CAP documentos por trimestre e instância. Nomes mascarados; nº do processo vira pseudônimo; segredo de justiça é descartado quando sinalizado."""
from c4 import *; import html, calendar, base64
sys.path.insert(0, str(F3 / "src")); from privacidade import limpar; from texto4 import meds, recorrente, repres
CAP = 60; P = BR / "jurisprudencia_v2"; Q = "fornecimento medicamento SUS"; NUM = re.compile(r"\d{7}-?\d\d\.?\d{4}\.?\d\.?\d\d\.?\d{4}|\d{20}")
def txt(t): return re.sub(r"\s+", " ", html.unescape(html.unescape(re.sub(r"<(?:script|style).*?</(?:script|style)>|<[^>]+>", " ", str(t), flags=re.S | re.I)))).strip()
br = lambda d: f"{d[8:]}/{d[5:7]}/{d[:4]}"; iso = lambda s: (lambda m: f"{m[3]}-{m[2]}-{m[1]}" if m else None)(re.search(r"(\d\d)/(\d\d)/(\d{4})", s or ""))
class Lim(Exception): pass
def ses(): s = requests.Session(); s.headers.update(UA); return s
def ok(r):
    if r.status_code in (202, 401, 403, 429): raise Lim(r.status_code)
    r.raise_for_status(); return r
def tjrs(s, a, b, k, i):
    p = {"aba": "jurisprudencia", "realizando_pesquisa": "1", "pagina_atual": k + 1, "q_palavra_chave": Q, "conteudo_busca": "ementa_completa", "filtroTribunal": -1, "filtroRelator": -1, "filtroOrgaoJulgador": -1, "filtroTipoProcesso": -1, "filtroClasseCnj": -1, "assuntoCnj": -1, "data_julgamento_de": br(a), "data_julgamento_ate": br(b), "facet": "on", "facet.sort": "index", "facet.limit": "index", "wt": "json", "ordem": "desc", "start": k * 10}
    j = json.loads(ok(s.post("https://www.tjrs.jus.br/buscas/jurisprudencia/ajax.php", data={"action": "consultas_solr_ajax", "metodo": "buscar_resultados", "parametros": requests.compat.urlencode(p)}, timeout=60)).text)["response"]
    return j["numFound"], [(d.get("numero_processo"), d.get("data_julgamento", "")[:10], d.get("nome_classe_cnj"), " ".join(d.get("ementa_completa") or []), "G2") for d in j["docs"]]
def tjes(s, a, b, k, i):
    j = ok(s.get("https://sistemas.tjes.jus.br/consulta-jurisprudencia/api/search", params={"core": {"G2": "pje2g", "G1": "pje1g"}[i], "q": Q, "page": k + 1, "per_page": 20, "dataIni": a, "dataFim": b}, timeout=60)).json()
    return j["total"], [(d.get("nr_processo"), (d.get("dt_juntada") or "")[:10], d.get("classe_judicial"), d.get("inteiro_teor") or d.get("acordao") or d.get("ementa"), i) for d in j["docs"]]
def tjpi(s, a, b, k, i):
    t = ok(s.get("https://jurisprudencia.tjpi.jus.br/jurisprudences/search", params={"q": "medicamento", "data_min": a, "data_max": b, "page": k + 1}, timeout=60)).text; L = []
    for c in t.split('<div class="callout')[1:]:
        n = NUM.search(c); L.append((n and n.group(), iso((re.search(r"Publica\S+\s*(\d\d/\d\d/\d{4})", txt(c[:4000])) or [None, ""])[1]), "mono" if "Terminativa" in c[:2500] else "acórdão", c[c.find('data-reveal-target="item"'):], "G2"))
    m = re.search(r"([\d.]+)\s+(?:resultado|registro|encontrad)", txt(t)); return int(m.group(1).replace(".", "")) if m else None, L
def tjba(s, a, b, k, i):
    q = "query f($d:DecisaoFilter!,$p:Int!,$n:Int!){filter(decisaoFilter:$d,pageNumber:$p,itemsPerPage:$n){decisoes{numeroProcesso instancia dataPublicacao dataJulgamento ementa conteudo classe{descricao}} itemCount}}"
    j = ok(s.post("https://jurisprudenciaws.tjba.jus.br/graphql", json={"query": q, "variables": {"p": k, "n": 20, "d": {"assunto": '"fornecimento de medicamento"', "orgaos": [], "relatores": [], "classes": [], "dataInicial": a + "T03:00:00.000Z", "dataFinal": b + "T03:00:00.000Z", "segundoGrau": True, "turmasRecursais": True, "tipoAcordaos": True, "tipoDecisoesMonocraticas": False, "ordenadoPor": "dataPublicacao"}}}, timeout=75)).json()["data"]["filter"]
    return j["itemCount"], [(d["numeroProcesso"], (d["dataJulgamento"] or d["dataPublicacao"] or "")[:10], (d.get("classe") or {}).get("descricao"), d.get("ementa") if len(d.get("ementa") or "") > 300 else d.get("conteudo"), "TR" if "TURMA" in str(d["instancia"]) else "G2") for d in j["decisoes"]]
def saj(base):
    def f(s, a, b, k, i):
        if k == 0:
            s.get(base + "consultaCompleta.do", timeout=60); t = ok(s.post(base + "resultadoCompleta.do", data={"conversationId": "", "dados.buscaInteiroTeor": "", "dados.pesquisarComSinonimos": "S", "dados.buscaEmenta": "medicamento", "dados.nuProcOrigem": "", "dados.nuRegistro": "", "classesTreeSelection.values": "", "assuntosTreeSelection.values": "", "secoesTreeSelection.values": "", "dados.dtJulgamentoInicio": br(a), "dados.dtJulgamentoFim": br(b), "dados.dtPublicacaoInicio": "", "dados.dtPublicacaoFim": "", "dados.origensSelecionadas": ["T", "R"], "tipoDecisaoSelecionados": "A", "dados.ordenarPor": "dtPublicacao"}, timeout=75)).text
        else: t = ok(s.get(base + "trocaDePagina.do", params={"tipoDeDecisao": "A", "pagina": k + 1}, timeout=75)).text
        L = []
        for c in t.split('class="fundocinza1"')[1:]:
            m = re.search(r'id="textAreaDados_\d+"[^>]*>(.*?)</div>', c, re.S); x = txt(c); n = NUM.search(x); d = re.search(r"Data do julgamento:?\s*(\d\d/\d\d/\d{4})", x); L.append((n and n.group(), iso(d.group(1)) if d else None, (re.search(r"Classe/Assunto:\s*([^/]{3,60})/", x) or [0, None])[1], m.group(1) if m else x, "G2"))
        m = re.search(r"Resultados \d+ a \d+ de (\d+)", txt(t)); return int(m.group(1)) if m else len(L), L
    return f
def tjpa(s, a, b, k, i):
    j = ok(s.post("https://jurisprudencia.tjpa.jus.br/bff/api/decisoes/buscar", json={"query": '"fornecimento de medicamento"', "queryType": "free", "queryScope": "ementa", "origem": ["tribunal de justiça do estado do pará"], "tipo": ["acórdão"], "dataJulgamentoInicio": a, "dataJulgamentoFim": b, "page": k, "size": 20, "sortBy": "relevancia", "sortOrder": "desc"}, timeout=75)).json()["data"]
    return j.get("totalElements"), [(d.get("numeroprocesso"), str(d.get("datajulgamento") or d.get("dataJulgamento") or d.get("datadocumento"))[:10], str(d.get("classe")), d.get("ementatextopuro") or d.get("textooriginal"), "G2") for d in j["content"]]
def tjsc(s, a, b, k, i):
    if k: return 0, []
    t = ok(s.post("https://busca.tjsc.jus.br/jurisprudencia/buscaajax.do?&categoria=acordaos&categoria=recurso", data={"q": Q, "only_ementa": "", "qualquer": "", "excluir": "", "prox1": "", "prox2": "", "proxc": "", "frase": "", "classe": "", "juizProlator": "", "origem": "", "relator": "", "radio_campo": "ementa", "faceta": "false", "busca": "avancada", "datainicial": br(a), "datafinal": br(b), "nuProcesso": "", "ps": "50", "sort": "dtJulgamento desc"}, timeout=75)).text
    M = dict(Jan=1, Feb=2, Mar=3, Apr=4, May=5, Jun=6, Jul=7, Aug=8, Sep=9, Oct=10, Nov=11, Dec=12); x = txt(t); m = re.search(r"([\d.]+) resultados? encontrad", x); L = []
    for c in re.split(r"Processo: (?=\S+ \(Acórdão d)", x)[1:]:
        d = re.search(r"Julgado em: \w+ (\w{3}) (\d\d) [\d:]+ \S+ (\d{4})", c); L.append((c.split()[0], f"{d[3]}-{M[d[1]]:02d}-{d[2]}" if d else None, (re.search(r"Classe: (\w[\w ]{3,30})", c) or [0, None])[1], c[c.find("Início do documento"):], "G2" if "Turma Recursal" not in c[:600] else "TR"))
    return int(m.group(1).replace(".", "")) if m else 0, L
def tjpr(s, a, b, k, i):
    u = "https://portal.tjpr.jus.br/jurisprudencia/publico/pesquisa.do?actionType=pesquisar"
    if k == 0: s.get(u, timeout=60)
    t = ok(s.post(u, data={"criterioPesquisa": Q, "dataJulgamentoInicio": br(a), "dataJulgamentoFim": br(b), "ambito": "-1", "idLocalPesquisa": "1", "iniciar": "Pesquisar", "pageSize": "20", "pageNumber": str(k + 1), "sortColumn": "processo_sDataJulgamento", "sortOrder": "DESC", "segredoJustica": "pesquisar sem"}, timeout=75)).text; m = re.search(r"([\d.]+) registro\(s\) encontrado", txt(t)); L = []
    for c in re.split(r"(?=<b>\s*Processo:)|(?=Processo:\s*</)", t)[1:]:
        x = txt(c); n = NUM.search(x[:300]); d = re.search(r"Data Julgamento:\s*(\d\d/\d\d/\d{4})", x)
        if n and d: L.append((n.group(), iso(d.group(1)), None, x[d.end():].split("Leia mais")[0] if "ementa" not in c.lower() else x[d.end():], "G2" if "Turma Recursal" not in x[:400] else "TR"))
    return int(m.group(1).replace(".", "")) if m else 0, L
F = dict(tjrs=tjrs, tjes=tjes, tjpi=tjpi, tjba=tjba, tjms=saj("https://esaj.tjms.jus.br/cjsg/"), tjac=saj("https://esaj.tjac.jus.br/cjsg/"), tjam=saj("https://consultasaj.tjam.jus.br/cjsg/"), tjpa=tjpa, tjsc=tjsc, tjpr=tjpr)
TRI = [(f"{y}-{m:02d}-01", f"{y}-{m+2:02d}-{calendar.monthrange(y, m+2)[1]}") for y in range(2026, 2018, -1) for m in (10, 7, 4, 1)]
PAPEL = r"(?:impetrante|impetrad[oa]|advogad[oa]|procurador(?:a)?|defensor(?:a)?(?: p[úu]blic[oa])?|relator(?:a)?|agravante|agravad[oa]|apelante|apelad[oa]|recorrente|recorrid[oa]|requerente|requerid[oa]|autor(?:a)?|r[ée]u|paciente|representante(?: legal)?|embargante|embargad[oa]|interessad[oa]|exequente|ju[íi]z(?:a)?|assistid[oa]|menor|parte)"
ENTE = r"ESTADO|MUNIC|UNI[ÃA]O|DISTRITO|MINIST|DEFENSORIA|FUNDO|SECRET|INSTITUTO|FAZENDA|FUNDA|PREFEIT|HOSPITAL"
P1 = re.compile(r"((?i:" + PAPEL + r")(?:\(?[ases/]*\)?)?(?:\(?[A-Z]*\)?)?\s*:\s*)((?:[A-ZÀ-Ý][A-Za-zÀ-ÿ'´.]*|d[aeo]s?|e)(?:\s+(?!(?i:" + PAPEL + r")\b)(?:[A-ZÀ-Ý][A-Za-zÀ-ÿ'´.]*|d[aeo]s?|e)){1,9})")
P2 = re.compile(r"(\b(?:por|em favor de|de|contra|pel[oa]|substituíd[oa]|menor|paciente|autora?|Sra?\.?|Dra?\.?|Des(?:embargadora?|\.)?)\s+)((?:[A-ZÀ-Ý]{2,}|[A-ZÀ-Ý][a-zà-ÿ]+)(?:\s+(?:[A-ZÀ-Ý]{2,}|[A-ZÀ-Ý][a-zà-ÿ]+|d[aeo]s?|D[AEO]S?|E)){2,7})")
COMUM = r"(?i)sa[úu]de|sistema|justi|direito|tribunal|medic|f[áa]rmac|constitui|repercuss|supremo|superior|tema|lei|rela[çc][ãa]o|rename|c[âa]mara|turma|vara|juizad|obriga|a[çc][ãa]o|agravo|apela|recurso|tutela|necess|fornec|tratament|p[úu]blic|nacional|c[óo]digo|processo|doen|s[íi]ndrome|transtorno|poder|comiss|ag[êe]ncia|vigil|protocolo|c[íi]vel|n[úu]cleo|conselho|federa|geral|especial|repetitiv"
P3 = re.compile(r"(\b(?i:genitor(?:a)?|m[ãa]e|pai|av[óo]|curador(?:a)?|tutor(?:a)?|filh[oa]|senhor(?:a)?)(?:,)?\s+)((?:[A-ZÀ-Ý]{2,}|[A-ZÀ-Ý][a-zà-ÿ]+)(?:\s+(?:[A-ZÀ-Ý]{2,}|[A-ZÀ-Ý][a-zà-ÿ]+|d[aeo]s?|D[AEO]S?)){1,7})")
P4 = re.compile(r"(?:[A-ZÀ-Ý][A-Za-zÀ-ÿ]+\s+(?:d[aeo]s? )?){2,6}(?=(?:Ju[íi]z|JU[ÍI]Z|Desembargador|DESEMBARGADOR|Relator|RELATOR)\b)")
def masc(t):
    t = P4.sub(lambda m: m.group(0) if re.search(COMUM + "|" + ENTE, m.group(0)) else "[NOME] ", P3.sub(lambda m: m.group(1) + "[NOME]", limpar(t))); t = P1.sub(lambda m: m.group(1) + (m.group(2) if re.match(ENTE, m.group(2)) else "[NOME]"), t)
    return P2.sub(lambda m: m.group(0) if re.search(ENTE, m.group(2)) or re.search(COMUM, m.group(2)) else m.group(1) + "[NOME]", t)
def corta(t): return t if len(t) <= 14000 else t[:7000] + " [...] " + t[-7000:]
def trib(tr, tri=TRI, grava=True):
    s = ses(); fal = 0
    for a, b in tri:
        for i in (("G2", "G1") if tr == "tjes" else ("G2",)):
            f = P / tr / f"{a}_{i}.json.gz"
            if f.exists() and grava: continue
            R, tot, k = [], None, 0
            try:
                while len(R) < CAP and k < 7:
                    n, L = F[tr](s, a, b, k, i); tot = n if k == 0 else tot; time.sleep(1.5)
                    R += [dict(pid=pid(x[0]) if x[0] else None, data=x[1], classe=x[2], inst=x[4], med=meds(txt(x[3])), rec=recorrente(txt(x[3])), rep=repres(txt(x[3])), texto=corta(masc(re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF]", NUM.sub("[PROC]", txt(x[3])))))) for x in L if x[3]]; k += 1
                    if not L or (tot is not None and len(R) >= tot): break
            except Lim as e: print(tr, "BARREIRA", e, "- paro este tribunal", flush=True); return
            except Exception as e:
                print(tr, a, type(e).__name__, str(e)[:90], flush=True); fal += 1; s = ses(); time.sleep(8)
                if fal > 6: return
                continue
            if not grava: print(f"\n## {tr} {i} total={tot} n={len(R)} datas={[r['data'] for r in R[:2]]} classe={[r['classe'] for r in R[:2]]} tam={[len(r['texto']) for r in R[:5]]} pid={sum(bool(r['pid']) for r in R)}\n{R[0]['texto'][:260] if R else ''}", flush=True); continue
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(gzip.compress(json.dumps(dict(trib=tr, ini=a, fim=b, total=tot, registros=R), ensure_ascii=False).encode())); registrar("jurisprudencia_" + tr, f"{tr}#{Q}#{a}_{b}_{i}", f)
    print(tr, "fim", flush=True)
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "teste":
        CAP = 21
        with ThreadPoolExecutor(10) as ex: list(ex.map(lambda t: trib(t, [("2025-04-01", "2025-06-30")], False), sys.argv[2:] or F))
    else:
        with ThreadPoolExecutor(len(F)) as ex: list(ex.map(trib, F))
