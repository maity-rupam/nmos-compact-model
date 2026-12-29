# GF180MCU NMOS: Id-Vg simulation and threshold-voltage extraction

Simulates the Id-Vg curve of the open-source GF180MCU 3.3 V NMOS transistor in
ngspice and extracts the threshold voltage (Vt) with three standard methods.

> All data here comes from simulation with the open GF180MCU model, not from
> measured silicon.
> I am planning to add more data and results along the way and make it a one source reference for new comers in the device modelling fields. I will be happy to collaborate and evolve.

## Methods

1. **Constant current**: Vt is the gate voltage where Id = I0 * W/L, with
   I0 = 100 nA. The crossing is interpolated on a log scale.
2. **ELR (extrapolation in the linear region)**: tangent to the Id-Vg curve at
   the point of maximum gm, extended to Id = 0. Vt is the intercept minus Vd/2.
3. **Ratio method / Y-function**: Y = Id / sqrt(gm) is a straight line in Vg.
   Its Vg-axis intercept is Vt (no Vd/2 correction applied here), and its slope
   gives the low-field mobility factor. The mobility degradation factor theta is
   estimated from the points in the fitted window.

## Result

Device: GF180MCU `nfet_03v3`, W = 10 um, L = 0.28 um, typical corner,
Vd = 0.05 V, Vb = 0 V, 27 C, 20 mV gate step.

| Method | Vt (V) |
|---|---|
| Constant current (100 nA * W/L) | 0.610 |
| ELR (max gm, minus Vd/2) | 0.628 |
| Y-function (theta = 0.42 1/V) | 0.675 |

The methods define Vt differently, so a spread of tens of millivolts is expected.
The Y-function value depends on its fitting window and on whether Vd/2 is
subtracted; both choices are stated above.

## Setup (macOS)

```bash
brew install ngspice python
python3 -m venv ~/venv-devmodel
source ~/venv-devmodel/bin/activate
pip install -r requirements.txt

# open GF180MCU PDK (installed outside this repository, under ~/.ciel)
ciel enable --pdk gf180mcu 7b70722e33c03fcb5dabcf4d479fb0822d9251c9
```

The PDK is not included in this repository. The netlist loads it from
`~/.ciel/gf180mcuC/libs.tech/ngspice/`.

Note: the plain `nfet_03v3` subcircuit is defined in the `fets_mm` section of
`sm141064.ngspice`, so the netlist loads both the `typical` and `fets_mm`
sections.

## Layout

```
common/vt_methods.py                  the three Vt extraction functions
mini1-gf180-warmup/
  netlists/idvg.cir                   ngspice netlist
  scripts/plot_idvg.py                plots the Id-Vg curve
  scripts/extract_vt.py               extracts Vt and prints the table
  data/                               simulation output (not tracked)
  results/                            plots (not tracked)
```

## Run

```bash
cd mini1-gf180-warmup
ngspice -b netlists/idvg.cir                  # writes data/idvg.txt
python scripts/plot_idvg.py                   # writes results/idvg.png
python scripts/extract_vt.py data/idvg.txt --W 10e-6 --L 0.28e-6 --Vd 0.05
```

`ngspice -b` runs in batch mode, so no X11 display is needed.

## Limitations

- The GF180MCU open PDK is an experimental preview of a 180 nm bulk process.
  It is used here to build and test the extraction flow, not as a production
  model.
- Results are from a simulation model, not from hardware.

## References

- G. Ghibaudo, "New method for the extraction of MOSFET parameters,"
  Electronics Letters, 24(9), 543-545, 1988.
- A. Ortiz-Conde et al., "A review of recent MOSFET threshold voltage
  extraction methods," Microelectronics Reliability, 2002.
- GF180MCU open source PDK, github.com/google/gf180mcu-pdk.
