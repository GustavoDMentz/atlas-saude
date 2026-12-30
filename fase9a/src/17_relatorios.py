"""Relatórios da IX-A (md e html) e figuras. Números vêm dos arquivos de dados."""
from c9 import *; import pandas as pd, numpy as np, base64, markdown, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
J = lambda n: json.load(open(D9/n)); V, K, L, PG, X = J("res_valor.json"), J("res_concentracao.json"), J("res_limpeza.json"), J("res_pagos.json"), J("res_cronologia.json"); I = V["internacional"]
C = lambda n: pd.read_csv(D9/n); br = lambda x, d=1: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", "."); pc = lambda x, d=0: br(100*x, d)+"%"
rk, pr, pos, cr, fi, ds, rec, rp, cad, dv, cu, ev, rv = [C(n) for n in ("ranking_beneficiarios.csv","pagos_ms_ranking.csv","posicao_brasil.csv","cronologia.csv","financas.csv","desconto_x_fabricantes.csv","concentracao_recortes.csv","registrado_x_pago_ms.csv","cadeia_medicamentos.csv","desenvolvimento.csv","custos_industriais.csv","eventos_societarios.csv","receitas_produto.csv")]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}); A, Bc = "#257de0", "#f47230"
def sv(g, n): g.tight_layout(); g.savefig(F9/"figuras"/n, dpi=150); plt.close(g)
o = ["1","2","3","4 a 5","6 a 10","mais de 10"]; q = ds.set_index("faixa").loc[o]; g, a = plt.subplots(figsize=(7, 3.4)); a.barh(o[::-1], q.mediana[::-1], color=A, height=.6); [a.text(v+.01, i, br(v, 2), va="center") for i, v in enumerate(q.mediana[::-1])]; a.set_xlabel("preço pago ÷ teto legal de venda ao governo (mediana)"); a.set_ylabel("fabricantes na CMED"); sv(g, "teto.png")
h = pos[pos["size"] >= 2].dropna(subset=["ms_sobre_mediana"]).sort_values("ms_sobre_mediana"); g, a = plt.subplots(figsize=(7.5, 6)); y = range(len(h)); a.axvline(1, color="#999", lw=1); a.scatter(h.ms_sobre_mediana, y, color=A, label="pago pelo Ministério", zorder=3); a.scatter(h.pf_sobre_mediana, y, color=Bc, label="Preço Fábrica (tabela)", zorder=3); a.set_yticks(list(y), h.med.str.capitalize()); a.set_xlabel("razão sobre a mediana das tabelas estrangeiras (1 = igual)"); a.legend(frameon=False); a.grid(axis="x", color="#eee"); sv(g, "internacional.png")
g, a = plt.subplots(figsize=(7, 3.6))
for p, l, c in (("2022-2026","fabricantes (compras registradas)",A),): z = rk[(rk.periodo == p) & rk.papel.str.startswith("fab")]; a.plot(z.posicao, z.acumulado*100, color=c, label=l)
z = pr.head(50); a.plot(range(1, len(z)+1), z.acumulado*100, color=Bc, label="recebedores (pago pelo Ministério, 2014 a 2026)"); a.set_ylim(0, 100); a.set_xlabel("número de grupos"); a.set_ylabel("% acumulado"); a.legend(frameon=False); sv(g, "curva.png")
t = lambda d: d.to_markdown(index=False) if False else "|"+"|".join(d.columns)+"|\n|"+"---|"*len(d.columns)+"\n"+"\n".join("|"+"|".join(str(x) for x in r)+"|" for r in d.itertuples(index=False))
top = rk[(rk.periodo == "2022-2026") & rk.papel.str.startswith("fab")].head(10); pg = pr.head(12); W = C("concentracao_mercados.csv"); ms = rec[(rec.dimensao == "comprador")].set_index("valor").parcela_1_fabricante; m22 = K["mercado|2022-2026|princípio ativo"]; f22 = K["2022-2026|g_fab"]; fr = lambda n: pos.set_index("med").loc[n]
vac = pr[pr.grupo.isin(["Pfizer","Butantan","GSK","OPAS","Fiocruz","AstraZeneca"])].real.sum()/pr.real.sum(); fl = C("fluxos_prioritarios.csv"); mu = fl[fl.g_forn == "Multicare"].valor_real_mi.sum(); recp = lambda g: rp.set_index("grupo").loc[g]
f25 = fi[fi.ano == 2025]; med = f25.groupby("tipo")[["margem_bruta","margem_operacional","pd_receita"]].median(); sp = X["sem_concorrente_e_sem_patente"]
ex = f"""# Fase IX-A: quem recebe, quem controla e quanto custa

*Projeto Atlas, dezembro de 2026. Reais de 2026, salvo indicação.*

## Resposta curta
**O que sustenta o preço é a falta de concorrente, e nem sempre há patente por trás dela.** Quando só uma empresa fabrica, o governo paga {pc(q.mediana['1'])} do teto legal; com mais de dez, {pc(q.mediana['mais de 10'])}. Dos 26 medicamentos prioritários, {X['sem_concorrente']} não têm concorrente com o mesmo princípio ativo no Brasil, e em {len(sp)} deles não localizei patente brasileira em vigor.

## As seis perguntas

| Pergunta | Resposta | Confiança |
|---|---|---|
| Quem recebe? | Entre os fabricantes, 10 grupos somam {pc(f22['cr10'])} das compras registradas de 2022 a 2026; 25 somam {pc(f22['cr25'])} | média |
| Quem controla a tecnologia? | Quase sempre um só grupo por medicamento; em {int((cad.desenvolvedor_original.str.contains('/')).sum())} dos 26, a origem passou por outra empresa ou instituição | alta |
| Quanto custa desenvolver? | Só há valor atribuível ao produto em 4 casos, todos parciais: de US$ 62 mi a US$ 744 mi | baixa |
| Quanto custa fabricar? | Trikafta: cerca de US$ 5,7 mil por ano; Naglazyme: 14% da venda. Para a maioria, não há dado | varia |
| Quanto as empresas faturam? | Keytruda, US$ 31,7 bi em 2025; Trikafta, US$ 10,3 bi; Spinraza, US$ 1,5 bi | alta |
| O mercado é concentrado? | Visto por empresa, não; visto por medicamento, muito: {pc(ms['Ministério da Saúde'])} do gasto do Ministério é com remédio de um só fabricante | alta |

## O que mais importa
- **O Brasil paga menos que a tabela dos países ricos quando compra pelo Ministério.** A mediana é {pc(1-I['ms_sobre_mediana']['mediana'])} abaixo das listas estrangeiras em {I['ms_sobre_mediana']['n']} medicamentos. As listas escondem descontos sigilosos, então o Brasil pode não estar pagando menos que o preço real lá fora.
- **A tabela brasileira não é barata.** O Preço Fábrica está {pc(I['pf_sobre_mediana']['mediana']-1)} acima da mediana estrangeira. A regra manda usar o menor preço externo na entrada, mas não acompanha as quedas posteriores.
- **Cinco importados passam por uma intermediária.** A Multicare vendeu R$ {br(mu/1e3)} bi em medicamentos da AstraZeneca/Alexion, da Vertex e da BioMarin. O valor que ela recebe não é receita do fabricante.
- **Trikafta:** a Vertex gastou US$ 18,5 bi em toda a sua pesquisa até o lançamento e vendeu US$ 63,8 bi em remédios para fibrose cística até 2024. O gasto é da empresa inteira, então é um teto.
- **Valor clínico explica parte do preço.** O custo sobe com o ganho em QALY, mas, para o mesmo ganho, um remédio de doença rara custa cerca de {br(V['valor']['raras'],0)} vezes mais (15 a 82), em parte por serem tratamentos para a vida toda.
- **Elevidys saiu do mercado brasileiro.** O registro foi cancelado em agosto de 2026, a pedido da Roche.

## O que não se pode concluir
- Mercado concentrado não prova abuso. Preço alto em relação ao custo de fabricação não é margem de lucro.
- "Não localizei patente" não é o mesmo que "não existe patente": li as famílias principais, não todas.
- Compra registrada não é pagamento. O caso extremo é o Zolgensma: R$ 2,5 bi homologados em 2025 para 385 doses, enquanto a Novartis inteira recebeu do Ministério R$ {br(recp('Novartis').pago_mi/1e3)} bi de 2021 a 2026.

## Para a Fase IX-B
A base `base_ix_b_medicamentos.csv` e a `compras_limpa.parquet` já trazem preço, volume, fabricante, concorrência, patente e referência externa. A IX-B não precisa coletar de novo.
"""
sc = f"""# Economia industrial dos medicamentos de alto custo no Brasil

*Relatório científico da Fase IX-A.*

## 1. Dados
- **Compras registradas:** {br(L['linhas_finais'],0)} registros de 2010 a 2026, R$ {br(L['valor_final_bi'],0)} bi, vindos do BPS e do Compras.gov.br (Fase II). Retirei R$ {br(L['preco_suspeito_bi'],0)} bi com preço suspeito e R$ {br(L['qtd_implausivel_bi'],0)} bi com quantidade implausível ({L['qtd_implausivel_n']} registros). O valor bruto da base não serve para medir gasto.
- **Pagamentos do Ministério:** R$ {br(PG['total_real_bi'],0)} bi a {PG['grupos']} grupos de 2014 a novembro de 2026, pela CGU. Inclui vacinas, hemoderivados e testes; não separa por medicamento.
- **Empresas:** balanços de 23 companhias na SEC e resultados da Roche. **Preços externos:** Estados Unidos, Itália, França, Japão, Reino Unido e Canadá.

## 2. Quem recebe
### Compras registradas, por fabricante ou dono da tecnologia, 2022 a 2026
{t(pd.DataFrame({"Posição": top.posicao, "Grupo": top.nome, "R$ bi": (top.valor_mi/1e3).map(br), "Parcela": top.parcela.map(lambda x: pc(x,1)), "Acumulado": top.acumulado.map(pc)}))}

A primeira posição da Novartis depende da homologação do Zolgensma (R$ 2,5 bi), que não virou pagamento nesse valor.

### Pago pelo Ministério, 2014 a novembro de 2026
{t(pd.DataFrame({"Grupo": pg.grupo, "R$ bi": (pg.real/1e9).map(br), "Parcela": pg.parcela.map(lambda x: pc(x,1))}))}

- **Vacinas dominam o topo:** Pfizer, Butantan, GSK, OPAS, Fiocruz e AstraZeneca somam {pc(vac)}, em grande parte por vacinas, sobretudo de Covid-19.
- **Laboratórios públicos e a OPAS** recebem {pc(PG['parcela_publicos'])}. Muitos repassam a parceiros privados de transferência de tecnologia; esse repasse não aparece.
- **As duas fontes conferem onde dá para comparar:** pago sobre registrado é {pc(recp('Multicare').pago_sobre_registrado)} na Multicare, {pc(recp('Ultragenyx').pago_sobre_registrado)} na Ultragenyx, {pc(recp('BioMarin').pago_sobre_registrado)} na BioMarin e {pc(recp('Novartis').pago_sobre_registrado)} na Novartis.
- **Empenhado e liquidado** por medicamento não existem em base aberta. Não estimei.

![Curva](../figuras/curva.png)

## 3. Concentração
{t(pd.DataFrame([dict(Definição=k.split('|')[2], **{"HHI médio, ponderado": br(v['hhi_medio_ponderado'],0), "HHI entre vendedores": br(v['hhi_forn_ponderado'],0), "Valor com 1 fabricante": pc(v['parcela_valor_1_fabricante']), "Valor com HHI acima de 2.500": pc(v['parcela_valor_hhi_2500'])}) for k, v in K.items() if k.startswith('mercado|2022')]))}

- **A definição de mercado muda tudo.** Por princípio ativo, {pc(m22['parcela_valor_1_fabricante'])} do valor está em monopólio; por classe terapêutica, {pc(K['mercado|2022-2026|classe terapêutica']['parcela_valor_1_fabricante'])}. Substitutos existem no papel, mas trocar de remédio nem sempre é possível.
- **Vários vendedores, um só fabricante:** {m22['n_1_fab_varios_forn']} princípios ativos, {pc(m22['parcela_valor_1_fab_varios_forn'])} do valor. A disputa no pregão é entre distribuidores.
- **O Ministério compra o que é exclusivo:** {pc(ms['Ministério da Saúde'])} do gasto, contra {pc(ms['Estadual'])} nos estados e {pc(ms['Municipal'])} nos municípios (2015 a 2026).
- A própria CMED adotou o HHI de 2.500 em 2025, como limite para uma regra de preço mais livre.

## 4. Estrutura de mercado e preço
![Teto](../figuras/teto.png)

- Dobrar o número de fabricantes está associado a preço {pc(-V['estrutura']['efeito_dobrar'])} menor em relação ao teto. Dentro do mesmo medicamento, ao longo do tempo, a associação cai para {pc(1-2**V['estrutura']['dentro_da_substancia'])}.
- O número de fabricantes, sozinho, responde por {pc(V['estrutura']['r2_so_fabricantes'])} da variação do preço relativo ({br(V['estrutura']['n'],0)} pares de medicamento e ano).
- É associação: medicamentos antigos e simples atraem mais fabricantes e também custam menos por outros motivos.

## 5. Patentes e concorrência
{t(pd.DataFrame({"Medicamento": cr.med.str.capitalize(), "1ª aprovação": cr[["aprovacao_eua","aprovacao_ue"]].min(axis=1).str[:4], "Patente no Brasil": cr.patente_br, "Concorrente na CMED": cr.concorrente_mesmo_ativo.fillna("nenhum").replace("", "nenhum")}))}

- **Sem patente localizada e sem concorrente:** {", ".join(sp)}.
- **Por que ninguém entra?** Os dados são compatíveis com quatro explicações, que não consigo separar: mercado pequeno, fabricação difícil, custo de registro e exclusividade em outros países, que adia o desenvolvimento de cópias. A galsulfase é o caso mais claro: 21 anos de mercado, sem patente localizada, sem cópia.
- **O Eylea mostra o contrário:** 13 versões concorrentes aprovadas na Europa e três na CMED em 2026.
- **Vencer a patente não basta.** O eculizumabe tem dois concorrentes na lista da CMED desde outubro de 2026, com patente de uso até março de 2027 e disputa judicial registrada na Fase III.

## 6. Desenvolvimento
{t(dv.assign(valor=dv.valor.map(lambda x: "" if pd.isna(x) or x == "" else br(float(x),0)))[["med","item","valor","unidade","natureza"]].rename(columns={"med":"Medicamento","item":"Item","valor":"Valor","unidade":"Unidade","natureza":"O que é"}))}

- **Origem pública ou filantrópica documentada:** Spinraza (Universidade de Massachusetts e Cold Spring Harbor, com NIH), Zolgensma e Elevidys (Nationwide Children's Hospital), Trikafta (Fundação de Fibrose Cística), Evrysdi (Fundação SMA). O valor público por produto não é identificável.
- **O preço da compra de uma empresa não é custo de pesquisa.** A Novartis pagou US$ 8,7 bi pela AveXis e a AstraZeneca, US$ 41 bi pela Alexion.

## 7. Fabricação
{t(cu[["med","medida","valor_texto","classe"]].rename(columns={"med":"Medicamento ou plataforma","medida":"Medida","valor_texto":"Valor","classe":"Classe"}))}

Classes: B, divulgado pelo fabricante; C, engenharia econômica independente; D, genérico da plataforma; F, não disponível. Nenhum caso chegou à classe A.

- **Única razão que calculo:** Trikafta. O Ministério paga cerca de R$ 460 mil por paciente ao ano; o custo mínimo estimado é de R$ 31 mil (US$ 5.676). A razão, perto de 15, não é margem: exclui pesquisa, royalties, distribuição e intermediária.

## 8. Vendas e margens
{t(pd.DataFrame({"Perfil": med.index, "Margem bruta": med.margem_bruta.map(pc), "Margem operacional": med.margem_operacional.map(pc), "Pesquisa ÷ receita": med.pd_receita.map(pc)}))}

*Medianas de 2025, da empresa inteira.*

- **Especializadas em doenças raras têm resultados opostos:** BioMarin e Alnylam lucram; Sarepta, Ionis e Ultragenyx perdem dinheiro. O preço alto não garante lucro.
- **Dependência de um produto:** o Trikafta é 86% da receita da Vertex; o Keytruda, 49% da receita da MSD.
- **Dinheiro devolvido ao acionista desde 2016,** para cada dólar de pesquisa: AbbVie 1,4; Novartis 1,4; Pfizer 1,3; Vertex 0,3.
- **Naglazyme é o único com custo e retorno próprios documentados:** US$ 142 mi de pesquisa direta até 2010 e US$ {br(rv[rv.med=='galsulfase'].valor_mi.sum()/1e3)} bi de vendas de 2008 a 2025. O custo exclui fracassos e capital.

## 9. Comparação internacional
![Internacional](../figuras/internacional.png)

- O Ministério paga menos que a mediana estrangeira em {I['ms_sobre_mediana']['abaixo_de_1']} de {I['ms_sobre_mediana']['n']} medicamentos; paga mais no Keytruda, no Amvuttra, no Nucala e no Lynparza.
- Contra o preço médio de venda nos Estados Unidos, já líquido de descontos comerciais, o Ministério paga {pc(I['ms_sobre_asp']['mediana'])} ({I['ms_sobre_asp']['n']} medicamentos).
- O Japão tem o menor preço na maioria dos casos. O câmbio do iene e as revisões periódicas de preço ajudam a explicar.
- **Lacunas:** Alemanha, Espanha, Portugal, Austrália e América Latina. Ontário usa bloqueio de robôs, o site australiano não respondeu e a base colombiana não tem dados recentes para esses medicamentos.
- As conversões por paridade de poder de compra, PIB e gasto público estão na base. Renda mediana não foi incluída.

## 10. Como o preço é formado no Brasil
- **Até março de 2026 (Resolução 2/2004):** remédio novo com ganho entrava pelo menor preço de uma cesta de nove países, mais o de origem.
- **Desde abril de 2026 (Resolução 3/2025, alterada pela 7/2026):** oito categorias; cesta de 14 países, com Japão, Reino Unido, Alemanha, México, Noruega e África do Sul; exige preço em pelo menos quatro.
- **Terapias avançadas** seguem sem regra própria: são caso omisso, à espera de ato específico.
- **Ponto cego:** a regra usa preço de lista, que não mostra desconto sigiloso.
- **Resultado:** o Preço Fábrica está acima do menor preço estrangeiro observado em {I['pf_sobre_min']['n']-I['pf_sobre_min']['abaixo_de_1']} de {I['pf_sobre_min']['n']} medicamentos. Parte vem da entrada do Japão, que não fazia parte da cesta antiga, e do câmbio.
- **Compras acima do teto:** {pc(V['teto']['parcela'])} dos registros comparáveis parecem superar até o Preço Fábrica com imposto. Em 45% deles o preço é o mesmo que os outros compradores pagam, sinal de teto ligado à unidade errada (caixa lida como frasco); não apurei o resto caso a caso. **Não use esse número como irregularidade.**

## 11. Preço e valor clínico
- Em {V['valor']['n']} avaliações da CONITEC, o custo incremental cresce com o ganho em QALY (elasticidade {br(V['valor']['elasticidade_custo_qaly'],2)}; intervalo {br(V['valor']['ic'][0],2)} a {br(V['valor']['ic'][1],2)}). O QALY sozinho responde por {pc(V['valor']['r2_so_qaly'])} da variação.
- Custo por QALY mediano: R$ {br(V['valor']['rcei_mediana_raras']/1e6)} mi em doença rara e R$ {br(V['valor']['rcei_mediana_outras']/1e3,0)} mil nas demais.
- **Os preços propostos não se ajustam ao limiar.** De {V['agrupamento_limiar']['n']} avaliações desde 2023, {V['agrupamento_limiar']['120000']['logo_abaixo']} ficaram logo abaixo de R$ 120 mil e {V['agrupamento_limiar']['120000']['logo_acima']} logo acima. Nos 22 com modelo, o preço proposto é, na mediana, {br(V['proposto_x_maximo']['120k']['mediana_razao'])} vezes o máximo compatível com R$ 120 mil e {br(V['proposto_x_maximo']['500k']['mediana_razao'])} vezes o de R$ 500 mil.
- Isso não demonstra estratégia de preço. Só entram medicamentos avaliados, e o mesmo produto aparece em várias indicações.

## 12. Hipóteses não confirmadas
- Que a patente explique, sozinha, a falta de concorrente.
- Que o preço proposto se aproxime do limiar da CONITEC.
- Que empresa de doença rara seja mais lucrativa.
- Que o Brasil pague mais que os outros países: pela tabela, em geral sim; pelo que o Ministério paga, em geral não.
"""
mt = f"""# Método, validação e limites

## O que foi feito
- **Grupos econômicos:** regras por nome, corrigidas por raiz de CNPJ. Conferi os 60 maiores fornecedores na Receita Federal, o que corrigiu cinco grupos (Bergamo, Biohosp, Dupatri, Prodiet e Inovamed). Uma amostra de 45 atribuições, sorteada com peso pelo valor, não mostrou erro; a leitura foi minha, então não é independente.
- **Fabricante:** {pc(L['cobertura_fabricante_valor'])} do valor tem fabricante identificado, por declaração, marca, fornecedor ou tecnologia.
- **Patentes:** leitura das famílias no Google Patents com os despachos do INPI. Descartei quatro documentos de partida que tratavam de outro produto.
- **Preços:** cada valor tem fonte, tipo e data. O preço dos Estados Unidos é o limite do Medicare dividido por 1,06.
- **Testes:** `testes/testes.py`, 23 verificações.

## Erros que encontrei e corrigi
1. A marca de compra judicial estava invertida: o texto "False" era lido como verdadeiro. Afetava só os recortes judiciais.
2. Elevidys e outra ata estavam lançados em dobro (R$ {br(L['repetidas_ms_bi'])} bi).
3. Unidades trocadas em risdiplam, Zolgensma e Brineura na lista da CMED.
4. Margens de Sarepta, Ionis e Johnson & Johnson vinham de rubricas parciais; foram retiradas.

## Divergências com fases anteriores
- **Fase III:** dizia não haver membro brasileiro para mepolizumabe e vosoritida. Há: a do mepolizumabe venceu em 2015 e a da vosoritida vale até 2030. A fase congelada não foi alterada.
- **Fase II:** a soma bruta de compras não mede gasto; aqui restam R$ {br(L['valor_final_bi'],0)} bi de R$ {br(L['valor_original_bi'],0)} bi.

## Qualidade da evidência
| Resultado | Qualidade | Pode citar? |
|---|---|---|
| Vendas e margens das empresas | alta | sim |
| Concentração por princípio ativo | alta | sim, com a definição de mercado |
| Preço pago ÷ teto por número de fabricantes | alta como associação | sim |
| Pagamentos por grupo | alta; inclui vacinas | sim, com a ressalva |
| Ranking por compras registradas | média | só com a ressalva do Zolgensma |
| Comparação com listas estrangeiras | média | sim, dizendo que é lista |
| "Sem patente localizada" | média | não sem busca completa no INPI |
| Custo de fabricação | baixa fora do Trikafta e do Naglazyme | só esses dois |
| Compras acima do teto | baixa | não |
| Efeito de doença rara (cerca de {br(V['valor']['raras'],0)} vezes) | média; 30 avaliações | com o intervalo |

## O que ficou de fora
- **Pagamentos antes de 2014:** não coletados. A comparação entre pago e registrado usa só 2021 a 2026, porque as compras registradas têm lacunas de 2017 a 2019.
- **Empenhado e liquidado por medicamento**, e pagamentos de estados e municípios por empresa.
- **Fabricante do princípio ativo:** não verificado em documento.
- **CADE e CVM:** a busca só trouxe o caso do sofosbuvir, sem decisão confirmada. Não consultei a CVM.
- **CORDIS, USPTO e Espacenet** não foram consultados. A busca no NIH é por nome do remédio e mede pesquisa posterior, não o financiamento da descoberta; por isso não a usei como tal.
- **Vendas mundiais** de Evrysdi, Imfinzi, Lynparza, Replagal e Crysvita são parciais.
- **Notícia usada como fonte:** cancelamento do Elevidys, aporte da Fundação de Fibrose Cística e valor do NIH para AME.
"""
def cols(n): d = pd.read_csv(D9/n, nrows=5) if n.endswith("csv") else pd.read_parquet(D9/n).head(3); return ", ".join(d.columns)
DIC = {"base_ix_b_medicamentos.csv":"Uma linha por medicamento, para a IX-B","compras_limpa.parquet":"Compras de 2010 a 2026, com fornecedor, fabricante e grupo","cadeia_medicamentos.csv":"Desenvolvedor, controlador, titular, fornecedores","fluxos_prioritarios.csv":"Valor por medicamento, fornecedor, comprador e região","matriz_fluxos.csv":"Comprador, fornecedor e fabricante, em R$ mi","ranking_beneficiarios.csv":"50 maiores por período e papel","pagos_ms_grupo_ano.csv":"Pago pelo Ministério por grupo e ano","registrado_x_pago_ms.csv":"Conferência entre as duas fontes","concentracao_mercados.csv":"HHI, CR1 e CR3 por mercado e definição","concentracao_recortes.csv":"Concentração por região, comprador e modalidade","cronologia.csv":"Aprovações, patente, exclusividade e concorrentes","patentes_br_novas.csv":"Patentes brasileiras lidas nesta fase","desenvolvimento.csv":"Custos de desenvolvimento e sua natureza","eventos_societarios.csv":"Aquisições, licenças e royalties","ensaios_nih.csv":"Ensaios clínicos e projetos do NIH","custos_industriais.csv":"Custos de fabricação e classe A a F","financas.csv":"Indicadores anuais por empresa","receitas_produto.csv":"Vendas mundiais por produto e ano","precos_internacionais.csv":"Preços por país, tipo e unidade","precos_brasil.csv":"Preço pago pelo Ministério e pelos demais","posicao_brasil.csv":"Brasil sobre o menor e o mediano estrangeiro","desconto_x_fabricantes.csv":"Pago sobre teto por número de fabricantes","acima_do_limite_para_revisao.csv":"Casos a revisar; não são irregularidades","excluidos_quantidade.csv":"Compras retiradas por quantidade implausível","fornecedores_receita.csv":"60 maiores fornecedores na Receita Federal","manifesto_fase9a.csv":"URL, hash e data de cada arquivo baixado"}
dc = "# Dicionário de dados\n\nArquivos em `data/`.\n\n" + "\n".join(f"### `{k}`\n{v}.\n\nColunas: {cols(k)}.\n" for k, v in DIC.items())
CSS = "<meta charset=utf-8><meta name=viewport content='width=device-width'><style>body{font:16px/1.55 system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#191919;background:#fff}table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border:1px solid #ddd;padding:.35rem .6rem;text-align:left}img{max-width:100%}</style>"
for n, x in (("01_executivo", ex), ("02_cientifico", sc), ("03_metodo_validacao", mt), ("04_dicionario", dc)):
    (F9/f"relatorios/{n}.md").write_text(x); h = re.sub(r'src="\.\./figuras/([^"]+)"', lambda k: 'src="data:image/png;base64,'+base64.b64encode((F9/"figuras"/k[1]).read_bytes()).decode()+'"', markdown.markdown(x, extensions=["tables"])); (F9/f"relatorios/{n}.html").write_text(CSS+h)
print(ex); print(sc[:9000])
