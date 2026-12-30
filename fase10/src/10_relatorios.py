"""Relatórios da Fase X (md + html) com números lidos dos resultados."""
from c10 import *; import markdown, base64
R = json.load(open(D10/"exploracao.json")); f = pd.read_csv(D10/"funil_compras.csv").set_index("etapa"); V = pd.read_csv(D10/"vies_vinculo.csv"); k = pd.read_parquet(D10/"ponte_catmat.parquet"); u = k[k.n_compras > 0]; A = pd.read_parquet(D10/"dim_ativo.parquet"); m = pd.read_parquet(D10/"dim_apresentacao.parquet"); N = pd.read_parquet(D10/"ponte_nomes.parquet"); Q = pd.read_parquet(D10/"ponte_conitec.parquet"); I = pd.read_csv(D10/"inventario_bases.csv")
c = con(F10/"atlas.duckdb", ro=True); co = dict(c.execute("select coerencia_registro, count(*) from compras.aquisicoes group by 1").fetchall()); lic = c.execute("select count(*), count(distinct idCompraItem), avg((id_ativo is not null)::int) from compras.licitacoes").fetchone()
b = lambda x, n=0: f"{x:,.{n}f}".replace(",","X").replace(".",",").replace("X","."); pc = lambda x, n=1: b(100*x, n)+"%"; ic = lambda z, e=100: f"{b(e*z['b'],1)} (IC 95%: {b(e*z['lo'],1)} a {b(e*z['hi'],1)})"
conc = re.search(r"CONCORDÂNCIA.*?: (\d+) ([\d.]+) ponderada ([\d.]+)", (F10/"logs/03_catmat_ativo.txt").read_text()); st = u.groupby("status_ativo").agg(i=("catmat","size"), n=("n_compras","sum"), v=("valor","sum")); sf = u.groupby("status_formulacao").agg(i=("catmat","size"), n=("n_compras","sum"), v=("valor","sum")).sort_values("n", ascending=False); qm = Q[Q.tipo.eq("Medicamento")].groupby("linha_planilha").status.agg(lambda s: "confirmado" if "confirmado" in set(s) else "provável" if "provável" in set(s) else "ambíguo" if "ambíguo" in set(s) else "não identificado").value_counts()
rp = c.execute("select sum(repetida::int), sum(valor_real) filter(repetida), sum(coincide_com_ata::int), sum(valor_real) filter(coincide_com_ata) from compras.aquisicoes").fetchone(); MU = json.load(open(D10/"mudancas_v1_v2.json")); al = c.execute("select alerta, count(*) from compras.aquisicoes where alerta is not null group by 1 order by 2 desc").fetchall(); ambf = u[u.status_formulacao.eq("ambígua")]
def tab(d, h): return "| "+" | ".join(h)+" |\n|"+"---|"*len(h)+"\n"+"\n".join("| "+" | ".join(map(str, r))+" |" for r in d)
sm = lambda cr, va: V[(V.criterio == cr) & (V.variavel == va)].dif_padronizada.iloc[0]; reg = R["A_regressao"]; ab = R["A_abaixo_mercado"]; C = {x["sit"]: x for x in R["C"]}; rt = R["C_regressao_tribunal_ano"]
REL = {}
REL["01_executivo"] = f"""# Fase X: a infraestrutura de pesquisa do Atlas

*29 de dezembro de 2026. Integração das bases das Fases I a IX-B e do levantamento dos NatJus.*

O acervo agora responde a perguntas que cruzam bases. Uma **base mestra de medicamentos** liga duas áreas mantidas separadas: compras e licitações, e economia da saúde.

![Arquitetura dos dados](../figuras/arquitetura.png)

## O que a integração alcança

- **Compras:** {pc(f.pn['com ativo'])} dos {b(f.n['compras'])} registros têm princípio ativo identificado; em {pc(f.pn['ativo confirmado'])}, confirmado por duas evidências independentes. A formulação (ativo, concentração e forma) está confirmada do mesmo modo em {pc(f.pn['e formulação confirmada'])}.
- **Licitações:** {pc(lic[2])} dos registros têm princípio ativo.
- **CONITEC:** {b(qm.get('confirmado',0))} das {b(qm.sum())} recomendações de medicamentos têm vínculo que coincide com o da Fase II.
- **Produto exato:** só {pc(f.pn['e GGREM único'])} das compras chegam à apresentação comercial. É o limite de qualquer análise por marca ou fabricante.

## O que ela não alcança

**Processos judiciais não informam o medicamento.** Não é possível ligar um processo a uma compra. Só as 12 mil decisões com texto têm medicamento; o resto se integra por tribunal, estado e ano.

## Achado exploratório principal

**Referência de preço defasada anda junto com pregão sem vencedor.** Quando o valor de referência fica abaixo do preço pago no trimestre anterior, {pc(ab['falha_abaixo'],0)} dos itens fracassam; quando fica acima, {pc(ab['falha_acima'],0)}.

![Pregões sem vencedor por nível do valor de referência](../figuras/referencia_fracasso.png)

A associação persiste no mesmo comprador, medicamento e mês, e some quando a referência é embaralhada. **Ainda não é prova de causa.** Vale para comprimidos e cápsulas.

## O que falta

Revisão humana dos vínculos, a começar pelos {b(len(ambf))} itens com formulação ambígua.
"""
REL["02_metodo_qualidade"] = f"""# Método, qualidade dos vínculos e limitações

## 1. Como o medicamento é identificado

A base mestra tem quatro níveis, para que cada análise use o que precisa.

{tab([["Princípio ativo", b(len(A)), "Fração ativa; associação é diferente do componente isolado"],["Formulação", b(c.execute('select count(*) from mestre.dim_formulacao').fetchone()[0]), "Ativo, éster, concentração e forma"],["Apresentação", b(len(m)), "Código GGREM da CMED, com EAN e registro"],["Produto", b(c.execute('select count(*) from mestre.dim_produto').fetchone()[0]), "Registro na Anvisa (9 dígitos)"]], ["Nível","Registros","Definição"])}

O vínculo do catálogo de compras (CATMAT) usa duas evidências independentes: o **texto** do item e o **registro da Anvisa** digitado pelos compradores no Banco de Preços em Saúde. "Confirmado" exige que as duas concordem, tanto no ativo quanto na formulação.

## 2. Resultado dos vínculos nas compras

{tab([[s, b(r.i), b(r.n), pc(r.n/st.n.sum()), pc(r.v/st.v.sum())] for s, r in st.sort_values('n', ascending=False).iterrows()], ["Princípio ativo","Itens","Compras","% das compras","% do valor"])}

{tab([[s, b(r.i), b(r.n), pc(r.n/sf.n.sum()), pc(r.v/sf.v.sum())] for s, r in sf.iterrows()], ["Formulação","Itens","Compras","% das compras","% do valor"])}

![Perdas em cada etapa](../figuras/funil.png)

## 3. Como a base foi revisada

A primeira versão foi conferida em só 200 itens. A segunda passou por uma auditoria do conjunto inteiro:

{tab([
["Componentes", "Todos os itens comprados", "Procura na descrição ativos conhecidos fora do vínculo, e o inverso"],
["Concentração e forma", "374 mil compras com registro", "Compara o catálogo com o produto registrado"],
["Fusões", "316 chaves com mais de um nome; lidas as 144 de ativo único", "Produtos diferentes agrupados no mesmo ativo"],
["Separações", "333 pares de nomes parecidos; lidos os 229 mais comprados", "Grafias não unificadas"],
["CONITEC", "Todas as 804 recomendações de medicamentos", "Leitura das associações e dos casos não triviais"],
["Decisões e demais bases", "1.046 nomes", "Leitura de todos os não triviais"],
["Preço", "Todos os pares de códigos com a mesma formulação", "Diferença acima de 3 vezes indica fusão indevida"]], ["Camada","Alcance","O que verifica"])}

### Erros sistemáticos encontrados e corrigidos

- **Produtos diferentes agrupados:** anfotericina B e doxorrubicina lipossomais com as comuns. O teste de preço denunciou: R$ 2.337 contra R$ 35.
- **Forma errada em associações:** "associada COM" era lido como comprimido.
- **Ésteres ignorados:** benzatina, procaína e outros só eram lidos em um campo da descrição.
- **Concentração total e por ml** não se reconheciam, como 40 mg e 100 mg/ml de enoxaparina.
- **Falsos acertos na CONITEC:** "solução injetável" virava aminofilina; associações perdiam componentes.
- **Grafias não unificadas,** como captoprila e fluorouracil.

### O que mudou

Compras com formulação confirmada ou provável passaram de {pc(MU['form_v1'])} para {pc(MU['form_v2'])}. O princípio ativo mudou em {b(MU['ativo_mudou_itens'])} itens ({b(MU['ativo_mudou_compras'])} compras). Outros {b(MU['form_perdeu'])} itens perderam a formulação, porque o vínculo antigo não se sustentava.

## 4. Quão confiáveis são os vínculos

Depois da auditoria, as regras foram congeladas e 467 itens inéditos foram lidos:

{tab([["Princípio ativo confirmado","250","0","0 a 1,5%"],["Princípio ativo provável","150","2 (1,3%)","0,4 a 4,7%"]], ["Estrato","Itens lidos","Erros de ativo","IC 95%"])}

Na formulação, houve 0 erros em 228 confirmadas e 4 em 164 prováveis (2,4%), todos de forma. Houve ainda 1 erro de concentração em item sem par. **Todos foram corrigidos depois da leitura;** as taxas acima são as de antes da correção.

{tab([["Texto do catálogo x registro da compra", f"{b(int(conc[1]))} itens", pc(float(conc[2]))],["CMED x Anvisa pelo mesmo registro", b(m.status_ativo.ne('sem registro na Anvisa').sum()), pc((m.status_ativo.eq('confirmado')).sum()/m.status_ativo.ne('sem registro na Anvisa').sum())],["Compra a compra: registro x catálogo", b(co['coerente']+co['divergente']), pc(co['coerente']/(co['coerente']+co['divergente']))]], ["Concordância entre fontes","Casos","Princípio ativo igual"])}

**A leitura foi feita por IA e não é validação humana.** Quem escreveu as regras também leu os casos. As amostras estão em `data/amostra*`, prontas para outro leitor.

## 5. Quem fica de fora é diferente

![Diferença entre vinculados e não vinculados](../figuras/vies.png)

- **Os {pc(1-MU['form_v2'])} das compras sem formulação são de itens mais caros** e comprados em menor quantidade (diferença padronizada de {b(sm('formulação confirmada ou provável','log preço'),2)} no preço). Estudos de medicamentos especiais devem relatar essa perda.
- **O registro da Anvisa não é preenchido ao acaso:** é menos comum nos municípios ({b(sm('registro Anvisa preenchido (BPS)','municipal'),2)}) e mais comum desde 2021 ({b(sm('registro Anvisa preenchido (BPS)','desde_2021'),2)}).

A versão anterior deste relatório dizia que incluir os vínculos prováveis eliminava o viés de preço. **Isso não vale mais** e foi corrigido.

## 6. Problemas das fontes

{tab([[x.capitalize(), b(n)+" compras", "Coluna `alerta` em compras.aquisicoes"] for x, n in al]+[
["Mesma compra no BPS e no Compras.gov", f"{b(rp[0])} compras, R$ {b(rp[1]/1e9,2)} bilhões", "Coluna `repetida`; usar compras.aquisicoes_unicas para somar"],
["Registro do BPS igual a uma ata de preços", f"{b(rp[2])} compras, R$ {b(rp[3]/1e9,2)} bilhões", "Coluna `coincide_com_ata`: o valor pode ser teto, não gasto"],
["CMED lista associação como componente isolado", pc(m.status_ativo.eq('ambíguo: associação').mean())+" das apresentações", "Marcadas como ambíguas"],
["Mesmo EAN em mais de um GGREM", b(m.ean_repetido.sum())+" apresentações", "Sinalizadas; EAN sozinho não identifica"],
["Registro digitado de outro medicamento", b(co['divergente'])+" compras", "Coluna `coerencia_registro`"],
["Licitação com mais de um resultado por item", f"{b(lic[0])} linhas para {b(lic[1])} itens", "Usar ordem_resultado = 1"],
["Nome genérico no catálogo (vitaminas, extratos)", f"{b(int((u.metodo_ativo=='nome genérico do catálogo').sum()))} itens, {pc(u[u.metodo_ativo.eq('nome genérico do catálogo')].n_compras.sum()/u.n_compras.sum())} das compras", "Não vinculados"],
["Mesma formulação em mais de um código CATMAT", f"{R['D']['formulacoes']} formulações", f"Preço difere {b(100*(R['D']['razao_mediana']-1))}% na mediana"]], ["Problema","Dimensão","Tratamento"])}

**Errata das fases anteriores:** as somas de compras das Fases II a IX-B contam essas repetidas duas vezes. O efeito é de cerca de 1,3% no total, mas chega a ser grande em medicamentos isolados. Essas fases seguem congeladas; para somas novas, use a Fase X.

Seguem valendo as erratas anteriores: Elevidys na Fase II, sentenças favoráveis na Fase III e contagem de fabricantes na IX-B.

## 7. Limitações

- **DCB:** a lista oficial não foi obtida em formato estruturado; a grafia da CMED serve de aproximação.
- **ATC:** vem dos registros do VigiMed, no quarto nível. Está disponível para 96% das compras, mas alguns ativos têm mais de um código. A classe da CMED segue outro sistema.
- **Impostos:** as compras não informam se o preço inclui ICMS.
- **Concentração:** mg/g e mg/ml são tratados na mesma base, o que serve para vincular, não para calcular dose.
- **Equivalências discutíveis:** simeticona e dimeticona; heparina suína e bovina. Pedem revisão de farmacêutico.
- **Preço CMED é teto legal,** não preço de mercado nem custo.

As decisões metodológicas estão em `DECISOES.md`, em ordem cronológica.
"""
REL["03_exploratorio"] = f"""# Relatório exploratório

**Nada aqui é confirmatório.** Foram feitas cinco explorações, e todas estão relatadas, com ou sem resultado. Os intervalos não foram ajustados para múltiplas comparações.

## A. Valor de referência e pregão sem vencedor

**Pergunta:** itens com referência abaixo do preço de mercado fracassam mais?

Foram {b(R['A_n']['itens'])} itens de pregão de comprimidos e cápsulas; {b(R['A_n']['com_preco_mercado'])} têm preço de comparação, a mediana paga no trimestre anterior pela mesma formulação (mínimo de 5 resultados).

![Pregões sem vencedor por nível do valor de referência](../figuras/referencia_fracasso.png)

- Itens abaixo do mercado são {pc(ab['parcela_itens'],0)} do total e {pc(ab['parcela_falhas'],0)} dos fracassos.
- No mesmo comprador, formulação e mês, uma referência 20% abaixo do mercado se associa a cerca de {b(100*reg['neg']['b']*0.2231,0)} pontos percentuais a mais de fracasso.

{tab([[n, b(z['n']), ic(z['abaixo'])] for n, z in R['A_robustez'].items()], ["Recorte","Itens","Associação por unidade de log abaixo do mercado, em pontos"])}

**Leitura:** a associação aparece até onde há três ou mais laboratórios e onde a referência respeita o teto da CMED. **Ameaças:** compradores com referência baixa podem diferir em prazo de pagamento, local de entrega ou lote, e isso não é observado.

## B. Decisão da CONITEC e preço

**Pergunta:** depois da primeira decisão, medicamentos aprovados e rejeitados seguem caminhos diferentes nas compras fora do Ministério?

![Diferença de preço entre aprovados e rejeitados](../figuras/conitec_preco.png)

**Resultado nulo.** Não há diferença detectável de preço ({R['B_preco']['ativos_pos']} ativos aprovados e {R['B_preco']['ativos_neg']} rejeitados) nem de número de compradores. Os intervalos são largos, de cerca de ±20%: um efeito moderado passaria despercebido. Aquisições centralizadas, principal via da incorporação, ficaram fora.

## C. Situação na CONITEC na data da decisão judicial

{tab([[s, b(x['n']), x['ativos'], b(x['taxa'],1)+"%", f"{b(x['lo'],1)} a {b(x['hi'],1)}"] for s, x in sorted(C.items(), key=lambda y: -y[1]['taxa'])], ["Situação na data","Decisões","Medicamentos","Concessão","IC 95%"])}

Comparando no mesmo tribunal e ano, só decisões favoráveis se associam a {ic(rt['fav'])} pontos a mais de concessão em relação a medicamentos nunca avaliados. **Rejeição pela CONITEC não se associa a menos concessão** do que nunca ter sido avaliado: {ic(rt['desf'])} pontos. Dentro do mesmo medicamento, os dados não permitem concluir.

O resultado combina com o de Wang et al. (2020), que não encontrou evidência de que a criação da CONITEC tenha aumentado a deferência dos juízes ([Social Science & Medicine](https://pmc.ncbi.nlm.nih.gov/articles/PMC7769796)).

## D. Um medicamento, vários códigos

{R['D']['formulacoes']} formulações são compradas sob mais de um código CATMAT. Entre códigos da mesma formulação, unidade e ano, o preço mediano difere {b(100*(R['D']['razao_mediana']-1))}% na mediana e {b(100*(R['D']['razao_p90']-1))}% no décimo mais disperso. Dimensão pequena: serve como nota metodológica, não como artigo.

## E. Perfil terapêutico das compras judiciais

Antineoplásicos e imunomoduladores (ATC L) são {pc([x for x in R['E'] if x['atc1']=='L'][0]['judicial'],0)} do valor judicial e {pc([x for x in R['E'] if x['atc1']=='L'][0]['administrativa'],0)} do administrativo. Anti-infecciosos fazem o inverso. Vale para as compras identificadas como judiciais, que não são todas.
"""
REL["05_dicionario"] = "# Dicionário\n\nTodos os campos estão em `data/dicionario_campos.csv`. O inventário das bases anteriores ("+b(len(I))+" arquivos) está em `data/inventario_bases.csv`.\n\n"+tab([[f"`{x}`", b(c.execute(f"select count(*) from {x}").fetchone()[0]), y] for x, y in DT.items()], ["Tabela","Linhas","Conteúdo"])+"""

## Valores de status

- **confirmado:** duas evidências independentes concordam (nas pontes de nomes, nome exato).
- **provável:** uma evidência forte.
- **ambíguo:** evidências em conflito ou mais de um candidato; ver a coluna de alternativa.
- **não identificado:** nenhum correspondente localizado. Não significa que não exista.

## Classificação das bases

- **Originais:** arquivos baixados, em `datasets/atlas/*/bruto`, com hash nos manifestos.
- **Derivadas:** tabelas tratadas em `fase*/data`.
- **Resultados:** saídas de análise, que não devem alimentar novas análises sem conferência.
- **Definitivas para uso:** as do DuckDB desta fase.
"""
CSS = "<!doctype html><html lang=pt-BR><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Atlas, Fase X</title><style>body{font:16px/1.6 system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;color:#1c1c1a;background:#fff}h1{font-size:1.6rem}h2{font-size:1.2rem;margin-top:2rem}table{border-collapse:collapse;font-size:14px;display:block;overflow-x:auto}td,th{border-bottom:1px solid #ddd;padding:.35rem .6rem;text-align:left;vertical-align:top}img{max-width:100%}code{background:#f3f2ee;padding:0 .25rem}</style>"
for n, t in REL.items():
    assert "nan" not in t.lower().split(), n; (F10/"relatorios"/f"{n}.md").write_text(t); h = markdown.markdown(t, extensions=["tables","sane_lists"]); h = re.sub(r'src="\.\./figuras/([^"]+)"', lambda z: 'src="data:image/png;base64,'+base64.b64encode((F10/"figuras"/z[1]).read_bytes()).decode()+'"', h); (F10/"relatorios"/f"{n}.html").write_text(CSS+h); print(n, len(t.split()))
