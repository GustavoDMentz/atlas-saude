"""Séries de contexto: PIB per capita nominal (IBGE/SIDRA 6784, var 9812) e IPCA mensal (BCB/SGS 433)."""
import requests, pandas as pd, hashlib, datetime as dt
from comum import *
d = ACERVO / "externo"; d.mkdir(exist_ok=True); reg = []
def pega(nome, u):
    r = requests.get(u, timeout=60, headers={"User-Agent": UA}); r.raise_for_status(); (d / nome).write_bytes(r.content)
    reg.append(dict(arquivo=f"externo/{nome}", url=u, sha256=hashlib.sha256(r.content).hexdigest(), bytes=len(r.content), coletado_em=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))); return r.json()
j = pega("ibge_sidra6784_pib_per_capita.json", "https://apisidra.ibge.gov.br/values/t/6784/n1/all/v/9812/p/all")
p = pd.DataFrame(j[1:])[["D3C", "V"]]; p.columns = ["ano", "pib_pc"]; p = p[p.pib_pc.str.match(r"^\d")].astype(float); p.ano = p.ano.astype(int)
j = pega("bcb_sgs433_ipca.json", "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/2011&dataFinal=31/12/2026")
c = pd.DataFrame(j); c["data"] = pd.to_datetime(c.data, dayfirst=True); c["ind"] = (1 + c.valor.astype(float) / 100).cumprod()
c["fator"] = c.ind.iloc[-1] / c.ind; c[["data", "fator"]].to_csv(DADOS / "ipca_fator.csv", index=False); p.to_csv(DADOS / "pib_per_capita.csv", index=False)
pd.DataFrame(reg).to_csv(DADOS / "manifesto_externo.csv", index=False)
print(p.tail(15).to_string()); print("IPCA até", c.data.max(), "fator 2012-01:", c.fator.iloc[12])
