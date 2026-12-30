from nj import *
import json
V = {}
for q in ("fonajus","natjus","nat-jus","plano-estadual-execucao","plano de acao encaminhado pelo estado","cartilha fonajus","folder fonajus","demandas assistencia saude","ordens judiciais saude"):
    for pg in range(1, 5):
        try: r = requests.get("https://www.cnj.jus.br/wp-json/wp/v2/media", params=dict(search=q, per_page=100, page=pg, _fields="id,date,source_url,title,mime_type"), headers=UA, timeout=50)
        except requests.RequestException as e: print(q, type(e).__name__); break
        if r.status_code != 200: 
            if pg == 1: print(q, r.status_code, r.text[:90])
            break
        j = r.json(); V |= {i["source_url"]: i for i in j}
        if len(j) < 100: break
P = {u: i for u, i in V.items() if u.endswith(".pdf")}; (PJ/"data/cnj_midia.json").write_text(json.dumps(P, ensure_ascii=False)); print(len(V), len(P))
for u, i in sorted(P.items(), key=lambda x: x[1]["date"]): print(i["date"][:10], u.split("uploads/")[1])
