"""Base dos 27 estados: demografia, renda, educação, longevidade, planos, advogados, especialistas, centros, processos, concessões, despesa judicial, pacientes tratados."""
from c8 import *; import pandas as pd, numpy as np
P = BR.parent/"proc"; COD = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(), "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split()))
R = lambda k: pd.read_csv(D8/f"ibge_{k}.csv", dtype={"cod":str}).assign(uf=lambda d: d.cod.map(COD)); B = R("pop2026").set_index("uf")[["nome","valor"]].rename(columns={"valor":"pop"})
B["regiao"] = [{"1":"Norte","2":"Nordeste","3":"Sudeste","4":"Sul","5":"Centro-Oeste"}[{v:k for k,v in COD.items()}[u][0]] for u in B.index]
i = R("censo_idade"); i = i[i.Idade.ne("Total")]; q = i[i.Idade.str.match(r"^(\d+ a \d+ anos|100 anos ou mais)$")].copy(); q["ini"] = q.Idade.str.extract(r"^(\d+)")[0].astype(int); q = q[(q.ini%5 == 0)]; T = q.groupby("uf").valor.sum(); f = lambda m: q[m].groupby("uf").valor.sum()/T
B["p60"], B["p0_14"], B["homens"] = f(q.ini >= 60), f(q.ini < 15), q[q.Sexo.eq("Homens")].groupby("uf").valor.sum()/T; q.groupby(["uf","Sexo","ini"]).valor.sum().reset_index().to_csv(D8/"pop_idade_uf.csv", index=False)
B["nasc"] = R("nasc").set_index("uf").valor; r = R("renda"); c = [x for x in r.columns if x.startswith("Classes")][0]; B["renda"] = r[r[c].eq("Total")].set_index("uf").valor; B["gini"] = R("gini").set_index("uf").valor; B["pib_pc"] = R("pib").set_index("uf").valor*1000/B["pop"]
e = R("estudo"); B["estudo"] = e[e["Grupo de idade"].eq("25 anos ou mais")].set_index("uf").valor if e["Grupo de idade"].eq("25 anos ou mais").any() else e[e["Grupo de idade"].eq("15 anos ou mais")].set_index("uf").valor; v = R("vida"); B["vida"] = v[v.Ano.astype(str).eq("2026")].set_index("uf").valor
t = html = (BR/"ans/cobertura_uf_2610.html").read_text(encoding="utf-8"); import html as H; an = dict(re.findall(r'"([^"]+)";([\d,]+)', H.unescape(t))); B["plano"] = B.nome.map(lambda n: float(an[n].replace(",",".")))
o = re.sub(r"[|\s]{2,}", "|", re.sub(r"<[^>]+>", "|", (BR/"oab/quadro.html").read_text(errors="ignore"))); ad = {}
for u, m in re.findall(r"\|([A-Z]{2})\|([\d.]+)\|", o[o.find("SECCIONAL"):]): ad.setdefault(u, int(m.replace(".","")))     # primeira tabela: total de regulares
B["adv"] = B.index.map(ad)/B["pop"]*1e5
# especialistas e centros
L = [pd.read_parquet(x).assign(uf=x.stem[2:4]) for x in sorted((P/"pf").glob("*.parquet"))]
if L:
    d = pd.concat(L); s = d[d.sus].groupby(["uf","esp"]).pid.nunique().unstack(fill_value=0); a = d.groupby(["uf","esp"]).pid.nunique().unstack(fill_value=0)
    for k in ("geneticista","neurologista","hematologista","oncologista","pneumologista","imunologista","reumatologista","dermatologista","pediatra"): B[f"{k}_sus"], B[k] = s[k]/B["pop"]*1e5, a[k]/B["pop"]*1e5
    B["medicos"] = d.groupby("uf").pid.nunique()/B["pop"]*1e5; B["n_geneticista"] = a["geneticista"]; d[d.sus].groupby(["mun","esp"]).pid.nunique().unstack(fill_value=0).to_csv(D8/"especialistas_mun.csv"); cap = pd.read_csv(BR/"geo/municipios.csv", dtype={"codigo_ibge":str}); cp = set(cap[cap.capital.eq(1)].codigo_ibge.str[:6]); B["neuro_capital"] = d[d.sus&d.esp.eq("neurologista")&d.mun.isin(cp)].groupby("uf").pid.nunique()/s["neurologista"]
h = pd.read_csv(D8/"habilitacoes.csv", dtype=str); h["g"] = h.SGRUPHAB; rr = h[h.g.isin(["3501","3502","3503","3504","3505","3506","3507","3508","3509","3510","3511","3512"])].drop_duplicates("CNES"); rr.to_csv(D8/"centros_raras.csv", index=False); B["centros_raras"] = rr.groupby(rr.CODUFMUN.str[:2].map(COD)).CNES.nunique(); B["centros_raras"] = B.centros_raras.fillna(0); B["triagem_fc"] = h[h.g.eq("1407")].groupby(h.CODUFMUN.str[:2].map(COD)).CNES.nunique()
# distância da população ao centro de doenças raras mais próximo
m = pd.read_csv(BR/"geo/municipios.csv", dtype={"codigo_ibge":str}).set_index("codigo_ibge"); pm = R("pop2026mun").set_index("cod").valor; m["pop"] = pm; m = m[m["pop"].notna()]; m["c6"] = m.index.str[:6]; ce = m[m.c6.isin(rr.CODUFMUN.str[:6])]; la, lo = np.radians(m.latitude.values)[:, None], np.radians(m.longitude.values)[:, None]; l2, o2 = np.radians(ce.latitude.values)[None], np.radians(ce.longitude.values)[None]
m["dist_km"] = (2*6371*np.arcsin(np.sqrt(np.sin((la-l2)/2)**2+np.cos(la)*np.cos(l2)*np.sin((lo-o2)/2)**2))).min(1); m["uf"] = m.index.str[:2].map(COD); B["dist_raras"] = m.groupby("uf").apply(lambda x: np.average(x.dist_km, weights=x["pop"])); m[["nome","uf","pop","latitude","longitude","dist_km"]].to_csv(D8/"municipios.csv")
# hemofilia (registro Hemovida) e Judiciário
z = {}; tx = (BR/"docs/coag2025.pdf.txt").read_text(); tx = tx[tx.find("Tabela 5. Prevalência das Coagulopatias Hereditárias e demais"):]; tx = tx[tx.find("unidade federada e região"):tx.find("Tabela 6.")]
for u, x, y, w in re.findall(r"^\s*([A-Z]{2})\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", tx, re.M): z[u] = (int(x.replace(".","")), int(y.replace(".","")), int(w.replace(".","")))
B["hemoA"], B["hemoB"], B["vw"] = [B.index.map(lambda u: z[u][k]) for k in range(3)]; B["hemoA_100k_h"] = B.hemoA/(B["pop"]*B.homens)*1e5
V = pd.read_csv(D4b/"volume_tribunal.csv").set_index("trib"); tj = {u: "tj"+u.lower() for u in COD.values()}; tj["DF"] = "tjdft"; p = pd.read_parquet(D4b/"processos.parquet", columns=["trib","ano","ibge","aj","exec_autonoma"]); p = p[p.trib.str.startswith("trf")&p.ibge.notna()&p.aj.dt.year.between(2023, 2025)]; p["uf"] = p.ibge.astype(int).astype(str).str[:2].map(COD); fr = p.groupby("trib").uf.value_counts(normalize=True)
Y = ["2023","2024","2025"]; B["acoes_tj"] = B.index.map(lambda u: V.loc[tj[u], Y].mean()); B["acoes_trf"] = 0.
for (t_, u), x in fr.items(): B.loc[u, "acoes_trf"] += x*V.loc[t_, Y].mean()
B["acoes"] = B.acoes_tj+B.acoes_trf; B["acoes_100k"] = B.acoes/B["pop"]*1e5
A = pd.read_csv(D4b/"antes_depois.csv"); 
for k, n in (("sentenca","conc"),("liminar","limi")): w = A[A.des.eq(k)].set_index("trib"); B[n+"_pre"], B[n+"_pos"] = B.index.map(lambda u: w.pre.get(tj[u])), B.index.map(lambda u: w.pos.get(tj[u]))
s = pd.read_csv(D5/"sentencas_estados.csv"); s = s[s.ano.isin([2024, 2025])]; fi = pd.read_csv(D2/"ipca_fator_2009.csv", parse_dates=["data"]); fa = fi.groupby(fi.data.dt.year).fator.mean(); s["r"] = s.sentencas_custeio*s.ano.map(fa); B["desp_jud_pc"] = s.groupby("uf").r.mean()/B["pop"]; s["sr"] = s.saude_pago*s.ano.map(fa); B["saude_pc"] = s.groupby("uf").sr.mean()/B["pop"]; B["registra"] = B.desp_jud_pc > 5
B.to_csv(D8/"base_uf.csv"); pd.set_option("display.width", 260); print(B.drop(columns=["nome"]).round(2).to_string()); print(B.isna().sum()[lambda x: x > 0])
