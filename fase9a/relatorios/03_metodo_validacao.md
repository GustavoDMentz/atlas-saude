# Método, validação e limites

## O que foi feito
- **Grupos econômicos:** regras por nome, corrigidas por raiz de CNPJ. Conferi os 60 maiores fornecedores na Receita Federal, o que corrigiu cinco grupos (Bergamo, Biohosp, Dupatri, Prodiet e Inovamed). Uma amostra de 45 atribuições, sorteada com peso pelo valor, não mostrou erro; a leitura foi minha, então não é independente.
- **Fabricante:** 90% do valor tem fabricante identificado, por declaração, marca, fornecedor ou tecnologia.
- **Patentes:** leitura das famílias no Google Patents com os despachos do INPI. Descartei quatro documentos de partida que tratavam de outro produto.
- **Preços:** cada valor tem fonte, tipo e data. O preço dos Estados Unidos é o limite do Medicare dividido por 1,06.
- **Testes:** `testes/testes.py`, 23 verificações.

## Erros que encontrei e corrigi
1. A marca de compra judicial estava invertida: o texto "False" era lido como verdadeiro. Afetava só os recortes judiciais.
2. Elevidys e outra ata estavam lançados em dobro (R$ 2,4 bi).
3. Unidades trocadas em risdiplam, Zolgensma e Brineura na lista da CMED.
4. Margens de Sarepta, Ionis e Johnson & Johnson vinham de rubricas parciais; foram retiradas.

## Divergências com fases anteriores
- **Fase III:** dizia não haver membro brasileiro para mepolizumabe e vosoritida. Há: a do mepolizumabe venceu em 2015 e a da vosoritida vale até 2030. A fase congelada não foi alterada.
- **Fase II:** a soma bruta de compras não mede gasto; aqui restam R$ 185 bi de R$ 582 bi.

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
| Efeito de doença rara (cerca de 36 vezes) | média; 30 avaliações | com o intervalo |

## O que ficou de fora
- **Pagamentos antes de 2014:** não coletados. A comparação entre pago e registrado usa só 2021 a 2026, porque as compras registradas têm lacunas de 2017 a 2019.
- **Empenhado e liquidado por medicamento**, e pagamentos de estados e municípios por empresa.
- **Fabricante do princípio ativo:** não verificado em documento.
- **CADE e CVM:** a busca só trouxe o caso do sofosbuvir, sem decisão confirmada. Não consultei a CVM.
- **CORDIS, USPTO e Espacenet** não foram consultados. A busca no NIH é por nome do remédio e mede pesquisa posterior, não o financiamento da descoberta; por isso não a usei como tal.
- **Vendas mundiais** de Evrysdi, Imfinzi, Lynparza, Replagal e Crysvita são parciais.
- **Notícia usada como fonte:** cancelamento do Elevidys, aporte da Fundação de Fibrose Cística e valor do NIH para AME.
