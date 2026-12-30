"""Etapa 3b: preço por dose de vacina (item do contrato x objeto do contrato, MS) e preços de insumos nas compras públicas 2025-26."""
from c7 import *; import pandas as pd
P = pathlib.Path("/mnt/dados_linux/datasets/atlas/fase5/bruto/contratos_ms"); L, C = [], []
for f in P.glob("2_*.json"): L += json.loads(f.read_text()).get("resultado", [])
for f in P.glob("1_*.json"): C += json.loads(f.read_text()).get("resultado", [])
i, c = pd.DataFrame(L), pd.DataFrame(C); k = ["numeroContrato", "niFornecedor"]
i = i[~i.contratoItemExcluido.eq(True) & ~i.contratoExcluido.eq(True)]
i = i.merge(c.drop_duplicates(k)[k+["objeto"]], on=k, how="left"); t = (i.descricaoIitem.fillna("")+" "+i.objeto.fillna("")).map(sa)
v = i[t.str.contains("vacina") & ~t.str.contains("veterinar|armazena|transporte")].copy(); v["ano"] = v.dataVigenciaInicial.str[:4].astype(int)
R = [("covid","Covid-19"),("influenza","Influenza"),("dengue","Dengue"),("hpv|papiloma","HPV"),("hepatite b","Hepatite B"),("hepatite a","Hepatite A"),("varicela","Varicela"),("raiva","Raiva humana"),("acwy","Meningocócica ACWY"),("meningo","Meningocócica C"),("sincicial","VSR (gestante)"),("pneumo","Pneumocócica 13"),("difteria","DTP acelular")]
v["vacina"] = [next((n for p, n in R if re.search(p, sa(str(o)+" "+str(d)))), None) for o, d in zip(v.objeto, v.descricaoIitem)]
v = v.drop_duplicates(k+["numeroItem","quantidadeItem","valorUnitarioItem"]); v["quantidadeItem"] = v.quantidadeItem.astype(float); v.to_csv(D7/"vacinas_contratos.csv", index=False)
g = v[v.ano.ge(2023)&v.vacina.notna()].groupby("vacina").apply(lambda x: pd.Series(dict(doses_mi=x.quantidadeItem.sum()/1e6, valor_mi=x.valorTotalItem.sum()/1e6, preco_dose=x.valorTotalItem.sum()/x.quantidadeItem.sum(), minimo=x.valorUnitarioItem.min(), maximo=x.valorUnitarioItem.max(), ultimo=x.sort_values("dataVigenciaInicial").valorUnitarioItem.iloc[-1], anos=f"{x.ano.min()}-{x.ano.max()}", n=len(x)))); g.to_csv(D7/"preco_vacinas.csv"); print(g.to_string())
print(v[v.vacina.isna()&v.ano.ge(2022)][["numeroContrato","quantidadeItem","valorUnitarioItem","objeto"]].to_string())
a = pd.read_parquet(D2/"aquisicoes.parquet", columns=["descricao","un_norm","preco","qtd","ano","judicial_texto","tipo_compra","preco_real","valor_suspeito","esfera"]); a = a[a.ano.ge(2025)&~a.valor_suspeito.fillna(False).astype(bool)]; d = a.descricao.map(sa); O = []
for n, p in {"Insulina NPH, frasco 10 mL":"insulina.*nph.*100 ?ui/ml", "Insulina regular, frasco 10 mL":"insulina.*regular.*100 ?ui/ml","Amoxicilina 500 mg, cápsula":"^amoxicilina,? .*500 ?mg(?!.*clavul)","Losartana 50 mg, comprimido":"losartana.*50 ?mg(?!.*hidroc)","Metformina 850 mg, comprimido":"metformina.*850 ?mg","Azitromicina 500 mg, comprimido":"azitromicina.*500 ?mg","Dolutegravir 50 mg, comprimido":"dolutegravir.*50 ?mg(?!.*lamiv)","Trastuzumabe, frasco":"trastuzumabe(?!.*(entans|derux))","Benzilpenicilina benzatina 1,2 mi UI":"benzilpenicilina.*benzatina.*1\.?200"}.items():
    x = a[d.str.contains(p)]; 
    if len(x): O.append(dict(item=n, n=len(x), un=x.un_norm.mode().iat[0] if x.un_norm.notna().any() else "", p25=x.preco.quantile(.25), mediana=x.preco.median(), p75=x.preco.quantile(.75), ponderado=(x.preco*x.qtd).sum()/x.qtd.sum(), desc=x.descricao.mode().iat[0][:80]))
o = pd.DataFrame(O); o.to_csv(D7/"preco_insumos.csv", index=False); print(o.to_string())
