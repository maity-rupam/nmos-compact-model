# GF180MCU NMOS: Vt extraction, short-channel effects and mismatch Monte Carlo

A warm-up project that sets up a reproducible simulation and parameter-extraction flow on the GlobalFoundries GF180MCU open-source PDK. The device is the 3.3 V NMOS (`nfet_03v3`, W = 10 µm, typical corner, 27 °C).

**What it covers**
- Id–Vg simulation in the linear (Vd = 0.05 V) and saturation (Vd = 3.3 V) regions
- Threshold-voltage extraction by several methods (constant current, ELR, Y-function, ESR)
- Vt, DIBL and subthreshold swing versus channel length
- Mismatch-only Monte Carlo analysis, with a Pelgrom plot

**Scope.** All results are simulated from the PDK's BSIM4 compact model. They are not compared with silicon measurements, so nothing here validates the model against hardware.

**Tools:** ngspice 47 (netlists), Python with NumPy and Matplotlib (extraction and plots), shell scripts (sweeps), VS Code.
