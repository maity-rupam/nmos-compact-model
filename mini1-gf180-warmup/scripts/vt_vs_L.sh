#!/bin/bash
# deterministic Vt(L) and DIBL sweep, GF180MCU nfet_03v3, W = 10 um
# run from mini1-gf180-warmup
LENGTHS="0.4 0.49 0.51 0.6 1.19 1.21 2.0 5.0"
BASE=netlists/monte_carlo/mc_mismatch.cir

mkdir -p data/vtl results

# 1. simulate: linear (Vd = 0.05 V) and saturation (Vd = 3.3 V)
for L in $LENGTHS; do
  for mode in lin sat; do
    if [ $mode = lin ]; then VD=0.05; else VD=3.3; fi
    sed -e "s#data/mm/test1.txt#data/vtl/${mode}_L${L}.txt#" \
        -e "s#L=0.28u#L=${L}u#" \
        -e "s#sw_stat_mismatch=1#sw_stat_mismatch=0#" \
        -e "s#^Vd d 0 0.05#Vd d 0 ${VD}#" \
        $BASE > /tmp/vtl_run.cir
    ngspice -b /tmp/vtl_run.cir > /dev/null
  done
done

# 2. extract constant-current Vt and DIBL
echo "L_um,Vt_lin,Vt_sat,DIBL_mV_per_V" > results/vt_vs_L.csv
for L in $LENGTHS; do
  Lm=$(awk -v l=$L 'BEGIN{printf "%.3e", l*1e-6}')
  vl=$(MPLBACKEND=Agg python scripts/extract_vt.py data/vtl/lin_L${L}.txt --W 10e-6 --L $Lm --Vd 0.05 | grep "Constant current" | awk '{print $(NF-1)}')
  vs=$(MPLBACKEND=Agg python scripts/extract_vt.py data/vtl/sat_L${L}.txt --W 10e-6 --L $Lm --Vd 3.3 | grep "Constant current" | awk '{print $(NF-1)}')
  echo "$L,$vl,$vs" | awk -F, '{printf "%s,%s,%s,%.1f\n", $1,$2,$3,($2-$3)/3.25*1000}'
done >> results/vt_vs_L.csv

cat results/vt_vs_L.csv