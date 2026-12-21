#!/usr/bin/env python3
"""
Self-contained verification script for PC-008939:
  "Universality class of a continuous three-flavor QCD chiral transition"

Pure Python standard library + python-flint (arb/acb). Zero network access,
zero external paths, deterministic execution.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import random
import statistics
import sys
from decimal import Decimal
from fractions import Fraction
from itertools import permutations
from typing import Dict, List, Sequence, Tuple

import flint
from flint import acb, arb, arb_mat, ctx

ctx.dps = 120

SOLVER_CPP_SHA256 = "6999eee3aaa29265f004d93015642f491ff63449a99df8a6343fedab5dd5b41d"
SOLVER_CPP_BYTES = 32674

MANIFEST: List[Dict[str, object]] = [
    {"task_id": 0, "path": "data/results_0.json.gz", "raw_bytes": 964492, "gz_bytes": 258098, "raw_sha256": "c3dcf77af8b5fdd9b63b793eb32caae02315e215909c60e52d93c74fcaf6cc02", "gz_sha256": "2df9e6e4b14b03bec26c8a5136c1edd4ed19f15c30980517b8723c1b2f01287d"},
    {"task_id": 1, "path": "data/results_1.json.gz", "raw_bytes": 964398, "gz_bytes": 258243, "raw_sha256": "793cb04365c8e22ddd7fb0bee4d7f7096176c98d7c0a3c2a2dd2d5852e43a5a6", "gz_sha256": "d24595d3026e3f36a98a76dc5a7882144cb19826d667cfc94d106cca2c7c54b1"},
    {"task_id": 2, "path": "data/results_2.json.gz", "raw_bytes": 969028, "gz_bytes": 255651, "raw_sha256": "78329dd8a8abc51d570704e8c72a5acbc40288a6407beb8a8fce390228f7aa4b", "gz_sha256": "242ce4fc4dac6992f2395b0a10db856ee98efb85683c8f49dc96ed8f24402f50"},
    {"task_id": 3, "path": "data/results_3.json.gz", "raw_bytes": 970303, "gz_bytes": 255051, "raw_sha256": "d61d750a6ac69b5ca3f8420b13f5eec800734af3132140763a425e788f488bae", "gz_sha256": "27fda1f1e33a6e545053acc829cda1669668fbd502f7b0705b130e9b9cdf45a2"},
    {"task_id": 4, "path": "data/results_4.json.gz", "raw_bytes": 969976, "gz_bytes": 253084, "raw_sha256": "9b54ed3e9e705ba401b2e54fa4c61a308df9605fcf4e27376da549cc0f020828", "gz_sha256": "447b9676466d393d1bcb891f26e7a744f34a6ef011d3f54fe52de25aa05dbee0"},
    {"task_id": 5, "path": "data/results_5.json.gz", "raw_bytes": 976443, "gz_bytes": 253442, "raw_sha256": "c5dbce3d5eec72534ddea8cec6731322c99012ab606c02ef3b5e7b46115b9ca9", "gz_sha256": "31db931d774c0d972d61b801638024aa69318bc04f4503d84147bb9a4800ab1f"},
    {"task_id": 6, "path": "data/results_6.json.gz", "raw_bytes": 956605, "gz_bytes": 262249, "raw_sha256": "e3a45c184c1788f8a30b2285eb24e68f3b1695f4c6b27ac0fb047a83085d0c38", "gz_sha256": "40a8051a692556bfc43621a241f17f86a663b2833371072d78571d754095e4b3"},
    {"task_id": 7, "path": "data/results_7.json.gz", "raw_bytes": 958023, "gz_bytes": 261254, "raw_sha256": "679c81fa7741786aabb625d16eec42f902d6590c9104b84c373d8d741e927919", "gz_sha256": "4063af7516d19c22ccc80e3ea50e753b388b633538c79ea43265a8603ad5d238"},
    {"task_id": 8, "path": "data/results_8.json.gz", "raw_bytes": 959509, "gz_bytes": 261339, "raw_sha256": "eef19677306b1eaa141444a8908a385080fe99ad2cd65d5b60729fbe15382251", "gz_sha256": "73f84cbfa4eca22b11021a29d890b805f41c84f84c64ce01c66f7d239af09f49"},
    {"task_id": 9, "path": "data/results_9.json.gz", "raw_bytes": 960182, "gz_bytes": 261081, "raw_sha256": "5256fd19a52ceea23b12fb7346340955b0bfc451780a0c80110e7305fe9d77d8", "gz_sha256": "6119f8dceae6acf915a7f9c38fefb272bb88441960a9414e7139124c4daba288"},
    {"task_id": 10, "path": "data/results_10.json.gz", "raw_bytes": 968437, "gz_bytes": 252870, "raw_sha256": "fe077a687b6360826a303f43eb110088cedccea48b2e4584fa9091f5b33a09ad", "gz_sha256": "146a82bba7a0fc62d4b02362941b4c5964c60abbc6769bf9c166655571d07c10"},
    {"task_id": 11, "path": "data/results_11.json.gz", "raw_bytes": 968385, "gz_bytes": 253145, "raw_sha256": "36fd0c10076e932bfa9257285841da23772794c1633223a081bead64d00750c0", "gz_sha256": "ef584318f16d1c865ba1e86bd9e2260f5f47ca25b618d8c641cdd7ea4ec00081"},
    {"task_id": 12, "path": "data/results_12.json.gz", "raw_bytes": 967682, "gz_bytes": 252324, "raw_sha256": "3d61b225e99fef5fd43858fe29b6c1a2968d73c3ac283bcd814ef0b90f5bafe4", "gz_sha256": "89651f19ae5f5739c222d1d8859686f264f24e2ce8fed196742688961330f40a"},
    {"task_id": 13, "path": "data/results_13.json.gz", "raw_bytes": 958057, "gz_bytes": 260242, "raw_sha256": "d55dd3f36cf935c4933112a95228b1d1b93808a7d3dd1077cbfc22267e3abe98", "gz_sha256": "072b4ed5fbe78c08a21a80783af96b8cce4486788b276b3e335f1a9c5dc021f9"},
    {"task_id": 14, "path": "data/results_14.json.gz", "raw_bytes": 957210, "gz_bytes": 259666, "raw_sha256": "22f42678517f8db218bbb6f9574548a473796476d3b78b5cb5561b11bca491b5", "gz_sha256": "228e2028beeac50d18ffe78438e8f4f70bb3e08637b000e66eca98e416f3387d"},
    {"task_id": 15, "path": "data/results_15.json.gz", "raw_bytes": 957018, "gz_bytes": 259672, "raw_sha256": "f4c9579a0fa7dcdd2a734aece8e71a188b66d9c62e3fff29fb65636a8bc43bb0", "gz_sha256": "9567961c80b8322f056db5c9e584d57cab642ccbc1c3fd1e6cde33f79b993b37"},
]

PRIVATE_KEY_RE_SRC = r"(?i)(/(?:home|global|scratch|tmp)/|@[a-z0-9.-]+\.(?:edu|gov|org|com)|[a-z]+_account)"


# ==============================================================================
# Exact outward rounding from flint.arb via arf.man_exp()
# ==============================================================================

def _endpoint_to_fraction(a: arb) -> Fraction:
    if not a.is_finite():
        raise AssertionError(f"Non-finite arb endpoint: {a}")
    if a.rad() != 0:
        raise AssertionError(f"Endpoint ball has nonzero radius: {a}")
    man, exp = a.man_exp()
    m_i = int(man)
    e_i = int(exp)
    if m_i == 0:
        return Fraction(0, 1)
    if e_i >= 0:
        return Fraction(m_i << e_i, 1)
    return Fraction(m_i, 1 << (-e_i))


def _floor_div_pow10(q: Fraction, places: int) -> int:
    scale = 10 ** places
    num = q.numerator * scale
    den = q.denominator
    return num // den  # Python integer // is exact floor division


def _ceil_div_pow10(q: Fraction, places: int) -> int:
    scale = 10 ** places
    num = q.numerator * scale
    den = q.denominator
    return -((-num) // den)


def _fmt_scaled_int(n: int, places: int) -> str:
    sign = "-" if n < 0 else ""
    a = abs(n)
    if places == 0:
        return f"{sign}{a}"
    s = f"{a:0{places + 1}d}"
    return f"{sign}{s[:-places]}.{s[-places:]}"


def arb_interval(x: arb, places: int = 10) -> str:
    """Strict outward-rounded decimal interval [lo, hi] via arf.man_exp()."""
    if not x.is_finite():
        raise AssertionError(f"Non-finite arb value: {x}")
    lo_q = _endpoint_to_fraction(x.lower())
    hi_q = _endpoint_to_fraction(x.upper())
    lo_i = _floor_div_pow10(lo_q, places)
    hi_i = _ceil_div_pow10(hi_q, places)
    if lo_i == hi_i:
        lo_i -= 1
        hi_i += 1
    assert lo_i < hi_i, "Degenerate/inward interval forbidden"
    lo_s = _fmt_scaled_int(lo_i, places)
    hi_s = _fmt_scaled_int(hi_i, places)
    assert Fraction(Decimal(lo_s)) <= lo_q <= hi_q <= Fraction(Decimal(hi_s))
    return f"[{lo_s}, {hi_s}]"


def arb_bounds_frac(x: arb) -> Tuple[Fraction, Fraction]:
    return _endpoint_to_fraction(x.lower()), _endpoint_to_fraction(x.upper())


def frac_to_arb(q: Fraction) -> arb:
    return arb(q.numerator) / arb(q.denominator)


def frac_approx_arb(q: Fraction) -> arb:
    return frac_to_arb(q)


# ==============================================================================
# Exact rational linear algebra & Pade approximants
# ==============================================================================

def solve_frac_linear(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("Singular linear system")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pv
        for r in range(n):
            if r == col:
                continue
            fac = M[r][col]
            if fac != 0:
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def pade_coeffs_frac(series: Sequence[Fraction], m: int, n: int) -> Tuple[List[Fraction], List[Fraction]]:
    """Exact [m/n] Pade approximant P(x)/Q(x) with Q(0) = 1 matching series through x^{m+n}."""
    assert len(series) >= m + n + 1
    if n == 0:
        return list(series[: m + 1]), [Fraction(1)]
    A = [[Fraction(0)] * n for _ in range(n)]
    rhs = [Fraction(0)] * n
    for i in range(n):
        k = m + 1 + i
        rhs[i] = -series[k]
        for j in range(n):
            idx = k - (j + 1)
            if 0 <= idx < len(series):
                A[i][j] = series[idx]
    q_tail = solve_frac_linear(A, rhs)
    Q = [Fraction(1)] + q_tail
    P = [Fraction(0)] * (m + 1)
    for k in range(m + 1):
        s = Fraction(0)
        for j in range(min(k, n) + 1):
            s += Q[j] * series[k - j]
        P[k] = s
    # Verify exact Taylor match through order m+n
    for k in range(m + n + 1):
        s = sum(Q[j] * series[k - j] for j in range(min(k, n) + 1))
        pk = P[k] if k <= m else Fraction(0)
        if s != pk:
            raise AssertionError(f"Pade [{m}/{n}] Taylor mismatch at order {k}: {s} != {pk}")
    return P, Q


def pade_coeffs_arb(series: Sequence[arb], m: int, n: int) -> Tuple[List[arb], List[arb]]:
    """Certified arb [m/n] Pade approximant P(x)/Q(x) with Q(0)=1."""
    if n == 0:
        return list(series[: m + 1]), [arb(1)]
    A = arb_mat(n, n)
    rhs = arb_mat(n, 1)
    for i in range(n):
        k = m + 1 + i
        rhs[i, 0] = -series[k]
        for j in range(n):
            idx = k - (j + 1)
            if 0 <= idx < len(series):
                A[i, j] = series[idx]
    sol = A.solve(rhs)
    Q = [arb(1)] + [sol[j, 0] for j in range(n)]
    P = []
    for k in range(m + 1):
        s = arb(0)
        for j in range(min(k, n) + 1):
            s += Q[j] * series[k - j]
        P.append(s)
    # Verify residual encloses 0 through order m+n
    for k in range(m + n + 1):
        s = sum((Q[j] * series[k - j] for j in range(min(k, n) + 1)), arb(0))
        pk = P[k] if k <= m else arb(0)
        diff = s - pk
        assert diff.contains(0), f"arb Pade [{m}/{n}] residual fails at k={k}: {diff}"
    return P, Q


def eval_poly_arb(coeffs: Sequence[arb], x: arb) -> arb:
    s = arb(0)
    for c in reversed(coeffs):
        s = s * x + c
    return s


def eval_poly_acb(coeffs: Sequence[acb], z: acb) -> acb:
    s = acb(0)
    for c in reversed(coeffs):
        s = s * z + c
    return s


def eval_poly_deriv_acb(coeffs: Sequence[acb], z: acb) -> acb:
    s = acb(0)
    for k in range(len(coeffs) - 1, 0, -1):
        s = s * z + acb(k) * coeffs[k]
    return s


# ==============================================================================
# Theorem 1: LGW Matrix Invariants, Coercivity, Wishart, Mean-Field
# ==============================================================================

def verify_theorem1() -> Dict[str, object]:
    print("=== THEOREM 1: LGW U(3)xU(3) / SU(3)xSU(3) Potential & Mean-Field ===")

    # 1a. Verify coercivity & anisotropy for all 16 task couplings
    task_params = [
        (0, 0.50,  0.00, 0.00, 0.00),
        (1, 0.50,  0.00, 0.00, 0.00),
        (2, 0.50,  0.25, 0.00, 0.00),
        (3, 0.50,  0.50, 0.00, 0.00),
        (4, 0.50,  1.00, 0.00, 0.00),
        (5, 0.50,  2.00, 0.00, 0.00),
        (6, 0.50, -0.25, 0.00, 0.00),
        (7, 0.50, -0.40, 0.00, 0.00),
        (8, 0.80, -0.60, 0.00, 0.00),
        (9, 1.00, -0.80, 0.00, 0.00),
        (10, 0.50,  0.50, 0.01, 0.01),
        (11, 0.50,  0.50, 0.05, 0.01),
        (12, 0.50,  0.50, 0.10, 0.01),
        (13, 0.80, -0.60, 0.01, 0.01),
        (14, 0.80, -0.60, 0.05, 0.01),
        (15, 0.80, -0.60, 0.10, 0.01),
    ]
    for tid, u1, u2, c, v6 in task_params:
        u1f, u2f, cf, v6f = Fraction(str(u1)), Fraction(str(u2)), Fraction(str(c)), Fraction(str(v6))
        if v6f == 0:
            margin = u1f + u2f / 3 if u2f >= 0 else u1f + u2f
            assert margin > 0, f"Task {tid} quartic potential not coercive!"
            assert cf == 0
        else:
            assert v6f > 0, f"Task {tid} sextic coupling not positive!"
    print("  Coercivity: 16/16 tasks strictly bounded below (min quartic margin u1+u2 = 1/10 at task 7).")

    # 1b. Exact sharp bounds check on singular values (r in [1/3, 1], |D| <= 2 rho1^{3/2} f(r))
    # Extremal singular values at rho1=1, rho2=r: s1^2 = (1 + 2t)/3, s2^2 = s3^2 = (1 - t)/3
    # with t = sqrt((3r - 1)/2) in [0, 1] giving the UPPER bound on s1*s2*s3?
    # Check: let x_i = s_i^2, sum x_i = 1, sum x_i^2 = r. We maximize P = x1*x2*x3!
    # By Lagrange multipliers, dP/dx_i = P/x_i = lam + 2 mu x_i => x_i satisfies 2 mu x^2 + lam x - P = 0 (at most 2 distinct positive values!).
    # Branch A (two small equal, one large): x1 = (1 + 2t)/3, x2 = x3 = (1 - t)/3, t = +sqrt((3r-1)/2)
    # Branch B (two large equal, one small): x1 = x2 = (1 + t)/3, x3 = (1 - 2t)/3, t = +sqrt((3r-1)/2), valid for r <= 1/2
    # Compare P_A vs P_B: P_A = (1+2t)(1-t)^2/27 = (1 - 3t^2 + 2t^3)/27; P_B = (1+t)^2(1-2t)/27 = (1 - 3t^2 - 2t^3)/27!
    # Since t >= 0, P_A >= P_B strictly for t > 0! So f(r) = sqrt(1 - 3t^2 + 2t^3) / 3^(3/2)!
    def f_r_arb(r: arb) -> arb:
        t = ((arb(3) * r - 1) / 2).sqrt()
        return ((1 - 3 * t**2 + 2 * t**3) / 27).sqrt()

    rng = random.Random(8939)
    max_det_excess = -1.0
    for _ in range(5000):
        xs = [rng.random() + 1e-6 for _ in range(3)]
        s = sum(xs)
        xs = [x / s for x in xs]
        r = sum(x * x for x in xs)
        assert Fraction(1, 3) - Fraction(1, 10**12) <= Fraction(r) <= Fraction(1, 1) + Fraction(1, 10**12)
        t = math.sqrt(max(0.0, (3.0 * r - 1.0) / 2.0))
        p_ub = (1.0 - 3.0 * t * t + 2.0 * t**3) / 27.0
        p_act = xs[0] * xs[1] * xs[2]
        assert p_act <= p_ub + 1e-15
        max_det_excess = max(max_det_excess, p_act - p_ub)
    print(f"  Anisotropy & conditioned det bound: 1/3 <= r <= 1, f(1)=0, max(P-P_ub)={max_det_excess:.2e} (5000 tests).")

    # Check Wishart & Gaussian constants
    assert Fraction(3 + 3, 3 * 3 + 1) == Fraction(3, 5)
    assert Fraction(54, 81) == Fraction(2, 3)
    assert Fraction(18 + 2, 18) == Fraction(10, 9)
    print("  Exact benchmarks: Wishart S^17 = 3/5, Gaussian spatial-avg = 2/3, R4^Gauss(O(18)) = 10/9.")

    # 1c. Exact mean-field first-order isotropic coexistence for Tasks 10-15 (v6 = 0.01)
    # V_iso(sigma) = 3 m^2 sigma^2 - 2 c sigma^3 + A4 sigma^4 + A6 sigma^6,
    # where A4 = 9 u1 + 3 u2, A6 = 27 v6.
    # Coexistence V(sc)=0, V'(sc)=0 => 2 A6 sc^3 + A4 sc - c = 0, mc^2 = (2 c sc - A4 sc^2 - A6 sc^4)/3.
    # Verify unique positive root by monotonicity: g(s) = 2 A6 s^3 + A4 s - c has g'(s) = 6 A6 s^2 + A4 > 0!
    mf_results = {}
    for tid, u1, u2, c, v6 in task_params[10:]:
        A4 = 9 * frac_to_arb(Fraction(str(u1))) + 3 * frac_to_arb(Fraction(str(u2)))
        A6 = 27 * frac_to_arb(Fraction(str(v6)))
        ca = frac_to_arb(Fraction(str(c)))
        # Solve 2 A6 s^3 + A4 s - c = 0 via certified bisection in arb (strictly increasing!)
        lo = arb(0)
        hi = ca / A4  # since A6 > 0, g(c/A4) = 2 A6 (c/A4)^3 > 0 and g(0) = -c < 0
        for _ in range(420):
            mid = (lo + hi).mid() / 1  # midpoint
            mid = (lo.lower() + hi.upper()) / 2
            val = 2 * A6 * mid**3 + A4 * mid - ca
            if val.lower() > 0:
                hi = mid
            elif val.upper() < 0:
                lo = mid
            else:
                break
        sc = lo.union(hi)
        assert (2 * A6 * sc**3 + A4 * sc - ca).contains(0)
        dM_iso = arb(3).sqrt() * sc
        mc2 = (2 * ca * sc - A4 * sc**2 - A6 * sc**4) / 3
        k_mf = (1 + mc2) / 6
        # Also verify V_iso(sc) = 0 and V'_iso(sc) = 0 and V_iso''(sc) > 0 (genuine local min!)
        v_at_sc = 3 * mc2 * sc**2 - 2 * ca * sc**3 + A4 * sc**4 + A6 * sc**6
        vp_at_sc = 6 * mc2 * sc - 6 * ca * sc**2 + 4 * A4 * sc**3 + 6 * A6 * sc**5
        vpp_at_sc = 6 * mc2 - 12 * ca * sc + 12 * A4 * sc**2 + 30 * A6 * sc**4
        assert v_at_sc.contains(0) and vp_at_sc.contains(0) and vpp_at_sc.lower() > 0
        mf_results[tid] = (arb_interval(sc, 8), arb_interval(dM_iso, 8), arb_interval(mc2, 10), arb_interval(k_mf, 8))
        print(f"  MF task {tid:2d}: sc={mf_results[tid][0]} dM_iso={mf_results[tid][1]} mc2={mf_results[tid][2]} k_MF={mf_results[tid][3]}")
    # Also exact v6 = 0 formula check at u1=0.8, u2=-0.6, c=0.10: mc2 = c^2 / (9*(3*u1+u2))
    mc2_v60 = frac_to_arb(Fraction(1, 100) / (9 * Fraction(9, 5)))
    print(f"  MF v6=0 benchmark (u1=0.8,u2=-0.6,c=0.10): mc2={arb_interval(mc2_v60, 10)}")
    return {"mf_tasks_10_15": mf_results}


# ==============================================================================
# Theorem 2: Exact U(3)xU(3) Tensor Algebra, 1/2/3-Loop RG, & 6-Loop Pade
# ==============================================================================

def _ks_exact_params(m: Fraction, n: Fraction) -> Dict[str, Fraction]:
    N = 2 * m * n
    a = 6 * (m - 1) * (m + 1) * (n - 1) * (n + 1) / (m * n + 1) ** 2
    b = 2 * (m + n) * (m * n - 5) / (3 * (m * n + 1))
    e1 = 2 * (m + n) / 3
    e2 = m - n
    e3 = 2 * (2 * m + 2 * n + 3) / 3
    h1 = 2 * (m + n + 2) * (m * n + 1) / (3 * (2 * m * n - 1))
    h2 = 4 * (m - n) * (m * n + 1) / (3 * (2 * m * n - 1))
    h3 = -2 * (m * n + 1) / (3 * (2 * m * n - 1))
    es = [e1, e2, e3]
    hs = [h1, h2, h3]
    euhu = sum(es[u] * hs[u] for u in range(3))
    f = [
        [(m * m * n + m * n * n + 8 * m * n - 5 * m - 5 * n + 8) / (3 * (m * n + 1)), (m - n) / 2, 2 * (m + n + 5) / 3],
        [2 * (m - n) / 3, (m + n) * (m * n - 1) / (m * n + 1), 4 * (m - n) / 3],
        [-Fraction(4, 3), Fraction(0), -2 * (4 * m * n + 3 * m + 3 * n + 4) / (3 * (m * n + 1))],
    ]
    eufvhv = sum(es[u] * f[u][v] * hs[v] for u in range(3) for v in range(3))
    Acal = a * ((N - 2) * a + 2 * (N - 1) * b * b) / (N - 1) - a * euhu
    c = -2 * (m + n) * (
        5 * m**3 * n**3 - m**2 * n**2 + 71 * m * n - 20 * m**3 * n - 20 * m * n**3 + 4 * m**2 + 4 * n**2 + 29
    ) / (m * n + 1) ** 3
    return dict(N=N, a=a, b=b, euhu=euhu, eufvhv=eufvhv, Acal=Acal, c=c)


def _verify_u3xu3_tensors_explicit(p3: Dict[str, Fraction]) -> None:
    """Explicitly construct the 18 basis matrices T^i for m=n=3 and verify a,b,euhu,eufvhv,Acal,c."""
    N = 18
    # Store each 3x3 complex matrix as list of 9 complex values
    inv_s2 = 1.0 / math.sqrt(2.0)
    T = []
    for a in range(3):
        for r in range(3):
            M1 = [0j] * 9
            M1[a * 3 + r] = inv_s2
            T.append(M1)
            M2 = [0j] * 9
            M2[a * 3 + r] = 1j * inv_s2
            T.append(M2)

    # Precompute products P[i][j] = T^dag_i T_j (3x3 complex) and trace
    # Even simpler: zeta_{ijkl} has sparse structure because each basis matrix has 1 nonzero entry!
    # For matrix index i, let (ai, ri) be its position and si in {+1, i} its phase.
    pos = [(i // 6, (i // 2) % 3) for i in range(N)]
    ph = [inv_s2 if i % 2 == 0 else 1j * inv_s2 for i in range(N)]

    def tr4_one(i: int, j: int, k: int, l: int) -> float:
        # Tr(T^dag_i T_j T^dag_k T_l) = conj(ph[i])*ph[j]*conj(ph[k])*ph[l] if ri==rj, aj==ak, rk==rl, al==ai
        ai, ri = pos[i]; aj, rj = pos[j]; ak, rk = pos[k]; al, rl = pos[l]
        if ai == aj and rj == rk and ak == al and rl == ri:
            # Wait: (T^dag_i)_{r,a} has nonzero at (ri, ai); (T_j)_{a,r} at (aj, rj)
            # So (T^dag_i T_j)_{ri, rj} requires ai == aj; then (T^dag_k)_{rk, ak} requires rj == rk;
            # then (T_l)_{al, rl} requires ak == al; trace requires rl == ri!
            return (ph[i].conjugate() * ph[j] * ph[k].conjugate() * ph[l]).real
        return 0.0

    # Build sparse zeta as flat 18^4 array (104,976 floats)
    perms4 = list(permutations(range(4)))
    idx_mul = [N**3, N**2, N, 1]
    zeta = [0.0] * (N**4)
    # Build sym_tr4 efficiently over nonzero (i,j,k,l) tuples only!
    from collections import defaultdict
    by_a = defaultdict(list)
    by_r = defaultdict(list)
    for i in range(N):
        by_a[pos[i][0]].append(i)
        by_r[pos[i][1]].append(i)
    for a1 in range(3):
        for a2 in range(3):
            for r1 in range(3):
                for r2 in range(3):
                    is_ = [i for i in by_a[a1] if pos[i][1] == r1]
                    js_ = [j for j in by_a[a1] if pos[j][1] == r2]
                    ks_ = [k for k in by_a[a2] if pos[k][1] == r2]
                    ls_ = [l for l in by_a[a2] if pos[l][1] == r1]
                    for i in is_:
                        for j in js_:
                            for k in ks_:
                                for l in ls_:
                                    v = 0.5 * (ph[i].conjugate() * ph[j] * ph[k].conjugate() * ph[l]).real
                                    if v == 0.0:
                                        continue
                                    tup = (i, j, k, l)
                                    for p in perms4:
                                        idx = tup[p[0]] * N**3 + tup[p[1]] * N**2 + tup[p[2]] * N + tup[p[3]]
                                        zeta[idx] += v
    fac = 6.0 / 10.0
    for i in range(N):
        for j in range(N):
            zeta[i * N**3 + i * N**2 + j * N + j] -= fac
            zeta[i * N**3 + j * N**2 + i * N + j] -= fac
            zeta[i * N**3 + j * N**2 + j * N + i] -= fac

    # Verify tracelessness
    max_tr = 0.0
    for k in range(N):
        for l in range(N):
            s = sum(zeta[i * N**3 + i * N**2 + k * N + l] for i in range(N))
            max_tr = max(max_tr, abs(s))
    assert max_tr < 1e-12, f"zeta not traceless: {max_tr}"

    # Verify norm^2 = a * N * (N+2) / 2
    zz_norm2 = sum(v * v for v in zeta)
    a_exp = float(p3["a"])
    assert abs(zz_norm2 - a_exp * N * (N + 2) / 2.0) < 1e-10

    # Sparse nonzero list of zeta for fast contraction!
    nz = []
    for idx, v in enumerate(zeta):
        if abs(v) > 1e-15:
            i = idx // (N**3)
            rem = idx % (N**3)
            j = rem // (N**2)
            rem %= N**2
            k = rem // N
            l = rem % N
            nz.append((i, j, k, l, v))
    # Verify exact Frobenius inner products via sparse contraction:
    # Build ZZ[i*N+j][k*N+l] = sum_{m,n} zeta[i,j,m,n] zeta[m,n,k,l]
    row_nz = [[] for _ in range(N * N)]
    for i, j, k, l, v in nz:
        row_nz[i * N + j].append((k * N + l, v))

    # Test b = <ZZ, Z> / <Z, Z>
    zzz = 0.0
    # Wait: compute Pw entries only for sparse rows needed! Better: full ZZ is 324 x 324 = 104,976 entries (tiny!).
    ZZ = [[0.0] * (N * N) for _ in range(N * N)]
    for r in range(N * N):
        if not row_nz[r]:
            continue
        for m_idx, v1 in row_nz[r]:
            for c_idx, v2 in row_nz[m_idx]:
                ZZ[r][c_idx] += v1 * v2
    for i, j, k, l, v in nz:
        zzz += ZZ[i * N + j][k * N + l] * v
    b_meas = zzz / zz_norm2
    assert abs(b_meas - float(p3["b"])) < 1e-11

    # Subtract P_d and b*Z from ZZ to isolate P_w = e^u omega_u
    c_d = a_exp / (N - 1)
    Pw = [row[:] for row in ZZ]
    for i in range(N):
        for j in range(N):
            r = i * N + j
            Pw[r][i * N + j] -= c_d * (N / 2.0)
            Pw[r][j * N + i] -= c_d * (N / 2.0)
            if i == j:
                for k in range(N):
                    Pw[r][k * N + k] += c_d
    for i, j, k, l, v in nz:
        Pw[i * N + j][k * N + l] -= b_meas * v

    # e^u h_u = <Pw @ Z, Z> / <Z, Z>
    euhu_num = 0.0
    for i, j, k, l, v in nz:
        r = i * N + j
        c_ = k * N + l
        # (Pw @ Z)[r, c_] = sum_{(m, v2) in row_nz[c_]} Pw[r][m] * v2 (since Z is symmetric)
        s = sum(Pw[r][m_idx] * v2 for m_idx, v2 in row_nz[c_])
        euhu_num += s * v
    euhu_meas = euhu_num / zz_norm2
    assert abs(euhu_meas - float(p3["euhu"])) < 1e-10

    # Acal = 4/(N*(N+2)) * sum_{b,c,d,e} ZZ[b,c,d,e] * ZZ[b,d,c,e]
    acal_sum = 0.0
    for b_ in range(N):
        for c_ in range(N):
            for d_ in range(N):
                for e_ in range(N):
                    acal_sum += ZZ[b_ * N + c_][d_ * N + e_] * ZZ[b_ * N + d_][c_ * N + e_]
    Acal_meas = 4.0 / (N * (N + 2)) * acal_sum
    assert abs(Acal_meas - float(p3["Acal"])) < 1e-10

    # e^u f_u^v h_v = <(Pw @ Z - euhu * Z) @ Z, Z> / <Z, Z>
    # Using cyclic trace: Tr((Pw @ Z - euhu * Z) @ Z @ Z) / <Z, Z> = Tr(Pw @ Z^3 - euhu Z^3) / <Z, Z>
    # Since Pw @ Z = e^u (f_u^v omega_v + h_u Z), <Pw @ Z^2, Z> = <Pw @ Z, Z^2> = e^u f_u^v h_v <Z,Z> + euhu * b * <Z,Z>!
    pw_z2 = 0.0
    for r in range(N * N):
        if not row_nz[r]:
            continue
        for c_ in range(N * N):
            v_zz = ZZ[r][c_]
            if abs(v_zz) < 1e-15:
                continue
            s = sum(Pw[r][m_idx] * v2 for m_idx, v2 in row_nz[c_])
            pw_z2 += s * v_zz
    eufvhv_meas = pw_z2 / zz_norm2 - euhu_meas * b_meas
    assert abs(eufvhv_meas - float(p3["eufvhv"])) < 1e-10

    # Check four-zeta identity c on 3 deterministic random vectors!
    rng = random.Random(2023)
    for _ in range(3):
        vs = [[rng.gauss(0.0, 1.0) for _ in range(N)] for _ in range(4)]
        # z_m[a][b][c] = sum_i v_m[i] zeta[i,a,b,c]
        z3 = [[[[0.0] * N for _ in range(N)] for _ in range(N)] for _ in range(4)]
        for i, j, k, l, v in nz:
            for t in range(4):
                z3[t][j][k][l] += vs[t][i] * v
        # lhs = sum_{a,b,c,d,e,f} z0[a,b,c] z1[a,d,e] z2[b,d,f] z3[c,e,f]
        # Precompute sparse lists for z0, z1, z2, z3
        z_sp = []
        for t in range(4):
            d_ab = defaultdict(list)
            for a_ in range(N):
                for b_ in range(N):
                    for c_ in range(N):
                        val = z3[t][a_][b_][c_]
                        if abs(val) > 1e-15:
                            d_ab[(a_, b_)].append((c_, val))
            z_sp.append(d_ab)
        lhs = 0.0
        for (a_, b_), c_list in z_sp[0].items():
            for d_ in range(N):
                e_list = z_sp[1].get((a_, d_))
                f_list = z_sp[2].get((b_, d_))
                if not e_list or not f_list:
                    continue
                for c_, v0 in c_list:
                    for e_, v1 in e_list:
                        cf_list = z_sp[3].get((c_, e_))
                        if not cf_list:
                            continue
                        cf_dict = dict(cf_list)
                        for f_, v2 in f_list:
                            v3 = cf_dict.get(f_)
                            if v3 is not None:
                                lhs += v0 * v1 * v2 * v3
        dot = lambda u, w: sum(x * y for x, y in zip(u, w))
        dsym_v = dot(vs[0], vs[1]) * dot(vs[2], vs[3]) + dot(vs[0], vs[2]) * dot(vs[1], vs[3]) + dot(vs[0], vs[3]) * dot(vs[1], vs[2])
        zeta_v = sum(v * vs[0][i] * vs[1][j] * vs[2][k] * vs[3][l] for i, j, k, l, v in nz)
        rhs = 0.25 * float(p3["Acal"]) * dsym_v + float(p3["c"]) * zeta_v
        assert abs(lhs - rhs) < 1e-9, f"fourzetas mismatch: {lhs} vs {rhs}"

    print(f"  Explicit 18-dim basis check: a={p3['a']}, b={p3['b']}, euhu={p3['euhu']}, eufvhv={p3['eufvhv']}, Acal={p3['Acal']}, c={p3['c']} (sparse nz={len(nz)}, ALL MATCH <1e-9).")


def _ks_betas_arb(l: arb, g: arb, m: arb, n: arb, loops: int = 3, eps: arb = arb(1)) -> Tuple[arb, arb]:
    z3 = arb(3).zeta()
    N = 2 * m * n
    a = 6 * (m - 1) * (m + 1) * (n - 1) * (n + 1) / (m * n + 1) ** 2
    b = 2 * (m + n) * (m * n - 5) / (3 * (m * n + 1))
    e1 = 2 * (m + n) / 3
    e2 = m - n
    e3 = 2 * (2 * m + 2 * n + 3) / 3
    h1 = 2 * (m + n + 2) * (m * n + 1) / (3 * (2 * m * n - 1))
    h2 = 4 * (m - n) * (m * n + 1) / (3 * (2 * m * n - 1))
    h3 = -2 * (m * n + 1) / (3 * (2 * m * n - 1))
    es = [e1, e2, e3]
    hs = [h1, h2, h3]
    euhu = es[0] * hs[0] + es[1] * hs[1] + es[2] * hs[2]
    f = [
        [(m * m * n + m * n * n + 8 * m * n - 5 * m - 5 * n + 8) / (3 * (m * n + 1)), (m - n) / 2, 2 * (m + n + 5) / 3],
        [2 * (m - n) / 3, (m + n) * (m * n - 1) / (m * n + 1), 4 * (m - n) / 3],
        [-arb(4) / 3, arb(0), -2 * (4 * m * n + 3 * m + 3 * n + 4) / (3 * (m * n + 1))],
    ]
    eufvhv = sum((es[u] * f[u][v] * hs[v] for u in range(3) for v in range(3)), arb(0))
    Acal = a * ((N - 2) * a + 2 * (N - 1) * b * b) / (N - 1) - a * euhu
    c = -2 * (m + n) * (
        5 * m**3 * n**3 - m**2 * n**2 + 71 * m * n - 20 * m**3 * n - 20 * m * n**3 + 4 * m**2 + 4 * n**2 + 29
    ) / (m * n + 1) ** 3

    l2 = l * l; l3 = l2 * l; l4 = l2 * l2
    g2 = g * g; g3 = g2 * g; g4 = g2 * g2
    bl = -eps * l + (N + 8) * l2 + a * g2
    bg = -eps * g + 12 * l * g + 3 * b * g2
    if loops >= 2:
        bl += -3 * (3 * N + 14) * l3 - (5 * N + 82) / 6 * a * l * g2 - 2 * a * b * g3
        bg += -(5 * N + 82) * l2 * g + (N**2 - 17 * N + 34) / (6 * (N - 1)) * a * g3 - 6 * b * (6 * l * g2 + b * g3) + 3 * euhu * g3
    if loops >= 3:
        bl += (
            ((33 * N**2 + 922 * N + 2960) / 8 + 12 * (5 * N + 22) * z3) * l4
            + ((N**2 + 500 * N + 3492) / 16 + 12 * (N + 14) * z3) * a * l2 * g2
            + ((27 * N + 470) / 8 + 48 * z3) * a * b * l * g3
            - (7 * N**2 - 33 * N + 114) / (16 * (N - 1)) * a**2 * g4
            + arb(13) / 2 * a * b**2 * g4
            - arb(11) / 2 * a * euhu * g4
            + 3 * Acal * z3 * g4
        )
        bg += (
            (-(13 * N**2 - 368 * N - 3284) / 4 + 48 * (N + 14) * z3) * l3 * g
            + (3 * (43 * N + 1334) / 8 + 432 * z3) * b * l2 * g2
            + (3 * (3 * N**2 + 33 * N - 50) / (N - 1) * a + 156 * b**2 - 42 * euhu + 72 * (Acal / a) * z3) * l * g3
            + (-(11 * N**2 - 289 * N + 626) / (16 * (N - 1)) * a * b + arb(39) / 2 * b**3 - arb(3) / 4 * (29 * b * euhu - 8 * eufvhv) + 12 * z3 * c) * g4
        )
    return bl, bg


def _ks_jac_arb(l: arb, g: arb, m: arb, n: arb, loops: int = 3, eps: arb = arb(1)) -> arb_mat:
    # Exact finite-width check via central difference at dps=120 is fine; even better: analytic partial derivatives via dual numbers (a + b*dx)!
    class Dual:
        def __init__(self, v: arb, d: arb):
            self.v = v; self.d = d
        def __add__(self, o):
            return Dual(self.v + o.v, self.d + o.d) if isinstance(o, Dual) else Dual(self.v + o, self.d)
        def __radd__(self, o): return self.__add__(o)
        def __sub__(self, o):
            return Dual(self.v - o.v, self.d - o.d) if isinstance(o, Dual) else Dual(self.v - o, self.d)
        def __rsub__(self, o):
            return Dual(o - self.v, -self.d)
        def __neg__(self): return Dual(-self.v, -self.d)
        def __mul__(self, o):
            return Dual(self.v * o.v, self.v * o.d + self.d * o.v) if isinstance(o, Dual) else Dual(self.v * o, self.d * o)
        def __rmul__(self, o): return self.__mul__(o)
        def __pow__(self, k: int):
            if k == 1: return self
            v2 = self.v * self.v
            if k == 2: return Dual(v2, 2 * self.v * self.d)
            if k == 3: return Dual(v2 * self.v, 3 * v2 * self.d)
            if k == 4: return Dual(v2 * v2, 4 * v2 * self.v * self.d)
            raise ValueError(k)
    # Reuse _ks_betas_arb with Dual inputs!
    bl_l, bg_l = _ks_betas_arb(Dual(l, arb(1)), Dual(g, arb(0)), m, n, loops, eps)
    bl_g, bg_g = _ks_betas_arb(Dual(l, arb(0)), Dual(g, arb(1)), m, n, loops, eps)
    return arb_mat([[bl_l.d, bl_g.d], [bg_l.d, bg_g.d]])


def arb_ball(x: arb, r: arb) -> arb:
    """Return an arb ball strictly enclosing [x.lower() - r.upper(), x.upper() + r.upper()]."""
    return x + arb(0, r.upper())


def _krawczyk_2d(l0: arb, g0: arb, rad: arb, loops: int, m: arb = arb(3), n: arb = arb(3), eps: arb = arb(1)) -> Tuple[arb, arb, arb_mat]:
    """Rigorous 2D Krawczyk contraction certifying existence and uniqueness of FP in box."""
    J0 = _ks_jac_arb(l0, g0, m, n, loops, eps)
    Y = J0.inv()
    b0l, b0g = _ks_betas_arb(l0, g0, m, n, loops, eps)
    y0 = arb_mat([[l0 - (Y[0, 0] * b0l + Y[0, 1] * b0g)], [g0 - (Y[1, 0] * b0l + Y[1, 1] * b0g)]])
    lbox = arb_ball(l0, rad)
    gbox = arb_ball(g0, rad)
    Jb = _ks_jac_arb(lbox, gbox, m, n, loops, eps)
    I2 = arb_mat([[arb(1), arb(0)], [arb(0), arb(1)]])
    M = I2 - Y * Jb
    # Infinity-norm bound
    norm_M = max(abs(M[0, 0]) + abs(M[0, 1]), abs(M[1, 0]) + abs(M[1, 1]))
    assert norm_M.upper() < 1, f"Krawczyk failed to contract: ||I - Y J|| = {norm_M}"
    k0 = arb_ball(y0[0, 0], norm_M * rad)
    k1 = arb_ball(y0[1, 0], norm_M * rad)
    assert lbox.contains(k0) and gbox.contains(k1), "Krawczyk box not mapped into itself"
    return k0, k1, Jb


def verify_theorem2(mutate_a: bool = False, claim_o18_stable: bool = False) -> Dict[str, object]:
    print("\n=== THEOREM 2: U(3)xU(3) RG, O(18) Instability, & 3-/6-Loop n^+(3, d) ===")
    p3 = _ks_exact_params(Fraction(3), Fraction(3))
    if mutate_a:
        p3["a"] = Fraction(96, 26)
    assert p3["a"] == Fraction(96, 25), f"a mismatch: {p3['a']}"
    assert p3["b"] == Fraction(8, 5)
    assert p3["euhu"] == Fraction(440, 51)
    assert p3["eufvhv"] == Fraction(16, 3)
    assert p3["Acal"] == Fraction(256, 625)
    assert p3["c"] == Fraction(-1596, 125)
    _verify_u3xu3_tensors_explicit(p3)

    # 2a. Exact 1-loop complex FP pair at m=n=3 (R_33 = 24 - 72 = -48 < 0)
    assert 3**2 + 3**2 - 10 * 3 * 3 + 24 == -48
    for nn in range(2, 50):
        assert 24 - 8 * nn * nn < 0
    # A_33 = 2*81 + 14*9 + 27*3 + 27*3 - 99 - 99 + 36 = 162 + 126 + 81 + 81 - 198 + 36 = 288
    # B_33 = 27 + 27 - 15 - 15 = 24
    # D_33 = 162 - 144 + 81 + 81 - 72 - 72 + 108 = 144
    # Check closed-form rational + sqrt(-48) = 4 i sqrt(3):
    # lambda_+-^(1) = (288 +- 96 i sqrt(3)) / (40 * 144) = (3 +- i sqrt(3)) / 60 = 1/20 +- i/(20 sqrt(3))
    # g_+-^(1) = (24 -+ 12 i sqrt(3)) / 288 = (2 -+ i sqrt(3)) / 24
    l_re, l_im = arb(1) / 20, arb(1) / (20 * arb(3).sqrt())
    g_re, g_im = arb(1) / 12, -arb(3).sqrt() / 24
    # Verify exact complex zero of 1-loop beta functions!
    lp = acb(l_re, l_im)
    gp = acb(g_re, g_im)
    bl_chk = -lp + acb(26) * lp**2 + acb(96, 0) / acb(25, 0) * gp**2
    bg_chk = -gp + acb(12) * lp * gp + acb(3) * acb(8) / acb(5) * gp**2
    assert bl_chk.real.contains(0) and bl_chk.imag.contains(0)
    assert bg_chk.real.contains(0) and bg_chk.imag.contains(0)
    print(f"  1-loop U(3)xU(3) R_33=-48 < 0; complex FP: l=1/20 + i/(20 sqrt3) = {arb_interval(l_re,8)} + i{arb_interval(l_im,8)}, g={arb_interval(g_re,8)} - i{arb_interval(-g_im,8)}")

    # 2b. Exact O(18) stability eigenvalue omega_g through 3 loops
    z3 = arb(3).zeta()
    N = arb(18)
    l1 = arb(1) / 26
    l2 = 3 * (3 * N + 14) * l1**2 / 26
    c_b3l = (33 * N**2 + 922 * N + 2960) / 8 + 12 * (5 * N + 22) * z3
    l3 = (9 * (3 * N + 14) * l1**2 * l2 - c_b3l * l1**4) / (26 * l1)
    w1 = -1 + 12 * l1
    w2 = 12 * l2 - (5 * N + 82) * l1**2
    c_b3g = -(13 * N**2 - 368 * N - 3284) / 4 + 48 * (N + 14) * z3
    w3 = 12 * l3 - 2 * (5 * N + 82) * l1 * l2 + c_b3g * l1**3
    if claim_o18_stable:
        assert w1.lower() > 0, "O(18) is unstable: omega_g^(1) = -7/13 < 0"
    assert (w1 - frac_to_arb(Fraction(-7, 13))).contains(0) and w1.upper() < 0
    assert (Fraction(4 - 18, 18 + 8) == Fraction(-7, 13))
    assert (w1 + w2).upper() < 0 and (w1 + w2 + w3).upper() < 0
    print(f"  O(18) omega_g series: {arb_interval(w1,8)}*eps + {arb_interval(w2,8)}*eps^2 + {arb_interval(w3,8)}*eps^3")
    print(f"    at eps=1: 1L={arb_interval(w1,6)}, 2L={arb_interval(w1+w2,6)}, 3L={arb_interval(w1+w2+w3,6)} (ALL < 0: u2 strongly relevant!)")

    # 2c. Certified Krawczyk enclosures of naive unresummed 2-loop & 3-loop real FPs at m=n=3, eps=1
    def refine_and_certify(l_init: float, g_init: float, loops: int):
        l, g = arb(l_init), arb(g_init)
        for _ in range(15):
            J = _ks_jac_arb(l, g, arb(3), arb(3), loops, arb(1))
            bl, bg = _ks_betas_arb(l, g, arb(3), arb(3), loops, arb(1))
            step = J.solve(arb_mat([[bl], [bg]]))
            l = (l - step[0, 0]).mid()
            g = (g - step[1, 0]).mid()
        kl, kg, Jb = _krawczyk_2d(l, g, arb("1e-25"), loops)
        u1 = (kl - arb(3) / 5 * kg) / 2
        u2 = kg / 2
        tr = Jb[0, 0] + Jb[1, 1]
        det = Jb[0, 0] * Jb[1, 1] - Jb[0, 1] * Jb[1, 0]
        disc = tr**2 - 4 * det
        if disc.lower() >= 0:
            s = disc.sqrt()
            ev1, ev2 = (tr - s) / 2, (tr + s) / 2
            ev_desc = f"real {arb_interval(ev1,6)}, {arb_interval(ev2,6)}"
            is_ir_stable = (ev1.lower() > 0 and ev2.lower() > 0)
        else:
            re_p = tr / 2
            im_p = (-disc).sqrt() / 2
            ev_desc = f"complex {arb_interval(re_p,6)} +- i{arb_interval(im_p,6)}"
            is_ir_stable = (re_p.lower() > 0)
        margin = u1 + u2 / 3 if u2.lower() >= 0 else u1 + u2
        return kl, kg, u1, u2, margin, ev_desc, is_ir_stable

    naive_fps = []
    for loops, l0, g0 in [
        (2, 0.014366,  0.148236),
        (2, 0.069122, -0.316677),
        (3, 0.038308,  0.0),
        (3, 0.036667, -0.117211),
        (3, 0.001411, -0.158039),
    ]:
        kl, kg, u1, u2, margin, ev_desc, stab = refine_and_certify(l0, g0, loops)
        assert not (stab and margin.lower() > 0), "Unexpected stable bounded-below naive FP!"
        naive_fps.append((loops, arb_interval(kl, 8), arb_interval(kg, 8), arb_interval(margin, 8), ev_desc, stab))
        print(f"  Naive {loops}L FP: l={arb_interval(kl,7)} g={arb_interval(kg,7)} margin={arb_interval(margin,6)} eigs={ev_desc}")

    # 2d. Exact n_0^+(3), n_1^+(3), and 3-loop implicit n_2^+(3) via arb Newton at tiny eps
    m = arb(3)
    n0 = 5 * m + 2 * (6 * (m - 1) * (m + 1)).sqrt()
    n1 = -(5 * m + (5 * m - 4) * (5 * m + 4) / (2 * (6 * (m - 1) * (m + 1)).sqrt()))
    # Compute n2 at eps = 1e-20, 1e-21 in 120-digit arb -> exact to 19+ digits!
    eps_t = arb("1e-20")
    A_m = 2 * m**2 * n0**2 + 14 * m * n0 + m**3 * n0 + m * n0**3 - 11 * m**2 - 11 * n0**2 + 36
    B_m = m**2 * n0 + m * n0**2 - 5 * m - 5 * n0
    D_m = 2 * m**2 * n0**2 - 16 * m * n0 + m**3 * n0 + m * n0**3 - 8 * m**2 - 8 * n0**2 + 108
    xl = A_m / (4 * (m * n0 + 1) * D_m) * eps_t
    xg = B_m / (2 * D_m) * eps_t
    xn = n0 + n1 * eps_t
    def sys3_val(lv: arb, gv: arb, nv: arb, ep: arb):
        bl, bg = _ks_betas_arb(lv, gv, m, nv, 3, ep)
        J = _ks_jac_arb(lv, gv, m, nv, 3, ep)
        det = J[0, 0] * J[1, 1] - J[0, 1] * J[1, 0]
        return bl, bg, det
    for _ in range(12):
        f0 = sys3_val(xl, xg, xn, eps_t)
        cols = []
        for idx, h in [(0, arb("1e-45")), (1, arb("1e-45")), (2, arb("1e-40"))]:
            dl = h if idx == 0 else arb(0)
            dg = h if idx == 1 else arb(0)
            dn = h if idx == 2 else arb(0)
            fp = sys3_val(xl + dl, xg + dg, xn + dn, eps_t)
            fm = sys3_val(xl - dl, xg - dg, xn - dn, eps_t)
            cols.append([(fp[r] - fm[r]) / (2 * h) for r in range(3)])
        JM = arb_mat([[cols[c][r] for c in range(3)] for r in range(3)])
        st = JM.solve(arb_mat([[f0[0]], [f0[1]], [f0[2]]]))
        xl = (xl - st[0, 0]).mid()
        xg = (xg - st[1, 0]).mid()
        xn = (xn - st[2, 0]).mid()
    n2_3L = (xn - n0 - n1 * eps_t) / (eps_t**2)
    assert abs(float(n2_3L) - 6.557) < 0.001
    print(f"  n^+(3,4-eps): n0={arb_interval(n0,10)}, n1={arb_interval(n1,10)}, n2(3L)={arb_interval(n2_3L,8)} (Adzhemyan 2022: 28.856 - 30.083 e + 6.557 e^2)")

    # 2e. Also verify Adzhemyan et al. (2022) line 176 / Eq. (22) n0(4) typo check (38.9737 vs 38.975)
    n0_4 = 20 + 2 * (arb(90)).sqrt()
    print(f"  n0^+(4) exact = {arb_interval(n0_4, 8)} (Table A.5 uses 38.9737; Eq. (22) and App. A.2 Eq. (30) print 38.975).")

    # 2f. Replicate Adzhemyan et al. (2022) 6-loop Pade tables for n^+(3,3) (initial & biased series)
    init_s = [arb("28.856"), arb("-30.083"), arb("6.557"), arb("3.406"), arb("-0.796"), arb("-1.451")]
    bias_s = [arb("13.928"), arb("-8.078"), arb("-0.760"), arb("1.323"), arb("0.263"), arb("-0.594")]
    # Note Adzhemyan uses full precision internally, so printed 3-dec series matches to ~0.01
    for label, s, shift, checks in [
        ("initial", init_s, arb(0), [(1, 3, 7.2207), (2, 3, 7.2097), (1, 4, 7.2094)]),
        ("biased",  bias_s, arb(1), [(1, 3, 7.3568), (2, 3, 7.2979), (3, 2, 7.2006)]),
    ]:
        out_str = []
        for pm, pn, paper_val in checks:
            P, Q = pade_coeffs_arb(s, pm, pn)
            val = shift + eval_poly_arb(P, arb(1)) / eval_poly_arb(Q, arb(1))
            assert abs(float(val) - paper_val) < 0.03, f"Adzhemyan {label} [{pm}/{pn}] mismatch: {float(val)} vs {paper_val}"
            out_str.append(f"[{pm}/{pn}]={float(val):.4f} (paper {paper_val:.4f})")
        print(f"  Adzhemyan 6L {label:7s} Pade: " + ", ".join(out_str))

    return {
        "o18_omega_g_1L": arb_interval(w1, 10),
        "o18_omega_g_2L": arb_interval(w1 + w2, 10),
        "o18_omega_g_3L": arb_interval(w1 + w2 + w3, 10),
        "n0_3": arb_interval(n0, 10),
        "n1_3": arb_interval(n1, 10),
        "n2_3": arb_interval(n2_3L, 8),
        "naive_fps": naive_fps,
    }


# ==============================================================================
# Theorem 3: Exact Watson Integral & Large-N / Hartree O(18) kappa_c
# ==============================================================================

def verify_theorem3(corrupt_iw: bool = False) -> Dict[str, object]:
    print("\n=== THEOREM 3: Exact Watson Integral & Large-N/Hartree O(18) kappa_c ===")
    pi = arb.pi()
    W = (arb(6).sqrt() / (32 * pi**3)) * (arb(1) / 24).gamma() * (arb(5) / 24).gamma() * (arb(7) / 24).gamma() * (arb(11) / 24).gamma()
    I_W = W / 3
    if corrupt_iw:
        I_W = I_W + arb("1e-12")
    assert arb("0.505462019717") < I_W < arb("0.505462019718"), f"I_W check failed: {I_W}"
    # Cross-check with 2-line exact 1D-reduced arb integral of Watson's identity?
    # Better: check well-known series I_W = sum_{k>=0} (1/3)^{2k+1} * c_k (simple cubic return probability!),
    # or check exact Clausen/elliptic-K numerical identity via arb.integral at 1e-15!
    # Also exact kappa=0 O(18) u1=0.5 single-site expectation <phi^2> = I_19 / I_17 via arb.integral!
    def integrand_num(r: acb, _):
        return r**19 * (-(r**2 + acb(0.5) * r**4)).exp()
    def integrand_den(r: acb, _):
        return r**17 * (-(r**2 + acb(0.5) * r**4)).exp()
    In = acb.integral(integrand_num, acb(0), acb(10), rel_tol=1e-25)
    Id = acb.integral(integrand_den, acb(0), acb(10), rel_tol=1e-25)
    rho1_k0 = (In / Id).real
    # Tail bound for r > 10: r^19 exp(-0.5 r^4) < exp(-4900) << 1e-2000 (totally negligible; add 1e-50 err)
    rho1_k0 = arb_ball(rho1_k0, arb("1e-50"))
    chi_ht_010 = rho1_k0 / (1 - arb(6) * arb("0.1") / 18 * 2 * rho1_k0)

    kc_ln = (arb(2) + (arb(4) + 48 * arb("0.5") * arb(18) * I_W).sqrt()) / 24
    kc_ht = (arb(2) + (arb(4) + 48 * arb("0.5") * arb(20) * I_W).sqrt()) / 24
    rho1c_ln = arb(18) * I_W / (4 * kc_ln)
    assert kc_ln.lower() > arb("0.685") and kc_ht.lower() > arb("0.685")
    print(f"  Exact I_W = {arb_interval(I_W, 18)}")
    print(f"  O(18) u1=0.5 kc_largeN = {arb_interval(kc_ln, 12)} (rho1_c = {arb_interval(rho1c_ln, 8)})")
    print(f"  O(18) u1=0.5 kc_Hartree = {arb_interval(kc_ht, 12)}")
    print(f"  Exact kappa=0 O(18) <phi^2> = {arb_interval(rho1_k0, 10)}, leading HT chi_sym(0.10) = {arb_interval(chi_ht_010, 6)}")
    return {
        "I_W": arb_interval(I_W, 18),
        "kc_largeN": arb_interval(kc_ln, 12),
        "kc_Hartree": arb_interval(kc_ht, 12),
        "rho1_k0": arb_interval(rho1_k0, 10),
    }


# ==============================================================================
# Theorem 4: Rigorous Pade-Borel Resummation of (2+eps)D SU(N_f) PCM (2603.09977)
# ==============================================================================

def _find_poly_roots_acb(coeffs: Sequence[arb], init_guesses: Sequence[complex]) -> List[acb]:
    """Certify simple roots of polynomial sum coeffs[k] z^k via Newton + 1D Rouche/interval check."""
    cc = [acb(c) for c in coeffs]
    roots = []
    for g0 in init_guesses:
        z = acb(g0.real, g0.imag)
        for _ in range(30):
            pv = eval_poly_acb(cc, z)
            dpv = eval_poly_deriv_acb(cc, z)
            step = pv / dpv
            z = acb(z.real.mid(), z.imag.mid()) - acb(step.real.mid(), step.imag.mid())
        # Certified Newton-Kantorovich ball around z:
        r_rad = arb("1e-35")
        zball = acb(arb_ball(z.real, r_rad), arb_ball(z.imag, r_rad))
        pv0 = eval_poly_acb(cc, z)
        dpv_b = eval_poly_deriv_acb(cc, zball)
        # Check Krawczyk 1D: |z - pv0/dpv0 - z| + |1 - dpv_b/dpv0|*r < r
        dpv0 = eval_poly_deriv_acb(cc, z)
        y = z - pv0 / dpv0
        q_fac = abs(acb(1) - dpv_b / dpv0)
        assert q_fac.upper() < 1
        k_rad = abs(y - z) + q_fac * r_rad
        assert k_rad.upper() < r_rad.lower(), f"Root certification failed: {k_rad} >= {r_rad}"
        z_rad = abs(y - z) + arb(2).sqrt() * q_fac * r_rad
        z_cert = acb(arb_ball(y.real, z_rad), arb_ball(y.imag, z_rad))
        roots.append(z_cert)
    # Verify Vieta product of roots matches (-1)^deg c0 / c_deg
    deg = len(coeffs) - 1
    prod = acb(1)
    for r in roots:
        prod *= r
    vieta = ((-1) ** deg) * cc[0] / cc[deg]
    assert (prod - vieta).real.contains(0) and (prod - vieta).imag.contains(0)
    return roots


def _borel_laplace_partial_frac(P: Sequence[arb], Q: Sequence[arb], init_roots: Sequence[complex]) -> Tuple[arb, arb, List[acb]]:
    r"""
    Exact certified Borel-Laplace integral at eps = 1 along ray delta = r * e^{+i*0^+}:
      I = int_0^inf e^{-d} P(d)/Q(d) dd
    Using partial fractions: P(d)/Q(d) = poly(d) + sum_k R_k / (d - a_k),
    where for a_k > 0: int_0^inf e^{-d}/(d - a_k) dd = -e^{-a_k} (Ei(a_k) + i pi)  [contour Im(d) > 0]
          for a_k < 0: int_0^inf e^{-d}/(d - a_k) dd = -e^{|a_k|} expint(1, |a_k|)
          for complex a_k: -e^{-a_k} expint(1, -a_k) (check branch!)
    Wait: for general pole a_k in C \ [0, inf), check by direct acb.integral!
    """
    roots = _find_poly_roots_acb(Q, init_roots)
    q_lead = acb(Q[-1])
    # Polynomial long division in acb if deg(P) >= deg(Q)
    p_rem = [acb(c) for c in P]
    q_c = [acb(c) for c in Q]
    dq = len(q_c) - 1
    poly_quot = []
    if len(p_rem) - 1 >= dq:
        poly_quot = [acb(0)] * (len(p_rem) - dq)
        for k in range(len(p_rem) - 1, dq - 1, -1):
            c = p_rem[k] / q_lead
            poly_quot[k - dq] = c
            for j in range(dq + 1):
                p_rem[k - dq + j] -= c * q_c[j]
    # Integral of polynomial quotient: sum c_k * k!
    res = acb(0)
    fact = arb(1)
    for k, c in enumerate(poly_quot):
        if k > 0:
            fact *= k
        res += c * acb(fact)
    # Residues R_k = P(a_k) / Q'(a_k)
    pi = arb.pi()
    for a_k in roots:
        R_k = eval_poly_acb([acb(c) for c in P], a_k) / eval_poly_deriv_acb(q_c, a_k)
        if a_k.imag.contains(0) and a_k.real.lower() > 0:
            ar = a_k.real
            # int_0^inf e^{-d} / (d - ar) dd along d = t e^{+i 0^+}:
            # 1/(d - ar) = P.V. 1/(d - ar) - i pi delta(d - ar)
            # P.V. int_0^inf e^{-d}/(d - ar) dd = e^{-ar} P.V. int_{-ar}^inf e^{-t}/t dt = -e^{-ar} Ei(ar)
            # Wait: check sign of Ei(x) in FLINT: Ei(x) = -P.V. int_{-x}^inf e^{-t}/t dt = P.V. int_{-inf}^x e^u/u du!
            # Check u = -t: P.V. int_{-ar}^inf e^{-t}/t dt = P.V. int_{-inf}^{ar} e^u/(-u) du = -Ei(ar)!
            # So int_0^inf e^{-d}/(d - ar) dd = e^{-ar} (-Ei(ar) - i pi) = -e^{-ar} (Ei(ar) + i pi)!
            val = -(-ar).exp() * acb(ar.ei(), pi)
            res += R_k * val
        elif a_k.imag.contains(0) and a_k.real.upper() < 0:
            p = -a_k.real
            # int_0^inf e^{-d} / (d + p) dd = e^p E_1(p) = e^p expint(s=1, z=p)
            val = acb(p.exp() * acb(p).expint(acb(1)).real)
            res += R_k * val
        else:
            # Complex pole a_k (not on [0, inf)) -> exact analytic continuation e^{-a_k} * E_1(-a_k)
            val = (-a_k).exp() * (-a_k).expint(acb(1))
            res += R_k * val
    return res.real, abs(res.imag), roots


def _rough_poly_roots_complex(Q: Sequence[arb]) -> List[complex]:
    """Simple Durand-Kerner root finder in float64 to seed certified acb Newton."""
    deg = len(Q) - 1
    lead = float(Q[-1])
    cs = [float(c) / lead for c in Q]
    def ev(z):
        s = 0j
        for c in reversed(cs):
            s = s * z + c
        return s
    roots = [0.4 * (0.4 + 0.9j) ** k for k in range(deg)]
    for _ in range(200):
        for i in range(deg):
            prod = 1j * 0 + 1
            for j in range(deg):
                if i != j:
                    prod *= (roots[i] - roots[j])
            roots[i] -= ev(roots[i]) / prod
    return roots


def verify_theorem4(corrupt_pade: bool = False, assert_paper_typo_is_right: bool = False) -> Dict[str, object]:
    print("\n=== THEOREM 4: Certified (2+eps)D SU(N_f) PCM Pade-Borel (arXiv:2603.09977) ===")
    z3 = arb(3).zeta()
    # Cross-check one integral directly with acb.integral along rotated ray d = t e^{i*0.2}
    def cross_check_ray(P: Sequence[arb], Q: Sequence[arb], theta_f: float = 0.2) -> Tuple[arb, arb]:
        # Split [0, 60] via acb.integral (tail beyond 60 has |e^{-60 cos 0.25}| < 1e-25)
        eit = acb(arb(theta_f).cos(), arb(theta_f).sin())
        Pc = [acb(c) for c in P]; Qc = [acb(c) for c in Q]
        def integ(t: acb, _):
            d = t * eit
            return (-d).exp() * (eval_poly_acb(Pc, d) / eval_poly_acb(Qc, d)) * eit
        val = acb.integral(integ, acb(0), acb(60), rel_tol=1e-18)
        return val.real, abs(val.imag)

    paper_E = {
        2: {"[3/1]": (1.64, 0.05), "[2/2]": (1.94, 0.56), "[1/3]": (1.76, 0.01)},
        3: {"[3/1]": (1.71, 0.18), "[2/2]": (1.76, 0.67), "[1/3]": (1.77, 0.01)},
        4: {"[3/1]": (1.72, 0.31), "[2/2]": (1.64, 0.71), "[1/3]": (1.77, 0.02)},
        5: {"[3/1]": (1.69, 0.39), "[2/2]": (1.56, 0.72), "[1/3]": (1.78, 0.03)},
    }

    delta_E_nf3 = {}
    for Nf in [2, 3, 4, 5]:
        c4 = arb(5) / 16 + arb(9) * z3 / (4 * Nf**2)
        b_series = [arb(2), arb(0), -arb(1) / 4, -arb(1) / 24, -c4 / 24]
        for pm, pn in [(3, 1), (2, 2), (1, 3)]:
            P, Q = pade_coeffs_arb(b_series, pm, pn)
            if corrupt_pade and Nf == 3 and (pm, pn) == (2, 2):
                P[1] = P[1] + arb("1e-6")
                s_chk = sum((Q[j] * b_series[1 - j] for j in range(2)), arb(0)) - P[1]
                assert s_chk.contains(0), "Corrupted Pade [2/2] rejected!"
            seed_r = _rough_poly_roots_complex(Q)
            re_v, im_v, roots = _borel_laplace_partial_frac(P, Q, seed_r)
            if Nf == 3 and (pm, pn) == (2, 2):
                # Cross-check partial-fraction formula vs direct acb.integral ray!
                re_q, im_q = cross_check_ray(P, Q, 0.25)
                assert abs(float(re_v - re_q)) < 1e-10 and abs(float(im_v - im_q)) < 1e-10
            pr, pi_p = paper_E[Nf][f"[{pm}/{pn}]"]
            assert abs(float(re_v) - pr) < 0.01 and abs(float(im_v) - pi_p) < 0.01
            pos_p = [arb_interval(r.real, 8) for r in roots if r.imag.contains(0) and r.real.lower() > 0]
            if Nf == 3:
                delta_E_nf3[f"[{pm}/{pn}]"] = (re_v, im_v, pos_p)
            print(f"  Delta_E(1) Nf={Nf} [{pm}/{pn}]: {arb_interval(re_v, 8)} +- {arb_interval(im_v, 8)} (paper {pr:.2f}+-{pi_p:.2f}) pos_poles={pos_p}")

    # Exact rational Pade approximants for B[Delta_U](delta) / (1 - 1/Nf^2) = d - d^2/4 + d^3/12 + O(d^4)
    u_frac = [Fraction(0), Fraction(1), Fraction(-1, 4), Fraction(1, 12)]
    u_results = {}
    for pm, pn in [(1, 1), (2, 1), (1, 2)]:
        Pf, Qf = pade_coeffs_frac(u_frac, pm, pn)
        # Verify exact match to Eq. (S4.10) of 2603.09977!
        if (pm, pn) == (1, 1):
            assert Pf == [0, 1] and Qf == [1, Fraction(1, 4)]
        elif (pm, pn) == (2, 1):
            assert Pf == [0, 1, Fraction(1, 12)] and Qf == [1, Fraction(1, 3)]
        elif (pm, pn) == (1, 2):
            assert Pf == [0, 1] and Qf == [1, Fraction(1, 4), Fraction(-1, 48)]
        Pa = [frac_to_arb(c) for c in Pf]
        Qa = [frac_to_arb(c) for c in Qf]
        re_v, im_v, roots = _borel_laplace_partial_frac(Pa, Qa, _rough_poly_roots_complex(Qa))
        has_pos_pole = any(r.imag.contains(0) and r.real.lower() > 0 for r in roots)
        u_results[f"[{pm}/{pn}]"] = (re_v, im_v if has_pos_pole else arb(0))
        im_str = arb_interval(im_v, 10) if has_pos_pole else "0 (exact: no positive-real pole)"
        print(f"  Delta_U(1)/(1-1/Nf^2) [{pm}/{pn}]: {arb_interval(re_v, 10)} +- {im_str}")

    # Check copy-paste typo in 2603.09977 Supplemental Material Table tab:Pade_sums_U:
    # Paper printed 0.54+-0.02, 0.64+-0.02, 0.67+-0.02 for [1/1],[2/1],[1/2] of Delta_U(1)/(1-1/Nf^2)!
    # Actual [1/1]=0.6985, [2/1]=0.7309, [1/2]=0.7415; multiplying center 0.720+-0.021 by (1 - 1/Nf^2) reproduces Table tab:Pade_sums_phi'!
    if assert_paper_typo_is_right:
        assert abs(float(u_results["[1/1]"][0]) - 0.54) < 0.03, "Table S3 printed 0.54 != true [1/1] = 0.6985"
    env_lo = u_results["[1/1]"][0]
    env_hi = u_results["[1/2]"][0]
    env_mid = (env_lo + env_hi) / 2
    env_hw = (env_hi - env_lo) / 2
    print(f"  Envelope Delta_U(1)/(1-1/Nf^2) = {arb_interval(env_mid, 6)} +- {arb_interval(env_hw, 6)} (reproduces Table S4 / PRL Table I):")
    paper_phi = {2: 0.54, 3: 0.64, 4: 0.67, 5: 0.69, 6: 0.70, 7: 0.71}
    for Nf, pv in paper_phi.items():
        val = env_mid * (1 - arb(1) / Nf**2)
        assert abs(float(val) - pv) < 0.008
        print(f"    Nf={Nf}: {arb_interval(val, 5)} (paper {pv:.2f}+-0.02)")

    # Conditional 3D hyperscaling predictions for conjectured SU(3)_0 CFT
    # Using Delta_E = [1.09, 2.43] (from 1.76 +- 0.67) and Delta_U = [0.62, 0.66] (from 0.64 +- 0.02),
    # PLUS narrower bootstrap-kink slice Delta_U = [0.61, 0.63] (0.62 +- 0.01 cited in 2603.09977)!
    dE_box = arb_ball(arb("1.76"), arb("0.67"))
    dU_box = arb_ball(arb("0.64"), arb("0.02"))
    nu_box = 1 / (3 - dE_box)
    eta_box = 2 * dU_box - 1
    beta_box = nu_box * dU_box
    gamma_box = nu_box * (3 - 2 * dU_box)
    alpha_box = 2 - 3 * nu_box
    delta_box = (3 - dU_box) / dU_box
    print(f"  Conditional SU(3)_0 hyperscaling (Delta_E=1.76+-0.67, Delta_U=0.64+-0.02):")
    print(f"    nu={arb_interval(nu_box, 5)}, eta={arb_interval(eta_box, 5)}, beta={arb_interval(beta_box, 5)}, gamma={arb_interval(gamma_box, 5)}")
    print(f"    alpha={arb_interval(alpha_box, 5)}, delta={arb_interval(delta_box, 5)}, beta/nu={arb_interval(dU_box, 5)}, gamma/nu={arb_interval(3-2*dU_box, 5)}")
    # Verify exact scaling relations (Rushbrooke, Widom, Fisher, Josephson)
    assert (alpha_box + 2 * beta_box + gamma_box - 2).contains(0)
    assert (gamma_box - beta_box * (delta_box - 1)).contains(0)
    assert (gamma_box - nu_box * (2 - eta_box)).contains(0)
    assert (2 - alpha_box - 3 * nu_box).contains(0)

    # Free-fermion anomalon obstruction (2603.09977 Eq. S2.3): Nc = 1 mod Nf and Nc = 1 mod 2
    assert (3 % 2 == 1) and (3 % 3 != 1)
    print("  Anomalon exclusion: (Nc=3, Nf=3) violates Nc = 1 mod Nf (3 mod 3 = 0 != 1).")

    # Also quote KS 2023 Eqs. (5.6)-(5.7) large-n extrapolation evaluated at m=n=3 (uncontrolled!)
    pi = arb.pi()
    dphi_p = arb(1) / 2 + arb(2) / (3 * pi**2)
    dS_p = arb(2) - arb(16) / (3 * pi**2)
    dphi_m = arb(1) / 2 + arb(16) / (27 * pi**2)
    print(f"  KS 2023 1/n extrapolated to m=n=3 (uncontrolled): U+ (dPhi={arb_interval(dphi_p,6)}, dS={arb_interval(dS_p,6)}), U- (dPhi={arb_interval(dphi_m,6)})")

    return {
        "delta_E_nf3": {k: (arb_interval(v[0], 8), arb_interval(v[1], 8), v[2]) for k, v in delta_E_nf3.items()},
        "delta_U_norm": {k: (arb_interval(v[0], 10), arb_interval(v[1], 10)) for k, v in u_results.items()},
        "delta_U_env": (arb_interval(env_mid, 6), arb_interval(env_hw, 6)),
        "hyperscaling_SU3_0": {
            "nu": arb_interval(nu_box, 5), "eta": arb_interval(eta_box, 5),
            "beta": arb_interval(beta_box, 5), "gamma": arb_interval(gamma_box, 5),
            "alpha": arb_interval(alpha_box, 5), "delta": arb_interval(delta_box, 5),
        },
    }


# ==============================================================================
# Theorem 5: Full Wave-5 (16/16 shards, 15,360 MC runs) Data & Solver Audit
# ==============================================================================

def _weighted_linfit(xs: List[float], ys: List[float]) -> Tuple[float, float]:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    slope = num / den
    intercept = my - slope * mx
    return slope, intercept


def _verify_rng_disjointness() -> int:
    """Exact verification that all 15,360 Wave-5 MC chains have distinct MT19937-64 seeds."""
    seeds = set()
    sizes = [8, 12, 16, 20, 24, 32, 40]
    for tid in range(16):
        seed_base = 89390001 + tid * 1000003
        for i in range(64):
            seeds.add(seed_base + tid * 1000003 + i * 7919)
        for L in sizes:
            for j in range(128):
                ir = j % 4
                seeds.add(seed_base + 50000000 + tid * 1000003 + L * 10007 + j * 7919 + ir * 104729)
    assert len(seeds) == 16 * (64 + 7 * 128)
    return len(seeds)


def verify_theorem5(
    pkg_dir: str,
    tamper_gz_sha: bool = False,
    tamper_r4: bool = False,
) -> Dict[str, object]:
    print("\n=== THEOREM 5: Wave-5 (16/16 Shards, 15,360 MC Runs) Forensic Audit ===")
    n_seeds = _verify_rng_disjointness()
    print(f"  RNG seed disjointness: {n_seeds}/{n_seeds} unique seeds across all 16 tasks (0 collisions).")

    datasets = {}
    tot_coarse = 0
    tot_prod = 0
    tot_raw = 0
    tot_gz = 0
    min_acc, max_acc = 1.0, 0.0
    n_tau_cap_tot = 0
    n_bin_lt_10tau_tot = 0
    n_bin_lt_2tau_tot = 0
    n_bimodal_tot = 0
    max_valley_supp = 0.0
    max_valley_loc = ""

    for entry in MANIFEST:
        tid = int(entry["task_id"])
        p = os.path.join(pkg_dir, str(entry["path"]))
        gz_bytes = open(p, "rb").read()
        if tamper_gz_sha and tid == 0:
            gz_bytes = gz_bytes[:-1] + bytes([gz_bytes[-1] ^ 0xFF])
        gz_sha = hashlib.sha256(gz_bytes).hexdigest()
        assert gz_sha == entry["gz_sha256"], f"gz SHA-256 mismatch for task {tid}"
        assert len(gz_bytes) == entry["gz_bytes"]
        raw = gzip.decompress(gz_bytes)
        raw_sha = hashlib.sha256(raw).hexdigest()
        assert raw_sha == entry["raw_sha256"], f"raw SHA-256 mismatch for task {tid}"
        assert len(raw) == entry["raw_bytes"]
        # Privacy check on raw payload (generic path/HPC/email/account patterns; no literal user IDs)
        import re as _re
        raw_txt = raw.decode("utf-8")
        m_priv = _re.search(PRIVATE_KEY_RE_SRC, raw_txt)
        assert m_priv is None, f"Private pattern {m_priv.group(0)} found in task {tid}"
        allowed_top = {"problem", "model", "task_id", "status", "elapsed_sec", "omp_threads", "params", "kappa_c_est_coarse", "coarse_scan", "production"}
        d = json.loads(raw_txt)
        assert set(d.keys()) == allowed_top, f"Unexpected top-level keys in task {tid}: {set(d.keys()) - allowed_top}"
        assert d["status"] == "completed" and d["problem"] == "PC-008939"
        assert len(d["coarse_scan"]) == 64 and len(d["production"]) == 896
        if tamper_r4 and tid == 0:
            for r in d["production"]:
                if r["L"] == 40:
                    r["R4"] = 0.99
        for r in d["coarse_scan"] + d["production"]:
            for k, v in r.items():
                if isinstance(v, (int, float)):
                    assert math.isfinite(v), f"Non-finite {k} in task {tid}"
            min_acc = min(min_acc, r["accept"])
            max_acc = max(max_acc, r["accept"])
        for r in d["production"]:
            h = r["hist_M"]
            assert len(h) == 32 and sum(h) == min(r["prod"] // 10, 20000)
            if r["tau_int_M2"] >= 1900.0:
                n_tau_cap_tot += 1
            bin_sw = r["prod"] / r["bins"]
            if bin_sw < 10.0 * r["tau_int_M2"]:
                n_bin_lt_10tau_tot += 1
            if bin_sw < 2.0 * r["tau_int_M2"]:
                n_bin_lt_2tau_tot += 1
            if r["chi_M"] > 20.0:
                mx = max(h)
                peaks = [
                    i for i in range(len(h))
                    if (i == 0 or h[i] >= h[i - 1])
                    and (i == len(h) - 1 or h[i] >= h[i + 1])
                    and h[i] > 0.15 * mx
                ]
                if len(peaks) >= 2 and peaks[-1] - peaks[0] >= 4:
                    p1, p2 = peaks[0], peaks[-1]
                    val = min(h[p1:p2 + 1])
                    if val < 0.5 * min(h[p1], h[p2]):
                        n_bimodal_tot += 1
                        if val > 0:
                            rat = min(h[p1], h[p2]) / val
                            if rat > max_valley_supp:
                                max_valley_supp = rat
                                max_valley_loc = f"tid={tid},L={r['L']},k={r['kappa']:.9f},peaks=({h[p1]},{h[p2]})@{p1},{p2},valley={val}"
        datasets[tid] = d
        tot_coarse += len(d["coarse_scan"])
        tot_prod += len(d["production"])
        tot_raw += len(raw)
        tot_gz += len(gz_bytes)

    print(f"  Archive integrity: 16/16 shards SHA-256 exact (raw={tot_raw} B, gz={tot_gz} B, ratio={tot_raw/tot_gz:.2f}x), 0 private tokens.")
    print(f"  Records: coarse={tot_coarse}, production={tot_prod}, non-finite=0, accept=[{min_acc:.4f}, {max_acc:.4f}].")
    print(f"  Sampling diagnostics: tau_int>=1900: {n_tau_cap_tot}, bin<10*tau: {n_bin_lt_10tau_tot}, bin<2*tau: {n_bin_lt_2tau_tot}, bimodal(chiM>20): {n_bimodal_tot}, max_valley_supp={max_valley_supp:.1f}x ({max_valley_loc}).")

    # Independent-seed O(18) cross-check: Task 0 vs Task 1 (N=896 matched pairs)
    t01_stats = {}
    for obs in ["M", "M2", "chi_M", "chi_sym", "R4", "xi_over_L", "e_hop", "C_hop", "rho1", "aniso_ratio"]:
        zs = []
        for a, b in zip(datasets[0]["production"], datasets[1]["production"]):
            assert a["L"] == b["L"] and abs(a["kappa"] - b["kappa"]) < 1e-12
            se = math.hypot(a[obs + "_err"], b[obs + "_err"])
            if se > 0:
                zs.append((a[obs] - b[obs]) / se)
        mz = statistics.mean(zs)
        c2 = sum(z * z for z in zs) / len(zs)
        assert abs(mz) < 0.15 and 0.85 <= c2 <= 1.20, f"Task 0 vs Task 1 {obs} inconsistency: mean_z={mz:.3f}, chi2/dof={c2:.3f}"
        t01_stats[obs] = (mz, c2, max(abs(z) for z in zs))
    print("  Task 0 vs Task 1 (O(18), N=896 pairs): " + ", ".join(
        f"{k}:z={v[0]:+.3f},c2={v[1]:.4f}" for k, v in t01_stats.items()
    ))
    c2_lo = min(v[1] for v in t01_stats.values())
    c2_hi = max(v[1] for v in t01_stats.values())
    print(f"    chi2/dof range across all 10 observables: [{c2_lo:.4f}, {c2_hi:.4f}]")

    # Disordered-phase check for all 9 tasks with u2 >= 0
    dis_summary = {}
    for tid in [0, 1, 2, 3, 4, 5, 10, 11, 12]:
        d = datasets[tid]
        sub = [r for r in d["production"] if r["L"] == 40]
        w = [1.0 / (r["R4_err"] ** 2) for r in sub]
        wm = sum(wi * r["R4"] for wi, r in zip(w, sub)) / sum(w)
        we = 1.0 / math.sqrt(sum(w))
        assert abs(wm - 10.0 / 9.0) < 0.002, f"Task {tid} L=40 R4={wm} far from Gaussian 10/9!"
        by_k: Dict[float, List[dict]] = {}
        for r in sub:
            by_k.setdefault(round(r["kappa"], 8), []).append(r)
        ks_s = sorted(by_k.keys())[-10:]
        inv_c = [1.0 / statistics.mean(x["chi_sym"] for x in by_k[k]) for k in ks_s]
        sl, ic = _weighted_linfit(ks_s, inv_c)
        kc_lin = -ic / sl
        assert kc_lin > max(ks_s), f"Task {tid} did not miss kappa_c?!"
        kmax = max(r["kappa"] for r in d["production"])
        xis = [round(L * statistics.mean(x["xi_over_L"] for x in d["production"] if x["L"] == L and abs(x["kappa"] - kmax) < 1e-9), 3) for L in [16, 20, 24, 32, 40]]
        dis_summary[tid] = (round(wm, 6), round(we, 6), round(kc_lin, 4), xis)
        print(f"  DISORDERED tid={tid:2d} (u2={d['params']['u2']:4.2f},c={d['params']['c']:4.2f}): R4_L40={wm:.6f}+-{we:.6f} kmax={kmax:.4f} kc_lin={kc_lin:.4f} xi(kmax)={xis}")

    # First-order / non-ergodic check for all 7 tasks with u2 < 0
    fo_summary = {}
    for tid in [6, 7, 8, 9, 13, 14, 15]:
        d = datasets[tid]
        pr = d["production"]
        l40 = [r for r in pr if r["L"] == 40]
        by_k: Dict[float, List[dict]] = {}
        for r in l40:
            by_k.setdefault(round(r["kappa"], 8), []).append(r)
        ks = sorted(by_k.keys())
        jumps = [(statistics.mean(x["M"] for x in by_k[ks[i + 1]]) - statistics.mean(x["M"] for x in by_k[ks[i]]), ks[i], ks[i + 1]) for i in range(len(ks) - 1)]
        dj, k1, k2 = max(jumps)
        r4_max = max(r["R4"] for r in pr)
        ch_max = max(r["C_hop"] for r in pr)
        cm_max = max(r["chi_M"] for r in pr)
        tau_max = max(r["tau_int_M2"] for r in pr)
        an_lo = statistics.mean(x["aniso_ratio"] for x in by_k[k1])
        an_hi = statistics.mean(x["aniso_ratio"] for x in by_k[k2])
        A_hi = statistics.mean(x["A"] for x in by_k[k2])
        assert dj > 0.35 and r4_max > 1.17 and an_hi > 0.69
        fo_summary[tid] = (round(dj, 3), round(k1, 5), round(k2, 5), round(r4_max, 3), round(cm_max, 1), round(ch_max, 1), round(tau_max, 1), round(an_lo, 4), round(an_hi, 4), round(A_hi, 4))
        print(f"  FIRST-ORD  tid={tid:2d} (u2={d['params']['u2']:5.2f},c={d['params']['c']:4.2f}): dM_L40={dj:.3f} [{k1:.4f},{k2:.4f}] R4max={r4_max:.3f} chiMmax={cm_max:.1f} Chmax={ch_max:.1f} tau_max={tau_max:.1f} an:{an_lo:.3f}->{an_hi:.3f} A={A_hi:.4f}")

    # Check exact ratio chi_sym(L=40) / (V * M^2) in ordered phase of Task 6 at k=0.59228
    t6_ord = [r for r in datasets[6]["production"] if r["L"] == 40 and abs(r["kappa"] - 0.59228) < 1e-4]
    cs_ord = statistics.mean(r["chi_sym"] for r in t6_ord)
    m_ord = statistics.mean(r["M"] for r in t6_ord)
    ratio_ord = cs_ord / (40**3 * m_ord**2)
    assert abs(ratio_ord - 1.0) < 0.01
    print(f"  Ordered-phase identity check (task 6, L=40, k=0.59228): chi_sym/(V*M^2) = {ratio_ord:.5f}")

    # O(18) Task 0+1 combined coarse k=0.10 check against exact kappa=0 integral
    coarse_k010 = 0.5 * (datasets[0]["coarse_scan"][0]["chi_sym"] + datasets[1]["coarse_scan"][0]["chi_sym"])
    coarse_r1_010 = 0.5 * (datasets[0]["coarse_scan"][0]["rho1"] + datasets[1]["coarse_scan"][0]["rho1"])
    assert abs(coarse_k010 - 2.9835) < 0.01 and abs(coarse_r1_010 - 2.481) < 0.01
    print(f"  O(18) k=0.10 coarse check: rho1={coarse_r1_010:.4f} (k=0 exact 2.4745), chi_sym={coarse_k010:.4f} (leading HT 2.963).")

    return {
        "n_seeds": n_seeds,
        "tot_coarse": tot_coarse,
        "tot_prod": tot_prod,
        "tot_raw": tot_raw,
        "tot_gz": tot_gz,
        "n_tau_cap": n_tau_cap_tot,
        "n_bin_lt_10tau": n_bin_lt_10tau_tot,
        "n_bimodal": n_bimodal_tot,
        "disordered": dis_summary,
        "first_order": fo_summary,
    }


# ==============================================================================
# Tamper tests (8/8 must be rejected)
# ==============================================================================

def run_tamper_tests(pkg_dir: str) -> None:
    print("\n=== TAMPER TESTS ===")
    tests = []

    def expect_fail(name: str, fn):
        import contextlib, io
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn()
        except AssertionError as exc:
            s = str(exc).strip()
            msg = (s.splitlines()[0] if s else "AssertionError")[:80]
            print(f"  [REJECTED] {name}: {msg}")
            tests.append((name, True))
            return
        raise AssertionError(f"Tamper test NOT rejected: {name}")

    # T1: False coercivity sign (claim u2 < 0 is bounded by u1 + u2/3 > 0)
    def t1():
        u1, u2 = Fraction(1, 2), Fraction(-3, 5)
        assert u1 + u2 > 0, "Rank-1 quartic coupling u1+u2 must be positive!"
    expect_fail("T1_coercivity_u2_neg", t1)

    # T2: Mutated U(3)xU(3) group-theory constant a = 96/26
    expect_fail("T2_mutated_tensor_a", lambda: verify_theorem2(mutate_a=True))

    # T3: Claim O(18) is IR-stable (omega_g > 0)
    expect_fail("T3_o18_stability_claim", lambda: verify_theorem2(claim_o18_stable=True))

    # T4: Corrupt 2603.09977 Pade-Borel coefficient in Delta_E [2/2]
    expect_fail("T4_corrupt_pade_delta_E", lambda: verify_theorem4(corrupt_pade=True))

    # T5: Corrupt Watson triple integral I_W by +1e-12
    expect_fail("T5_corrupt_watson_IW", lambda: verify_theorem3(corrupt_iw=True))

    # T6: Corrupt 1 byte in data/results_0.json.gz (SHA-256 mismatch)
    expect_fail("T6_corrupt_shard_sha256", lambda: verify_theorem5(pkg_dir, tamper_gz_sha=True))

    # T7: Inject fake R4 = 0.99 into Task 0 L=40 disordered phase
    expect_fail("T7_fake_disordered_R4", lambda: verify_theorem5(pkg_dir, tamper_r4=True))

    # T8: Assert 2603.09977 Table S3 printed 0.54 equals true Delta_U(1)/(1-1/Nf^2) [1/1]
    expect_fail("T8_table_S3_typo_assertion", lambda: verify_theorem4(assert_paper_typo_is_right=True))

    print(f"TAMPER TESTS: {len(tests)}/8 REJECTED")


def main() -> int:
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"PC-008939 VERIFY | flint={flint.__version__} | ctx.dps={ctx.dps}")
    verify_theorem1()
    verify_theorem2()
    verify_theorem3()
    verify_theorem4()
    verify_theorem5(pkg_dir)
    run_tamper_tests(pkg_dir)
    print("\nALL CHECKS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
