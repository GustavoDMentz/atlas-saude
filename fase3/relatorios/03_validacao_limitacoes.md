# Validação, qualidade e inventário de limitações, Fase III

## 1. Validação
| Extração | Amostra | Resultado |
|---|---|---|
| TJDFT: pedido concedido ou negado | 40 acórdãos do lote de teste, lidos antes de ver a classificação | 30/30 corretos; 7 de 37 sem classificação |
| TJDFT: conclusão do NatJus | idem | 17/18 corretos; 6 de 24 sem classificação |
| Situação e prazo de patentes | 14 patentes sorteadas; 9 com página lida | 9/9 coerentes com os despachos do INPI. É releitura da mesma fonte, não fonte independente |
| STJ: menções a temas e órgãos | até 5 trechos por termo, lote de teste | 35 de 35 trechos confirmam a menção; vários são citação padronizada das teses, não análise do caso |
| Famílias de patentes | 59 publicações-semente, título e titular lidos | duas trocadas após a leitura |

Desenvolvimento e teste foram separados por hash, e as regras, congeladas antes da leitura. Houve um só leitor. Acerto de 30 em 30 é compatível com precisão real a partir de cerca de 88%. A leitura dos despachos do INPI **não** teve validação independente: a Revista da Propriedade Industrial recusou o download.

## 2. Fontes
| Fonte | Situação |
|---|---|
| DataJud (CNJ) | 33 de 33 tribunais, só contagens agregadas; chave pública do CNJ |
| STJ, dados abertos | 109 dias sorteados |
| TJDFT, API de jurisprudência | 6.531 acórdãos; nomes mascarados |
| Painel do e-NatJus | Totais lidos em 23/12/2026 |
| e-NatJus, notas individuais | **Não obtidas**: reCAPTCHA |
| STF, portal | **Recusou acesso** (403); usados documentos de TJSC, TRF3, TJMG, TJES e CNJ |
| INPI, busca e RPI | **Não obtidas** (403) |
| Google Patents | Lido com pausas; houve limite de requisições |
| Orange e Purple Book | Consultados para seleção; datas dos EUA não usadas |
| AGU, TCU, secretarias | Não coletados |

## 3. Resultados negativos ou inconclusivos
- Judicialização prévia não se associou a decisão favorável da CONITEC.
- O efeito dos Temas 6 e 1234 no **volume** de ações não foi identificado: o teste com data falsa varia tanto quanto o real.
- O degrau nas concessões do TJDFT em setembro de 2024 não é estatisticamente claro, porque já havia queda.
- O STJ quase não discute mérito clínico.
- Não foi possível separar inovação de extensão comercial com dados públicos.

## 4. Problemas de dados
- Parte dos tribunais grava a data de ajuizamento em formato que vira "ano 2608"; os dois formatos foram somados.
- Desde 2022, tribunais usam subcódigos de assunto sozinhos. A primeira coleta os omitia e foi refeita.
- A base da Anvisa não traz a data do primeiro registro de forma confiável.
- Dois registros idênticos de 136 unidades de delandistrogeno, com 5 dias de diferença (R$ 2,0 bi cada), provavelmente são duplicata. Só um entrou nas projeções. **Isso também afeta a Fase II**, que somou os dois.
- O mascaramento de nomes é automático e pode falhar. Os 213 arquivos do TJDFT foram regravados após reforço do filtro; no manifesto, vale o último hash de cada arquivo. Os originais com nomes não foram guardados, por privacidade.

## 5. Questões em aberto
- Quanto da queda nas concessões vem de pedidos diferentes, e não de critérios diferentes?
- Quem deixou de obter o medicamento e com que consequência clínica?
- Por que demoram anos entre o fim da patente e o primeiro concorrente: registro, preço, processo judicial ou escala?
- Há outras patentes brasileiras que bloqueiem nivolumabe, daratumumabe ou secuquinumabe?

## 6. Próximos passos
1. Pedir ao CNJ, pela Lei de Acesso à Informação, as notas do e-NatJus sem dados pessoais.
2. Repetir a leitura de acórdãos em outros tribunais com API aberta, com dois leitores.
3. Conferir no INPI as patentes dos dez maiores itens da projeção.
