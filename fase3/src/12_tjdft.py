"""Acórdãos do TJDFT (API pública de jurisprudência) sobre fornecimento de medicamento pelo SUS. Guarda só campos necessários, com nomes mascarados; descarta segredo de justiça."""
from c3 import *; from privacidade import limpar
U = "https://jurisdf.tjdft.jus.br/api/v1/pesquisa"; P = BR / "tjdft"; P.mkdir(parents=True, exist_ok=True)
SEM = [(f"{y}-{a}", f"{y}-{b}") for y in range(2026, 2016, -1) for a, b in (("07-01", "12-31"), ("01-01", "06-30"))]
Q = ["fornecimento de medicamento natjus", "fornecimento de medicamento conitec", "medicamento não padronizado distrito federal sus", "medicamento não incorporado sus tema 1234", "fornecimento de medicamento sus secretaria de saúde"]
def pag(q, k, se=None):
    f = P / f"{hashlib.sha1((q + str(se or str())).encode()).hexdigest()[:8]}_{k:03d}.json.gz"
    if f.exists(): return json.loads(gzip.decompress(f.read_bytes()))
    for t in range(3):
        try:
            r = requests.post(U, json={"query": q, "termosAcessorios": [{"campo": "base", "valor": "acordaos"}] + ([{"campo": "dataJulgamento", "valor": f"entre {se[0]} e {se[1]}"}] if se else []), "pagina": k, "tamanho": 40}, headers=UA, timeout=90); time.sleep(1.2)
            if r.status_code == 200:
                j = r.json(); R = []
                for x in j["registros"]:
                    if str(x.get("segredoJustica")).lower() == "true": continue
                    c = next((re.sub(r"<[^>]+>", " ", str(v)) for a, v in x.items() if "teor" in a.lower() and len(str(v)) > 500), "")
                    R.append(dict(uuid=x["uuid"], acordao=x.get("identificador"), data=str(x.get("dataJulgamento"))[:10], publicacao=str(x.get("dataPublicacao"))[:10], orgao=x.get("descricaoOrgaoJulgador"), classe=x.get("codigoClasseCnj"), turma_recursal=x.get("turmaRecursal"), ementa=limpar(x.get("ementa") or ""), decisao=limpar(x.get("decisao") or ""), teor=limpar(re.sub(r"\s+", " ", c))[:40000]))
                o = dict(total=j["hits"], registros=R); f.write_bytes(gzip.compress(json.dumps(o, ensure_ascii=False).encode())); registrar("tjdft", f"{U}#{q}#pagina={k}", f); return o
            if r.status_code in (403, 429): print("limite", r.status_code); return None
        except requests.RequestException as e: print(type(e).__name__)
        time.sleep(8)
if __name__ == "__main__":
    ids = set(); q = "fornecimento de medicamento sus distrito federal"
    def um(se):
        o = pag(q, 0, se); n = (o or {}).get("total"); k = 0; u = set()
        while o and o["registros"] and k < 20: u |= {x["uuid"] for x in o["registros"]}; k += 1; o = pag(q, k, se)
        return se, n, k, len(u)
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(um, SEM): print(r, flush=True)
