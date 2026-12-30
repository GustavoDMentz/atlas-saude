import importlib.util,pathlib,collections
s=importlib.util.spec_from_file_location("m",pathlib.Path(__file__).with_name("10_matriz.py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
D,M=m.D,m.M; u=lambda k:M[k]["url"].replace(" ","%20"); lk=lambda t,k:f"[{t}]({u(k)})"
c=collections.Counter(r["modelo"] for r,_ in D); by=lambda x:", ".join(r["uf"] for r,_ in D if r["modelo"]==x)
nl=lambda k:sum(r[k].startswith("Não localizad") for r,_ in D)
ev=collections.Counter(r["grau_evidencia"] for r,_ in D)
T=[]; a=T.append
a(f"""# NatJus dos 27 Tribunais de Justiça: organização, ingresso e remuneração

Pesquisa documental encerrada em 28/12/2026. Referência de comparação: Credenciamento nº 01/2026 do TJRS.

## Resposta curta

- **O TJRS é o único dos 27 em que localizei a exigência de notas técnicas anteriores.** O próprio estudo técnico do tribunal reconhece que não há padrão nacional e que a exigência é uma escolha administrativa, não uma imposição do CNJ ({lk("ETP, itens 4.1 a 4.4","rs_pncp_02")}).
- **Dois tribunais têm seleção aberta menos restritiva, com edital lido:** Roraima credencia médicos e farmacêuticos sem pedir experiência, e Pernambuco selecionou farmacêuticos usando a experiência só como pontuação.
- **A maioria não seleciona por edital.** Usa servidores, cedidos ou instituições. Nesses casos a porta de entrada é o concurso, a indicação pelo órgão de origem ou a contratação pela instituição.
- **Não localizei nenhum tribunal que habilite estatística, atuária, economia, informática em saúde ou engenharia biomédica para elaborar notas.** Isso não prova que seja proibido em todos.
- **A regra do TJRS mudou em 24/07/2026:** passaram a valer também notas feitas em âmbito administrativo, como em hospitais e órgãos de saúde ({lk("edital retificado","rs_pncp_05")}).

## Como ler

| Grau | Significado | Tribunais |
|---|---|---|
| A | Edital, contrato, termo, lei ou portaria lidos | {ev['A']} |
| B | Página, ata, cartilha ou relatório oficial (CNJ ou tribunal), sem o ato que rege o ingresso | {ev['B']} |
| C | Ponto central apoiado em imprensa ou em documento de outro órgão | {ev['C']} |

O grau vale para a linha como um todo; campos isolados podem ter apoio mais fraco. **"Não localizado" quer dizer que não achei a informação, não que a exigência não exista.** Profissões "na equipe" descrevem quem trabalha lá, não quem pode se candidatar. Os números do e-NatJus são notas registradas no sistema, de anos diferentes, e não servem para ordenar tribunais por produtividade.

## Matriz 1: modelo e ingresso
""")
def tab(cols,heads):
    a("| "+" | ".join(["TJ"]+heads)+" |"); a("|"+"---|"*(len(cols)+1))
    for r,_ in D: a("| "+" | ".join([f"**{r['uf']}**"]+[r[k].replace("|","/") for k in cols])+" |")
    a("")
tab(["modelo","graduacoes","especializacao","experiencia_previa","ingresso_sem_experiencia","grau_evidencia"],["Modelo","Graduações","Especialização","Experiência prévia","Ingresso sem experiência","Grau"])
a("## Matriz 2: áreas não clínicas, custo e produção\n")
tab(["areas_nao_clinicas","remuneracao_por_nota","custo_orcamento","profissionais","demanda_producao"],["Áreas não clínicas","Remuneração","Custo ou orçamento","Profissionais","Demanda e produção"])
a("## Matriz 3: qualificação, lacunas e fontes\n")
a("| TJ | Organização | Treinamento | Supervisão e avaliação | Lacunas | Fontes e datas |\n|---|---|---|---|---|---|")
for r,f in D: a(f"| **{r['uf']}** | {r['descricao_modelo']} | {r['treinamento']} | {r['supervisao_avaliacao']} | {r['lacunas']} | "+"; ".join(f"[{d}]({u(k)})" for k,d in f)+" |")
a(f"""
## Comparação com o TJRS

| Item | TJRS 01/2026 | TJRR 01/2025 | TJPE 2025 | HCPA 012/2023 (Justiça Federal) | TJMG 346/2026 |
|---|---|---|---|---|---|
| Quem entra | Pessoa física | Profissional credenciado, trabalho remoto | Temporário | Pessoa física ou jurídica | Instituição (UFMG) |
| Graduações | 7 da saúde | Medicina e farmácia | Farmácia | Medicina e farmácia | Equipe de saúde |
| Pós-graduação | Obrigatória | Não localizada como exigência geral | Só pontua | Obrigatória, em qualquer área | Formação em clínica médica ou correlata |
| Experiência | 5 notas, judiciais ou administrativas | Não consta | Só pontua | 1 publicação em ATS **ou** 5 notas | Leitura crítica e medicina baseada em evidências |
| Pagamento | R$ 500 por nota | R$ 441,27 ou R$ 544,22, até 5 vezes | R$ 4.650 por mês | R$ 450 por avaliação | R$ 1.380 por nota, à instituição |
| Treinamento | Afastado | Capacitação e cursos | Não localizado | Não localizado | Não localizado |
| Revisão | Por amostragem | Pela equipe interna | Não localizada | Por revisores do projeto | Médicos do tribunal |

Fontes: {lk("TJRS","rs_pncp_05")}, {lk("TJRR","rr_edital_2025")}, {lk("TJPE","pe_selecao")}, {lk("HCPA","hcpa_012_2023")}, {lk("TJMG","mg_contrato_1")}. O HCPA não é Tribunal de Justiça; entra porque o TJRS o citou como precedente. Os R$ 1.380 de Minas incluem tributos e custos da instituição, portanto não são comparáveis ao que um parecerista recebe.

## Análise crítica

### 1. O TJRS é amplo na profissão e estreito na experiência
Aceita sete graduações, mais que os outros editais lidos. Mas soma pós-graduação e cinco notas, sem alternativa. O HCPA, citado como precedente, aceitava uma publicação em ATS, até um trabalho de conclusão de curso, no lugar das notas. O TJRS ficou só com o caminho mais rígido.

### 2. A exigência cria um problema circular
Quem nunca fez notas não entra, e o tribunal declara que não vai formar ninguém. A retificação de julho abriu uma saída para quem já trabalha em hospital ou órgão de saúde, mas não para o recém-formado. O argumento do tribunal é real: sem formação nem revisão integral, a experiência prévia substitui o controle de qualidade.

### 3. O efeito aparece nas atas
Nas atas de junho a outubro de 2026, a falta das notas (letra D) foi pendência em cerca de 18 das 26 inabilitações que contei. A contagem é por pessoa e por ata; a mesma pessoa pode aparecer mais de uma vez, e muitas tinham outras pendências. Contei pelo menos 9 habilitações entre junho e agosto; em outubro, novas habilitações aguardavam decisão da Direção-Geral. Enquanto isso, a demanda foi de 9.207 pedidos em 2024 para 16.912 em 2025. **Não dá para afirmar que a regra causou a falta de profissionais:** faltam dados sobre quem desistiu de se inscrever.

### 4. Quem abre a porta compensa com formação e revisão
Roraima é o contraexemplo mais claro: não pede experiência, capacita os credenciados e faz a equipe interna revisar as notas ({lk("relatório de 2023","rr_relatorio_2023")}, {lk("folder do CNJ","cnj_rr")}). A escala é muito menor: 335 notas em 2024.

Há também portas para estudantes: o Ceará, com a Unifor, e Mato Grosso do Sul, com estágio supervisionado de farmácia. São vias de aprendizado, não de credenciamento.

### 5. Contratar instituições transfere a seleção
Em Minas, Santa Catarina e Rondônia quem escolhe o parecerista é a instituição. Isso pode facilitar a entrada de iniciantes sob supervisão, mas também torna os critérios menos visíveis. Não localizei as regras internas dessas seleções.

### 6. Áreas não clínicas
A {lk("Resolução CNJ 479/2022","cnj_res479")} pede profissionais com conhecimento técnico em saúde e em política pública de saúde. Ela não lista profissões. O espaço jurídico para um estatístico ou economista **parece existir em equipes institucionais**, em apoio à análise de custo-efetividade, mas isso é interpretação minha: não encontrei caso concreto. No TJRS, a lista fechada impede.

### 7. Contexto nacional
O {lk("diagnóstico do CNJ de novembro de 2026","cnj_diagnostico_natjus_2026")} conta 435 profissionais e 86.040 notas em 2025, nos 32 núcleos do país, e 16 núcleos relatam equipe insuficiente. Ele só publica totais, sem abrir por tribunal.

## Fatos, inferências e hipóteses

| Afirmação | Situação |
|---|---|
| O TJRS exige pós-graduação e cinco notas e não oferece formação | Comprovado no edital e no estudo técnico |
| TJRR não lista experiência ou notas entre os requisitos; TJPE só pontua | Comprovado nos editais lidos |
| Só o TJRS exige notas anteriores | Verdadeiro **entre os documentos localizados**; faltam atos de vários tribunais |
| A maioria usa cessão, quadro próprio ou instituição | Apoiado por fontes oficiais; classificação minha |
| A regra do TJRS reduz o número de habilitados | Compatível com as atas; efeito não medido |
| Instituições contratadas recebem iniciantes | Hipótese, sem documento |
| Áreas não clínicas poderiam atuar em equipes institucionais | Hipótese, sem caso localizado |

## Modelos identificados

| Modelo | Tribunais | Quais |
|---|---|---|
""".rstrip("\n"))
for k,n in c.most_common(): a(f"| {k} | {n} | {by(k)} |")
a(f"""
A classificação é minha e difere da do CNJ, que agrupa 32 núcleos em três tipos.

## Lacunas

- **Experiência prévia:** sem informação em {nl('experiencia_previa')} dos 27 tribunais. **Especialização:** em {nl('especializacao')}. **Treinamento:** em {nl('treinamento')}. **Custo ou orçamento:** em {nl('custo_orcamento')}.
- **Maiores vazios:** Alagoas, Maranhão, Sergipe, Rondônia e o núcleo do SUS em Mato Grosso.
- **Contratos não localizados:** Santa Catarina e Rondônia com a Funmed, e os convênios de São Paulo. A busca do PNCP falhou em parte das consultas, então eles podem estar lá.
- **Páginas inacessíveis na coleta:** TJPB, TJTO, rede NatJus e parte do TJRJ e do TJSP. Não contornei bloqueios.
- **Dados antigos:** DF (2018), a equipe inicial do Amapá e PE antes da seleção.
- **Leitura única:** a extração foi feita só por mim, com reconferência dos números centrais nos documentos. Confira o original antes de citar em peça formal.

Os pedidos de acesso à informação mais úteis seriam a SC, RO, SP e MT: contrato ou convênio, valor por nota, perfil exigido e forma de ingresso. Nenhum foi enviado.

## Arquivos

- `matriz_natjus_27_tribunais.csv`: uma linha por tribunal, com todos os campos e links.
- `fontes_natjus.csv`: cada fonte usada, com data, hash e arquivo no acervo local.
""")
(m.R/"relatorio_natjus.md").write_text("\n".join(T),encoding="utf-8"); print(c,ev,{k:nl(k) for k in ("experiencia_previa","especializacao","treinamento","custo_orcamento","ingresso_sem_experiencia")})
