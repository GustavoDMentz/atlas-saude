"""Fontes externas em lote: SEC, NIH, ClinicalTrials, FDA, EMA, preços estrangeiros, câmbio, renda, CMED."""
from c9 import *
import requests
G = "https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/cmed/legislacao/"
L = []; a = L.append
CIK = dict(vertex=875320, biomarin=1048477, sarepta=873303, novartis=1114448, biogen=875045, ionis=874015, alnylam=1178670, astrazeneca=901832, msd=310158, bms=14272, sanofi=1121404, amgen=318154, pfizer=78003, gsk=1131399, ptc=1070081, ultragenyx=1515673, jnj=200406, lilly=59478, novonordisk=353278, gilead=882095, abbvie=1551152, regeneron=872589, takeda=1395064)
for k, c in CIK.items(): a(("sec", f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json", f"{k}.json", None))
M = {"delandistrogeno":"delandistrogene moxeparvovec","onasemnogeno":"onasemnogene abeparvovec","nusinersena":"nusinersen","risdiplam":"risdiplam","atalureno":"ataluren","vosoritida":"vosoritide","lumasirana":"lumasiran","patisirana":"patisiran","eculizumabe":"eculizumab","ravulizumabe":"ravulizumab","elexacaftor":"elexacaftor","inebilizumabe":"inebilizumab","burosumabe":"burosumab","alfagalsidase":"agalsidase alfa","galsulfase":"galsulfase","elosulfase":"elosulfase alfa","alfacerliponase":"cerliponase alfa","pembrolizumabe":"pembrolizumab","nivolumabe":"nivolumab","durvalumabe":"durvalumab","blinatumomabe":"blinatumomab","olaparibe":"olaparib","mepolizumabe":"mepolizumab","tafamidis":"tafamidis","aflibercepte":"aflibercept"}
json.dump(M, open(D9/"medicamentos_en.json", "w"), ensure_ascii=False)
for k, e in M.items():
    a(("ctgov", "https://clinicaltrials.gov/api/v2/studies", f"{k}.json", {"query.intr": e, "pageSize": 1000, "countTotal": "true", "fields": "NCTId,LeadSponsorName,LeadSponsorClass,CollaboratorClass,Phase,EnrollmentCount,StartDate,StudyFirstPostDate,OverallStatus,StudyType"}))
    a(("openfda", "https://api.fda.gov/drug/drugsfda.json", f"{k}.json", {"search": f'openfda.generic_name:"{e}"', "limit": 5}))
a(("fda", "https://www.fda.gov/media/76860/download", "orange.zip", None))
for m in ("December","November","October"): a(("fda", f"https://www.accessdata.fda.gov/drugsatfda_docs/PurpleBook/2026/purplebook-search-{m}-data-download.csv", f"purple_{m}.csv", None))
a(("ema", "https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx", "medicines.xlsx", None))
a(("ema", "https://www.ema.europa.eu/en/documents/report/medicines-output-orphan_designations-report_en.xlsx", "orphan.xlsx", None))
C = "https://www.cms.gov/files/zip/"
for n in ("january-2027-medicare-part-b-payment-limit-files-12-22-2026-final-file", "january-2027-ndc-hcpcs-crosswalk-12-22-2026-final-file"): a(("precos/eua", C+n+".zip", n+".zip", None))
for c in "AH": a(("precos/italia", f"https://www.aifa.gov.it/documents/20142/3815901/Classe-{c}_per_principio-attivo_31-07-2026.csv", f"classe_{c}.csv", None))
for f in ("CIS_CIP_bdpm.txt","CIS_bdpm.txt","CIS_COMPO_bdpm.txt"): a(("precos/franca", "https://base-donnees-publique.medicaments.gouv.fr/download/file/"+f, f, None))
for i in range(1, 5): a(("precos/japao", f"https://www.mhlw.go.jp/topics/2025/04/xls/tp20260318-01_0{i}.xlsx", f"nhi_{i}.xlsx", None))
for i in ("PA.NUS.PPP","NY.GDP.PCAP.CD","NY.GDP.PCAP.PP.CD","SH.XPD.GHED.PC.CD","PA.NUS.FCRF"): a(("contexto", f"https://api.worldbank.org/v2/country/BRA;USA;CAN;GBR;DEU;FRA;ESP;ITA;PRT;AUS;JPN;COL;MEX;CHL;ARG;PER/indicator/{i}", f"wb_{i}.json", {"format":"json","per_page":2000,"date":"2010:2026"}))
for s, n in ((3694,"usd"),(21620,"eur"),(21624,"gbp"),(433,"ipca")): a(("contexto", f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{s}/dados", f"bcb_{n}.json", {"formato":"json","dataInicial":"01/01/2018","dataFinal":"24/12/2026"}))
for f in ("copy3_of_ResoluoCMCMED32025consolidada.pdf","copy_of_RESCM_2_2004.pdf","RESOLUOCMCMED7DE28DEMAIODE2026DOU.pdf","NotaTcnican.1412026SEISCMEDGADIPANVISA.pdf","RESOLUOCMCMEDN.4DE30DEMARODE2026DOU.pdf"): a(("cmed", G+f, f, None))
a(("cmed", "https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/cmed/precos/arquivos/lista_pmvg_20261224_112947124.xlsx/@@download/file", "pmvg_20261224.xlsx", None))
def um(x): return x[2], baixar(*x[:3], params=x[3], t=90, n=2)
def nih(k):
    p = BR/"nih"/f"{k}.json"; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return
    try:
        r = requests.post("https://api.reporter.nih.gov/v2/projects/search", json={"criteria":{"advanced_text_search":{"operator":"and","search_field":"projecttitle,abstracttext","search_text":f'"{M[k]}"'}},"limit":500,"include_fields":["ProjectNum","CoreProjectNum","FiscalYear","AwardAmount","ProjectTitle","Organization","AgencyIcAdmin"]}, timeout=60)
        r.ok and p.write_bytes(r.content)
    except requests.RequestException as e: print("nih", k, type(e).__name__)
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as x: F = [n for n, p in x.map(um, L) if p is None]
    for k in M: nih(k)
    print("faltou", F); print("FIM")
