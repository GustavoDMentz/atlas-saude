"""Links, imagens e principais números do README contra as tabelas do repositório."""
import json, re, pathlib, unicodedata, pandas as pd
R = pathlib.Path(__file__).resolve().parents[2]; T = (R/"README.md").read_text(encoding="utf8"); csv = lambda p, **k: pd.read_csv(R/p, **k)
def test_links_e_imagens():
    L = re.findall(r"\]\(([^)#\s][^)\s]*)\)", T)+re.findall(r'(?:src|srcset)="([^"]+)"', T); assert len(L) >= 55; assert not [l for l in L if not l.startswith("http") and not (R/l).exists()]
def test_ancoras():
    a = lambda s: re.sub(r"[^\w\- ]", "", s.strip().lower()).replace(" ", "-"); H = {a(h) for h in re.findall(r"^#{1,4} (.+)$", re.sub(r"```.*?```", "", T, flags=re.S), re.M)}; assert not [x for x in re.findall(r"\]\(#([^)]+)\)", T) if x not in H]
def test_imagens_tem_texto_e_par_escuro():
    I = re.findall(r'<img src="leiame/(\w+)\.png" alt="([^"]{60,})">', T); assert len(I) == 18 == len(set(i for i, _ in I)); assert all((R/f"leiame/escuro/{i}.png").exists() for i, _ in I)
def test_judicial():
    d = csv("leiame/data/tribunais_antes_depois.csv").set_index("trib"); f = (d.depois-d.antes).round(); assert (f["tjrs"], f["tjce"], f["tjsp"], f["tjmg"], f["tjsc"]) == (-34, -27, -23, -22, -22) and len(d) == 23
    q = csv("leiame/data/liminares_trimestre.csv"); assert round(q.entre_decididas.iloc[0]) == 86 and round(q.entre_todas.iloc[-1]) == 30
    b = csv("fase8/data/base_uf.csv").set_index("uf"); assert [round(b.acoes_100k[u]) for u in ("RS","MS","SC","MG","SP","BA","AM")] == [196,124,94,65,27,12,2] and round(b.acoes.sum()/b["pop"].sum()*1e5) == 39
    s = (R/"revisao/data/13_robustez_queda.txt").read_text(); assert all(x in s for x in ("63.0","42.1","39.1","17.9"))
def test_precos():
    e = csv("leiame/data/evento_principal.csv"); e = e[e.amostra == "principal"].set_index("chave").efeito_pct; assert [round(e[k]) for k in ("1","3","5")] == [-24,-43,-48]
    assert [round(100*x) for x in csv("fase9a/data/desconto_x_fabricantes.csv").mediana] == [99,89,75,58,43,21]
    p = csv("leiame/data/pregoes_por_empresas.csv").falha; assert (round(100*p.iloc[0]), round(100*p.iloc[-1])) == (41, 18)
def test_gasto_e_conitec():
    c = csv("fase5/data/contratos_judiciais_farmaco.csv").total; assert round(100*c.head(10).sum()/c.sum()) == 77 and round(100*c.head(2).sum()/c.sum()) == 46
    a = json.loads((R/"fase7/data/res_atuarial.json").read_text())["aberto"]; assert [round(a[k]["acum"]["2050"][1]) for k in ("conservador","intermediário","estresse")] == [114,193,331]
    r = csv("leiame/data/recusados_concedidos.csv").set_index("nome"); assert tuple(r.loc["CANABIDIOL"]) == (204,112) and tuple(r.loc["ESILATO DE NINTEDANIBE"]) == (162,105)
    q = csv("leiame/data/qaly.csv"); q = q[q.rcei_real.between(1e3, 1e8)].groupby("decisao_positiva").rcei_real.agg(["size","median"]); assert (q["size"][True], round(q["median"][True]/1e3), q["size"][False], round(q["median"][False]/1e3)) == (95,111,138,351)
def test_natjus_e_doencas():
    s = csv("leiame/data/natjus_informacao.csv").iloc[:, 2:-1].sum(); assert sorted(s) == [5,6,9,10,11,16]
    d = csv("fase8/data/esperado_registrado.csv").set_index("doenca").razao; assert [round(100*d[k]) for k in ("Pompe","MPS I","AME 5q","Esclerose múltipla")] == [8,19,27,100]
def test_curiosidades():
    d = csv("leiame/data/pregoes_por_remedio.csv").set_index("nome"); f = d.desertos+d.fracassados; pc = (100*f/d.itens).round(); assert round(100*f.sum()/d.itens.sum()) == 26 and f["INSULINA HUMANA"] == 946
    assert [int(pc[k]) for k in ("CLORIDRATO DE TETRACAÍNA;CLORIDRATO DE FENILEFRINA","CLORIDRATO DE PETIDINA","BROMIDRATO DE FENOTEROL","RIFAMPICINA","CLORIDRATO DE PROXIMETACAÍNA","CLORANFENICOL","CLORIDRATO DE RANITIDINA","INSULINA HUMANA")] == [95,87,86,85,84,82,77,64]
    p = csv("leiame/data/preco_dez_anos.csv"); assert len(p) == 648 and int((p.variacao_real_pct <= 0).sum()) == 439 and round(100*((p.p_2025_26/p.p_2015_16).median()-1)) == -17
    r = p[(p.nome == "RIVAROXABANA")&(p.conc == "20 mg")].iloc[0]; assert (round(r.p_2015_16, 2), round(r.p_2025_26, 2), round(r.variacao_real_pct)) == (10.85, .29, -97)
def test_sem_nome_pessoal(): assert not re.search(r"gustavo|dullius|gumentz", T, re.I)
