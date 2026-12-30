"""Matriz origem-destino: em cada ato x fonte, quanto cada rubrica cortada pode ter financiado o plano judicial (4705/0004).
Limites de identificação: max=min(corte, reforço judicial); min=max(0, judicial+corte-total de cortes). Proporcional = hipótese. Exata quando min=max."""
from c7 import *; import pandas as pd
a = pd.read_parquet(D7/"alteracoes.parquet"); a["ac"] = a.acao.str[:4]; a["po"] = a.plano_orcamentario.str[:4]; a["f"] = a.fonte.str[:4]
A = a[(a.ac=="4705")&(a.po=="0004")]; R = []
for (y, inst, n, dt_), _ in A.groupby(["ano","tipo_instrumento_legal","numero_documento","data_publicacao_instrumento_legal"]):
    z = a[(a.ano==y)&(a.tipo_instrumento_legal==inst)&(a.numero_documento==n)&(a.data_publicacao_instrumento_legal==dt_)]
    for f, w in z.groupby("f"):
        g = w.assign(acao=w.acao.str[:4].map(w.drop_duplicates("ac").set_index("ac").acao)).groupby(["orgao","ac","po"]).agg(liq=("liq","sum"), acao=("acao","first"), plano_orcamentario=("plano_orcamentario","first")).reset_index(); jm = g.ac.eq("4705")&g.po.eq("0004")
        J = g[jm].liq.sum()
        if abs(J) < 1: continue
        o = g[~jm & (g.liq*J < 0)]; T = o.liq.abs().sum(); mesma = g[~jm & (g.liq*J > 0)].liq.abs().sum()
        for r in o.itertuples():
            c = abs(r.liq); R.append(dict(ano=y, ato=f"Portaria {n}", instrumento=inst, data=dt_, fonte=f, sentido="reforço" if J>0 else "retirada", judicial=abs(J), orgao=r.orgao, acao=r.acao, plano=r.plano_orcamentario, contrapartida=c, total_contrapartidas=T, minimo=max(0, abs(J)+c-max(T, abs(J)+mesma)), maximo=min(c, abs(J)), proporcional=abs(J)*c/max(T, abs(J)+mesma), saldo_fonte=round(T-abs(J)-mesma)))
r = pd.DataFrame(R); r.to_csv(D7/"origem_destino.csv", index=False)
for k, g in r.groupby(["data","ato","fonte","sentido"]):
    print("\n", k, f"judicial {g.judicial.iloc[0]/1e6:.1f} mi | contrapartidas {g.total_contrapartidas.iloc[0]/1e6:.1f} | saldo {g.saldo_fonte.iloc[0]/1e6:.1f}")
    print(g.sort_values("contrapartida", ascending=False).head(7).assign(acao=lambda d:d.acao.str[:55], plano=lambda d:d.plano.str[:40])[["acao","plano","contrapartida","minimo","maximo","proporcional"]].round(-5).to_string(index=False))
s = pd.read_parquet(D7/"execucao_fns.parquet"); V=["dini","datual","emp","liq","pago"]
print(s[s.ac.isin(["20YE"])].groupby(["ano","poc"])[V].sum().div(1e6).round(0).to_string())
print(s[s.ac.isin(["20AE","4705"])&s.ano.between(2021,2026)].groupby(["ac","ano","poc"])[V].sum().div(1e6).round(0).to_string())
