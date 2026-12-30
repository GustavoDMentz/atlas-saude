"""STJ, íntegras de decisões (dados abertos). Metadados de todos os dias: só linhas com assunto de medicamentos no SUS. Texto: 2 dias sorteados por mês, sem o cabeçalho de partes e advogados."""
from c3 import *; import random, zipfile, io
from privacidade import limpar
P = BR / "stj"; P.mkdir(parents=True, exist_ok=True); IX = P / "indice.json"; COD = {"12484", "11884", "10069"}; EXTRA = {"12492", "12493", "12494", "12495", "12496"}
if not IX.exists():
    r = requests.get("https://dadosabertos.web.stj.jus.br/api/3/action/package_show?id=integras-de-decisoes-terminativas-e-acordaos-do-diario-da-justica", headers=UA, timeout=90).json()["result"]["resources"]; D = {}
    for x in r:
        m = re.search(r"20\d{6}", x["name"].replace("-", ""))
        if m: D.setdefault(m.group(), {})["m" if "metadad" in x["name"].lower() else "z"] = x["url"]
    IX.write_text(json.dumps(D)); registrar("stj", "package_show integras", IX)
D = json.loads(IX.read_text()); dias = sorted(d for d in D if len(D[d]) == 2)
rnd = random.Random(20261223); por = {}
for d in dias: por.setdefault(d[:6], []).append(d)
SORT = {d for k in sorted(por) for d in rnd.sample(por[k], min(2, len(por[k])))}
def get(u, t=150):
    for k in range(4):
        try:
            r = requests.get(u, headers=UA, timeout=(15, t))
            if r.status_code == 200: return r.content
        except requests.RequestException: pass
        time.sleep(6 * (k + 1))
sid = lambda x: next(str(v) for k, v in x.items() if k.lower() in ("seqdocumento", "sequencialdocumento", "seq_documento"))
def dia(d):
    q = P / "meta" / f"{d}.json"; q.parent.mkdir(exist_ok=True)
    if not q.exists():
        b = get(D[d]["m"])
        if not b: return d, None
        L = json.loads(b); S = [x for x in L if COD & set(re.findall(r"\d+", str(x.get("assuntos"))))]
        q.write_text(json.dumps(dict(dia=d, url=D[d]["m"], sha256_original=hashlib.sha256(b).hexdigest(), total_dia=len(L), saude=S), ensure_ascii=False)); registrar("stj_meta", D[d]["m"], q)
    S = json.loads(q.read_text())["saude"]; z = P / "texto" / f"{d}.json"; z.parent.mkdir(exist_ok=True)
    if d in SORT and S and not z.exists():
        b = get(D[d]["z"], 300)
        if b:
            Z = zipfile.ZipFile(io.BytesIO(b)); N = {n.rsplit("/", 1)[-1].split(".")[0]: n for n in Z.namelist()}; T = {}
            for x in S:
                n = N.get(str(sid(x)))
                if n:
                    t = Z.read(n).decode("utf8", "replace"); t = re.sub(r"<br\s*/?>|</p>", "\n", t); t = re.sub(r"<[^>]+>", " ", t); m = re.search(r"\b(DECIS[ÃA]O|EMENTA)\b", t); t = t[m.start():] if m else t[400:]
                    T[str(sid(x))] = limpar(re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF]", t))
            z.write_text(json.dumps(dict(url=D[d]["z"], sha256_original=hashlib.sha256(b).hexdigest(), textos=T), ensure_ascii=False)); registrar("stj_texto", D[d]["z"], z)
    return d, len(S)
if __name__ == "__main__":
    dias = sorted(SORT); rnd.shuffle(dias); print(len(dias), "dias;", len(SORT), "sorteados", flush=True); n = 0
    with ThreadPoolExecutor(3) as ex:
        for i, (d, k) in enumerate(ex.map(dia, dias), 1):
            n += k or 0
            if i % 10 == 0: print(i, d, n, flush=True)
