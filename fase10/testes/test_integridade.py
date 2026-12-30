"""Verificações automáticas da Fase X. Rodar: .venv/bin/python -m pytest -q fase10/testes"""
import sys, pathlib, pytest; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"src"))
from c10 import *; from farmaco import *
@pytest.fixture(scope="module")
def c(): return con(F10/"atlas.duckdb", ro=True)
um = lambda c, q: c.execute(q).fetchone()[0]
@pytest.mark.parametrize("t,k", [("dim_ativo","id_ativo"),("dim_ativo","chave"),("dim_formulacao","id_formulacao"),("dim_apresentacao","ggrem"),("dim_produto","registro9"),("ponte_catmat","catmat")])
def test_chave_unica(c, t, k): assert um(c, f"select count(*)-count(distinct {k}) from mestre.{t}") == 0
def test_identificador_unico(c): assert um(c, "select count(*) from (select tipo,valor from mestre.ponte_identificadores group by all having count(*)>1)") == 0
@pytest.mark.parametrize("t", ["mestre.dim_formulacao","mestre.dim_apresentacao","mestre.dim_produto","mestre.ponte_catmat","mestre.ponte_nomes","mestre.ponte_identificadores","saude.conitec_ativo","saude.decisao_ativo"])
def test_integridade_ativo(c, t): assert um(c, f"select count(*) from {t} x left join mestre.dim_ativo a using(id_ativo) where x.id_ativo is not null and a.id_ativo is null") == 0
def test_componentes(c): assert um(c, "select count(*) from mestre.ponte_ativo_componente p left join mestre.dim_ativo a on a.id_ativo=p.id_componente where a.id_ativo is null") == 0
def test_formulacao_de_catmat_confirmada(c): assert um(c, "select count(*) from mestre.ponte_catmat k left join mestre.dim_formulacao f using(id_formulacao) where k.status_formulacao='confirmada' and f.id_formulacao is null") == 0
def test_ambiguo_nao_vira_confirmado(c): assert um(c, "select count(*) from mestre.ponte_catmat where status_ativo='confirmado' and (ativo_pelo_registro is null or n_registro<3 or parcela_registro<.6)") == 0
@pytest.mark.parametrize("v,o", [("compras.aquisicoes","fase9a/data/compras_limpa.parquet"),("compras.licitacoes","fase9b/data/licitacoes_itens.parquet"),("compras.precos_cmed","fase2/data/cmed_precos.parquet"),("saude.processos","fase4b/data/processos.parquet"),("saude.decisoes","fase4/data/decisoes_analise.parquet")])
def test_cruzamento_nao_multiplica(c, v, o): assert um(c, f"select count(*) from {v}") == um(c, f"select count(*) from '{RA}/{o}'")
def test_valor_preservado(c): assert abs(um(c, "select sum(valor_real) from compras.aquisicoes")/um(c, f"select sum(valor_real) from '{RA}/fase9a/data/compras_limpa.parquet'")-1) < 1e-9
def test_datas(c): assert um(c, "select count(*) from compras.aquisicoes where year(data) not between 2009 and 2026") == 0
def test_sem_dado_pessoal(c):
    k = {x[0] for x in c.execute("select lower(column_name) from information_schema.columns").fetchall()}; assert not k & {"cpf","nome_parte","paciente","autor","numero_processo","numeroprocesso","cns"}
@pytest.mark.parametrize("a,b", [("VANCOMICINA CLORIDRATO","CLORIDRATO DE VANCOMICINA"),("ALFAEPOETINA","EPOETINA ALFA"),("LOSARTANA POTÁSSICA","losartano"),("CAPTOPRILA","CAPTOPRIL"),("FLUOROURACIL","FLUORURACILA"),("FILGRASTIM PEGUILADO","PEGFILGRASTIM"),("CANDESARTANA CILEXETILA","CANDESARTANA"),("ALFAGALSIDASE","AGALSIDASE ALFA"),("VITAMINA A","RETINOL"),("NOREPINEFRINA","noradrenalina")])
def test_equivalentes(a, b): assert ativos(a)[0] == ativos(b)[0]
@pytest.mark.parametrize("a,b", [("PREDNISONA","PREDNISOLONA"),("HIDRÓXIDO DE ALUMÍNIO","HIDRÓXIDO DE MAGNÉSIO"),("TRASTUZUMABE","TRASTUZUMABE DERUXTECANA"),("LOSARTANA","LOSARTANA;HIDROCLOROTIAZIDA"),("INSULINA GLARGINA","INSULINA HUMANA"),("CLORETO DE SÓDIO","CLORETO DE POTÁSSIO"),("DOBUTAMINA","DOPAMINA"),("SULFADIAZINA","SULFADIAZINA DE PRATA"),("LORATADINA","DESLORATADINA"),("SALICILATO DE METILA","BENZOATO DE BENZILA"),("ÁCIDO FÓLICO","ÁCIDO FOLÍNICO"),("OMEPRAZOL","ESOMEPRAZOL"),("CALCITRIOL","CALCIPOTRIOL"),("FILGRASTIM","PEGFILGRASTIM"),("TENOFOVIR DISOPROXILA","TENOFOVIR ALAFENAMIDA")])
def test_nao_equivalentes(a, b): assert ativos(a)[0] != ativos(b)[0]
@pytest.mark.parametrize("t,r", [("500 MG COM","500 mg"),("1 G PO","1000 mg"),("250 MG/5 ML SUSP","50 mg/ml"),("(80,0 + 12,5) MG COM","12.5 mg + 80 mg"),("2% CREME","20 mg/ml"),("5.000 UI/ML","5000 ui/ml"),("50 MCG","0.05 mg"),("80 MG + 10 MG/ML","10 mg/ml + 80 mg/ml"),("0,35 MG, BLISTER COM 35 UNIDADES","0.35 mg"),("2% + 1:200.000","0.005 mg/ml + 20 mg/ml"),("0,25% + 1/200.000UI","0.005 mg/ml + 2.5 mg/ml"),("0,6UI + 1%","0.6 ui/ml + 10 mg/ml"),("3.000 + 800 UI/ML","800 ui/ml + 3000 ui/ml"),("25 MCG/DOSE","0.025 mg")])
def test_concentracao(t, r): assert sconc(conc(t)) == r
@pytest.mark.parametrize("t,r", [("CREME VAGINAL, C/ APLICADOR","vaginal"),("AEROSSOL NASAL","nasal"),("COLUTÓRIO","tópica"),("PÓ LIÓFILO P/ INJETÁVEL","injetável pó"),("CAP GEL MOLE CT BL","sólida oral"),("SOLUÇÃO OFTÁLMICA","oftálmica"),("COM REV LIB PROL","sólida oral LP"),("PO INAL CT","inalatória"),("0,25 MG/ML SOL CAP CT FR","tópica"),("AEROSOL TÓPICO","tópica")])
def test_forma(t, r): assert forma(t) == r
@pytest.mark.parametrize("t,v", [("ANFOTERICINA B, CARACTERÍSTICAS ADICIONAIS: LIPOSOMAL","lipossomal"),("BENZILPENICILINA, APRESENTAÇÃO: BENZATINA","benzatina"),("INSULINA, ORIGEM: HUMANA, TIPO: NPH","nph"),("PROTAMINA CLORIDRATO",""),("OMEPRAZOL, COMPOSIÇÃO: OMEPRAZOL MAGNÉSICO","magnesico")])
def test_variante(t, v): assert variante(t, "") == v
@pytest.mark.parametrize("a,b,v,r", [("40 mg","100 mg/ml","0.4 ml","equivalente"),("24 mg + 26 mg","50 mg",None,"equivalente"),("61.5 mg/ml","61.95 mg/ml",None,"igual"),("500 mg","1250 mg",None,None),("50 mg","500 mg",None,None)])
def test_concentracao_equivalente(a, b, v, r): assert conc_compat(a, b, v) == r
def test_com_nao_e_comprimido(): assert forma("LIDOCAÍNA, ASSOCIADA COM EPINEFRINA, DOSAGEM: 2%", True) is None
def test_equivalente_a(): assert conc2("CARBONATO DE CÁLCIO, 1250 MG (EQUIVALENTE A 500 MG DE CÁLCIO)") == ("1250 mg", "500 mg")
def test_confirmada_exige_registro(c): assert um(c, "select count(*) from mestre.ponte_catmat where status_formulacao='confirmada' and (n_registro_formulacao<2 or parcela_formulacao<.6)") == 0
def test_ativo_ambiguo_sem_formulacao(c): assert um(c, "select count(*) from mestre.ponte_catmat where status_ativo='ambíguo' and id_formulacao is not null") == 0
def test_mesma_formulacao_preco_coerente(c):
    n, t = c.execute("""with x as (select id_formulacao f, un_norm, catmat, median(preco_real) p from compras.aquisicoes where status_formulacao in ('confirmada','provável') and alerta is null and not extremo and ano>=2018 group by all having count(*)>=8) select sum((greatest(a.p,b.p)/least(a.p,b.p)>5)::int), count(*) from x a join x b on a.f=b.f and a.un_norm=b.un_norm and a.catmat<b.catmat""").fetchone(); assert n/t < .02, (n, t)
def test_repetidas_um_para_um(c): assert um(c, "select count(*)-count(distinct linha_bps)+count(*)-count(distinct linha_compras) from compras.repetidas") == 0
def test_repetida_so_no_compras(c): assert um(c, "select count(*) from compras.aquisicoes where repetida and fonte<>'COMPRAS'") == 0
def test_unicas_fecham(c): assert um(c, "select count(*) from compras.aquisicoes_unicas") + um(c, "select count(*) from compras.repetidas where status='repetida'") == um(c, "select count(*) from compras.aquisicoes")
def test_repetida_tem_mesmo_valor(c): assert um(c, "select count(*) from compras.repetidas r join compras.aquisicoes a on a.linha=r.linha_compras join compras.aquisicoes b on b.linha=r.linha_bps where r.status='repetida' and (a.qtd<>b.qtd or abs(a.preco/b.preco-1)>.0051 or a.uf<>b.uf or a.id_ativo<>b.id_ativo)") == 0
