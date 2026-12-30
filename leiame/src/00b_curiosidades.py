"""Tabelas das curiosidades: remédios sem vencedor nos pregões e preço em dez anos. Lê fase10/atlas.duckdb."""
import duckdb, pathlib
R = pathlib.Path(__file__).resolve().parents[2]; D = R/"leiame/data"; c = duckdb.connect(str(R/"fase10/atlas.duckdb"), read_only=True)
c.sql("""select a.nome, count(*) itens, sum((sit='Deserto')::int)::int desertos, sum((sit='Fracassado')::int)::int fracassados, count(distinct unidadeOrgaoCodigoUnidade) compradores
 from compras.licitacoes join mestre.dim_ativo a using(id_ativo) where ordem_resultado=1 and mod='Pregão' and sit in('Homologado','Fracassado','Deserto') and status_ativo in('confirmado','provável') group by 1 order by (desertos+fracassados)/itens desc, 1""").df().to_csv(D/"pregoes_por_remedio.csv", index=False)
c.sql("""with k as (select id_formulacao f, id_ativo, un_norm, preco_real p, preco_real/fator_ipca pn, instituicao i, case when ano in(2015,2016) then 'a' when ano in(2025,2026) then 'b' end t from compras.aquisicoes_unicas
  where preco_real>0 and not extremo and alerta is null and tipo_valor not like 'ata%' and not judicial and comprador<>'Ministério da Saúde' and id_formulacao is not null and status_formulacao in('confirmada','provável')),
 r as (select f, un_norm, any_value(id_ativo) id_ativo, count(*) filter(t='a') n_2015_16, count(*) filter(t='b') n_2025_26, count(distinct i) filter(t='a') ia, count(distinct i) filter(t='b') ib, median(p) filter(t='a') p_2015_16, median(p) filter(t='b') p_2025_26 from k group by 1,2)
 select a.nome, d.conc, d.forma, un_norm unidade, n_2015_16, n_2025_26, round(p_2015_16,4) p_2015_16, round(p_2025_26,4) p_2025_26, round(100*(p_2025_26/p_2015_16-1),1) variacao_real_pct from r join mestre.dim_ativo a using(id_ativo) join mestre.dim_formulacao d on d.id_formulacao=f
 where n_2015_16>=15 and n_2025_26>=15 and ia>=8 and ib>=8 order by p_2025_26/p_2015_16 desc, 1, 2""").df().to_csv(D/"preco_dez_anos.csv", index=False)
