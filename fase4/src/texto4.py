"""Extração do texto bruto, em memória: medicamentos, tipo de recorrente e representação. Nada disso identifica pessoas."""
from c4 import *; import importlib
sys.path.insert(0, str(F3 / "src")); X = importlib.import_module("11_stj_extrair"); N, MARCA, raiz, B = dict(X.N), dict(X.MARCA), X.raiz, X.B
for k in ("tratam", "materi", "conjun", "azul", "drogas", "suplem", "antine", "fracao", "oleo", "compre", "capsul", "ampola", "frasco", "seringa", "pacien", "produt"): [N.pop(q) for q in list(N) if q.startswith(k)]
MARCA |= {"ozempic": "SEMAGLUTIDA", "wegovy": "SEMAGLUTIDA", "rybelsus": "SEMAGLUTIDA", "nucala": "MEPOLIZUMABE", "xolair": "OMALIZUMABE", "dupixent": "DUPILUMABE", "kalydeco": "IVACAFTOR", "orkambi": "LUMACAFTOR", "ofev": "NINTEDANIBE", "esbriet": "PIRFENIDONA", "xarelto": "RIVAROXABANA", "venvanse": "LISDEXANFETAMINA", "stelara": "USTEQUINUMABE", "ocrevus": "OCRELIZUMABE", "lynparza": "OLAPARIBE", "avastin": "BEVACIZUMABE", "lucentis": "RANIBIZUMABE", "eylia": "AFLIBERCEPTE", "tresiba": "INSULINA DEGLUDECA", "forxiga": "DAPAGLIFLOZINA", "prolia": "DENOSUMABE", "ultomiris": "RAVULIZUMABE"}
PEDIDOS = {"nusinersena": "NUSINERSENA", "onasemnogeno": "ONASEMNOGENO", "elexacaftor": "ELEXACAFTOR", "ivacaftor": "IVACAFTOR", "semaglutida": "SEMAGLUTIDA", "pembrolizumabe": "PEMBROLIZUMABE", "mepolizumabe": "MEPOLIZUMABE", "eculizumabe": "ECULIZUMABE", "canabidiol": "CANABIDIOL", "cannabidiol": "CANABIDIOL", "risdiplam": "RISDIPLAM", "pembrolizumab": "PEMBROLIZUMABE"}
def meds(t):
    W = set(re.findall(r"[a-z]{5,}", sa(t))); return sorted({str(PEDIDOS.get(w) or MARCA.get(w) or N[raiz(w)][1]).upper() for w in W if w in PEDIDOS or w in MARCA or raiz(w) in N})[:8]
EN = r"estado|municip|uniao|distrito federal|fazenda publica|ente (?:publico|estatal|federa|municipal)|poder publico|secretari|autarquia|fundo (?:estadual|municipal)|iamspe|ipasgo|reu\b|demandad|requerid|impetrad"
PA = r"autora?\b|parte autora|parte requerente|requerente|paciente|impetrante|demandante|ministerio publico|defensoria|menor|particular"
def tipo(s): s = s[:90]; e, p = re.search(EN, s), re.search(PA, s); return "ente" if e and (not p or e.start() < p.start()) else "paciente" if p else None
def recorrente(t):
    s = sa(t)[:9000]; s = re.sub(r"\s+", " ", s); r = []
    for m in re.finditer(r"(?:agravante|apelante|recorrente)(?:\(?s?\)?)\s*:\s*([^:]{3,90})", s[:3500]):
        q = m.group(1); r.append("ente" if re.match(r"(?:o |a )?(?:estado|municip|uniao|distrito|fazenda|secretari|fundo)", q.strip()) else "paciente")
    if not r:
        for m in re.finditer(r"(?:interpost[oa]s?|manejad[oa]s?|aviad[oa]s?) (?:pel[oa]s?|por) (.{3,90})|(?:irresignacao|insurgencia|inconformismo|recurso|apelo|apelacao|reclamo|agravo)(?: \w+){0,2} (?:d[oa]s?) (.{3,60})", s):
            q = tipo(m.group(1) or m.group(2)); q and r.append(q)
            if m.group(1) and q: r = [q]; break
    return None if not r else "ambos" if len(set(r)) > 1 else r[0]
def repres(t):
    s = sa(t); return "defensoria" if re.search(r"defensor(?:ia)? public|assistid[oa] pela defensoria", s) else "ministerio publico" if re.search(r"(?:autor|agravad[oa]|apelad[oa]|agravante|apelante|recorrente|recorrid[oa]|proposta|ajuizada|interpost[oa]|pel[oa])s?(?:\(s\))?\s*:?\s*(?:o |pelo )?ministerio publico", s) else None
