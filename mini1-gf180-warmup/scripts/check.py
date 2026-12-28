import numpy as np
import matplotlib.pyplot as plt

Vg, Id = np.loadtxt("data/L0p28_sat.txt", unpack=True)
s = np.sqrt(np.abs(Id))
ds = np.gradient(s, Vg)
i = np.argmax(ds)
print("i =", i, " Vg[i] =", Vg[i], " sqrt(Id)[i] =", s[i], " slope =", ds[i])
print("intercept =", Vg[i] - s[i] / ds[i])

plt.plot(Vg, s)
plt.axvline(Vg[i], ls=":", c="gray")
plt.plot([Vg[i] - s[i] / ds[i], Vg[i]], [0, s[i]], "r")
plt.xlabel("Vg (V)"); plt.ylabel("sqrt(Id)")
plt.savefig("results/esr_check.png", dpi=150)