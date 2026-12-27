import numpy as np
import matplotlib.pyplot as plt

Vg, Id = np.loadtxt("data/idvg.txt", unpack=True)
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot(Vg, Id * 1e6)
ax[0].set(xlabel="Vg (V)", ylabel="Id (µA)", title="Linear")
ax[1].semilogy(Vg, np.abs(Id))
ax[1].set(xlabel="Vg (V)", ylabel="|Id| (A)", title="Log")
plt.tight_layout()
plt.savefig("results/idvg.png", dpi=150)