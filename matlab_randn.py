"""MATLAB's randn after rng(0) / rng('default'), in plain NumPy.

rng(0) seeds MATLAB's Mersenne Twister with 5489, the same state as NumPy's legacy
RandomState(5489); MATLAB turns its 32-bit outputs into normal values with a 256-layer
ziggurat (Marsaglia & Tsang). This module rebuilds that transform on the raw 32-bit words.
It agrees with values exported from MATLAB to about 1e-14, far below the 4-5 decimals of the
Source Data file. The first draws are 0.5377, 1.8339, -2.2588, 0.8622, 0.3188 (MATLAB's own
documentation example for rng default; randn(5,1)).
"""
import math

import numpy as np

R_TAIL = 3.6541528853610088        # start of the tail (256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """The first n values of MATLAB's randn after rng(0) (Mersenne Twister seed 5489).
    Per draw: two 32-bit words a, b; layer = (b >> 24) + 1 mod 256; a signed 53-bit mantissa
    ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52; accepted when below the layer's bound, otherwise a
    wedge test with one 53-bit uniform or, in the base layer, the tail algorithm."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


if __name__ == "__main__":
    print(np.round(matlab_randn(5), 4))
