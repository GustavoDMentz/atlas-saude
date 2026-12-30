"""IBGE (SIDRA): população por idade, nascimentos, renda, Gini, PIB, escolaridade, esperança de vida; OAB (quadro da advocacia)."""
from c8 import *; import pandas as pd
A = "https://servicodados.ibge.gov.br/api/v3/agregados/"
Q = {"pop2026":"6579/periodos/2026/variaveis/9324?localidades=N3[all]","pop2026mun":"6579/periodos/2026/variaveis/9324?localidades=N6[all]","censo_idade":"9514/periodos/2022/variaveis/93?localidades=N3[all]&classificacao=2[4,5]|287[all]|286[113635]","nasc":"2609/periodos/2024/variaveis/217?localidades=N3[all]&classificacao=232[0]|240[0]|2[0]","renda":"7531/periodos/2025/variaveis/10824?localidades=N3[all]&classificacao=1019[all]","gini":"7435/periodos/2025/variaveis/10681?localidades=N3[all]","pib":"5938/periodos/2023/variaveis/37?localidades=N3[all]","estudo":"7126/periodos/2025/variaveis/3593?localidades=N3[all]&classificacao=2[6794]|58[all]","vida":"7362/periodos/2018/variaveis/2503?localidades=N3[all]&classificacao=2[6794]|1933[all]"}
def g(k):
    p = baixar("ibge", A+Q[k], k+".json", t=40, n=1)
    if not p: return k, None
    L = []
    for v in json.loads(p.read_text()):
        for r in v["resultados"]:
            c = {x["nome"]: list(x["categoria"].values())[0] for x in r["classificacoes"]}
            for s in r["series"]: L += [dict(cod=s["localidade"]["id"], nome=s["localidade"]["nome"], per=a, valor=b, **c) for a, b in s["serie"].items()]
    d = pd.DataFrame(L); d["valor"] = pd.to_numeric(d.valor, errors="coerce"); d.to_csv(D8/f"ibge_{k}.csv", index=False); return k, len(d), d.head(1).to_dict("records")
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(g, Q): print(r)
    p = baixar("oab", "https://www.oab.org.br/institucionalconselhofederal/quadroadvogados", "quadro.html", t=30); t = re.sub(r"<[^>]+>", "|", p.read_text(errors="ignore")); t = re.sub(r"[|\s]{2,}", "|", t); i = t.find("|AC|"); print(t[max(0,i-200):i+700])
