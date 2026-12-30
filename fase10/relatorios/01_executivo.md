# Fase X: a infraestrutura de pesquisa do Atlas

*29 de dezembro de 2026. Integração das bases das Fases I a IX-B e do levantamento dos NatJus.*

O acervo agora responde a perguntas que cruzam bases. Uma **base mestra de medicamentos** liga duas áreas mantidas separadas: compras e licitações, e economia da saúde.

![Arquitetura dos dados](../figuras/arquitetura.png)

## O que a integração alcança

- **Compras:** 98,9% dos 953.350 registros têm princípio ativo identificado; em 93,8%, confirmado por duas evidências independentes. A formulação (ativo, concentração e forma) está confirmada do mesmo modo em 90,7%.
- **Licitações:** 97,0% dos registros têm princípio ativo.
- **CONITEC:** 731 das 804 recomendações de medicamentos têm vínculo que coincide com o da Fase II.
- **Produto exato:** só 37,6% das compras chegam à apresentação comercial. É o limite de qualquer análise por marca ou fabricante.

## O que ela não alcança

**Processos judiciais não informam o medicamento.** Não é possível ligar um processo a uma compra. Só as 12 mil decisões com texto têm medicamento; o resto se integra por tribunal, estado e ano.

## Achado exploratório principal

**Referência de preço defasada anda junto com pregão sem vencedor.** Quando o valor de referência fica abaixo do preço pago no trimestre anterior, 37% dos itens fracassam; quando fica acima, 13%.

![Pregões sem vencedor por nível do valor de referência](../figuras/referencia_fracasso.png)

A associação persiste no mesmo comprador, medicamento e mês, e some quando a referência é embaralhada. **Ainda não é prova de causa.** Vale para comprimidos e cápsulas.

## O que falta

Revisão humana dos vínculos, a começar pelos 228 itens com formulação ambígua.
