"""Itens de contratações da Lei 14.133 (classe 6505, medicamentos) no Compras.gov.br: valor estimado, resultado, situação. Mensal, paginado, retomável, 2 conexões."""
from cb import *; import calendar
U = "https://dadosabertos.compras.gov.br/modulo-contratacoes/2_consultarItensContratacoes_PNCP_14133"
K = ["idCompra","idCompraItem","unidadeOrgaoCodigoUnidade","orgaoEntidadeCnpj","numeroItemPncp","descricaoResumida","codItemCatalogo","codigoPdm","nomePdm","unidadeMedida","orcamentoSigiloso","criterioJulgamentoNome","situacaoCompraItemNome","tipoBeneficioNome","quantidade","valorUnitarioEstimado","temResultado","codFornecedor","nomeFornecedor","quantidadeResultado","valorUnitarioResultado","dataInclusaoPncp","dataResultado"]
def pag(ini, fim, k):
    for t in range(5):
        try:
            r = requests.get(U, params=dict(pagina=k, tamanhoPagina=500, materialOuServico="M", codigoClasse=6505, dataInclusaoPncpInicial=ini, dataInclusaoPncpFinal=fim), headers=UA, timeout=(15, 120))
            if r.status_code == 200 and r.content[:1] == b"{": return r
            if r.status_code in (401, 403): return None
        except requests.RequestException: pass
        time.sleep(6*(t+1))
    return None
def mes(ym):
    y, m = ym; p = BR/"licitacoes"/f"{y}{m:02d}.jsonl.gz"; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return
    ini, fim = f"{y}-{m:02d}-01", f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"; out, k, n, tot = [], 1, 1, None
    while k <= n:
        r = pag(ini, fim, k)
        if r is None: print("FALHA", y, m, k, flush=True); return
        j = r.json(); out += j.get("resultado") or []; n = j.get("totalPaginas") or 1; tot = j.get("totalRegistros"); k += 1
    b = gzip.compress("\n".join(json.dumps({c: x.get(c) for c in K}, ensure_ascii=False) for x in out).encode()); p.write_bytes(b)
    with c9._t:
        novo = not MAN.exists()
        with open(MAN, "a", newline="") as f: w = csv.writer(f); novo and w.writerow(["fonte","url","arquivo","sha256","bytes","coletado_em"]); w.writerow(["licitacoes", f"{U}?codigoClasse=6505&dataInclusaoPncpInicial={ini}&dataInclusaoPncpFinal={fim} ({n} páginas)", str(p.relative_to(ACV)), hashlib.sha256(b).hexdigest(), len(b), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")])
    print(y, m, len(out), "de", tot, flush=True)
M = [(y, m) for y in range(2026, 2021, -1) for m in range(12, 0, -1)]
with ThreadPoolExecutor(2) as ex: list(ex.map(mes, M))
print("FIM", flush=True)
