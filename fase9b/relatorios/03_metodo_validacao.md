# Método, validação e limites

## Integridade
Fases I a IX-A conferidas por hash, sem alteração. A IX-A foi congelada antes do fechamento desta fase; a IX-B começou enquanto terminava a coleta de pagamentos da IX-A, que não alimenta estes cálculos.

## Métodos
- **Preços:** logaritmo do preço real, efeito fixo de apresentação e ano, erro agrupado por apresentação.
- **Entrada:** imputação. Efeitos de item e ano são ajustados só em observações sem concorrente; o efeito é o observado menos o previsto. Intervalo por 300 reamostragens de substâncias.
- **QALY:** custo incremental = parte fixa + parte do remédio × preço novo ÷ preço do modelo. Nunca multipliquei a razão inteira.
- **Projeções:** Fase VII para a judicialização e Fase VIII para as 11 doenças. Estratégias entram como fator de preço, com implantação em três anos. Preço menor só age nos 64% pagos por estados e municípios.

## Premissas minhas (SUP)
- Queda com concorrentes nas projeções: 10% a 50%, centro 31%.
- Parte do gasto judicial que ganha concorrente até 2035: 10% a 40%.
- Renegociação: ritmo observado entre os quartis, por até dez anos; metade do ritmo na judicialização.
- Falhas das terapias gênicas: cenários de 0 a 30% ao ano.

## Auditoria
- **Leitura de 40 pares sorteados** Ministério × demais: apresentação e unidade coincidem em 40. Em 3 (omalizumabe, burosumabe 10 mg e bosentana), o preço sugere cadastro trocado. Leitura minha, não independente.
- **Fiocruz** foi retirada da base descentralizada depois da primeira rodada.
- **Suspeita descartada:** os preços muito baixos do Ministério não eram erro de unidade; repetem-se por vários anos.
- **Testes automáticos:** `testes/testes.py`.

### Sensibilidade
|Amostra|Ministério|Judicial|Dobrar o volume|
|---|---|---|---|
|central (corte 20x)|-13,9%|12,2%|-4,5%|
|corte 5x|-12,7%|8,2%|-3,9%|
|corte 2x|-7,6%|0,3%|-2,3%|
|sem atas de registro|-4,5%|15,3%|-4,4%|
|≥10 compras no item-ano|-12,4%|14,5%|-4,5%|

**Duas conclusões são frágeis.** A vantagem do Ministério líquida de volume depende das atas de registro, que são preço-teto. E o prêmio judicial some quando se cortam preços a mais de 2 vezes da mediana: ele vem de poucas compras muito caras.

## Divergências com fases anteriores
- **Prêmio judicial:** a Fase V achou 16% com o mesmo volume; aqui são 13%, com base mais limpa.
- **Onze doenças:** R$ 95 bi e R$ 118 bi diferem só pela concorrência suposta.
- Nada foi alterado retroativamente.

## O que ficou de fora
- **Número de participantes e propostas válidas, aditivos, multas e atrasos:** a API não informa.
- **Licitações de maio a setembro de 2026:** quase vazias na origem. Itens anteriores à Lei 14.133 não entram.
- **Tributação, frete e prazo:** não constam do registro de compra.
- **Resultado do acordo do Zolgensma e avaliação final do piloto da nusinersena:** não encontrei publicados.
- **Espanha, França e Alemanha:** não achei cláusulas em fonte oficial.
- **Economia por município:** a base permite por estado e tipo de comprador; ver o painel.

## O que pode ser publicado
| Resultado | Força |
|---|---|
| Queda após a entrada de concorrentes | alta, com o intervalo |
| Falhas em pregão por número de fabricantes | alta como descrição |
| Preço do Ministério menor no mesmo item | alta como descrição; imposto não separado |
| Vantagem do Ministério líquida de volume | baixa |
| Economia com precedente | média |
| Centralização de tudo e projeções | cenário; não citar como previsão |
