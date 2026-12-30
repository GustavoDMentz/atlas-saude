# Atlas, Fase VIII: método, validação e lacunas
## Fontes
| Fonte | Uso | Período |
|---|---|---|
| DATASUS, autorizações de medicamentos | Pacientes por doença, idade, peso, residência | set/2025, ago e set/2026 |
| CNES, profissionais e habilitações | Especialistas e centros | out/2026 |
| SIM | Óbitos com menção às doenças | 2024 |
| IBGE | População, renda, educação, longevidade | 2022 a 2026 |
| ANS | Planos privados | out/2026 |
| OAB | Advogados | consulta em dez/2026 |
| Hemovida (Ministério da Saúde) | Hemofilia por estado | 2025 |
| Fases II a VII | Preços, custos, processos, gasto judicial | – |

## Tipos de evidência
- **Observação direta:** pacientes em tratamento, especialistas, processos, gasto registrado, saída em 12 meses.
- **Estimativa epidemiológica:** casos esperados.
- **Reconstrução:** pacientes de SP e GO, custo por paciente.
- **Simulação:** convergência, equalização, projeções.
- **Não identificável:** número de não diagnosticados; propensão individual a ajuizar; separação entre custo e duração.

## Validações
- Hemofilia e advogados somam os totais nacionais publicados.
- Fatores multiplicados reproduzem o gasto; parcelas somam 100%.
- Modelos testados deixando cada estado de fora e contra dados embaralhados.
- Contagem de pacientes não usa a mesma fonte dos casos esperados.
- Testes automáticos em `testes/`. **Não houve** revisão por equipe independente.

## Problemas encontrados
- **SP e GO** têm o identificador do paciente inutilizado. Usei autorizações, corrigidas pela razão dos outros 25 estados (Neuromielite óptica 0,00, SHUa 0,00, Duchenne 0,00; demais acima de 0,97).
- **Paraná** quase não registra AME e fibrose cística nesse sistema; seus zeros não são ausência de doença.
- **Pesos** implausíveis (abaixo de 2 kg ou acima de 180 kg) foram ignorados no custo.
- A primeira leitura da OAB pegou a tabela errada; corrigida antes de qualquer resultado.
- Amiloidose: a apresentação de 61 mg foi excluída, por tratar também formas não hereditárias.

## Divergências com fases anteriores
- Saída de tratamento: suposta na Fase VII, medida aqui. Os resultados congelados não mudaram.
- Preço: as Fases V e VII usaram a mediana de todas as compras; o Ministério paga perto da metade em modulador, nusinersena, risdiplam e alfagalsidase.
- Ações por estado incluem a Justiça Federal, repartida pelo município da vara; as fases anteriores mostravam por tribunal.

- **Santa Catarina:** com só as ações estaduais, parecia um caso de tratamento caro; incluir a Justiça Federal inverteu a leitura.
- A primeira versão usava registro e preço mediano; a conferência com o volume comprado mostrou erro nos dois sentidos e levou à correção.

## Lacunas
- Neoplasias, asma grave e dermatite: a fração elegível a biológicos não é identificável nessas bases; sem projeção.
- IDH: usei renda, educação e longevidade separadas, não o índice composto.
- Defensoria: sem dado atual por estado. Laboratórios moleculares e tempo de viagem: não obtidos.
- Prevalências marcadas como "literatura, não relida" vieram de conhecimento geral, não de documento conferido. Vale revisá-las antes de citar.
- Município de residência do autor não existe na base judicial; só o da vara.
- Incidência, progressão e mortalidade por doença não foram modeladas separadamente.
- Nenhum pedido de informação foi enviado.

## Privacidade
O identificador criptografado só foi usado em memória e em arquivos intermediários fora do projeto, para contar pessoas entre meses. Nada foi cruzado com outra base. O painel oculta contagens estaduais menores que 5.

## Fontes consultadas na web
[Hemofilia 2025](https://www.gov.br/saude/pt-br/composicao/saes/doacao-de-sangue/publicacoes/coagulopatias/dados-perfil-coagulopatias-hereditarias-brasil-2025.pdf) · [HPN, CONITEC 1.134](https://www.gov.br/conitec/pt-br/midias/relatorios/2026/relatorio-de-recomendacao-no-1134-ravulizumabe-crovalimabe-pegcetacoplana-e-iptacopana.pdf/@@display-file/file) · [Triagem de AME em São Paulo](https://medicinasa.com.br/?p=167771) · [Estados com triagem de AME](https://agenciabrasil.ebc.com.br/saude/noticia/2026-08/organizacoes-pedem-mais-agilidade-no-diagnostico-da-ame-no-pais) · [Cobertura do teste do pezinho](https://agenciagov.ebc.com.br/noticias/202406/ministerio-desenvolve-acoes-para-reestruturar-o-programa-nacional-de-triagem-neonatal) · [Fibrose cística, GBEFC](https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/cssf/apresentacoes-em-eventos/eventos-2026/20-05-2026-audiencia-publica-incorporacao-da-terapia-tripla-para-o-tratamento-da-fibrose-cistica/apresentacao-grupo-brasileiro-de-estudos-em-fibrose-cistica-gbefc/view) · [Quadro da OAB](https://www.oab.org.br/institucionalconselhofederal/quadroadvogados)
