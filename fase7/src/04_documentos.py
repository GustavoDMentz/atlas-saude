"""Documentos sobre orçamento da judicialização (portarias, TCU, imprensa especializada). Texto extraído ao lado do original."""
from c7 import *; import html, subprocess
L = {"dou_282.html":"https://www.in.gov.br/web/dou/-/portaria-gm/mpo-n-282-de-9-de-outubro-de-2023-515462246","dou_316.html":"https://www.in.gov.br/en/web/dou/-/portaria-gm/mpo-n-316-de-3-de-novembro-de-2023-520679591","dou_319.html":"https://www.in.gov.br/en/web/dou/-/portaria-gm/mpo-n-319-de-7-de-novembro-de-2023-521374446","dou_361.html":"https://www.in.gov.br/web/dou/-/portaria-gm/mpo-n-361-de-8-de-dezembro-de-2023-529258808",
"tcu_noticia_gestao.html":"https://portal.tcu.gov.br/imprensa/noticias/tribunal-fiscaliza-a-gestao-de-demandas-judiciais-de-medicamento","port7676.html":"https://www.lex.com.br/portaria-ms-no-7-676-de-14-de-agosto-de-2025/","ric360.pdf":"https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=2430148&filename=Tramitacao-RIC+360%2F2024",
"tcu_aviso1122.pdf":"https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/cffc/expedientes-recebidos/Aviso001.122_2025GABPRES.pdf","scielo_temas.html":"https://www.scielo.br/j/sdeb/a/CsXQQGG6yMbGfLLWVhSfK7C/?format=html&lang=pt"}
def f(i):
    n, u = i; p = baixar("documentos", u, n, t=40, n=1)
    if not p: return n, None
    if n.endswith("pdf"): subprocess.run(["pdftotext","-layout",str(p),str(p)+".txt"], timeout=40)
    else:
        t = p.read_text(errors="ignore"); t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t); t = re.sub(r"(?i)</(p|li|h\d|tr|div)>", "\n", t); t = html.unescape(re.sub(r"<[^>]+>", " ", t)); (p.parent/(n+".txt")).write_text(re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", t)))
    return n, (p.parent/(n+".txt")).stat().st_size
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: print(list(ex.map(f, L.items())))
