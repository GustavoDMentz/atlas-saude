"""Confere na Receita Federal (via BrasilAPI) quem são os maiores fornecedores: razão social, atividade e sócios pessoa jurídica. Sócios pessoa física não são gravados."""
from c9 import *; import pandas as pd
d = pd.read_parquet(D9/"compras_limpa.parquet", columns=["raiz","cnpj_fornecedor","g_forn","nat_forn","valor_real","fornecedor"]); d["c"] = d.cnpj_fornecedor.astype(str).str.zfill(14); d = d[d.c.str.fullmatch(r"\d{14}")]
t = d.groupby("raiz").agg(v=("valor_real","sum"), g=("g_forn","first"), n=("fornecedor","first"), c=("c", lambda s: s.mode().iat[0])).nlargest(60, "v").reset_index(); O = []
def um(r):
    p = BR/"receita"/f"{r.raiz}.json"; p.parent.mkdir(exist_ok=True)
    if not p.exists():
        try: q = requests.get(f"https://brasilapi.com.br/api/cnpj/v1/{r.c}", headers=UA, timeout=20)
        except requests.RequestException: return None
        if q.status_code != 200: return None
        j = q.json(); p.write_text(json.dumps(dict(razao=j.get("razao_social"), cnae=j.get("cnae_fiscal_descricao"), uf=j.get("uf"), situacao=j.get("descricao_situacao_cadastral"), socios_pj=[s["nome_socio"] for s in (j.get("qsa") or []) if s.get("identificador_de_socio") in (1, 3)]), ensure_ascii=False)); time.sleep(.4)
    return dict(raiz=r.raiz, grupo_atribuido=r.g, valor_mi=r.v/1e6, **json.loads(p.read_text()))
with ThreadPoolExecutor(2) as x: O = [o for o in x.map(um, t.itertuples()) if o]
o = pd.DataFrame(O); o["socios_pj"] = o.socios_pj.map("; ".join); o.to_csv(D9/"fornecedores_receita.csv", index=False); print(len(o), "de", len(t)); pd.set_option("display.width", 230, "display.max_colwidth", 60); print(o.round(0).to_string())
