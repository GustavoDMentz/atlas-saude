from nj import *
import json, time
S = "https://pncp.gov.br/api/search/"; V = {}
for q in ("natjus","nat-jus","núcleo de apoio técnico do judiciário notas técnicas saúde","notas técnicas judicialização da saúde tribunal de justiça"):
    for tp in ("edital","contrato","ata"):
        for pg in (1, 2, 3):
            try: r = requests.get(S, params=dict(q=q, tipos_documento=tp, ordenacao="-data", pagina=pg, tam_pagina=50, status="todos"), headers=UA, timeout=40)
            except requests.RequestException as e: print(type(e).__name__); break
            if r.status_code != 200: print(q, tp, r.status_code, r.text[:80]); break
            it = r.json().get("items", []); 
            for i in it: V[i.get("item_url") or i.get("id")] = i
            if len(it) < 50: break
            time.sleep(.5)
(PJ/"data/pncp_busca.json").write_text(json.dumps(list(V.values()), ensure_ascii=False)); rx = re.compile(r"nat.?jus|n[uú]cleo de apoio t[eé]cnico|notas? t[eé]cnicas?", re.I)
L = [i for i in V.values() if rx.search((i.get("description") or "")+" "+(i.get("title") or ""))]; print(len(V), len(L))
for i in sorted(L, key=lambda x: (x.get("uf") or "", x.get("data_publicacao_pncp") or "")): print(i.get("uf"), (i.get("data_publicacao_pncp") or "")[:10], (i.get("orgao_nome") or "")[:42], "|", i.get("document_type"), "|", i.get("item_url"), "|", i.get("valor_global"), "|", re.sub(r"\s+", " ", i.get("description") or "")[:230])
