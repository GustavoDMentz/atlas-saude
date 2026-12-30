"""Tabela 1 da revisão de 2021 (doi 10.3390/ijerph182211765, CC BY 4.0) -> CSV longo e largo. Só transcreve; nada é corrigido."""
import re, hashlib, csv, xml.etree.ElementTree as ET
from pathlib import Path
R = Path(__file__).resolve().parents[1]; B = Path("/mnt/dados_linux/datasets/atlas/ambiente/bruto")
PT = dict(l.split("=") for l in """Paracetamol/Acetaminophen=Paracetamol|Loratadine=Loratadina|Promethazine=Prometazina|Amoxicillin=Amoxicilina|Cefalexin=Cefalexina|Ciprofloxacin=Ciprofloxacino|Clarithromycin=Claritromicina|Enoxacin=Enoxacino|Enrofloxacin=Enrofloxacino|Linezolid=Linezolida|Norfloxacin=Norfloxacino|Sulfamethoxazole=Sulfametoxazol|Tetracycline=Tetraciclina|Trimethoprim=Trimetoprima|Metformin=Metformina|Fluconazole=Fluconazol|Atenolol=Atenolol|Diltiazem=Diltiazem|Losartan=Losartana|Propanolol=Propranolol|Atorvastatin=Atorvastatina|Bezafibrate=Bezafibrato|Gemfibrozil=Genfibrozila|Triclosan=Triclosana|Cimetidine=Cimetidina|Omeprazole=Omeprazol|Ranitidine=Ranitidina|Acyclovir=Aciclovir|Bisphenol A=Bisfenol A|4-Nonylphenol=4-Nonilfenol|4-Octylphenol=4-Octilfenol|17-beta-Estradiol=Estradiol|Estriol=Estriol|Estrone=Estrona|17-alpha-Ethinylestradiol=Etinilestradiol|Levonorgestrel=Levonorgestrel|Acetylsalicylic acid=Ácido acetilsalicílico|Diclofenac=Diclofenaco|Ibuprofen=Ibuprofeno|Ketoprofen=Cetoprofeno|Naproxen=Naproxeno|Betamethasone=Betametasona|Dexamethasone=Dexametasona|Prednisone=Prednisona""".split("|"))
CL = dict(enumerate("analgésico e antitérmico|antialérgico|antibiótico|antidiabético|antifúngico|anti-hipertensivo|hipolipemiante|antisséptico|antiulceroso|antiviral|insumo químico (não é remédio)|estrogênio|contraceptivo hormonal|anti-inflamatório|corticoide".split("|"), 1))
def num(s):
    return float(s.replace(",", "")) if re.fullmatch(r"[\d,]+(\.\d+)?", s) else None
def faixa(s):
    """-> (minimo, maximo, situacao). '<x' sozinho: nada acima do limite de detecção."""
    s = s.strip()
    if s in ("-", ""): return None, None, "sem dado"
    if "–" in s:
        a, b = (x.strip() for x in s.split("–", 1)); m = num(b)
        return a, m, "detectado" if m is not None else "ilegível na fonte"
    return s, None, "não detectado" if s.startswith("<") else "ilegível na fonte"
def ler():
    t = re.sub(r"<!DOCTYPE[^>]*>", "", (B/"PMC8620687.xml").read_text("utf8"), count=1).strip()
    tw = next(x for x in ET.fromstring(t).iter("table-wrap") if "Occurrence of pharm" in "".join(x.find("caption").itertext()))
    out = []; nome = cl = None
    for tr in tw.findall(".//tr")[2:]:
        c = [re.sub(r"\s+", " ", "".join(y.itertext())).strip() for y in tr]
        if c[0] not in ("RW", "DW"):
            m = re.fullmatch(r"(.+?) (\d+)", c.pop(0)); nome, cl = m[1], int(m[2])
        mn, mx, st = faixa(c[2])
        out.append(dict(substancia=PT[nome], nome_original=nome, classe=CL[cl], matriz={"RW": "manancial", "DW": "água tratada"}[c[0]],
            n_dados=c[1] if c[1] != "-" else "", faixa_original=c[2], minimo_original=mn or "", maximo_ng_l="" if mx is None else mx, situacao=st,
            refs_na_revisao=c[3], n_refs=len(re.findall(r"\d+", c[3]))))
    return out
if __name__ == "__main__":
    L = ler()
    def w(p, l):
        with open(R/"data"/p, "w", newline="", encoding="utf8") as f:
            d = csv.DictWriter(f, l[0].keys()); d.writeheader(); d.writerows(l)
    w("concentracoes_brasil.csv", L)
    P = {}
    for r in L: P.setdefault(r["substancia"], {})[r["matriz"]] = r
    G = []
    for s, x in P.items():
        a, b = x["manancial"], x["água tratada"]; ma, mb = a["maximo_ng_l"], b["maximo_ng_l"]
        G.append(dict(substancia=s, classe=a["classe"], max_manancial_ng_l=ma, situacao_manancial=a["situacao"], n_manancial=a["n_dados"],
            max_tratada_ng_l=mb, situacao_tratada=b["situacao"], n_tratada=b["n_dados"],
            tratada_maior_que_manancial="sim" if ma != "" and mb != "" and mb > ma else "", um_so_estudo="sim" if max(a["n_refs"], b["n_refs"]) == 1 else ""))
    w("resumo_por_substancia.csv", G)
    F = [("PMC8620687.xml", "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8620687/fullTextXML"), ("wilkinson_2022.pdf", "https://eprints.whiterose.ac.uk/183690/1/e2113947119.full.pdf")]
    w("manifesto.csv", [dict(arquivo=n, url=u, coletado_em="2026-12-29", bytes=(B/n).stat().st_size, sha256=hashlib.sha256((B/n).read_bytes()).hexdigest()) for n, u in F])
    print(len(L), len(G)); print(*[r for r in L if "ileg" in r["situacao"]], sep="\n")
    print("tratada maior:", [g["substancia"] for g in G if g["tratada_maior_que_manancial"]]); print("um estudo:", [g["substancia"] for g in G if g["um_so_estudo"]])
