"""Recalcula o SHA-256 de todos os arquivos do manifesto e resume cobertura por classe."""
import hashlib, pandas as pd
from comum import *
m = pd.read_csv(DADOS / "manifesto.csv").drop_duplicates("url", keep="last"); a = m.dropna(subset=["arquivo"]).copy()
def h(p):
    s = hashlib.sha256()
    with open(ACERVO / p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): s.update(b)
    return s.hexdigest()
a["ok"] = [(ACERVO / p).exists() and h(p) == s for p, s in zip(a.arquivo, a.sha256)]; i = pd.read_csv(DADOS / "inventario_urls.csv")
t = pd.DataFrame({"inventariados": i.classe.value_counts(), "tentados": m.classe.value_counts(), "arquivos": a.classe.value_counts(), "hash_ok": a.groupby("classe").ok.sum(), "MB": (a.groupby("classe").bytes.sum() / 1e6).round(1), "conteudo_unico": a.groupby("classe").sha256.nunique()}).fillna(0)
t.to_csv(DADOS / "cobertura_acervo.csv"); print(t.to_string()); print("arquivos", len(a), "íntegros", int(a.ok.sum()), "GB", round(a.bytes.sum() / 1e9, 2))
