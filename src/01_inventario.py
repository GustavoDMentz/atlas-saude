"""Lê o sitemap oficial da CONITEC e classifica cada URL. Saída: data/inventario_urls.csv"""
import gzip, re, datetime as dt
import requests, pandas as pd
from comum import *
SM = "https://www.gov.br/conitec/sitemap{}.xml.gz"
REGRAS = [  # (classe, regex sobre o caminho) - a primeira que casar vence
 ("imagem", r"\.(png|jpe?g|jfif|gif|svg|webp)(/|$)|^midias/imagens"),
 ("planilha_oficial", r"^midias/dados-em-excel/.+"),
 ("portaria", r"^midias/relatorios/portaria/.+"),
 ("dossie", r"dossie"),
 ("limiar", r"^midias/.*limiar"),
 ("contribuicoes_cp", r"^midias/consultas/contribuicoes/"),
 ("diretriz_metodologica", r"^midias/artigos_publicacoes/diretri|^midias/relatorios/2016/.*diretrizesmetod|^midias/relatorios/2016/diretrizes_metod"),
 ("legislacao", r"^midias/legislacao/.+"),
 ("relatorio_traduzido", r"^midias/.*/(en|es)20\d\d/"),
 ("relatorio_sociedade", r"^midias/(relatorios|consultas)/.*(sociedade|resoc)"),
 # relatórios finais guardados pelo portal fora da pasta de relatórios (nº 532-573 de 2020 e parte de 2012-2015)
 ("relatorio_final", r"^midias/consultas/relatorios/2020/.*(recomendacao_5\d\d|_5[3-7]\d_|_5[3-7]\d\.pdf)|^midias/artigos_publicacoes/(?!diretri).*final[^/]*\.pdf"),
 ("relatorio_preliminar", r"^midias/consultas/relatorios/.+"),
 ("relatorio_final", r"^midias/(relatorios|incorporados)/.+"),
 ("protocolo", r"^midias/protocolos/.+"),
 ("ata_reuniao", r"^midias/reuniao_conitec/.+"),
 ("consulta_publica_dou", r"^midias/consultas/.+"),
 ("noticia", r"^assuntos/noticias"),
 ("outra_midia", r"^midias/"),
]
def classe(c):
    for n, r in REGRAS:
        if re.search(r, c, re.I): return n
    return "pagina"
linhas = []
for i in (1, 2, 3):
    r = requests.get(SM.format(i), headers={"User-Agent": UA}, timeout=60); r.raise_for_status()
    (ACERVO / "bruto" / "sitemap").mkdir(parents=True, exist_ok=True); (ACERVO / "bruto" / "sitemap" / f"{dt.date.today()}_sitemap{i}.xml.gz").write_bytes(r.content)
    x = gzip.decompress(r.content).decode("utf8")
    for b in re.findall(r"<url>(.*?)</url>", x, re.S):
        u = re.search(r"<loc>(.*?)</loc>", b, re.S).group(1).strip(); u = u[u.rfind("https://www.gov.br"):]  # o portal às vezes prefixa um endereço interno de proxy
        m = re.search(r"<lastmod>(.*?)</lastmod>", b, re.S)
        linhas.append((u, m.group(1).strip() if m else None))
assert all(u.startswith("https://www.gov.br/conitec") for u, _ in linhas)
d = pd.DataFrame(linhas, columns=["url", "lastmod"]).drop_duplicates("url")
d["caminho"] = d.url.str.replace(BASE, "", regex=False)
d["classe"] = d.caminho.map(classe)
d["ano_url"] = d.caminho.str.extract(r"/(20[0-2]\d)/")[0]
d["inventariado_em"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
d.to_csv(DADOS / "inventario_urls.csv", index=False)
print(len(d)); print(d.classe.value_counts().to_string())
