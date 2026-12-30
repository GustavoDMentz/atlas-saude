"""Normaliza as planilhas oficiais e liga cada linha ao PDF do relatório final (número + conferência do nome da tecnologia).
Saídas: data/recomendacoes.csv, data/demandas.csv, data/relatorios.csv, data/ligacao.csv"""
import glob, gzip, re, unicodedata
import pandas as pd
from comum import *
sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()
lim = lambda s: re.sub(r"\s+", " ", str(s)).strip()
pl = lambda s: glob.glob(str(BRUTO / "planilha_oficial" / f"*{s}*"))[0]
# --- recomendações
r = pd.read_excel(pl("recomendacoesdaconitec_20261217")); r.columns = ["ano","tecnologia","rel_tecnico","rel_sociedade","rec_conitec","decisao_ms","portaria","data_publicacao","tipo","indicacao"]
for c in ("tecnologia","rec_conitec","decisao_ms","portaria","tipo","indicacao"): r[c] = r[c].map(lim)
r.insert(0, "linha_planilha", r.index + 2)
r["num_relatorio"] = pd.to_numeric(r.rel_tecnico.astype(str).str.replace(".", "", regex=False).str.extract(r"(\d+)")[0])
def acao(s):
    s = sa(s); neg = s.startswith("nao ") ; s2 = s[4:] if neg else s
    a = "incorporar" if s2.startswith("incorpor") else "ampliar" if s2.startswith("ampliar") else "excluir" if s2.startswith("exclu") else "aprovar" if s2.startswith(("aprov","atualiz")) else "outro"
    return a, (not neg)
r["acao"], r["rec_positiva"] = zip(*r.rec_conitec.map(acao)); r["decisao_positiva"] = r.decisao_ms.map(lambda s: acao(s)[1])
r["ms_divergiu"] = r.rec_conitec.map(acao) != r.decisao_ms.map(acao)
r["data_publicacao"] = pd.to_datetime(r.data_publicacao)
r["ano_divergente"] = r.data_publicacao.dt.year != r.ano
# universo analítico: acesso a tecnologia (incorporar/ampliar), sem PCDT
r["universo_acesso"] = r.acao.isin(["incorporar","ampliar"]) & (r.tipo != "Protocolos e Diretrizes")
r.to_csv(DADOS / "recomendacoes.csv", index=False)
# --- demandas
d = pd.read_excel(pl("painel_demandas_conitec_202611217")); d.columns = ["origem","data_protocolo","tipo","tema","demandante","tecnologia","status","indicacao","motivo","data_decisao"]
for c in ("origem","tipo","tema","demandante","tecnologia","status","indicacao","motivo"): d[c] = d[c].where(d[c].isna(), d[c].map(lim))
d.insert(0, "linha_planilha", d.index + 2)
AREAS = [("Infectologia","infecto|parasit"),("Oncologia","onco"),("Cardiovascular","cardio|vascular|angio"),("Hematologia","hemato"),("Neurologia","neuro"),("Genética","genet"),("Pneumologia","pneumo"),("Endocrinologia","endocr"),("Imunologia/Alergia","imuno|alerg"),("Reumatologia","reumat"),("Nefrologia/Urologia","nefro|uro"),("Dermatologia","dermat"),("Oftalmologia","oftalm"),("Gastro/Hepatologia","gastro|hepat"),("Ortopedia","ortop"),("Ginecologia/Obstetrícia","gineco|obstet|mulher"),("Psiquiatria","psiq")]
d["area"] = d.tema.map(lambda t: next((a for a, x in AREAS if re.search(x, sa(t))), "Outras") if isinstance(t, str) else None)
PESSOAS = {l.strip() for l in (RAIZ / "src" / "pessoas_fisicas.txt").read_text().splitlines()}  # não divulgadas no relatório
def tipo_dem(x):
    s = sa(x)
    if re.search(r"/ms\b|ministerio da saude|anvisa|ans\b|ebserh|fiocruz|instituto nacional|inca\b", s): return "governo_federal"
    if re.search(r"secretaria (de estado|estadual|municipal|da saude|de saude do)|ses/|sms|conass|conasems|distrito federal", s): return "governo_subnacional"
    if re.search(r"associacao|sociedade bras|federacao|instituto|fundacao|conselho|liga|universidade|hospital|academia|colegio|defensoria|ministerio publico|tribunal|sociedade de", s): return "sociedade_academia_justica"
    if re.search(r"vara federal|justica|advocacia", s): return "sociedade_academia_justica"
    if s in PESSOAS: return "pessoa_fisica"
    return "empresa"
d["tipo_demandante"] = d.demandante.map(tipo_dem)
d["data_protocolo"] = pd.to_datetime(d.data_protocolo, errors="coerce"); d["data_decisao"] = pd.to_datetime(d.data_decisao, errors="coerce")
d["dias_ate_decisao"] = (d.data_decisao - d.data_protocolo).dt.days
d.loc[d.tipo_demandante == "pessoa_fisica", "demandante"] = "(pessoa física)"
d.to_csv(DADOS / "demandas.csv", index=False)
# --- relatórios (PDF): número pela capa
i = pd.read_csv(DADOS / "indice_textos.csv"); i = i[(i.classe == "relatorio_final") & i.estado.isin(["ok"])].copy()
def numero(t, url, ini):
    c = re.sub(r"\s+", " ", t); cands = []
    for k, x in (("capa", r"(?i)relat[óo]rio de recomenda[çc][ãa]o\D{0,60}?n\s?[º°o.]*\s*(\d[\d.]{0,4}\d)"), ("capa", r"(?i)\bn\s?[º°]\s*(\d\.?\d{0,3})\b"), ("rodape", r"(?i)Tecnologias no SUS\s*[–-]\s*CONITEC\s*[–-]*\s*(\d{2,4})")):
        m = re.search(x, ini if k == "capa" else c)
        if m:
            n = int(m.group(1).replace(".", ""))
            if k == "rodape" and n > 1000: n = int(str(n)[1:])
            cands.append((n, k))
    m = re.search(r"(?:no|ndeg|n-o|recomendacao|relatorio(?:-final)?|_)[-_]?(\d-\d{3}|\d{2,4})(?=[-_.]|$)", url.split("/")[-1])
    if m: cands.append((int(m.group(1).replace("-", "")), "url"))
    cands = [(n, k) for n, k in cands if 1 <= n <= 1250 and n not in range(2011, 2028)]
    return cands[0] if cands else (None, None)
rows = []
for x in i.itertuples():
    t = gzip.open(TEXTO / x.classe / f"{x.id}.txt.gz", "rt", encoding="utf8").read(); pg = t.split("\f")
    ini = re.sub(r"\s+", " ", " ".join(pg[:2]))[:2500]
    n, k = numero(t[:40000], x.url, ini)
    rows.append(dict(id=x.id, url=x.url, paginas=x.paginas, num_relatorio=n, fonte_num=k, capa=ini[:300], txtini=sa(" ".join(pg[:6])), pcdt=bool(re.search(r"protocolo clinico|diretrizes (brasil|terap|diagn|nacion)|protocolo de uso|protocolos? & diretrizes|protocolos e diretrizes", sa(ini)))))
R = pd.DataFrame(rows)
# --- ligação
PAR = set("para com dos das tratamento pacientes adultos uso sistema teste terapia associado associada cloridrato acetato sodico fumarato protocolo clinico diretrizes terapeuticas doenca procedimento".split())
def toks(s): return [w for w in re.findall(r"[a-z0-9]{4,}", sa(s)) if w not in PAR]
from collections import Counter
df = Counter(w for t in R.txtini for w in set(re.findall(r"[a-z0-9]{4,}", t)))
por = R.dropna(subset=["num_relatorio"]).groupby("num_relatorio"); L = []
def escore(tk, txt): return sum(w[:7] in txt for w in tk) / len(tk) if tk else 0
for a in r.itertuples():
    tk = toks(a.tecnologia); alvo = tk if a.tipo != "Protocolos e Diretrizes" else toks(a.indicacao)
    alvo = alvo or toks(a.indicacao); m = None
    if a.num_relatorio in por.groups:
        g = por.get_group(a.num_relatorio); s = [(escore(alvo, y.txtini), y.id) for y in g.itertuples()]; e, idd = max(s)
        if e >= .3: m = (idd, "numero+nome", e)
    if not m and a.tipo != "Protocolos e Diretrizes" and alvo:
        ti = toks(a.indicacao); s = []
        for y in R[R.pcdt == False].itertuples():
            cap = sa(y.capa) + " " + y.url.lower(); e = escore(alvo, cap)
            if e >= .6 and (pd.isna(y.num_relatorio) or abs(y.num_relatorio - (a.num_relatorio or 0)) == 0): s.append((e + .5 * escore(ti, y.txtini), y.id))
        if s:
            s.sort(reverse=True)
            if s[0][0] >= .8 and (len(s) == 1 or s[0][0] - s[1][0] > .1): m = (s[0][1], "nome", s[0][0])
    L.append(dict(linha_planilha=a.linha_planilha, id=m[0] if m else None, metodo=m[1] if m else None, escore=round(m[2], 2) if m else None))
L = pd.DataFrame(L); L.to_csv(DADOS / "ligacao.csv", index=False)
R.drop(columns="txtini").to_csv(DADOS / "relatorios.csv", index=False)
print("rel. com número:", R.num_relatorio.notna().sum(), "/", len(R)); x = r.merge(L, on="linha_planilha")
print("ligação universo acesso:", x[x.universo_acesso].id.notna().mean().round(3), "| geral", x.id.notna().mean().round(3)); print(L.metodo.value_counts().to_string())
print(x[x.universo_acesso].groupby("ano").id.agg(lambda s: f"{s.notna().sum()}/{len(s)}").to_dict())
print(d.area.value_counts().to_dict(), d.tipo_demandante.value_counts().to_dict()); print(d[d.tipo_demandante=="empresa_ou_outro"].demandante.value_counts().index.tolist())
