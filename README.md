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

![Vt extraction methods](results/vt_methods.png)

