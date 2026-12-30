# Relatório de qualidade, cobertura e limitações

## 1. Cobertura do acervo
| classe | inventariados | tentados | arquivos | hash_ok | MB | conteudo_unico |
|---|---|---|---|---|---|---|
| contribuicoes_cp | 1816 | 0 | 0 | 0 | 0.0 | 0 |
| imagem | 1626 | 0 | 0 | 0 | 0.0 | 0 |
| relatorio_sociedade | 1235 | 0 | 0 | 0 | 0.0 | 0 |
| noticia | 1226 | 0 | 0 | 0 | 0.0 | 0 |
| relatorio_final | 1212 | 1212 | 1191 | 1191 | 3022.4 | 1178 |
| portaria | 978 | 978 | 957 | 957 | 335.9 | 921 |
| relatorio_preliminar | 974 | 0 | 0 | 0 | 0.0 | 0 |
| consulta_publica_dou | 940 | 0 | 0 | 0 | 0.0 | 0 |
| outra_midia | 786 | 0 | 0 | 0 | 0.0 | 0 |
| pagina | 760 | 0 | 0 | 0 | 0.0 | 0 |
| protocolo | 571 | 0 | 0 | 0 | 0.0 | 0 |
| ata_reuniao | 508 | 0 | 0 | 0 | 0.0 | 0 |
| dossie | 284 | 84 | 80 | 80 | 297.6 | 79 |
| relatorio_traduzido | 85 | 0 | 0 | 0 | 0.0 | 0 |
| planilha_oficial | 47 | 47 | 47 | 47 | 5.7 | 44 |
| diretriz_metodologica | 35 | 35 | 34 | 34 | 124.6 | 33 |
| legislacao | 31 | 31 | 31 | 31 | 4.3 | 26 |
| limiar | 11 | 11 | 11 | 11 | 21.3 | 8 |

`tentados` = 0 indica classe inventariada (URL registrada) e **não baixada**: contribuições de consulta pública (contêm dados de pessoas), relatórios preliminares e para a sociedade, atas, protocolos, notícias e imagens. Tentados sem arquivo são, em geral, pastas do portal.

## 2. Problemas encontrados nas fontes oficiais
- **Planilhas sobrescritas sem versão.** 18 instantâneos da planilha de recomendações foram comparados. O arquivo com nome de 15/06/2026 traz portarias até 19/08/2026. Linhas têm redação e chaves alteradas entre versões.
- **Relatórios finais em pastas erradas:** o bloco nº 532–573 de 2020 está em "consultas/relatorios" e parte de 2012–2015 em "artigos_publicacoes".
- **HTML com status 200:** o portal devolveu páginas no lugar de PDFs de forma intermitente; por isso existe `02b_repescar.py`.
- **Sitemap instável:** uma leitura trouxe 5.005 URLs prefixadas por um endereço interno de proxy; o inventário agora as normaliza e arquiva o sitemap bruto.
- **6 linhas** têm ANO diferente do ano da data de publicação; ficam marcadas em `ano_divergente`.
- **Contagens que não batem:** o documento de limiar orçamentário de 2026 conta 344 análises de medicamentos em 2020–2024, com 38,2% favoráveis; a planilha oficial, no mesmo recorte, tem 276 linhas e 48,9%. As unidades de contagem parecem diferir; não foi possível reconciliar.

## 3. Validação da extração
**Leitura manual (lote B):** 25 relatórios sorteados por período. As regras foram congeladas (hash em `data/regras_congeladas_antes_lote_B.sha256`) antes da leitura.

| Parâmetro | Corretos | Errados | Perdidos | Precisão | Sensibilidade |
|---|---|---|---|---|---|
| Horizonte temporal | 6 | 0 | 1 | 100% | 86% |
| Impacto no 1º ano | 10 | 1 | 0 | 91% | 100% |
| Impacto em 5 anos | 9 | 4 | 0 | 69% | 69% |
| RCEI por ano de vida | 4 | 0 | 1 | 100% | 80% |
| RCEI por QALY | 8 | 0 | 0 | 100% | 100% |
| Recomendação inicial | 11 | 0 | 2 | 100% | 85% |

Na versão congelada, RCEI por QALY tinha 8 corretos e 1 falso (o próprio limiar de R$ 40 mil lido como RCEI), precisão de 89%. Depois foram feitas só duas correções: excluir valores idênticos aos limiares e valores de impacto acima de R$ 110 bi. A tabela mostra a versão atual, portanto levemente otimista. Com 25 relatórios, os intervalos são largos: 8 acertos em 8 são compatíveis com precisão real a partir de cerca de 63%.

**Referência externa:** dos 45 valores do Anexo A do relatório oficial de limiares (2022), 76% foram recuperados entre os que têm possível relatório no acervo. As perdas se concentram em relatórios antigos com tabelas em imagem ou formato livre.

## 4. Limitações por variável
| Variável | Uso recomendado |
|---|---|
| Decisão, data, tipo, origem | Confiável (planilhas oficiais) |
| RCEI por QALY, níveis 1 a 3 | Bom para análise agregada; conferir a página antes de citar um caso |
| Impacto em 5 anos | Só ordem de grandeza |
| Recomendação inicial | Boa quando presente |
| Modelo, tipo de análise, sensibilidade, certeza da evidência | Indica menção no texto, não validada à parte nem atribuída a demandante ou parecerista |
| Valores de nível 4 (corpo do relatório) | Evitar |

## 5. O que não foi feito
- A base de Curado e Silva (Mendeley, 10.17632/ytybvjj3br.1) não foi usada: o download direto tem bloqueio anti-robô. Baixada manualmente, serviria de terceira validação.
- Dossiês e portarias foram arquivados, mas não minerados. PDFs sem camada de texto não passaram por OCR.
- Não houve segundo leitor independente na validação manual.
