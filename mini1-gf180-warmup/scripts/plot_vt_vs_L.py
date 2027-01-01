import numpy as np
import matplotlib.pyplot as plt

# rows from the earlier deterministic runs; used only if the CSV does not already have them
EXTRA = {0.28: (0.610, 0.484), 1.0: (0.645, 0.626)}

d = {}
for line in open("results/vt_vs_L.csv").read().splitlines()[1:]:
    L, vl, vs, _ = line.split(",")
    d[float(L)] = (float(vl), float(vs))
for L, v in EXTRA.items():
    d.setdefault(L, v)

L = np.array(sorted(d))
vl = np.array([d[x][0] for x in L])
vs = np.array([d[x][1] for x in L])
dibl = (vl - vs) / 3.25 * 1000                      # mV/V

INK2, GRID, BLUE, ORANGE = "#666666", "#e7e7e7", "#257de0", "#f47230"
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4))

a1.plot(L, vl, "o-", color=BLUE, ms=6, lw=1.5, label="Vt,lin (Vd = 0.05 V)")
a1.plot(L, vs, "s-", color=ORANGE, ms=6, lw=1.5, label="Vt,sat (Vd = 3.3 V)")
a1.set_ylabel("Vt, constant current (V)")
a1.set_title("Vt vs L", loc="left", fontsize=11, fontweight="bold")
a1.legend(frameon=False, fontsize=9, loc="lower right")

a2.plot(L, dibl, "o-", color=BLUE, ms=6, lw=1.5)
a2.set_ylabel("DIBL (mV/V)")
a2.set_title("DIBL vs L", loc="left", fontsize=11, fontweight="bold")

for ax in (a1, a2):
    ax.set_xscale("log")
    ax.set_xticks([0.3, 0.5, 1, 2, 5])
    ax.set_xticklabels(["0.3", "0.5", "1", "2", "5"])
    ax.minorticks_off()
    ax.set_xlabel("L (µm), W = 10 µm")
    # for edge in (0.5, 1.2):                         # BSIM4 bin edges
    #     ax.axvline(edge, color=INK2, lw=0.8, ls=":")
    # ax.grid(color=GRID); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
# a1.text(0.5, a1.get_ylim()[0], " bin edges", color=INK2, fontsize=8, va="bottom")

fig.suptitle("GF180MCU nfet_03v3, typical corner, 27 °C (simulated, no mismatch)", x=0.01, ha="left", fontsize=9, color=INK2)
fig.tight_layout()
fig.savefig("results/vt_vs_L.png", dpi=200)