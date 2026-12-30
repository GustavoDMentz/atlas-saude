# Fase IX-A: quem recebe, quem controla e quanto custa

*Projeto Atlas, dezembro de 2026. Reais de 2026, salvo indicação.*

## Resposta curta
**O que sustenta o preço é a falta de concorrente, e nem sempre há patente por trás dela.** Quando só uma empresa fabrica, o governo paga 99% do teto legal; com mais de dez, 21%. Dos 26 medicamentos prioritários, 23 não têm concorrente com o mesmo princípio ativo no Brasil, e em 12 deles não localizei patente brasileira em vigor.

## As seis perguntas

| Pergunta | Resposta | Confiança |
|---|---|---|
| Quem recebe? | Entre os fabricantes, 10 grupos somam 48% das compras registradas de 2022 a 2026; 25 somam 77% | média |
| Quem controla a tecnologia? | Quase sempre um só grupo por medicamento; em 9 dos 26, a origem passou por outra empresa ou instituição | alta |
| Quanto custa desenvolver? | Só há valor atribuível ao produto em 4 casos, todos parciais: de US$ 62 mi a US$ 744 mi | baixa |
| Quanto custa fabricar? | Trikafta: cerca de US$ 5,7 mil por ano; Naglazyme: 14% da venda. Para a maioria, não há dado | varia |
| Quanto as empresas faturam? | Keytruda, US$ 31,7 bi em 2025; Trikafta, US$ 10,3 bi; Spinraza, US$ 1,5 bi | alta |
| O mercado é concentrado? | Visto por empresa, não; visto por medicamento, muito: 80% do gasto do Ministério é com remédio de um só fabricante | alta |

## O que mais importa
- **O Brasil paga menos que a tabela dos países ricos quando compra pelo Ministério.** A mediana é 29% abaixo das listas estrangeiras em 21 medicamentos. As listas escondem descontos sigilosos, então o Brasil pode não estar pagando menos que o preço real lá fora.
- **A tabela brasileira não é barata.** O Preço Fábrica está 14% acima da mediana estrangeira. A regra manda usar o menor preço externo na entrada, mas não acompanha as quedas posteriores.
- **Cinco importados passam por uma intermediária.** A Multicare vendeu R$ 6,4 bi em medicamentos da AstraZeneca/Alexion, da Vertex e da BioMarin. O valor que ela recebe não é receita do fabricante.
- **Trikafta:** a Vertex gastou US$ 18,5 bi em toda a sua pesquisa até o lançamento e vendeu US$ 63,8 bi em remédios para fibrose cística até 2024. O gasto é da empresa inteira, então é um teto.
- **Valor clínico explica parte do preço.** O custo sobe com o ganho em QALY, mas, para o mesmo ganho, um remédio de doença rara custa cerca de 36 vezes mais (15 a 82), em parte por serem tratamentos para a vida toda.
- **Elevidys saiu do mercado brasileiro.** O registro foi cancelado em agosto de 2026, a pedido da Roche.

## O que não se pode concluir
- Mercado concentrado não prova abuso. Preço alto em relação ao custo de fabricação não é margem de lucro.
- "Não localizei patente" não é o mesmo que "não existe patente": li as famílias principais, não todas.
- Compra registrada não é pagamento. O caso extremo é o Zolgensma: R$ 2,5 bi homologados em 2025 para 385 doses, enquanto a Novartis inteira recebeu do Ministério R$ 3,0 bi de 2021 a 2026.

## Para a Fase IX-B
A base `base_ix_b_medicamentos.csv` e a `compras_limpa.parquet` já trazem preço, volume, fabricante, concorrência, patente e referência externa. A IX-B não precisa coletar de novo.
