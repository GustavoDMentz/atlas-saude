"""Vínculo tecnologia CONITEC -> princípio ativo (PDM do CATMAT). Regra: todos os termos do PDM aparecem no nome da tecnologia (ou na indicação quando o nome é genérico).
Saída: data/vinculo_conitec_pdm.csv (uma linha por recomendação x PDM)."""
from c2 import *; import pandas as pd
c = pd.read_csv(D2 / "catmat_6505.csv.gz", dtype=str); r = pd.read_csv(F1 / "data/recomendacoes.csv")
SAIS = set("""cloridrato dicloridrato sulfato acetato sodico sodica potassico calcico maleato fumarato succinato tartarato besilato mesilato tosilato fosfato citrato bromidrato bromido brometo hemitartarato hidrato monoidratado
 dipropionato valerato pamoato lactato gluconato nitrato alfa beta gama humana humano recombinante conjugada associado associada com composto complexo sal base injetavel oral de da do e em para ao a o dimeglumina etexilato medoxomila proxetila disoproxil trometamol olamina dissodico magnesico""".split())
def termos(s): return [w for w in re.findall(r"[a-z0-9]+", sa(s)) if w not in SAIS and (len(w) > 3 or w in {"ivig"})]
SIN = {"interferona": "interferon", "imunoglobulina": "imunoglobulin", "tenofovir": "tenofovir"}
pd_ = c.groupby("codigoPdm").agg(nome=("nomePdm", "first"), n=("codigoItem", "size")).reset_index(); pd_["t"] = pd_.nome.map(termos); pd_ = pd_[pd_.t.str.len() > 0]
GEN = {"vacina", "medicamento", "manipulado", "manipulada", "outros", "associacao", "soro", "agua", "extrato", "solucao", "vitamina", "acido", "insulina", "fator", "toxina", "hormonio", "imunoglobulina", "kit", "oleo", "oxido", "cloreto", "proteina", "anticorpo", "terapia", "nutricao"}
m = r[(r.tipo == "Medicamento")]; L = []
raiz = lambda w: w[:-1] if len(w) > 6 and w[-1] in "aeo" else w
for a in m.itertuples():
    tx = " " + " ".join(re.findall(r"[a-z0-9]+", sa(a.tecnologia))) + " "; ind = " " + sa(a.indicacao) + " "
    for p in pd_.itertuples():
        k = [raiz(w) for w in p.t]
        if set(p.t) <= GEN: continue
        if all(re.search(r"\b" + re.escape(w), tx) for w in k): L.append((a.linha_planilha, a.ano, a.tecnologia, a.indicacao, a.decisao_ms, p.codigoPdm, p.nome, p.n, len(k)))
v = pd.DataFrame(L, columns="linha_planilha ano tecnologia indicacao decisao_ms codigoPdm nomePdm n_itens n_termos".split())
v = v.sort_values(["linha_planilha", "n_termos"], ascending=[True, False]); v.to_csv(D2 / "vinculo_conitec_pdm.csv", index=False)
print("recomendações de medicamentos", len(m), "vinculadas", v.linha_planilha.nunique(), "PDMs", v.codigoPdm.nunique()); print("sem vínculo:", m[~m.linha_planilha.isin(v.linha_planilha)].tecnologia.str[:45].value_counts().head(70).to_dict())
print(v[["tecnologia", "nomePdm"]].drop_duplicates().sample(35, random_state=1).to_string())
# sinônimos/ordem de nome conferidos à mão no catálogo
MANUAL = [("alfaelosulfase", 8502), ("alfacerliponase", 19627), ("insulina", 8428), ("isavuconazol", 19895), ("eritropoietina", 6869), ("toxina botul", 12852), ("zirconio", 30098), ("imunoglobulina humana", 8325), ("alfainterferona", 8436)]
nm = pd_.set_index(pd_.codigoPdm.astype(int)).nome; ja = set(zip(v.linha_planilha, v.codigoPdm.astype(int))); ex = []
for a in m.itertuples():
    for k, p in MANUAL:
        if k in sa(a.tecnologia) and "anti-hepatite" not in sa(a.tecnologia) and (a.linha_planilha, p) not in ja: ex.append((a.linha_planilha, a.ano, a.tecnologia, a.indicacao, a.decisao_ms, str(p), nm[p], 0, 1))
v = pd.concat([v, pd.DataFrame(ex, columns=v.columns)], ignore_index=True); print("vínculos manuais", len(ex), "| vinculadas", v.linha_planilha.nunique())
# alvo: o princípio ativo aparece antes de qualquer marcador de terapia de fundo; EXCL = homônimos sem relação com o medicamento
EXCL = {"ESTERASE", "CITRATO DE SÓDIO", "ACETATO DE ALUMÍNIO"}  # os dois últimos: erros achados na amostra de validação
def alvo(x):
    if x.n_itens == 0: return True
    t = sa(x.tecnologia); c = re.search(r"\b(associad\w*|combinad\w*|em combinacao|em associacao|em uso|apos)\b", t); k = min((m.start() for w in termos(x.nomePdm) for m in [re.search(re.escape(raiz(w)), t)] if m), default=0)
    return not (c and k > c.start())
v = v[~v.nomePdm.isin(EXCL)]; v["alvo"] = v.apply(alvo, axis=1); v.to_csv(D2 / "vinculo_conitec_pdm.csv", index=False); print("alvo:", v.alvo.mean().round(2), "PDMs alvo", v[v.alvo].codigoPdm.nunique(), "recs", v[v.alvo].linha_planilha.nunique())
