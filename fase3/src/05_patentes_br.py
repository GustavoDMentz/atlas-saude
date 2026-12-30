"""Membros brasileiros (bloco docdbFamily) das famílias-semente. Situação e vencimento a partir dos despachos do INPI reproduzidos na página. Saída: data/patentes_br.csv e data/patentes_br_eventos.csv"""
from c3 import *; import pandas as pd, importlib, datetime as D
m = importlib.import_module("04_patentes")
def familia(h): return sorted({x for t in re.findall(r'<tr[^>]*itemprop="docdbFamily".*?</tr>', h, re.S) for x in re.findall(r"BR(?:PI)?\d{7,13}[A-Z]\d?", t)})
base = lambda x: re.sub(r"[A-Z]\d?$", "", x)
def mais(d, n):
    try: return d.replace(year=d.year + n)
    except ValueError: return d.replace(year=d.year + n, day=28)
dt_ = lambda s: D.datetime.strptime(s, "%d/%m/%Y").date()
def situacao(ev, dep):
    """-> (situação, vencimento, base do cálculo, confiança, data da concessão). Eventos em ordem cronológica; vale o último texto de prazo."""
    E = []; 
    for e in ev:
        k = re.match(r"(\d{4}-\d\d-\d\d)\s+([A-Z]\d+[A-Z]*)\s*(.*)", e)
        if k: E.append((k.group(1), k.group(2), k.group(3)))
    E.sort(key=lambda x: x[0]); conc = [e for e in E if re.match(r"B16[A]", e[1])]; pr = [(d, t) for d, c, t in E for t in [t] if re.search(r"PRAZO DE VALIDADE|VALIDADE:", t, re.I)]
    venc = base_ = conf = None
    if pr:
        d, t = pr[-1]; k = re.search(r"(\d{1,2})\s*\(.*?\)\s*ANOS?\s*(?:CONTADOS?)?\s*(?:A PARTIR)?\s*D[EAO]\s*(\d{2}/\d{2}/\d{4})", t, re.I)
        if k: venc = mais(dt_(k.group(2)), int(k.group(1))); base_ = f"INPI: {k.group(1)} anos de {k.group(2)}"; conf = "alta"
    if venc is None and dep: venc = mais(D.date.fromisoformat(dep), 20); base_ = "estimado: 20 anos do depósito"; conf = "média" if conc else "baixa"
    if conf == "alta" and dep and int(base_.split()[1]) == 10:  # mínimo de 10 anos da concessão, afastado para fármacos pela ADI 5529 (2021)
        conf = "média"; base_ += " (regra derrubada na ADI 5529; correção não localizada)"; venc = mais(D.date.fromisoformat(dep), 20)
    u = [e for e in E if re.match(r"B(16|21|09|11|08|12|24|25|15|06|07|03|17|18|19|20|22)", e[1])]; cod = [e[1] for e in E]; hoje = D.date(2026, 12, 23); neg = max([e[0] for e in E if e[1].startswith(("B09B", "B11", "B12"))], default=""); 
    if any(c.startswith("B21") for c in cod): s = "extinta"
    elif conc or any("B16" in c for c in cod): s = "vencida (prazo)" if venc and venc < hoje else "concedida em vigor (presumida)"
    elif any(c.startswith("B09B") for c in cod): s = "indeferida (recurso)" if any(c.startswith("B12") and d > max(x[0] for x in E if x[1].startswith("B09B")) for d, c, _ in E) else "indeferida"
    elif any(c.startswith("B11") for c in cod): s = "arquivada"
    elif E: s = "pendente" if not (venc and venc < hoje) else "sem concessão; 20 anos decorridos"
    else: s = "sem despachos na fonte"
    tx = " ".join(t for _, _, t in E).upper()
    if re.search(r"ANULADA A PUBLICACAO CODIGO 16\.1", tx) and not any(c.startswith("B16A") and d > max(x[0] for x in E if "16.1" in x[2] and "ANULADA" in x[2].upper()) for d, c, _ in E): s = "concessão anulada pelo INPI"
    global EXTRA; EXTRA = dict(nulidade_admin=any(c.startswith("B17") for _, c, _ in E), vencimento_antes_adi=None)
    dez = re.search(r"10\s*\(DEZ\)\s*ANOS\s*CONTADOS\s*A PARTIR DE\s*(\d{2}/\d{2}/\d{4})", tx)
    if dez and dep: EXTRA["vencimento_antes_adi"] = max(mais(dt_(dez.group(1)), 10), mais(D.date.fromisoformat(dep), 20))
    return s, venc, base_, conf, conc[0][0] if conc else None, "; ".join(f"{d} {c}" for d, c, _ in E[-4:]), any(re.search(r"ACAO|JUDIC|VARA|TRF", t.upper()) for _, _, t in E)
EXTRA = {}
if __name__ == "__main__":
    L, V = [], []
    for d, l in m.SEM.items():
        for s in l.split():
            h = m.pagina(s)
            if not h: continue
            G = {}; [G.setdefault(base(x), []).append(x) for x in familia(h)]
            for b, docs in G.items():
                esc = sorted(docs, key=lambda x: ("B8" in x, "B1" in x, "A2" in x))[-1]; hb = m.pagina(esc)
                if not hb: L.append(dict(medicamento=d, semente=s, br=b, documento=esc, situacao="página ausente")); continue
                x = m.ler(hb); st, ve, ba, co, gr, ul, ju = situacao(x["eventos"], x["deposito"]); L.append(dict(medicamento=d, semente=s, br=b, documento=esc, titulo=x["titulo"], titular=x["titular"], prioridade=x["prioridade"], deposito=x["deposito"], concessao=gr, situacao=st, vencimento=ve, base_vencimento=ba, confianca=co, ultimos_despachos=ul, acao_judicial=ju, **EXTRA)); V += [dict(br=b, evento=e[:400]) for e in x["eventos"]]
                print(d, esc, st, ve, co, ba, "|", str(x["titulo"])[:60], flush=True)
    pd.DataFrame(L).to_csv(D3 / "patentes_br.csv", index=False); pd.DataFrame(V).drop_duplicates().to_csv(D3 / "patentes_br_eventos.csv", index=False)
