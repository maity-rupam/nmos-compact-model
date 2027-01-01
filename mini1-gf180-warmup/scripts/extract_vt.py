import argparse
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from vt_methods import vt_constant_current, vt_elr, vt_yfunction, vt_esr, ss_weak_inversion

p = argparse.ArgumentParser()
p.add_argument("file")
p.add_argument("--W", type=float, required=True)   # metres
p.add_argument("--L", type=float, required=True)   # metres
p.add_argument("--Vd", type=float, required=True)  # volts
a = p.parse_args()

Vg, Id = np.loadtxt(a.file, unpack=True)
Id = np.abs(Id)

vt_cc = vt_constant_current(Vg, Id, a.W, a.L)
vt_e = vt_elr(Vg, Id, a.Vd)
vt_y, A, theta, (vgf, Yf, slope, icpt) = vt_yfunction(Vg, Id)

print(f"Constant current (100 nA*W/L): {vt_cc:.4f} V")
if a.Vd <= 0.2:
    print(f"ELR (max gm, minus Vd/2)     : {vt_e:.4f} V")
    print(f"Y-function                   : {vt_y:.4f} V   (theta = {theta:.4f} 1/V)")
    print(f"Subthreshold swing: {ss_weak_inversion(Vg, Id, a.W, a.L):.1f} mV/dec")
else:
    print(f"ESR (sqrt(Id) extrapolation) : {vt_esr(Vg, Id):.4f} V")


# fig, ax = plt.subplots(1, 2, figsize=(10, 4))
# ax[0].semilogy(Vg, Id)
# ax[0].axhline(100e-9 * a.W / a.L, ls="--", c="gray")
# ax[0].axvline(vt_cc, ls=":", c="r")
# ax[0].set(xlabel="Vg (V)", ylabel="Id (A)", title="Constant current")
# ax[1].plot(vgf, Yf, "o", ms=3)
# xx = np.array([vt_y, vgf.max()])
# ax[1].plot(xx, slope * xx + icpt)
# ax[1].set(xlabel="Vg (V)", ylabel="Id/sqrt(gm)", title="Y-function fit")
# plt.tight_layout()
# plt.savefig("results/vt_methods.png", dpi=150)