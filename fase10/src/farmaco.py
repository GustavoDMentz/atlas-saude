"""Normalização farmacêutica: princípio ativo (fração ativa), sal/éster, concentração, forma e via.
Regras: sal simples sai da chave do ativo e fica em `sal`; éster de depósito e conjugados NÃO são equivalentes (entram na formulação ou no próprio ativo)."""
import re, unicodedata, functools
def sa(s): return "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c))
HID = r"(?:hemiepta|hemipenta|mono|di|tri|tetra|penta|hexa|hepta|octa|nona|deca|hemi|sesqui|hemipenta|hemihepta|hemiepta|semi)*-?(?:h?idratad[oa]|h?idrato)|anidr[oa]|h?idratad[oa]|solvatad[oa]|micronizad[oa]|etanolat[oa]|amorfo|cristalin[oa]|esteril|hemi|sesqui|recombinante|liofilizad[oa]|racemic[oa]"
SAL = "cloridrato dicloridrato monocloridrato tricloridrato hidrocloreto cloreto dicloreto bromidrato bromohidrato brometo iodeto sulfato hemissulfato bissulfato hidrogenossulfato hidrogenosulfato dissulfato fosfato difosfato monofosfato trifosfato nitrato mononitrato dinitrato carbonato bicarbonato sesquicarbonato maleato dimaleato fumarato hemifumarato difumarato tartarato bitartarato hemitartarato hidrogenotartarato succinato hemissuccinato hemisuccinato lactato citrato dicitrato digluconato levomalato hidroxinaftoato estolato dietilamonio dietilamina mesilato dimesilato metanossulfonato metilsulfato metilsulfato esilato besilato tosilato ditosilato tosilatos napsilato isetionato edisilato oxalato malato gliconato gluconato glucoheptonato lactobionato estearato etilsuccinato acetato diacetato triacetato pidolato aspartato trometamol trometamina meglumina olamina erbumina arginina lisina colina sacarato benzoato salicilato tanato orotato xinafoato embonato hibenzato resinato fendizoato oleato pivoxila proxetila medoxomila etexilato alafenamida disoproxila mofetila marboxila hidrobrometo dextrotartarato hiclato hcl clorid clor digliconato lisinato levolisinato trifenatato dimetilsulfoxido betaciclodextrina alfaciclodextrina propanodiol butanodiol microgranulos microgranulados peletizado cristalizado compactada policristalino purificada dimeglumina diaspartato nonadecassodica trissodica cilexetila glicinato h2o hidrocloridrato hidrogeno".split()
MET = "sodio sodica sodico dissodico dissodica trissodico monossodico potassio potassica potassico dipotassico calcio calcica calcico magnesio magnesico magnesica zinco zincica aluminio litio ferroso ferrico ferro bario bismuto amonio cobre manganes selenio estroncio".split()
EST = "decanoato enantato palmitato undecilato undecanoato cipionato pamoato acetonida acetonido hexacetonida furoato propionato dipropionato valerato butirato caproato hexanoato benzilico benzatina procaina fempropionato aceponato valeronato fenilpropionato isocaproato pivalato dipivalato hemihidrico lauroxila aminobutirato ciclopentilpropionato nph isofana regular protamina furoato fuorato lipossomal lipidico coloidal".split()
PRO = "pivoxila proxetila medoxomila etexilato alafenamida disoproxila mofetila marboxila".split()   # pró-fármacos: ativo à parte
INORG = set("prata hidroxido oxido dioxido peroxido permanganato hipoclorito tiossulfato nitrito selenito molibdato borato tetraborato iii ii elementar tricalcico bicalcico dibasico monobasico coloidal quelato fluoreto iodo polimaltosado carboximaltose isomaltosideo derisomaltose".split())
SALT = {s for s in SAL if s not in PRO}; METT = set(MET); ESTT = set(EST)
PAR = set("de do da dos das e a o em com para na no sal base equivalente uso solucao usp ph eur humano".split())
VAR = {"heptahidratado":"","fuorato":"furoato","procainada":"procaina","lipossomica":"lipossomal","lipossomas":"lipossomal","liposomal":"lipossomal","doxicilina":"doxiciclina","liposomais":"lipossomal","lipossomais":"lipossomal","liposomado":"lipossomal","lipidica":"lipidico","lipidicas":"lipidico","abirateron":"abiraterona","botullinica":"botulinica","isofana":"nph","captoprila":"captopril","nifedipina":"nifedipino","norfloxacina":"norfloxacino","levofloxacina":"levofloxacino","ciprofloxacina":"ciprofloxacino","ofloxacina":"ofloxacino","moxifloxacina":"moxifloxacino","nalaxona":"naloxona","oxitocina":"ocitocina","sildenafil":"sildenafila","fomoterol":"formoterol","ziprazidona":"ziprasidona","amilsuprida":"amissulprida","cefadroxil":"cefadroxila","fluorouracil":"fluoruracila","fluorouracila":"fluoruracila","infliximab":"infliximabe","basiliximab":"basiliximabe","gefitinib":"gefitinibe","fitonadiona":"fitomenadiona","iodopolividona":"iodopovidona","pvpi":"","propiltiuracila":"propiltiouracila","propiltiouracil":"propiltiouracila","glcosamina":"glicosamina","clorafenicol":"cloranfenicol","corafenicol":"cloranfenicol","belzilpenicilina":"benzilpenicilina","espirinolactona":"espironolactona","rifampina":"rifampicina","ornitin":"ornitina","meclizina":"meclozina","gluconato":"gliconato","trietanolamina":"trolamina","benazepril":"benazeprila","desoproxila":"disoproxila","hidroxicobalamina":"hidroxocobalamina","tazobactama":"tazobactam","meropenem":"meropenem","acetonido":"acetonida","carfilzomib":"carfilzomibe","eltrombopag":"eltrombopague","travoprost":"travoprosta","givinostat":"givinostate","lglicosidase":"alglicosidase","alglucosidase":"alglicosidase","glicosidase":"alglicosidase","tetraidrocanabinol":"tetrahidrocanabinol","interferon":"interferona","peginterferon":"peginterferona","clorfeniramina":"clorfenamina","amlodipina":"anlodipino","amlodipino":"anlodipino","orlipastat":"orlistate","orlistat":"orlistate","messalazina":"mesalazina","losartan":"losartana","losartano":"losartana","valsartan":"valsartana","candesartan":"candesartana","irbesartan":"irbesartana","telmisartan":"telmisartana","olmesartan":"olmesartana","eritropoetina":"eritropoietina","hesperidine":"hesperidina","fluor":"fluor", "adrenalina":"epinefrina","noradrenalina":"norepinefrina","dextrose":"glicose","metamizol":"dipirona","acetaminofeno":"paracetamol","lignocaina":"lidocaina","suxametonio":"suxametonio","succinilcolina":"suxametonio","fitomenadiona":"fitomenadiona","frusemida":"furosemida","aciclovir":"aciclovir","acyclovir":"aciclovir","tiroxina":"levotiroxina","fentanil":"fentanila","sufentanil":"sufentanila","remifentanil":"remifentanila","alfentanil":"alfentanila","timoglobulina":"timoglobulina","hidroclorotiazido":"hidroclorotiazida","clorotalidona":"clortalidona","glibenclamide":"glibenclamida","ziduvudina":"zidovudina","deruxtecano":"deruxtecana","trastuzumab":"trastuzumabe","levodopa":"levodopa","biperideno":"biperideno","ergometrina":"ergometrina","sevoflurane":"sevoflurano","isoflurane":"isoflurano","propofol":"propofol","ivermectin":"ivermectina","cefuroxima":"cefuroxima","mab":"mabe","miofenolato":"micofenolato","micofenolico":"micofenolico","betafolitropina":"folitropina beta","alfafolitropina":"folitropina alfa"}
FRASE = [(r"\bvitamina a\b(?! ?\+ ?z)","retinol"),(r"\bvitamina e\b","racealfatocoferol"),(r"\bfilgrastim[ ,]+peguilad[oa]\b|\bpeguilad[oa] filgrastim\b","pegfilgrastim"),(r"\balfainterferona (2[ab]) peguilada\b",r"alfapeginterferona \1"),(r"\bacetil cisteina\b","acetilcisteina"),(r"\brifamicina sv\b","rifamicina"),(r"\bpenicilina procainada\b","benzilpenicilina procaina"),(r"\bpenicilina benzatina\b","benzilpenicilina benzatina"),(r"\b17[- ]?(?=valerato|dipropionato|beta|boulardii)",""),(r"\bboulardii ?- ?17\b","boulardii"),(r"\bvasopressina sintetica\b","vasopressina"),(r"\bimunoglobulina (?:humana )?anti[- ]?d\b","imunoglobulina anti rho"),(r"\bpenicilina g\b","benzilpenicilina"),(r"\bbutil brometo de escopolamina\b","butilescopolamina"),(r"\baxetilcefuroxima\b","cefuroxima axetila"),(r"\bglicazida\b","gliclazida"),(r"\bcarboximetilcelulose\b","carmelose"),(r"\bdextran[oa]? ?(?:70|40)\b","dextrana"),(r"\bacido valproico\b|\bvalproato(?: de)? (?:sodio|semissodico)?|\bdivalproato(?: de)?(?: sodio)?|\bvalproico acido\b","valproato"),(r"\bvitamina c\b|\bascorbico acido\b","acido ascorbico"),(r"\bvitamina b1\b","tiamina"),(r"\bvitamina b6\b","piridoxina"),(r"\bvitamina b12\b","cianocobalamina"),(r"\bvitamina d3?\b","colecalciferol"),(r"\bvitamina k1?\b","fitomenadiona"),(r"\bescopolamina butilbrometo\b|\bbutilbrometo de escopolamina\b|\bbutilescopolamina brometo\b|\bbrometo de n-?butilescopolamina\b","butilescopolamina"),
 (r"\bheparinoides?\b","heparinoide"),(r"\btoxina botulinica (?:tipo )?a\b|\btoxina botulinica\b","toxina botulinica a"),(r"\bimunoglobulina humana normal\b|\bimunoglobulina g humana\b|\bimunoglobulina g\b","imunoglobulina humana"),(r"\balbumina serica humana\b|\balbumina humana\b","albumina humana"),(r"\bacetilsalicilico\b(?! )","acetilsalicilico"),(r"\bcanabidiol\b|\bcannabidiol\b","canabidiol"),(r"\bsulfametoxazol\+trimetoprima\b","sulfametoxazol + trimetoprima"),(r"\bcotrimoxazol\b","sulfametoxazol + trimetoprima"),(r"\bsoro fisiologico\b","cloreto sodio"),(r"\bmetoxipolietilenoglicol[- ](?:beta)?epoetina(?: beta)?\b","metoxipolietilenoglicol betaepoetina"),(r"\b(alfa|beta|gama|delta)[- ]?(epoetina|darbepoetina|agalsidase|alglicosidase|alglucosidase|galsulfase|elosulfase|velaglicerase|taliglicerase|interferona|peginterferona|eptacogue|octocogue|nonacogue|damoctocogue|turoctocogue|rurioctocogue|efmoroctocogue|lonoctocogue|eftrenonacogue|folitropina|lutropina|coriogonadotropina|corifolitropina|cerliponase|asfotase|avalglicosidase|cipaglicosidase|vestronidase|olipudase|pegvaliase|dornase|alteplase|dibotermina|lipegfilgrastim|galactosidase|coriogonadotrofina)\b",r"\2 \1")]
# Equivalências decididas em revisão de casos feita por IA (não é validação humana). chave encontrada -> chave adotada: motivo
ALIAS = {"heparina suina":("heparina","origem animal não altera o ativo; guardada no texto"),"metimazol":("tiamazol","sinônimo"),"boulardii saccharomyces 17":("boulardii saccharomyces","cepa"),"17 boulardii saccharomyces":("boulardii saccharomyces","cepa"),"70 sorbitol":("sorbitol","concentração no nome"),"400 polietilenoglicol":("polietilenoglicol","peso molecular no nome"),"bacterianos lisados":("bacteriano lisado","grafia"),"humana imunoglobulina normal":("humana imunoglobulina","grafia"),"imunoglobulina":("humana imunoglobulina","sem especificação"),"acido timolol":("timolol","maleato ácido = sal"),"expressos flavonoides hesperidina":("hesperidina","descrição do extrato"),"flavonoides hesperidina":("hesperidina","descrição do extrato"),
 "benzoilmetronidazol":("metronidazol","éster do mesmo ativo"),"goserrelina":("gosserrelina","grafia"),"deslanosideo":("deslanosido","grafia"),"tribenosideo":("tribenosido","grafia"),"tetraidrocanabinol":("tetrahidrocanabinol","grafia"),"dronabinol":("tetrahidrocanabinol","sinônimo"),"alfatirotropina":("alfa tirotropina","grafia"),"selexipague":("selexipag","grafia"),
 "dapaglifozina":("dapagliflozina","grafia"),"empaglifozina":("empagliflozina","grafia"),"trastruzumabe":("trastuzumabe","grafia"),"liroglutida":("liraglutida","grafia"),"clorferinamina":("clorfenamina","grafia"),"tetrizolina":("tetrazolina","sinônimo"),"glicerina":("glicerol","sinônimo"),"escetamina":("dextrocetamina","sinônimo"),
 "simeticona":("dimeticona","uso intercambiável no catálogo; simeticona contém sílica"),"liquido petrolato":("petrolato","grafia"),"ativado carvao vegetal":("ativado carvao","grafia"),"asparte insulina":("aspart insulina","grafia"),"asparta insulina":("aspart insulina","grafia"),"estilagem agua":("agua","grafia"),"agua injecao":("agua","água para injetáveis"),"agua injetaveis":("agua","água para injetáveis"),"agua esteril injecao":("agua","água para injetáveis"),"agua injetavel":("agua","água para injetáveis"),"agua destilada":("agua","água para injetáveis")}
@functools.lru_cache(None)
def ativo(s):
    k, a, b = _ativo(s); return (ALIAS[k][0] if k in ALIAS else k), a, b
def _ativo(s):
    """texto de UM componente -> (chave, sal, ester). Chave = tokens da fração ativa em ordem alfabética."""
    t = sa(s).lower(); vp = " ".join(re.findall(r"lipos+om\w+|complexo lipidico|lipidic\w+|coloidal|nph|isofana|regular", " ".join(re.findall(r"\(([^)]*)\)", t)))); t = re.sub(r"\([^)]*\)", " ", t)+" "+vp; t = re.sub(r"\b(?:port\.?|portaria)\b.*", " ", t); t = re.sub(rf"\b(?:{HID})\b", " ", t)
    for a, b in FRASE: t = re.sub(a, b, t)
    t = re.sub(r"\b(alfa|beta|gama|delta)[- ]?([a-z]*(?:[a-z]{3}ase|poetina|interferona|cogue|tropina))\b", r"\2 \1", t).replace(" galsidase alfa", " agalsidase alfa"); t = re.sub(r"\bgalsidase (alfa|beta)\b", r"agalsidase \1", t); t = re.sub(r"\bativad[oa] (alfa)\b|\b(eptacogue alfa) ativado\b", lambda m: m[1] or m[2], t); t = re.sub(r"\b\d+[.,]?\d*\s*(?:mg|mcg|g|ml|ui|u|%|meq|mmol|kg)\b(?:/\w+)?|\d+[.,]\d+|%", " ", t); T = [VAR.get(x, x) for x in re.findall(r"[a-z0-9]+", t) if x not in PAR]; T = " ".join(T).split()
    sal = [x for x in T if x in SALT or x in METT]; est = [x for x in T if x in ESTT]; b = [x for x in T if x not in SALT and x not in METT and x not in ESTT]
    b = [x for x in b if len(x) > 1 or x in "abcdek"]
    if set(b) <= {"benzila","metila","etila","nicotinila"} and b: return " ".join(sorted(set(b + [x for x in T if x in SALT]))), "", " ".join(sorted(set(est)))   # benzoato de benzila, salicilato de metila
    if not [x for x in b if x != "acido" and x not in INORG]:   # o próprio sal é o ativo (cloreto de sódio, hidróxido de alumínio)
        k = sorted(set(T)); return " ".join(k), "", ""
    return " ".join(sorted(set(b))), " ".join(sorted(set(sal))), " ".join(sorted(set(est)))
def ativos(s, sep=r";|\||\+"):
    """texto com um ou mais componentes -> (chave conjunta ordenada, sais, ésteres, n)"""
    P = [ativo(x.strip()) for x in re.split(sep, str(s)) if re.search(r"[A-Za-z]{3}", x)]; P = [p for p in P if p[0]]
    P = sorted(set(P)); K = sorted({p[0] for p in P}); return " + ".join(K), " + ".join(p[1] for p in P if p[1]), " + ".join(sorted({p[2] for p in P if p[2]})), len(K)

U = {"g":("mg",1000),"mg":("mg",1),"mcg":("mg",.001),"ug":("mg",.001),"µg":("mg",.001),"ng":("mg",1e-6),"ui":("ui",1),"u":("ui",1),"mui":("ui",1e6),"utr":("ui",1),"meq":("meq",1),"mmol":("mmol",1),"kcal":("kcal",1),"dose":("dose",1),"%":("%",1)}
RC = re.compile(r"(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)\s*(milh\w+ (?:de )?ui|mcg|ug|mg|ng|g|mui|ui|utr|u|meq|mmol|%)(?![a-z])(?:\s*/\s*(\d+(?:[.,]\d+)?)?\s*(ml|l|g|mg|dose|doses|h|hora|acionamento|acion|act|jato|gota|gotas|cm2|comp|cap)\b)?", re.I)
def num(x): return float(x.replace(".","").replace(",",".")) if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", x) else float(x.replace(",","."))
def conc(t):
    """lista ordenada de (valor, unidade) por unidade farmacotécnica, por ml, por g ou por dose; % vira 10 mg/ml ou mg/g (base marcada)"""
    R = []; t = re.sub(r"\(\s*(\d+(?:[.,]\d+)?(?:\s*\+\s*\d+(?:[.,]\d+)?)+)\s*\)\s*(MG|MCG|G|UI|%)(/ML|/G)?", lambda m: " + ".join(f"{x.strip()} {m[2]}{m[3] or ''}" for x in m[1].split("+")), sa(t), flags=re.I)
    t = re.sub(r"\b(\d[\d.,]*)\s*\+\s*(\d[\d.,]*)\s*(MG|MCG|G|UI|%)\b(\s*/\s*(?:ML|G|DOSE)\b)?", r"\1 \3\4 + \2 \3\4", t, flags=re.I); ep = [1000/num(x) for x in re.findall(r"\b1\s*[:/]\s*(\d{2,3}\.?000)(?:\s*UI)?\b", t, re.I)]; t = re.sub(r"\b1\s*[:/]\s*\d{2,3}\.?000(?:\s*UI)?\b", " ", t, flags=re.I)
    for v, u, dv, du in RC.findall(sa(t).lower().replace("mcg/","mcg/").replace("milhoes de ui","milhoes ui")):
        v = num(v); u = u.lower()
        if u.startswith("milh"): v *= 1e6; u = "ui"
        b, f = U[u]; v *= f; du = (du or "").lower(); dv = (num(dv) if dv else 1.0) or 1.0
        if b == "%": b, v, du = "mg", v*10, "ml"
        if du == "l": du, dv = "ml", dv*1000
        if du == "mg": du, dv = "g", dv/1000
        du = {"g":"ml","dose":"","doses":"","acion":"","acionamento":"","act":"","jato":"","hora":"h","gotas":"gota","comp":"","cap":""}.get(du, du)   # mg/g e mg/ml ficam na mesma base "por ml/g"
        R.append((float(f"{v/dv:.4g}"), b + (f"/{du}" if du else "")))
    R += [(float(f"{x:.4g}"), "mg/ml") for x in ep]
    if "%" in t and len(R) > 1: R = [(v, u if "/" in u else u + "/ml") for v, u in R]
    if len(R) > 1 and "/" in R[-1][1] and all("/" not in u for _, u in R[:-1]) and re.search(r"\+[^+]*/\s*(?:ml|g|dose)\b", t, re.I): R = [(v, u + "/" + R[-1][1].split("/")[1]) if "/" not in u else (v, u) for v, u in R]   # "80 mg + 10 mg/ml": a unidade vale para todos
    return R
def sconc(R): return " + ".join(f"{v:g} {u}" for v, u in sorted(R)) if R else None
FORMA = [("tópica",r"capilar|\bcapi\b|sol cap\b|aeros\w* top|\baer top"),("injetável pó", r"\bpo\b.*\binj|\bpo liof|liofil|\bpo p.*\b(?:inj|sol inj|susp inj)|\bpo sol inj|frasco-?ampola.*po\b"),("injetável",r"\binj|\binfus|seringa|caneta|\biv\b|\bim\b|\bsc\b|ampola"),("nasal",r"nasal|\bnas\b|suspensao spray"),("vaginal",r"\bvag|ovulo|\bovl\b"),("inalatória",r"aeros|\baer\b|\binal|nebuliz|spray oral|\bpo inal|\baer inal"),("oftálmica",r"oft|colirio"),("otológica",r"otolog|\boto?\b"),("retal",r"supos|\bsup\b|\bret\b|retal|enema"),("transdérmica",r"transd|adesivo|\bades\b"),("implante/DIU",r"implant|\bimpl\b|intrauter|\bdiu\b"),
 ("sólida oral LP",r"(?:comp?r?|com|cap|drg).*(?:lib(?:er\w*)? ?(?:prol|mod|cont|ret|retard|lent)|\blp\b|\bxr\b|\bretard)|lib(?:er\w*)? ?(?:prol|mod|cont|ret)|liberacao (?:prol|cont|modif|lenta)|acao prolongada"),("suspensão/solução oral",r"xarope|\bxpe\b|sol(?:ucao)? or|sus(?:p\w*)? or|suspensao|elixir|gotas|\bgot\b|\bgran\b|granulado|\bpo (?:or|p)|solucao oral|\bemul or|po oral|sache|\belx\b"),("tópica",r"colut|(?:pasta|\bpas\b) or|creme|\bcrem?\b|pom(?:ada)?\b|\bgel\b|\bderm\b|locao|topic|\btop\b|xamp|\bxam\b|pasta|unguento|\bemul\b|\bbuc\b"),("sólida oral",r"compr|\bcom\b|\bcap\b|capsula|drag|\bdrg\b|\btabl\b|past\b|pastilha|goma|\bcp\b")]
FORMA = [(a, re.compile(b)) for a, b in FORMA]
@functools.lru_cache(None)
def forma(t, livre=False):
    if livre: t = re.sub(r"\b(?:ASSOC\w*|JUNTO)\b[ _.]*(?:COM|C/)?|\bCOM\b", " ", sa(t).upper())   # no CATMAT "COM" é preposição, não comprimido
    t = " " + re.sub(r"[^a-z0-9%/\-]+", " ", sa(t).lower()).replace("gel mole", "mole").replace("gel dura", "dura").replace("gelatinosa", "") + " "
    for a, r in FORMA:
        if r.search(t): return a
    return None
VIA = {"injetável pó":"parenteral","injetável":"parenteral","sólida oral":"oral","sólida oral LP":"oral","suspensão/solução oral":"oral","tópica":"tópica","inalatória":"inalatória","nasal":"nasal","oftálmica":"oftálmica","otológica":"otológica","vaginal":"vaginal","retal":"retal","transdérmica":"transdérmica","implante/DIU":"implante"}
CONJ = "mofetila disoproxila alafenamida medoxomila etexilato axetila pivoxila proxetila marboxila deruxtecana entansina vedotina govitecana ozogamicina tesirina mertansina ravtansina".split()
ROT = r"(?:CONCENTRA\w*|DOSAGEM\w*|FORMA\w*|APRESENTA\w*|CARACTER\w*|USO|INDICA\w*|ADICIONA\w*|APLICA\w*|TIPO\w*|OUTROS|COMPOSI\w*|COMPONENTES\w*|PRINCIPIO ATIVO|ORIGEM|TEOR\w*|VITS|PUREZA|ASPECTO|FATOR|NOME|MINERAIS|VITAMINAS|EMBALAGEM)"
INS = "GLARGINA LISPRO ASPARTE ASPART DEGLUDECA DETEMIR GLULISINA HUMANA".split()
def catmat(desc, pdm, conhecidos=frozenset()):
    """descrição CATMAT -> (texto dos componentes, sal/éster/conjugado declarado)"""
    t = re.sub(r"[\s_]+", " ", sa(desc).upper()); t = re.sub(r"\bASSOC\w*\.?\s*", "ASSOCIADO ", t).replace("ASSOCIADO C/", "ASSOCIADO COM "); nome = sa(pdm).upper(); extra = []
    if nome.startswith("IMUNOGLOBULINA"):
        z = re.search(r"ANTI[- ]?(TETANIC\w*|RABIC\w*|HEPATITE B|TIMOCIT\w*|BOTULIN\w*|VARICELA)", t)
        if z: nome = "IMUNOGLOBULINA ANTI " + z[1]
    if nome.strip() == "GONADOTROPINA": nome += " CORIONICA" if "CORIONIC" in t else " MENOPAUSICA" if "MENOP" in t else ""
    m = re.search(rf"ASSOCIAD[OA]S?\s*(?:A|AO|AOS|AS|COM|C/)\s+(.+?)(?=,\s*{ROT}[ \w]*:|,\s*\d|,\s*(?:CREME|POMADA|GEL|SOLU|SUSP|XAROPE|INJET|COMPRIM|CAPSUL|COLIR|SPRAY|PO |LIBER|NA FORMA|AEROS|DRAGE|EMULS|ELIXIR|LOCAO)|$)", t)
    if m: extra = [x for x in re.split(r"\+|,| E |&", m[1]) if len(x.strip()) > 3]
    c = re.search(r"COMPOSICAO:\s*(?:SAL\s+)?([A-Z ]+?)\s*(?:,|$)", t); comp = c[1].strip() if c and "ASSOCIAD" not in c[1] else ""; cj = [x for x in CONJ if x.upper() in t]
    if cj: nome += " " + " ".join(x for x in cj if x.upper() not in nome)
    if nome.strip() == "INSULINA": nome += " " + " ".join([x for x in INS if re.search(rf"\b{x}\b", t)] or (["HUMANA"] if re.search(r"\bNPH\b|REGULAR", t) else [])) + "".join(f" {x}" for x in ("NPH","REGULAR","PROTAMINA") if re.search(rf"\b{x}\b", t)); extra = [] if "HUMANA" in nome else extra
    if nome.startswith("IMUNOGLOBULINA") and re.search(r"ANTI[- ]?RHO", t): nome = "IMUNOGLOBULINA ANTI RHO"
    if re.match(r"TROMETAMOL\b", nome) and comp and ativo(comp)[0] in conhecidos: nome, comp = comp, ""
    mc = re.search(r"COMPOSICAO:[^,]*\bCOM ([A-Z]{5,}(?: [A-Z]+)?)\s*(?:,|$)", t)
    if mc and not extra and ativo(mc[1])[0] in conhecidos and ativo(mc[1])[0] != ativo(nome)[0]: extra = [mc[1]]
    if comp and not extra and conhecidos:
        q = ativo(comp)[0]
        if q in conhecidos and q != ativo(nome)[0] and len(q) > 5: extra = [comp]
    return " + ".join([nome] + extra), comp

VP = re.compile(r"lipossom|complexo lipidico|coloidal")
def variante(desc, est):
    """éster, tipo de insulina ou veículo especial, procurado em TODA a descrição (não só em COMPOSIÇÃO)"""
    W = [VAR.get(x, x) for x in re.findall(r"[a-z]+", sa(desc).lower())]; e = {x for x in W if x in ESTT} | set(est.split()); e -= set() if "insulin" in sa(desc).lower() else {"protamina","nph","regular"}
    if re.search(r"MAGNESIC", sa(desc).upper()) and re.search(r"\b(?:OME|PANTO)PRAZOL", sa(desc).upper()): e.add("magnesico")   # MUPS/magnésico: produto e preço distintos do ácido livre ou sódico
    return " ".join(sorted(e))
EQ = re.compile(r"\(?\s*(?:EQUIVALENTE?S?|EQUIV\.?|CORRESPONDE\w*|TEOR)\b(?:\s+(?:A|AO|DE|EM))*", re.I)
def conc2(desc):
    """(principal, alternativa): separa 'X equivalente a Y' para não somar as duas expressões da mesma dose"""
    P = EQ.split(sa(desc), maxsplit=1)
    if len(P) == 1: return sconc(conc(desc)), None
    a, b = conc(P[0]), conc(P[1]); return (sconc(a) or sconc(b)), (sconc(b) if a else None)
# razões sal/base ou sal/elemento conhecidas: usadas só quando o registro das compras já aponta a formulação
RAZ = {"calcio carbonato":(2.5,),"calcio carbonato + colecalciferol":(2.5,),"ferroso sulfato":(5.0,),"epinefrina + lidocaina":(1.82,1.2,),"bupivacaina + epinefrina":(1.82,),"epinefrina + levobupivacaina":(1.82,),"diclofenaco":(1.16,),"valproato":(1.152,),"betametasona":(1.286,),"betametasona + cetoconazol":(1.28,),"betametasona + cetoconazol + neomicina":(1.28,1.667),"fentanila":(1.57,),"lidocaina + norepinefrina":(2.0,)}
def razao(ch, a, b):
    A, B, F = toks(a), toks(b), RAZ.get(ch, ())
    if not F or len(A) != len(B): return False
    for (v, u), (w, z) in zip(sorted(A, key=lambda x: (x[1], x[0])), sorted(B, key=lambda x: (x[1], x[0]))):
        if u != z or not (perto(v, w) or any(perto(max(v, w)/min(v, w), f, .03) for f in F)): return False
    return True
def toks(c): return sorted((float(x.split(" ")[0]), x.split(" ")[1]) for x in c.split(" + ")) if isinstance(c, str) and c else []
def perto(a, b, tol=.03): return a == b or (min(a, b) > 0 and abs(a-b)/max(a, b) <= tol)
def igual(A, B): 
    if len(A) != len(B): return False
    B = list(B)
    for v, u in A:
        z = next((y for y in B if y[1] == u and perto(v, y[0])), None)
        if z is None: return False
        B.remove(z)
    return True
def conc_compat(cat, cmed, vol):
    """compara concentração do catálogo com a da CMED: 'igual', 'equivalente' (total x por ml, soma de associação) ou None"""
    A, B = toks(cat), toks(cmed)
    if not A or not B: return None
    if igual(A, B): return "igual"
    m = re.match(r"([\d.]+) (ml|g|l)", vol if isinstance(vol, str) else ""); V = float(m[1])*(1000 if m[2] == "l" else 1) if m else None
    if V:
        T = [(v*V, u[:-3]) if u.endswith("/ml") else (v, u) for v, u in B]; D = [(v/V, u+"/ml") if "/" not in u else (v, u) for v, u in B]
        if igual(A, T) or igual(A, D): return "equivalente"
    if len(A) > 1 and len(B) == 1 and len({u for _, u in A}) == 1 and A[0][1] == B[0][1] and perto(sum(v for v, _ in A), B[0][0]): return "equivalente"
    return None
def forma_compat(cat, cmed, desc="", registro=False):
    if cat == "injetável" and cmed == "injetável pó" and not registro and re.search(r"(?:SOLUCAO|SUSPENSAO|EMULSAO)\s+(?:P/ ?)?INJ", sa(desc).upper()): return False   # "solução injetável" explícita só casa com pó se o registro confirmar
    return cat is None or cat != cat or cat == cmed or (cat == "injetável" and cmed == "injetável pó") or (cat == "suspensão/solução oral" and cmed == "suspensão/solução oral")
