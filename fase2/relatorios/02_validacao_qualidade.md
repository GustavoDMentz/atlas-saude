# Validação e qualidade, Fase II
## Vínculos conferidos por leitura
Amostras sorteadas (sementes 77 e 78) e lidas uma a uma. Um único leitor, sem segundo avaliador.

| Vínculo | Corretos | Precisão | IC 95% (Wilson) | Cobertura |
|---|---|---|---|---|
| Compra–CMED (fármaco, dose, unidades por embalagem) | 60/60 | 100% | 94–100% | 37% das compras |
| CONITEC–CATMAT, princípio ativo | 58/60 | 97% | 89–99% | 744 de 804 recomendações |
| CONITEC–CATMAT, mesma tecnologia exata | 51/60 | 85% | 74–92% | idem |

Os dois erros (micofenolato de sódio com citrato de sódio; hidróxido com acetato de alumínio) foram corrigidos depois da medição. Os outros sete são componentes de associações ou outra forma farmacêutica.

## Problemas encontrados nas fontes
| Problema | Evidência | Tratamento |
|---|---|---|
| Marca "judicial" apagada no BPS de dados abertos | 2020: 4.283 compras judiciais na planilha antiga, 0 na nova | 12.340 marcas recuperadas por chave exata; o que não pôde ser verificado virou desconhecido |
| Quantidades impossíveis | 2,2 milhões de seringas em um hospital; 250 milhões de frascos em um município pequeno | 183 registros fora das somas |
| Preços fora de escala | 3,0% dos registros a mais de 10× da mediana, com 57% do valor declarado | Excluídos das análises de preço e valor |
| Preço da caixa lançado como unidade | 1,5% dos comparáveis | Classe própria |
| Duplicidade entre sistemas | 4.272 itens do Compras.gov.br já no BPS; 5.939 repetidos no BPS | Removidos |
| Dispensas repetidas na API | 32.474 linhas, 10.988 itens únicos | Só itens únicos |

## Fontes não obtidas
- **Portal da Transparência antes de 2024:** passou a exigir CAPTCHA, que não foi contornado.
- **Pregões do Ministério antes de 2021:** o serviço não respondeu em tempo útil. O preço centralizado anterior a 2021 vem só de dispensas.
- **PNCP e contratos na íntegra:** não coletados.

## Escolhas que afetam resultados
- Teto com ICMS de 18% para todos: em estados com alíquota diferente, a classificação perto do limite pode mudar.
- PMVG aplicado a compras judiciais e a itens com CAP; PF nas demais. Com o mesmo teto (PF), 12,8% das judiciais e 9,5% das administrativas passam de 1,05×.
- Excluir preços a mais de 10× da mediana reduz a dispersão medida.
- "Sem decisão da CONITEC" inclui medicamentos antigos, já fornecidos antes de 2012.
- Todos os arquivos da Fase I continuam idênticos (`data/fase1_arquivos.sha256`).
