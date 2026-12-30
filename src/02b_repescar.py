"""Repete URLs que devolveram HTML com status 200 (resposta transitória do portal). O manifesto recebe nova linha; vale a última por URL."""
import sys, importlib, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from comum import *
c = importlib.import_module("02_coletar")
m = pd.read_csv(DADOS / "manifesto.csv").drop_duplicates("url", keep="last"); u = m[m.arquivo.isna()].url; i = pd.read_csv(DADOS / "inventario_urls.csv"); i = i[i.url.isin(u)]
with ThreadPoolExecutor(4) as ex: r = list(ex.map(c.baixar, list(i.itertuples())))
print(len(r), "repetidas;", sum(bool(x["arquivo"]) for x in r), "recuperadas"); print([x["url"].split("/pt-br/")[1] for x in r if not x["arquivo"]])
