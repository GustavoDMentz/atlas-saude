"""BPS 1997-2026 num esquema único -> data/bps_unificado.parquet. 1997-2019: planilhas gov.br; 2020-2026: CSV do dados abertos."""
from c2 import *; import pandas as pd, zipfile, warnings; warnings.filterwarnings("ignore")
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", sa(s)).strip()
MAPA = [("catmat", r"^codigo br"), ("descricao", r"^descricao( do)?( item| catmat)?$|^descricao do item"), ("unidade", r"unidade de fornecimento"), ("generico", r"^generico"), ("registro", r"anvisa"), ("data", r"^data( da)? compra|^compra$"), ("modalidade", r"^modalidade"), ("tipo_compra", r"^tipo( compra)?$"),
 ("cnpj_fabricante", r"^cnpj fabricante"), ("fabricante", r"fabricante"), ("cnpj_fornecedor", r"^cnpj fornecedor"), ("fornecedor", r"fornecedor"), ("cnpj_inst", r"^cnpj instituicao"), ("instituicao", r"^(nome( da)? )?instituicao( compradora)?$"), ("municipio", r"^municipio"), ("esfera", r"^esfera"), ("uf", r"^uf$"), ("qtd", r"^qtd itens|^quantidade"), ("preco", r"^preco unitario$|^unitario$|^pago$"), ("total", r"total"), ("insercao", r"insercao"), ("classe", r"^classe")]
COLS = "ano_arquivo catmat descricao unidade generico registro data modalidade tipo_compra cnpj_fabricante fabricante cnpj_fornecedor fornecedor cnpj_inst instituicao municipio esfera uf qtd preco total insercao classe capacidade id_bps recarga".split()
def antigo(y, arq=None):
    d = pd.read_excel(BR / "bps_govbr" / (arq or f"registro-de-compras-compilado-ano-base-{y}.bin"), header=None, dtype=str, engine="calamine", sheet_name=None); d = max(d.values(), key=len)
    h = next(i for i in range(12) if sum(bool(re.search(r"unitario|fornecimento|modalidade", norm(x))) for x in d.iloc[i]) >= 2); c = [norm(x) for x in d.iloc[h]]; b = d.iloc[h + 1:]; r = pd.DataFrame(index=b.index); us = set()
    num = {k for k, x in enumerate(c) if x == "fornecedor" and y >= 2018} | {k for k, x in enumerate(c) if x == "fabricante" and y >= 2018} | {k for k, x in enumerate(c) if x == "instituicao" and y >= 2018}
    if y >= 2018:  # nesses anos 'Fornecedor/Fabricante/Instituição' trazem CNPJ e 'Nome ...' traz o nome
        for k in num: c[k] = "cnpj " + c[k]
    for n, rx in MAPA:
        for k, x in enumerate(c):
            if k not in us and re.search(rx, x): r[n] = b.iloc[:, k]; us.add(k); break
    r["ano_arquivo"] = y; return r
def s3(y):
    z = zipfile.ZipFile(BR / "bps_s3" / f"{y}_csv.zip"); d = pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str)
    r = d.rename(columns=dict(co_catmat="catmat", ds_item="descricao", un_fornecimento="unidade", fg_generico="generico", registro_anvisa="registro", dt_compra="data", tp_compra="tipo_compra", no_fabricante="fabricante", no_fornecedor="fornecedor", cnpj_instituicao="cnpj_inst", no_instituicao="instituicao", no_municipio="municipio", ds_esfera="esfera", sg_uf="uf", qt_medicamento="qtd", vl_preco_unitario="preco", vl_preco_total="total", dt_insercao="insercao", co_classe="classe", vl_capacidade="capacidade", co_seq_bps="id_bps"))
    u = d.un_medida_capacidade if "un_medida_capacidade" in d else None
    if u is not None: r["unidade"] = u.fillna(r.unidade)  # traz a apresentação completa, ex. 'FRASCO 100,00 ML'
    r["recarga"] = d.ds_observacao.astype(str).str.contains("carga_"); r["ano_arquivo"] = y; return r
def numero(s):
    s = s.astype(str).str.strip().str.replace(r"[R$\s]", "", regex=True); br = s.str.contains(","); s = s.where(~br, s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)); return pd.to_numeric(s, errors="coerce")
def limpar(r):
    for c in ("qtd", "preco", "total", "capacidade"): r[c] = numero(r[c])
    t = r["data"].astype(str).str.strip(); iso = t.str.match(r"\d{4}-"); r["data"] = pd.to_datetime(t.where(iso, None).str[:10], errors="coerce").fillna(pd.to_datetime(t.where(~iso, None).str[:10], format="%d/%m/%Y", errors="coerce"))
    r["catmat"] = pd.to_numeric(r.catmat.astype(str).str.replace(r"\D", "", regex=True), errors="coerce").astype("Int64"); r["registro"] = r.registro.astype(str).str.replace(r"\D", "", regex=True).where(lambda s: s.str.len() >= 9)
    for c in ("cnpj_fabricante", "cnpj_fornecedor", "cnpj_inst"): r[c] = r[c].astype(str).str.replace(r"\.0$", "", regex=True).str.replace(r"\D", "", regex=True).str.zfill(14).where(lambda s: s != "0" * 14)
    r["tipo_compra"] = r.tipo_compra.astype(str).str.strip().str.upper().str[0].map({"A": "ADMINISTRATIVA", "J": "JUDICIAL"}); r["total_calc"] = r.qtd * r.preco
    for c in ("descricao", "unidade", "generico", "modalidade", "fabricante", "fornecedor", "instituicao", "municipio", "esfera", "uf", "insercao", "classe", "id_bps"): r[c] = r[c].astype("string").str.strip()
    return r
def judicial_recuperado(r, y):
    """A recarga de 29/08/2024 do dados abertos zerou tp_compra=JUDICIAL. Recupera a marca da planilha gov.br por chave exata."""
    v = limpar(antigo(y).reindex(columns=COLS)) if y <= 2022 else r.iloc[:0].copy()  # a planilha 2023-2024 não informa o tipo de compra
    K = lambda d: d.catmat.astype(str) + "|" + d.cnpj_inst.astype(str) + "|" + d.data.astype(str).str[:10] + "|" + d.qtd.round(2).astype(str) + "|" + d.preco.round(4).astype(str)
    g = pd.DataFrame(dict(k=K(v), j=v.tipo_compra.eq("JUDICIAL"))).groupby("k").j.agg(["min", "max"]); un = g[g["min"] == g["max"]]["max"]; k = K(r); m = k.map(un); r["tipo_origem"] = r.tipo_compra; r["marca_verificada"] = m.notna(); r["tipo_compra"] = r.tipo_compra.mask(m.eq(True), "JUDICIAL"); r.loc[r.recarga.eq(True) & m.isna(), "tipo_compra"] = None  # recarregada e não verificável -> desconhecida
    print("   ", y, "linhas gov.br", len(v), "judiciais lá", int(v.tipo_compra.eq("JUDICIAL").sum()), "| casadas no S3", round(m.notna().mean(), 3), "judiciais recuperadas", int((m.eq(True) & ~r.tipo_origem.eq("JUDICIAL")).sum())); return r
if __name__ == "__main__":
    P = []
    for y in range(1997, 2027):
        r = (s3 if y >= 2020 else antigo)(y).reindex(columns=COLS)
        r = limpar(r)
        if 2020 <= y <= 2024: r = judicial_recuperado(r, y)
        P.append(r[r.preco.notna() & r.descricao.notna()]); x = P[-1]; print(y, len(r), len(x), "catmat", round(x.catmat.notna().mean(), 2), "reg", round(x.registro.notna().mean(), 2), x.tipo_compra.value_counts(dropna=False).to_dict(), "data", round(x.data.notna().mean(), 2), "esf", x.esfera.str.upper().value_counts().head(4).to_dict(), flush=True)
    d = pd.concat(P, ignore_index=True); d.to_parquet(D2 / "bps_unificado.parquet", index=False); print(len(d))
