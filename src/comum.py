"""Caminhos e utilidades compartilhadas do Projeto Atlas."""
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
ACERVO = Path("/mnt/dados_linux/datasets/atlas")
BRUTO, TEXTO, DADOS = ACERVO / "bruto", ACERVO / "texto", RAIZ / "data"
FIG, REL = RAIZ / "figuras", RAIZ / "relatorios"
BASE = "https://www.gov.br/conitec/pt-br/"
UA = "Mozilla/5.0 (compatible; pesquisa-academica-ATS/1.0)"
