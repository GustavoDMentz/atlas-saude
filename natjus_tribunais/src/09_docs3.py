from nj import *
L=[("to_natjus","https://tjto.jus.br/saude/natjus-nucleos-de-apoio-tecnico-ao-judiciario"),("ba_natjus","https://www.tjba.jus.br/portal/nucleo-de-apoio-tecnico-do-judiciario-nat-jus/"),("al_natjus","https://www.tjal.jus.br/natjus"),("al_cgj","https://cgj.tjal.jus.br/index_130.php?pag=verNoticia&not=23187"),("pi_portaria1247","https://transparencia.tjpi.jus.br/legislacoes/2987/public"),("pi_acordo_tj","https://www.tjpi.jus.br/portaltjpi/tjpi/noticias-tjpi/judiciario-piauiense-firma-acordo-de-cooperacao-para-auxiliar-nos-litigios-relacionados-a-saude/"),("adjus_perfil","https://redenatjus.org.br/projeto-ad-jus-avanca-na-construcao-do-perfil-de-competencias-do-profissional-do-natjus/"),("adjus_consulta","https://redenatjus.org.br/participe-da-construcao-do-perfil-de-competencia-do-profissional-do-natjus/"),("rs_telessaude","https://www.ufrgs.br/telessauders/natjus/"),("rs_rudi","https://www.trf3.jus.br/documentos/emag/Cursos/Saude_Publica/Rudi_Roman.pdf"),("sp_natjus2","https://www.tjsp.jus.br/natjus"),("rr_capacita","https://www.tjrr.jus.br/index.php/nat-jus"),("rs_ato006","https://www.tjrs.jus.br/publicacoes/publ_adm_xml/monta1.php?codigo=006/2024-P"),("mt_noticia_oficial","https://www.tjmt.jus.br/noticias/2026/5/tjmt-abre-habilitacao-para-empresa-emitir-notas-tecnicas-na-saude-suplementar"),("rj_noticia","https://www.tjrj.jus.br/noticias-de-saude/noticia/-/visualizar-conteudo/10136/406344225"),("pe_ato648","https://portal.tjpe.jus.br/web/comite-estadual-de-saude/nats/natjus")]
R=lote(L,4); rx=r"(?i)m[ée]dicos?\b|farmac|composi|equipe|cargo|sele[çc]|credenc|capacit|estat[íi]st|econom|engenh|profission"
for k,p in R.items():
    if not p: continue
    t=re.sub(r"\s+"," ",texto(p)); print("\n##",k,len(t)); v=[]
    for m in re.finditer(rx,t):
        if v and m.start()-v[-1]<420: continue
        v.append(m.start()); print(" ·",t[max(0,m.start()-120):m.start()+330])
        if len(v)>=6: break
