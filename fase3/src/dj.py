"""Cliente do DataJud (API pública do CNJ). A chave é pública, publicada pelo CNJ na wiki; é lida na hora e não é gravada. Só consultas agregadas (size=0)."""
from c3 import *
_k = None
def chave():
    global _k
    if _k is None:
        h = re.sub(r"<[^>]+>", "", requests.get("https://datajud-wiki.cnj.jus.br/api-publica/acesso/", headers=UA, timeout=40).text); _k = re.search(r"APIKey\s+([A-Za-z0-9+/_-]{30,}={0,2})", h).group(1)
    return _k
def agg(trib, corpo, tag, t=100):
    """Consulta agregada com cache em bruto/datajud/<tag>_<trib>.json"""
    p = BR / "datajud" / f"{tag}_{trib}.json"; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return json.loads(p.read_text())
    u = f"https://api-publica.datajud.cnj.jus.br/api_publica_{trib}/_search"; corpo = {"size": 0, "track_total_hits": True, **corpo}
    for k in range(3):
        try:
            r = requests.post(u, headers={**UA, "Authorization": "APIKey " + chave(), "Content-Type": "application/json"}, json=corpo, timeout=t)
            if r.status_code == 200:
                j = r.json(); j["_consulta"] = corpo; assert not j["hits"].get("hits"); p.write_text(json.dumps(j, ensure_ascii=False)); registrar("datajud", u + "#" + tag, p); return j
            if r.status_code in (400, 401, 403, 404): print(trib, r.status_code, r.text[:300]); return None
        except requests.RequestException as e: print(trib, type(e).__name__)
        time.sleep(6 * (k + 1))
