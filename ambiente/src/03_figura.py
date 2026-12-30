"""Máximos registrados por substância: manancial e água tratada (escala log)."""
from pathlib import Path
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[1]; d = pd.read_csv(R/"data/resumo_por_substancia.csv")
d = d[~d.classe.str.contains("insumo") & d.max_manancial_ng_l.notna()].nlargest(24, "max_manancial_ng_l").iloc[::-1].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8.6, 8)); A, B, T = "#2a78d6", "#eb6834", "#52514e"
ok = d.max_tratada_ng_l.notna()
ax.hlines(d.index[ok], d.max_manancial_ng_l[ok], d.max_tratada_ng_l[ok], color="#c3c2b7", lw=2, zorder=1)
ax.scatter(d.max_manancial_ng_l, d.index, s=62, color=A, edgecolor="white", lw=1.5, zorder=3, label="Manancial (água bruta)")
ax.scatter(d.max_tratada_ng_l[ok], d.index[ok], s=62, color=B, marker="D", edgecolor="white", lw=1.5, zorder=3, label="Água tratada")
ax.set_xscale("log"); ax.set_yticks(d.index, d.substancia); ax.set_xticks([10, 100, 1000, 10000], ["10", "100", "1.000", "10.000"]); ax.minorticks_off(); ax.set_xlim(10, 40000)
ax.grid(axis="x", color="#e8e7e1", lw=.8); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(length=0, colors=T)
ax.set_xlabel("ng/L (escala logarítmica)", color=T); fig.suptitle("Maior concentração registrada no Brasil, por remédio", x=.02, ha="left", fontsize=13, weight="bold")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=2, frameon=False, borderaxespad=0)
fig.text(.02, .012, "São máximos, não valores típicos; os 24 maiores no manancial. Sem losango: não detectado, sem dado ou ilegível na fonte (naproxeno).\nFonte: revisão de 2021, doi 10.3390/ijerph182211765 (CC BY 4.0), Tabela 1.", fontsize=8, color=T)
fig.tight_layout(rect=(0, .045, 1, .985)); fig.savefig(R/"figuras/maximos_brasil.png", dpi=140, facecolor="white")
