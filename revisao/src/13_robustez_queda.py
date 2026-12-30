"""A queda por ajuizamento é real ou atraso de registro/contagem? Concessão em até 365 dias, por liminar OU sentença; só processos atualizados após o prazo."""
import sys; sys.path.insert(0, "artigo_judicializacao/src")
from cj import *
d = pr.base(); W = lambda y, p: round(100*float(np.average(np.asarray(y, float), weights=p)), 1); FIM_ = d.atual.max(); print("última atualização", FIM_)
C = [("2022-10-01","2023-10-01"),("2023-10-01","2024-09-20"),("2024-10-01","2025-10-01")]
for ramo in ("Estadual","Federal"):
    for a, b in C:
        g = d[(d.ramo == ramo)&(d.aj >= a)&(d.aj < b)]; up = g[(g.atual-g.aj).dt.days >= 365]
        for nome, z in (("todos", g), ("atualizados após 365d", up)):
            lim = z.tut_ok&z.dias_tut.between(0, 365); sen = z.suc&z.dias_sent.between(0, 365); neg = (z.sent.eq("improc")&z.dias_sent.between(0, 365)); sm = (z.sem_merito-z.aj).dt.days.between(0, 365); inc = (z.incomp-z.aj).dt.days.between(0, 365)
            print(ramo, a[:7], nome, "n", len(z), "| liminar ou sentença favorável em 1 ano", W(lim|sen, z.peso), "| improcedente", W(neg&~lim, z.peso), "| extinta s/ mérito", W(sm&~lim&~sen, z.peso), "| incompetência", W(inc&~lim&~sen, z.peso), "| nada", W(~(lim|sen|neg|sm|inc), z.peso))
# movimentos por processo e transferência de competência
g = d[(d.ramo == "Estadual")&(d.aj >= "2023-10-01")&(d.aj < "2025-10-01")]; g["p"] = g.aj >= "2024-09-20"; print("dias desde a última atualização (mediana)", ((FIM_-g.atual).dt.days).groupby(g.p).median().to_dict())
x = g[g.incomp.isna()]; print("sem as que tiveram incompetência: favorável/ajuizada em 90d", [W((x.tut_ok&x.dias_tut.between(0, 90))[x.p == i], x.peso[x.p == i]) for i in (False, True)])
