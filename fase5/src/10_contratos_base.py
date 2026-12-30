"""Contratos do MS com requisitante da área de judicialização (JUD). Valor CONTRATADO, não pago. Remove excluídos e versões repetidas do item."""
from c5 import *; import pandas as pd
P = BR/"contratos_ms"; ler = lambda k: pd.DataFrame([x for f in P.glob(k+"_*.json") for x in json.loads(f.read_text())["resultado"]])
c, i = ler("1"), ler("2"); c = c[~c.contratoExcluido.fillna(False)].sort_values("dataHoraInclusao").drop_duplicates("numeroControlePncpContrato", keep="last"); i = i[~i.contratoExcluido.fillna(False) & ~i.contratoItemExcluido.fillna(False)]
i = i.sort_values("dataHoraInclusao").drop_duplicates(["numeroControlePncpContrato","numeroItem","codigoItem","quantidadeItem","valorUnitarioItem"], keep="last")
c["jud"] = c.unidadesRequisitantes.fillna("").str.upper().str.contains("JUD") | c.objeto.fillna("").map(sa).str.contains("judicia"); c["ano"] = c.dataVigenciaInicial.str[:4].astype(int); c["sem_req"] = c.unidadesRequisitantes.fillna("").str.strip().eq("")
print(c.groupby("ano").agg(n=("jud","size"), sem_requisitante=("sem_req","mean"), jud=("jud","sum")).round(2).to_string())
k = "numeroControlePncpContrato"; m = i.merge(c[[k,"jud","ano","valorGlobal","objeto","unidadesRequisitantes"]].rename(columns={"valorGlobal":"vg"}), on=k, how="inner"); j = m[m.jud].copy()
som = j.groupby(k).agg(itens=("valorTotalItem","sum"), vg=("vg","first")); som["razao"] = som.itens/som.vg; print("contratos jud", int(c.jud.sum()), "com itens", len(som), "soma itens = valor global (±2%)", round(float(som.razao.between(.98,1.02).mean()),3)); 
j["valor"] = j.valorTotalItem*(j[k].map(1/som.razao.clip(lower=1)))   # nunca passar do valor global
j["farmaco"] = j.descricaoIitem.map(sa).str.split(",| - | concentr| compos").str[0].str.strip().str.replace(r"\s+"," ",regex=True)
c[c.jud].drop(columns=["nomeOrgao"]).to_csv(D5/"contratos_judiciais_ms.csv", index=False); j[[k,"ano","farmaco","descricaoIitem","codigoItem","quantidadeItem","valorUnitarioItem","valorTotalItem","valor","nomeRazaoSocialFornecedor","nomeModalidadeCompra","unidadesRequisitantes","dataVigenciaInicial"]].to_csv(D5/"contratos_judiciais_itens.csv", index=False)
print((c[c.jud].groupby("ano").valorGlobal.sum()/1e6).round(1).to_dict(), "itens", (j.groupby("ano").valor.sum()/1e6).round(1).to_dict())
t = j.pivot_table(index="farmaco", columns="ano", values="valor", aggfunc="sum").fillna(0)/1e6; t["total"] = t.sum(axis=1); t = t.sort_values("total", ascending=False); t.round(2).to_csv(D5/"contratos_judiciais_farmaco.csv"); print(t.head(30).round(1).to_string()); print("top10", round(float(t.total.head(10).sum()/t.total.sum()),3), "farmacos", len(t)); f = j.groupby("nomeRazaoSocialFornecedor").valor.sum().sort_values(ascending=False)/1e6; print(f.head(10).round(0).to_dict())
