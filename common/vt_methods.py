import numpy as np

def vt_constant_current(Vg, Id, W, L, I0=100e-9):
     """Vg where |Id| = I0*W/L, interpolated on a log scale."""

     Icrit = I0*W/L
     Id = np.maximum(np.abs(Id), 1e-30)
     idx = np.where(Id>=Icrit)[0]
     if len(idx)==0 or idx[0]==0:
          return np.nan
     i=idx[0]
     y0, y1 = np.log(Id[i-1]), np.log(Id[i])
     return Vg[i - 1] + (np.log(Icrit) - y0) * (Vg[i] - Vg[i - 1]) / (y1 - y0)

def ss_weak_inversion(Vg, Id, W, L, I0=100e-9):
    """Subthreshold swing in mV/decade, from Vg at I0/1000 and I0/10 (two decades), log-interpolated in Id."""
    Vg = np.asarray(Vg, float)
    Id = np.abs(np.asarray(Id, float))
    ok = Id > 0
    Vg, logI = Vg[ok], np.log10(Id[ok])
    logI = np.maximum.accumulate(logI)                 # keep it monotonic for interp
    Ic = I0 * W / L                                    # constant-current level
    lo, hi = np.log10(Ic / 1000), np.log10(Ic / 10)
    v_lo = np.interp(lo, logI, Vg)
    v_hi = np.interp(hi, logI, Vg)
    return (v_hi - v_lo) / (hi - lo) * 1000            # mV/dec

def vt_elr(Vg, Id, Vd):
    """Tangent at max gm, extended to Id = 0, minus Vd/2."""
    gm = np.gradient(Id, Vg)
    i = np.argmax(gm)
    vg0 = Vg[i] - Id[i] / gm[i]
    return vg0 - Vd / 2

def vt_yfunction(Vg, Id, below=0.1, above=0.6):
    """Straight-line fit of Y = Id/sqrt(gm) vs Vg around the max-gm point.
    Returns Vt, A = slope**2 (= mu0*Cox*(W/L)*Vd), theta, and the fit data."""
    gm = np.gradient(Id, Vg)
    i = np.argmax(gm)
    mask = (Vg >= Vg[i] - below) & (Vg <= Vg[i] + above) & (gm > 0)
    Y = Id[mask] / np.sqrt(gm[mask])
    slope, intercept = np.polyfit(Vg[mask], Y, 1)
    Vt = -intercept / slope
    A = slope ** 2
    x = Vg[mask] - Vt
    good = x > 0.05
    theta = np.median(A / Id[mask][good] - 1 / x[good])
    return Vt, A, theta, (Vg[mask], Y, slope, intercept)

def vt_esr(Vg, Id):
    """Extrapolation in the saturation region: tangent to sqrt(Id) at its
    maximum slope, extended to sqrt(Id) = 0."""
    s = np.sqrt(np.abs(Id))
    ds = np.gradient(s, Vg)
    i = np.argmax(ds)
    return Vg[i] - s[i] / ds[i]