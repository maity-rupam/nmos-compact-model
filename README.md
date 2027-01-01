# GF180MCU NMOS: Vt extraction, short-channel effects and mismatch Monte Carlo

A warm-up project that sets up a reproducible simulation and parameter-extraction flow on the GlobalFoundries GF180MCU open-source PDK. The device is the 3.3 V NMOS (`nfet_03v3`, W = 10 µm, typical corner, 27 °C).

**What it covers**
- Id–Vg simulation in the linear (Vd = 0.05 V) and saturation (Vd = 3.3 V) regions
- Threshold-voltage extraction by several methods (constant current, ELR, Y-function, ESR)
- Vt, DIBL and subthreshold swing versus channel length
- Mismatch-only Monte Carlo analysis, with a Pelgrom plot

**Scope.** All results are simulated from the PDK's BSIM4 compact model. They are not compared with silicon measurements, so nothing here validates the model against hardware.

**Tools:** ngspice 47 (netlists), Python with NumPy and Matplotlib (extraction and plots), shell scripts (sweeps), VS Code.

## Key findings

All results are simulated from the GF180MCU `nfet_03v3` ngspice model (W = 10 µm, typical corner, 27 °C). They are not compared with silicon measurements.

- **Vt depends on the extraction method.** At L = 0.28 µm and Vd = 0.05 V, constant-current, ELR and Y-function give 0.610, 0.628 and 0.675 V, a spread of 65 mV. I learnt new methods to extract Vt. Vt values should be specified along with its method of extraction.
- **Vt vs L.** Constant-current Vt_lin rises from 0.610 V at 0.28 µm to a peak of 0.663 V near 0.5 µm, then falls to 0.612 V at 5 µm. The Vt roll off classic case.
- **DIBL** falls from 38.8 mV/V at 0.28 µm to 2.9 mV/V at 5 µm.
- **Subthreshold swing is flat:** 87.5 ± 0.3 mV/dec (n ≈ 1.47) for L = 0.28 to 5 µm. SS has no length dependence in this PDK model.
- **Mismatch follows Pelgrom scaling.** Mismatch-only Monte Carlo (N = 400 per length, four lengths) matches the PDK's formula within about 5% at each length. The fitted slope is 5.15 mV·µm against 5.05 mV·µm from the PDK.

## Setup and how to reproduce

### Requirements
- ngspice 47 (run in batch mode, `ngspice -b`)
- GF180MCU open PDK, installed with `ciel`: `<PDK version / commit: fill in>`
- Python 3 with NumPy and Matplotlib (`pip install -r requirements.txt`)
- macOS or Linux shell (the sweep scripts use `bash`, `sed` and `awk`)

### PDK path
The netlists include the PDK model files by absolute path:

    /Users/<user>/.ciel/gf180mcuC/libs.tech/ngspice/design.ngspice
    /Users/<user>/.ciel/gf180mcuC/libs.tech/ngspice/sm141064.ngspice   (section: typical)

Edit these two lines in each netlist to match your install. Each netlist loads the `typical` section only. The `fets_mm` section is already included by it, and adding it again gives a redefinition error.

### Run order (from `mini1-gf180-warmup/`)
1. **Id–Vg and Vt.** Simulate `netlists/L0p28_lin.cir`, `L0p28_sat.cir`, `L_1_lin.cir`, `L_1_sat.cir`, then extract with `python scripts/extract_vt.py <data file> --W 10e-6 --L <L> --Vd <Vd>`.
2. **Vt, DIBL and SS vs L.** `./scripts/vt_vs_L.sh`, then `python scripts/plot_vt_vs_L.py`.
3. **Mismatch Monte Carlo.** The loops in `netlists/monte_carlo/` run 400 samples per length. See the Monte Carlo section for the commands.
4. **Pelgrom and histogram plots.** `python scripts/plot_pelgrom.py` and `python scripts/plot_mc.py`.

## Vt extraction methods

Four methods were compared. The constant-current value is the reference used elsewhere in this README.

| Method | Region | Definition |
|---|---|---|
| Constant current | linear, saturation | Vg at Id = I0·W/L, with I0 = 100 nA |
| ELR | linear | x-intercept of the tangent at max gm, minus Vd/2 |
| Y-function | linear | Vt from a linear fit of Y = Id/√gm, which removes mobility degradation |
| ESR | saturation | x-intercept of the tangent to √Id at its steepest point |

DIBL = (Vt,lin − Vt,sat) / (Vd,sat − Vd,lin), with Vd = 0.05 V and 3.3 V, and SS = dVg/dlog10(Id) in weak inversion.

| L (µm) | Region | Constant current (V) | ELR / ESR (V) | Y-function (V) |
|---|---|---|---|---|
| 0.28 | linear | 0.610 | 0.628 | 0.675 |
| 0.28 | saturation | 0.484 | 0.484 | n/a |
| 1.0 | linear | 0.6445 | 0.672 | 0.714 |
| 1.0 | saturation | 0.626 | 0.637 | n/a |

The extrapolation methods depend on mobility degradation and series resistance, so they differ from the constant-current value by up to 65 mV at 0.28 µm. A Vt is only meaningful with its method stated.

![Vt extraction methods](mini1-gf180-warmup/results/vt_methods.png)

## Vt and DIBL vs channel length

Vt (constant current, I0 = 100 nA·W/L) was extracted in the linear region (Vd = 0.05 V) and in saturation (Vd = 3.3 V) for ten lengths from 0.28 to 5 µm. DIBL is (Vt,lin − Vt,sat) / 3.25 V. Each run is deterministic (mismatch off), with W = 10 µm and a 20 mV Vg step.

| L (µm) | Vt_lin (V) | Vt_sat (V) | DIBL (mV/V) |
|---|---|---|---|
| 0.28 | 0.610 | 0.484 | 38.8 |
| 0.4 | 0.6494 | 0.6003 | 15.1 |
| 0.49 | 0.6624 | 0.6282 | 10.5 |
| 0.51 | 0.6628 | 0.6303 | 10.0 |
| 0.6 | 0.6572 | 0.6307 | 8.2 |
| 1.0 | 0.6445 | 0.626 | 5.8 |
| 1.19 | 0.6414 | 0.6246 | 5.2 |
| 1.21 | 0.6409 | 0.6242 | 5.1 |
| 2.0 | 0.6260 | 0.6113 | 4.5 |
| 5.0 | 0.6121 | 0.6027 | 2.9 |

![Vt and DIBL vs L](mini1-gf180-warmup/results/vt_vs_L.png)

- Vt_lin peaks near 0.5 µm (0.663 V). It falls by 53 mV towards 0.28 µm and by 51 mV towards 5 µm.
- DIBL rises steeply below 0.5 µm, and it is still decreasing at 5 µm, so the long-channel limit is not reached in this range, however it has become quite less at around L = 5 µm.

## Subthreshold swing

SS = dVg / d(log10 Id) was extracted in the linear region (Vd = 0.05 V) from the Vg values at Id = I0·W/L / 1000 and I0·W/L / 10 (two decades below the constant-current Vt level), with log interpolation.

| L (µm) | 0.28 | 0.4 | 0.49 | 0.51 | 0.6 | 1.0 | 1.19 | 1.21 | 2.0 | 5.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| SS (mV/dec) | 87.7 | 87.7 | 87.7 | 87.6 | 87.6 | 87.4 | 87.3 | 87.3 | 87.6 | 87.8 |

SS is 87.5 ± 0.3 mV/dec (n ≈ 1.47, since the ideal limit at 300 K is 59.6 mV/dec) and does not change with L. 

**Possible explanation** -
In BSIM4 the swing factor is n = 1 + NFACTOR·Cdep/Cox + (Cdsc + Cdscd·Vds + Cit)/Cox, and the Cdsc terms are what couple the drain to the channel at short L. In the PDK bins checked, `cdsc`, `cdscd` and `cit` are 0 and `nfactor` is 1, so n reduces to 1 + Cdep/Cox and has no length dependence. The model therefore does not reproduce any short-channel SS degradation.

SS was extracted only in the linear region.

## Mismatch Monte Carlo

**Method.** The PDK's `nfet_03v3` model includes a local-mismatch term, switched on with `sw_stat_mismatch=1` (global variation is off, `sw_stat_global=0`). For each device instance it draws a Gaussian threshold shift and a mobility scale factor.

$$
\sigma(V_t) = \frac{0.7071\, A_{VT}}{\sqrt{L_{\mathrm{eff}}\, W_{\mathrm{eff}}}}
$$

with

$$
A_{VT} = 7.148\ \mathrm{mV\cdot\mu m}, \qquad L_{\mathrm{eff}} = L - 0.15\ \mu\mathrm{m}, \qquad W_{\mathrm{eff}} = W + 0.1\ \mu\mathrm{m}
$$

The factor $0.7071 = 1/\sqrt{2}$ converts the pair coefficient $A_{VT}$ into the standard deviation of a single device.

Each sample is one ngspice run that draws new values. Linear-region constant-current Vt (Vd = 0.05 V) was extracted from each run. W = 10 µm, N = 400 samples per length, and the typical corner.

| L (µm) | N | mean Vt_lin (V) | σ measured (mV) | σ from PDK formula (mV) | measured / formula |
|---|---|---|---|---|---|
| 0.28 | 400 | 0.6100 | 4.60 | 4.41 | 1.04 |
| 0.6 | 400 | 0.6572 | 2.26 | 2.37 | 0.95 |
| 1.0 | 400 | 0.6446 | 1.70 | 1.73 | 0.99 |
| 2.0 | 400 | 0.6259 | 1.20 | 1.17 | 1.02 |

The sampling error on each σ is σ/√(2(N−1)), about 3.5% at N = 400, so all four ratios are within about 1.3 standard errors of 1.

![Vt mismatch histogram, L = 0.28 µm](mini1-gf180-warmup/results/mc_mismatch_hist_titled.png)

**Pelgrom plot.** - σ(Vt) against 1/√(Leff·Weff) is a straight line through the origin. The fitted slope is 5.15 mV·µm against 5.05 mV·µm from the PDK (0.7071 × 7.148), a difference of about 2%. In the pair convention (σ of the difference between two matched devices) this corresponds to A_VT ≈ 7.3 mV·µm, using the effective area. The PDK value is 7.148 mV·µm.

$$
\sigma(V_t) = S \cdot \frac{1}{\sqrt{L_{\mathrm{eff}} W_{\mathrm{eff}}}}, \qquad S_{\mathrm{fit}} = 5.15\ \mathrm{mV\cdot\mu m}, \quad S_{\mathrm{PDK}} = 0.7071 \times 7.148 = 5.05\ \mathrm{mV\cdot\mu m}
$$

![Pelgrom plot](mini1-gf180-warmup/results/mc_mismatch_pelgrom.png)



## Conclusion

This project took me from device-physics formulas to a full simulation and extraction flow. 

The most useful lesson was that a threshold voltage is only meaningful with its extraction method: on the same curve I got 0.610, 0.628 and 0.675 V from three methods. I also found that the model does not always behave the way the textbook says. Vt and DIBL changed strongly with channel length, but the subthreshold swing stayed flat, and reading the PDK's model parameters showed why. 

The mismatch Monte Carlo agreed with the PDK's Pelgrom formula to within the sampling error, which gave me confidence in my flow.

Next, I want to apply the same approach to a TCAD-to-compact-model extraction.