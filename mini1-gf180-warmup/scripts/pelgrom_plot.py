import glob
import numpy as np
import matplotlib.pyplot as plt

W = 10.0                      # um, drawn width
DW, DL = 0.1, 0.15            # Weff = W + 0.1, Leff = L - 0.15 (um), from the PDK
A_PDK = 0.7071 * 7.148        # mV*um, single-device slope from the PDK formula

SETS = {0.28: "L0p28", 0.6: "L0p6", 1.0: "L1p0", 2.0: "L2p0"}

x, s, err, Ls = [], [], [], []
for L, tag in SETS.items():
    files = glob.glob(f"results/vt_mm_{tag}*.txt")     # L0p28 also picks up L0p28b
    v = np.concatenate([np.loadtxt(f) for f in files]) * 1000   # mV
    n, sd = len(v), v.std(ddof=1)
    x.append(1 / np.sqrt((L - DL) * (W + DW)))
    s.append(sd)
    err.append(sd / np.sqrt(2 * (n - 1)))
    Ls.append(L)
    print(f"L={L:<5} n={n}  sigma={sd:.3f} mV  x={x[-1]:.4f}")

x, s, err = map(np.array, (x, s, err))
slope = (x * s).sum() / (x * x).sum()                  # fit through the origin
print(f"fit slope = {slope:.3f} mV*um   PDK = {A_PDK:.3f} mV*um")

fig, ax = plt.subplots(figsize=(6, 4.5))
xx = np.linspace(0, x.max() * 1.1, 50)
ax.plot(xx, A_PDK * xx, color="#191919", lw=1.5, label=f"PDK formula, slope {A_PDK:.2f} mV·µm")
ax.plot(xx, slope * xx, color="#f47230", lw=1.5, ls="--", label=f"fit through origin, slope {slope:.2f} mV·µm")
ax.errorbar(x, s, yerr=err, fmt="o", color="#257de0", ms=7, capsize=3, label="Monte Carlo, N = 400 each")
for xi, si, L in zip(x, s, Ls):
    ax.annotate(f"L = {L} µm", (xi, si), textcoords="offset points", xytext=(-8, 8), ha="right", fontsize=9, color="#666666")

ax.set_xlabel("1 / √(Leff · Weff)   (1/µm)")
ax.set_ylabel("σ(Vt_lin)   (mV)")
ax.set_title("Pelgrom plot: Vt_lin mismatch, W = 10 µm (simulated)", loc="left", fontsize=11, fontweight="bold")
ax.set_xlim(0, x.max() * 1.1); ax.set_ylim(0)
ax.grid(color="#e7e7e7"); ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout()
fig.savefig("results/mc_mismatch_pelgrom.png", dpi=200)