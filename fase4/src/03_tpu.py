"""Hierarquia oficial dos movimentos (Sistema de Gestão de Tabelas do CNJ, serviço SOAP público)."""
from c4 import *; import glob, collections
U = "https://www.cnj.jus.br/sgt/sgt_ws.php"
_S1 = requests.Session()
def soap(op, corpo):
    x = f'<?xml version="1.0"?><soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:sgt="{U}"><soapenv:Body><sgt:{op}>{corpo}</sgt:{op}></soapenv:Body></soapenv:Envelope>'
    for k in range(4):
        try:
            r = _S1.post(U, data=x.encode(), headers={**UA, "Content-Type": "text/xml; charset=utf-8", "SOAPAction": f"{U}#{op}"}, timeout=30); time.sleep(2)
            if "Rate limit" in r.text: time.sleep(45); continue
            return r.text
        except requests.RequestException: time.sleep(2 * k + 1)
    return ""
def um(c):
    n = soap("pesquisarItemPublicoWS", f"<tipoTabela>M</tipoTabela><tipoPesquisa>C</tipoPesquisa><valorPesquisa>{c}</valorPesquisa>")
    m = re.search(r"<nome[^>]*>([^<]*)", n); p = re.search(r"<cod_item_pai[^>]*>(\d+)", n); return c, m and m.group(1), [int(p.group(1))] if p else [], n[-900:]
if __name__ == "__main__":
    q = D4 / "tpu_movimentos.json"; T = json.loads(q.read_text()) if q.exists() else {}; C = collections.Counter()
    for f in glob.glob(str(BR / "processos*/*.gz")):
        o = json.loads(gzip.decompress(open(f, "rb").read()))
        for x in o["g1"] + o["g2"]: C.update({m[0] for m in x["mov"]})
    falta = [c for c, n in C.most_common() if n >= 8]; fila = list(falta)
    while fila:
        c = fila.pop(0)
        if (T.get(str(c)) or {}).get("nome"): v = T[str(c)]
        else: _, n, p, _ = um(c); v = T[str(c)] = dict(nome=n, pais=p); q.write_text(json.dumps(T, ensure_ascii=False, indent=0))
        fila += [x for x in v["pais"] if str(x) not in T and x not in fila]
    def cam(c, k=0): v = T.get(str(c)) or {}; return (cam(v["pais"][0], k + 1) if v.get("pais") and k < 8 else []) + [str(v.get("nome"))]
    for c in falta: print(c, C[c], " > ".join(cam(c)))
