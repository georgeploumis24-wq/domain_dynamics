"""Exact 2D Ising results used by domain_dynamics.ipynb, copied from the PHYS 212 PS2 package ising2d.exact.

    kaufman_thermo(L, K)   Kaufman's (1949) exact solution of the L x L torus (h = 0)
    onsager_energy(K)      Onsager's (1944) energy per spin of the infinite lattice (h = 0)
"""

import mpmath as mp
import numpy as np
from scipy.special import ellipkm1


def _kaufman_logZ(L, K):
    """ln Z of the L x L torus at h = 0 (mpmath, current working precision).

    Kaufman (1949), in the form quoted by Beale, PRL 76, 78 (1996):
        Z = 1/2 (2 sinh 2K)^(N/2) (Z1 + Z2 + Z3 + Z4),
        Z1 = prod_r 2 cosh(L g_{2r+1}/2),   Z2 = prod_r 2 sinh(L g_{2r+1}/2),
        Z3 = prod_r 2 cosh(L g_{2r}/2),     Z4 = prod_r 2 sinh(L g_{2r}/2),
    r = 0..L-1, with cosh g_k = cosh 2K coth 2K - cos(pi k / L) for k > 0 and
    g_0 = 2K + ln tanh K (which is negative for K < K_c).
    """
    K = mp.mpf(K)
    s2, c2 = mp.sinh(2 * K), mp.cosh(2 * K)
    a = c2 * c2 / s2
    half_L = mp.mpf(L) / 2
    Z1 = Z2 = Z3 = Z4 = mp.mpf(1)
    for r in range(L):
        g_odd = mp.acosh(a - mp.cos(mp.pi * (2 * r + 1) / L))
        g_even = 2 * K + mp.log(mp.tanh(K)) if r == 0 else mp.acosh(a - mp.cos(mp.pi * (2 * r) / L))
        Z1 *= 2 * mp.cosh(half_L * g_odd)
        Z2 *= 2 * mp.sinh(half_L * g_odd)
        Z3 *= 2 * mp.cosh(half_L * g_even)
        Z4 *= 2 * mp.sinh(half_L * g_even)
    return mp.log((2 * s2) ** (mp.mpf(L * L) / 2) * (Z1 + Z2 + Z3 + Z4) / 2)



def kaufman_thermo(L, K, dps=50):
    """Exact energy per spin e = <E>/(NJ) and specific heat per spin c (h = 0).

    e = -(1/N) d lnZ/dK and c = (K^2/N) d^2 lnZ/dK^2. The derivatives are taken
    numerically in 50-digit arithmetic, which is far more accurate than needed.
    """
    N = L * L
    with mp.workdps(dps):
        K = mp.mpf(K)
        d1 = mp.diff(lambda k: _kaufman_logZ(L, k), K, 1)
        d2 = mp.diff(lambda k: _kaufman_logZ(L, k), K, 2)
        return float(-d1 / N), float(K * K * d2 / N)


# --------------------------------------------------------------------------
# Thermodynamic limit (h = 0)
# --------------------------------------------------------------------------


def _kprime(K):
    """Signed complementary modulus kappa' = 2 tanh^2(2K) - 1 (zero exactly at K_c)."""
    t = np.tanh(2 * K)
    return t, 2 * t * t - 1


def onsager_energy(K):
    """Energy per spin <E>/(NJ) of the infinite lattice at h = 0.

    u = -coth(2K) [1 + (2/pi) kappa' K1(kappa)], kappa = 2 sinh 2K / cosh^2 2K,
    kappa' = 2 tanh^2 2K - 1 and K1 the complete elliptic integral of the first kind.
    ellipkm1(p) evaluates K1 at m = 1 - p = kappa^2, which stays accurate near K_c.
    """
    K = np.asarray(K, dtype=float)
    t, kp = _kprime(K)
    with np.errstate(divide="ignore", invalid="ignore"):
        term = np.where(kp == 0.0, 0.0, kp * ellipkm1(kp * kp))
    return -(1.0 / t) * (1.0 + (2.0 / np.pi) * term)


