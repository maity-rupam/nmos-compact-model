import glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10,
    "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": BASE, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.facecolor": "white", "axes.facecolor": "white",
})

W = 10e-6
SETS = [  # label, L [m], result files, raw data files, colour
    ("L = 0.28 µm", 0.28e-6, "results/vt_mm_L0p28*.txt", "data/mm/L0p28_*.txt", BLUE),
    ("L = 1.0 µm",  1.0e-6,  "results/vt_mm_L1p0*.txt",  "data/mm/L1p0_*.txt",  ORANGE),
]

def sigma_hand(L):   # mV, from the PDK mismatch formula
    return 0.7071 * 0.007148 / np.sqrt((L*1e6 - 0.15) * (W*1e6 + 0.1)) * 1e3

have = []
for label, L, rpat, dpat, col in SETS:
    files = sorted(glob.glob(rpat))
    if files:
        v = np.concatenate([np.loadtxt(f, ndmin=1) for f in files]) * 1e3   # mV
        have.append((label, L, dpat, col, v))

# ---- Figure 1: histograms ----
fig, axes = plt.subplots(1, len(have), figsize=(5.0*len(have), 3.8), squeeze=False)
for ax, (label, L, dpat, col, v) in zip(axes[0], have):
    n, m, s = len(v), v.mean(), v.std(ddof=1)
    coarse = np.allclose(v, np.round(v))          # values printed to 1 mV
    centre = round(m) if coarse else m
    edges = np.arange(-20.5, 20.6, 2.0) if coarse else np.arange(-18, 18.01, s/3)
    ax.hist(v - centre, bins=edges, density=True, color=col, edgecolor="white", linewidth=1.5)
    xs = np.linspace(-18, 18, 400)
    mu = m - centre
    ax.plot(xs, np.exp(-(xs-mu)**2/(2*s**2))/(s*np.sqrt(2*np.pi)), color=INK, lw=1.2)
    ax.text(0.97, 0.95, f"N = {n}\nmean = {m/1e3:.4f} V\nσ = {s:.2f} mV\nPDK formula: {sigma_hand(L):.2f} mV",
            transform=ax.transAxes, ha="right", va="top", fontsize=9, color=INK)
    ax.set_title(label, loc="left", fontsize=11, fontweight="bold")
    ax.set_xlim(-18, 18)
    ax.set_xlabel(f"Vt − {centre/1e3:.3f} V  (mV)")
    ax.set_ylabel("probability density (1/mV)")
fig.tight_layout()
fig.savefig("results/mc_mismatch_hist.png", dpi=200)

# ---- Figure 2: Pelgrom ----
fig, ax = plt.subplots(figsize=(5.2, 3.8))
xs = np.linspace(0, 1.0, 50)
ax.plot(xs, 0.7071*7.148*xs, color=INK2, lw=1.5, ls="--", label="PDK formula: 0.7071 · 7.148 mV·µm / √area")
for label, L, dpat, col, v in have:
    x = 1/np.sqrt((L*1e6 - 0.15) * (W*1e6 + 0.1))
    s = v.std(ddof=1)
    ax.errorbar(x, s, yerr=s/np.sqrt(2*(len(v)-1)), fmt="o", color=col, ms=8,
                mec="white", mew=1.5, capsize=3, lw=1.5)
    ax.annotate(label, (x, s), xytext=(8, 6), textcoords="offset points", fontsize=9, color=INK)
ax.set_xlim(0, 1.0); ax.set_ylim(0, 6)
ax.set_xlabel("1 / √(Leff · Weff)  (1/µm)"); ax.set_ylabel("σ(Vt) (mV)")
ax.legend(frameon=False, loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig("results/mc_mismatch_pelgrom.png", dpi=200)

# ---- Figure 3: Id-Vg overlay ----
fig, axes = plt.subplots(1, len(have), figsize=(5.0*len(have), 3.8), squeeze=False, sharey=True)
for ax, (label, L, dpat, col, v) in zip(axes[0], have):
    for f in sorted(glob.glob(dpat))[:60]:
        d = np.loadtxt(f)
        ax.plot(d[:, 0], np.abs(d[:, 1]), color=col, lw=1.0, alpha=0.35)
    crit = 100e-9 * W / L
    ax.axhline(crit, color=INK2, lw=1, ls="--")
    mv = v.mean() / 1e3
    ax.text(mv - 0.145, crit*1.3, "100 nA · W/L", fontsize=8, color=INK2)
    ax.set_yscale("log"); ax.set_xlim(mv - 0.15, mv + 0.10); ax.set_ylim(1e-9, 1e-4)
    ax.set_title(label, loc="left", fontsize=11, fontweight="bold")
    ax.set_xlabel("Vg (V)"); ax.set_ylabel("Id (A)")
fig.tight_layout()
fig.savefig("results/mc_mismatch_idvg_overlay.png", dpi=200)
print("saved 3 figures in results/")