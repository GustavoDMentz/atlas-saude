# Fase X: decisões metodológicas (registro cronológico)
1. **Fases I a IX-B e IV-B são só lidas.** Tudo é gravado em `fase10/` e `datasets/atlas/fase10/`. Nada é commitado nem enviado.
2. **Duas áreas separadas**: `saude` (CONITEC, judicialização, QALY, patentes, NatJus) e `compras` (aquisições, licitações, CMED). Só se ligam pela base `mestre`.
3. **Princípio ativo = fração ativa.** Sal simples sai da chave e fica em coluna própria. Éster de depósito, tipo de insulina humana e forma de liberação distinguem a formulação. Pró-fármacos (mofetila, disoproxila, medoxomila) e conjugados (deruxtecana) são ativos à parte.
4. **Associação nunca equivale ao componente isolado.** A chave é o conjunto ordenado dos componentes.
5. **Vínculo CATMAT -> ativo exige duas evidências para ser "confirmado":** texto do catálogo e registro Anvisa digitado nas compras. Uma só evidência = "provável"; conflito = "ambíguo".
6. **Sinônimos em `farmaco.ALIAS`** foram decididos por revisão de casos feita por IA. Simeticona = dimeticona e origem da heparina são os mais discutíveis; pedem revisão humana.
7. **ATC (4º nível, OMS)** vem do VigiMed/Anvisa, não de tabela da OMS. A classe da CMED é EphMRA e não equivale à ATC. O Wikidata recusou a consulta (erro 429) e não foi usado. A lista da DCB não foi obtida em formato estruturado; a grafia da CMED é usada como aproximação.
8. **Registro na compra:** a base limpa da IX-A não trazia o registro. Ele foi reanexado pela chave natural (item, data, CNPJ, instituição, quantidade, preço), só quando ela aponta um único registro.
9. **DuckDB com visões:** os fatos grandes continuam nos Parquet originais; o banco guarda dimensões, pontes e tabelas pequenas. Os caminhos são absolutos: mover o projeto exige rodar `src/06_duckdb.py` de novo.
10. **Processos do DataJud não trazem o medicamento.** Não há vínculo processo-compra nem processo-medicamento; só decisões com texto têm medicamento. A integração com compras é agregada (medicamento, UF, ano).
11. **Leitura por IA de vínculos CATMAT (não é validação humana).** Amostra 1 (semente 20261229, n=100): 2 erros de ativo, 7 de forma; corrigidos e transformados em teste. Amostra 2 (semente 4117, n=100, após a correção): 0 erros de ativo, 2 de concentração (insulina em pré-mistura, dienogeste), 1 de forma. A concordância de 98,1% com o registro é otimista: regras foram ajustadas vendo parte dos casos.
12. **Formulação "confirmada" sozinha enviesa preços** (diferença padronizada de 0,92 no log do preço): comprimidos sem forma declarada ficam em "provável". Usar confirmada + provável (0,15) ou declarar a restrição.

## Segunda versão (revisão aprofundada)
13. **Auditoria do conjunto inteiro** no lugar de amostras pequenas: componentes, registro, fusões, separações, CONITEC, demais nomes e preço.
14. **Formulação "confirmada" passou a exigir o registro da Anvisa** (3 ou mais compras, 60% coerentes). A regra anterior bastava-se com o texto. A decisão 12 está superada.
15. **Variante** (éster de depósito, tipo de insulina humana, lipossomal, magnésico) é procurada em toda a descrição e separa formulações.
16. **Concentrações equivalentes:** tolerância de 3%; total x por ml pelo volume; soma em associações. Razões sal/base conhecidas (`farmaco.RAZ`) só valem com apoio do registro e ficam como "provável".
17. **Ativo ambíguo não recebe formulação.**
18. **Amostra final:** 467 itens inéditos após congelar as regras (`regras_congeladas_f10.sha256`). Ativo confirmado 0/250, provável 2/150, 4 erros de forma e 1 de concentração em item sem par. Os erros foram corrigidos depois; as taxas não foram reestimadas.
19. **Coluna `alerta`** marca unidade incompatível com a forma e preço fora de 0,01 a 10 vezes o teto. As linhas não são excluídas.

20. **Compras repetidas entre BPS e Compras.gov:** mesmo ativo, UF, quantidade, preço (0,5%) e raiz do CNPJ do fornecedor, até 120 dias, um para um. Marca-se a linha do Compras.gov; nada é apagado. Com datas deslocadas em 365 dias, o valor dos pares cai de R$ 2,54 bi para R$ 34 mi. Pares com fornecedor diferente ficam como "possível" e não são retirados.
21. **BPS igual a ata:** quando o par no Compras.gov é uma ata de registro de preços, o valor do BPS pode ser o teto da ata, e não compra efetiva (`coincide_com_ata`).
