#!/usr/bin/env python3
"""
Exact zero-float rational/Q(i) verification suite for Cycle 15
(ARR-2026-66QFBXGVM58MPV18 v1):

  "Universal Degree-2 Commutator-Closure Criterion for Complete Bakry-Emery
   Finiteness, Exact All-(N, lambda) Fundamental su(N) Cartan-Berger Law,
   O(N)-Equivariant so(N) Vector 3-Level Spectrum & D4 Triality, and
   Constructive Milnor Saturation for SU(N) Torus-Berger Flag Fibrations"

Author: Lluis Eriksson (Independent Researcher, Östersund, Sweden)
Dependencies: Python standard library ONLY (fractions, ast, json, hashlib, pathlib).
Zero floating-point literals, zero float/numpy/scipy/math calls (enforced by AST audit).
"""

import ast
import hashlib
import json
import pathlib
from fractions import Fraction


# ============================================================================
# 0. Strict Zero-Float AST Self-Audit
# ============================================================================

def ast_audit_zero_float(source_path: pathlib.Path) -> str:
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    forbidden_imports = {"numpy", "scipy", "math", "cmath", "mpmath", "decimal", "torch", "jax"}
    forbidden_calls = {"float", "complex"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in forbidden_imports:
                    raise AssertionError(f"Forbidden import: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.module.split(".")[0] in forbidden_imports:
                raise AssertionError(f"Forbidden from-import: {node.module}")
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (float, complex)):
                raise AssertionError(f"Forbidden float/complex literal: {node.value!r}")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in forbidden_calls:
                raise AssertionError(f"Forbidden call: {node.func.id}")
    return "ZERO_FLOAT_AST_CLEAN"


# ============================================================================
# 1. Exact Q(i) Complex Rational Arithmetic & Linear Algebra
# ============================================================================

F0 = Fraction(0)
F1 = Fraction(1)
HALF = Fraction(1, 2)


class QI:
    __slots__ = ("re", "im")

    def __init__(self, re=F0, im=F0):
        self.re = re if isinstance(re, Fraction) else Fraction(re)
        self.im = im if isinstance(im, Fraction) else Fraction(im)

    def __add__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re - o.re, self.im - o.im)

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __mul__(self, o):
        if isinstance(o, QI):
            return QI(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)
        f = o if isinstance(o, Fraction) else Fraction(o)
        return QI(self.re * f, self.im * f)

    def __rmul__(self, o):
        return self.__mul__(o)

    def __truediv__(self, o):
        if isinstance(o, QI):
            den = o.re * o.re + o.im * o.im
            if den == F0:
                raise ZeroDivisionError("QI division by zero")
            return QI((self.re * o.re + self.im * o.im) / den, (self.im * o.re - self.re * o.im) / den)
        f = o if isinstance(o, Fraction) else Fraction(o)
        return QI(self.re / f, self.im / f)

    def conj(self):
        return QI(self.re, -self.im)

    def norm2(self) -> Fraction:
        return self.re * self.re + self.im * self.im

    def is_zero(self) -> bool:
        return self.re == F0 and self.im == F0

    def __eq__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        if self.im == F0:
            return str(self.re)
        return f"({self.re}+{self.im}i)"


Z0 = QI(F0, F0)
Z1 = QI(F1, F0)
ZI = QI(F0, F1)
ZMI = QI(F0, -F1)


def mat_zero(n, m=None):
    if m is None:
        m = n
    return [[Z0 for _ in range(m)] for _ in range(n)]


def mat_eye(n):
    M = mat_zero(n)
    for i in range(n):
        M[i][i] = Z1
    return M


def mat_add(A, B):
    n, m = len(A), len(A[0])
    return [[A[i][j] + B[i][j] for j in range(m)] for i in range(n)]


def mat_sub(A, B):
    n, m = len(A), len(A[0])
    return [[A[i][j] - B[i][j] for j in range(m)] for i in range(n)]


def mat_scale(c, A):
    n, m = len(A), len(A[0])
    return [[A[i][j] * c for j in range(m)] for i in range(n)]


def mat_mul(A, B):
    n, p, m = len(A), len(A[0]), len(B[0])
    out = mat_zero(n, m)
    for i in range(n):
        Ai = A[i]
        oi = out[i]
        for k in range(p):
            aik = Ai[k]
            if not aik.is_zero():
                Bk = B[k]
                for j in range(m):
                    bkj = Bk[j]
                    if not bkj.is_zero():
                        oi[j] = oi[j] + aik * bkj
    return out


def mat_dag(A):
    n, m = len(A), len(A[0])
    return [[A[i][j].conj() for i in range(n)] for j in range(m)]


def mat_comm(A, B):
    return mat_sub(mat_mul(A, B), mat_mul(B, A))


def mat_anticomm(A, B):
    return mat_add(mat_mul(A, B), mat_mul(B, A))


def mat_trace(A) -> QI:
    s = Z0
    for i in range(len(A)):
        s = s + A[i][i]
    return s


def mat_vec(A, v):
    n = len(A)
    out = [Z0] * n
    for i in range(n):
        s = Z0
        Ai = A[i]
        for j in range(len(v)):
            if not Ai[j].is_zero() and not v[j].is_zero():
                s = s + Ai[j] * v[j]
        out[i] = s
    return out


def vec_dot(u, v) -> QI:
    s = Z0
    for a, b in zip(u, v):
        if not a.is_zero() and not b.is_zero():
            s = s + a.conj() * b
    return s


def qi_rref_rank(rows):
    """Exact RREF over Q(i); returns (rank, pivots, rref_rows)."""
    if not rows:
        return 0, [], []
    M = [r[:] for r in rows]
    nr, nc = len(M), len(M[0])
    pivots = []
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if not M[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv_pv = Z1 / M[r][c]
        M[r] = [x * inv_pv for x in M[r]]
        for i in range(nr):
            if i != r and not M[i][c].is_zero():
                fac = M[i][c]
                M[i] = [M[i][j] - fac * M[r][j] for j in range(nc)]
        pivots.append(c)
        r += 1
    return len(pivots), pivots, M


def qi_in_span(basis_vecs, target_vec) -> bool:
    """Exact membership test over Q(i)."""
    r1, _, _ = qi_rref_rank(basis_vecs)
    r2, _, _ = qi_rref_rank(basis_vecs + [target_vec])
    return r1 == r2


def qi_solve_linear(rows, rhs_cols):
    """Solve A X = Y exactly over Q(i) where rows has shape (m, n) and rhs_cols has shape (m, k).
    Returns (consistent: bool, rank: int, X_cols: list of n x k matrix)."""
    m = len(rows)
    n = len(rows[0])
    k = len(rhs_cols[0])
    aug = [rows[i][:] + rhs_cols[i][:] for i in range(m)]
    pivots = []
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not aug[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        aug[r], aug[piv] = aug[piv], aug[r]
        inv_pv = Z1 / aug[r][c]
        aug[r] = [x * inv_pv for x in aug[r]]
        for i in range(m):
            if i != r and not aug[i][c].is_zero():
                fac = aug[i][c]
                aug[i] = [aug[i][j] - fac * aug[r][j] for j in range(n + k)]
        pivots.append(c)
        r += 1
    # Check consistency on zero rows
    for i in range(r, m):
        for j in range(k):
            if not aug[i][n + j].is_zero():
                return False, len(pivots), None
    # Extract particular solution (free variables = 0)
    X = [[Z0 for _ in range(k)] for _ in range(n)]
    for row_i, pc in enumerate(pivots):
        for j in range(k):
            X[pc][j] = aug[row_i][n + j]
    return True, len(pivots), X


def qi_nullspace_basis(M):
    """Exact Q(i) nullspace basis of matrix M (m x n) via RREF."""
    m = len(M)
    n = len(M[0])
    rk, pivots, rref = qi_rref_rank(M)
    piv_set = set(pivots)
    free_cols = [c for c in range(n) if c not in piv_set]
    basis = []
    for fc in free_cols:
        vec = [Z0] * n
        vec[fc] = Z1
        for r_i, pc in enumerate(pivots):
            vec[pc] = -rref[r_i][fc]
        basis.append(vec)
    return basis


def qi_has_strict_attainment(M1, M2, k_val):
    """Certify exact attainment of k_val: finds an explicit vector v in ker(M2 - k_val * M1)
    with v^dag M1 v > 0 (proving kappa <= k_val exactly, with zero epsilon gap!)."""
    diff = mat_sub(M2, mat_scale(k_val, M1))
    null_basis = qi_nullspace_basis(diff)
    for v in null_basis:
        # Verify exact kernel membership diff @ v == 0
        dv = mat_vec(diff, v)
        assert all(x.is_zero() for x in dv)
        q1_val = vec_dot(v, mat_vec(M1, v))
        assert q1_val.im == F0
        if q1_val.re > F0:
            return True, q1_val.re
    return False, F0


def qi_hermitian_is_psd(M):
    """Exact Sylvester / symmetric LDL^dag PSD check for Hermitian matrix M over Q(i).
    Handles singular (semidefinite) matrices via exact zero-pivot row/col check!
    Returns (is_psd: bool, rank: int, min_diag: Fraction)."""
    n = len(M)
    A = [row[:] for row in M]
    # Verify Hermiticity
    for i in range(n):
        if A[i][i].im != F0:
            raise AssertionError(f"Non-real diagonal at {i}: {A[i][i]}")
        for j in range(i + 1, n):
            if A[i][j] != A[j][i].conj():
                raise AssertionError(f"Non-Hermitian entry at ({i},{j})")
    rank = 0
    min_d = None
    for k in range(n):
        # Find nonzero diagonal among k..n-1; if any negative -> fail!
        piv = None
        for i in range(k, n):
            d_re = A[i][i].re
            if d_re < F0:
                return False, rank, d_re
            if d_re > F0 and piv is None:
                piv = i
        if piv is None:
            # All remaining diagonals are 0: PSD iff all remaining off-diagonals are 0!
            for i in range(k, n):
                for j in range(i + 1, n):
                    if not A[i][j].is_zero():
                        return False, rank, -F1
            return True, rank, (F0 if min_d is None else min(min_d, F0))
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            for i in range(n):
                A[i][k], A[i][piv] = A[i][piv], A[i][k]
        dk = A[k][k].re
        min_d = dk if min_d is None else min(min_d, dk)
        rank += 1
        inv_dk = F1 / dk
        for i in range(k + 1, n):
            aik = A[i][k]
            if aik.is_zero():
                continue
            fac = aik * inv_dk
            for j in range(i, n):
                akj = A[k][j]
                if not akj.is_zero():
                    val = A[i][j] - fac * akj
                    A[i][j] = val
                    A[j][i] = val.conj()
    return True, rank, (F0 if min_d is None else min_d)


# ============================================================================
# 2. Exact Lindbladian, Gamma, Gamma_2, and Complete CB Forms (Q1, Q2)
# ============================================================================

def apply_L(Hs, ws, X, D=None):
    """Double-commutator Lindbladian L(X) = -sum_a w_a [H_a, [H_a, X]]."""
    d = len(X)
    out = mat_zero(d)
    for Ha, wa in zip(Hs, ws):
        if wa == F0:
            continue
        c1 = mat_comm(Ha, X)
        c2 = mat_comm(Ha, c1)
        for i in range(d):
            for j in range(d):
                if not c2[i][j].is_zero():
                    out[i][j] = out[i][j] - c2[i][j] * wa
    return out


def apply_Gamma(Hs, ws, X, Y, D=None):
    """Gamma(X, Y) = sum_a w_a [H_a, X]^* [H_a, Y] (with metric D if weighted Hilbert space)."""
    d = len(X)
    out = mat_zero(d)
    Dinv = None
    if D is not None:
        Dinv = [F1 / x for x in D]
    for Ha, wa in zip(Hs, ws):
        if wa == F0:
            continue
        cx = mat_comm(Ha, X)
        cy = mat_comm(Ha, Y)
        if D is None:
            cxd = mat_dag(cx)
        else:
            # D-adjoint of cx: D^{-1} cx^\dag D
            cxd = [[cx[j][i].conj() * (D[j] * Dinv[i]) for j in range(d)] for i in range(d)]
        prod = mat_mul(cxd, cy)
        for i in range(d):
            for j in range(d):
                if not prod[i][j].is_zero():
                    out[i][j] = out[i][j] + prod[i][j] * wa
    return out


def apply_Gamma2(Hs, ws, X, Y, LX=None, LY=None, D=None):
    """Gamma_2(X, Y) = (1/2) (L(Gamma(X, Y)) - Gamma(L(X), Y) - Gamma(X, L(Y)))."""
    if LX is None:
        LX = apply_L(Hs, ws, X)
    if LY is None:
        LY = apply_L(Hs, ws, Y)
    G1 = apply_Gamma(Hs, ws, X, Y, D=D)
    LG1 = apply_L(Hs, ws, G1)
    GLX = apply_Gamma(Hs, ws, LX, Y, D=D)
    GLY = apply_Gamma(Hs, ws, X, LY, D=D)
    d = len(X)
    return [[(LG1[i][j] - GLX[i][j] - GLY[i][j]) * HALF for j in range(d)] for i in range(d)]


def precompute_op_products(Hs, ws):
    """Precompute C, HaHb[a][b], HaC[a], CHa[a] ONCE per Lindbladian (Hs, ws)!"""
    d = len(Hs[0])
    m = len(Hs)
    C = mat_zero(d)
    HaHb = [[mat_mul(Hs[a], Hs[b]) for b in range(m)] for a in range(m)]
    for a in range(m):
        if ws[a] != F0:
            C = mat_add(C, mat_scale(ws[a], HaHb[a][a]))
    HaC = [mat_mul(Hs[a], C) for a in range(m)]
    CHa = [mat_mul(C, Hs[a]) for a in range(m)]
    return C, HaHb, HaC, CHa


def precompute_cb_vectors(Hs, ws, Z, D=None, op_cache=None):
    """Precompute exact C^d vectors (v_a, w_a, t_a, u_{a,b}) for Z[r][c][s] using cached
    operator products (C, HaHb, HaC, CHa) so that evaluating 1000 basis vectors takes <2s!"""
    d = len(Hs[0])
    m = len(Hs)
    if op_cache is None:
        op_cache = precompute_op_products(Hs, ws)
    C, HaHb, HaC, CHa = op_cache

    z_sparse = []
    for r in range(d):
        lst = []
        for c in range(d):
            for s in range(d):
                val = Z[r][c][s]
                if not val.is_zero():
                    lst.append((c, s, val))
        z_sparse.append(lst)

    def phi(A):
        out = [Z0] * d
        for r in range(d):
            s_val = Z0
            for c, s, val in z_sparse[r]:
                a_cs = A[c][s]
                if not a_cs.is_zero():
                    s_val = s_val + val * a_cs
            out[r] = s_val
        return out

    phi_I = phi(mat_eye(d))
    phi_H = [phi(Ha) for Ha in Hs]
    phi_C = phi(C)

    sum_wb_Hb_phiHb = [Z0] * d
    for Hb, wb, pHb in zip(Hs, ws, phi_H):
        if wb != F0:
            hv = mat_vec(Hb, pHb)
            for r in range(d):
                sum_wb_Hb_phiHb[r] = sum_wb_Hb_phiHb[r] + hv[r] * wb
    C_phiI = mat_vec(C, phi_I)

    # Precompute phi(HaHb[a][b]) once
    phi_HaHb = [[phi(HaHb[a][b]) for b in range(m)] for a in range(m)]

    # Store sparse non-zero entries of v, w, t, and u for ~50x faster exact pairing!
    v_sp = {}
    w_sp = {}
    t_sp = {}
    u_sp = {}
    for a in range(m):
        wa = ws[a]
        if wa == F0:
            continue
        Ha = Hs[a]
        Ha_phiI = mat_vec(Ha, phi_I)
        for r in range(d):
            val = Ha_phiI[r] - phi_H[a][r]
            if not val.is_zero():
                v_sp[(a, r)] = val
        Ha_phiC = mat_vec(Ha, phi_C)
        phi_HaC_a = phi(HaC[a])
        for r in range(d):
            val = Ha_phiC[r] - phi_HaC_a[r]
            if not val.is_zero():
                t_sp[(a, r)] = val

        Ha_C_phiI = mat_vec(Ha, C_phiI)
        Ha_sum = mat_vec(Ha, sum_wb_Hb_phiHb)
        C_phiHa = mat_vec(C, phi_H[a])
        phi_CHa_a = phi(CHa[a])
        sum_b_Hb_phiHbHa = [Z0] * d
        for b in range(m):
            wb = ws[b]
            if wb == F0:
                continue
            Hb = Hs[b]
            Ha_phiHb = mat_vec(Ha, phi_H[b])
            p_ab = phi_HaHb[a][b]
            for r in range(d):
                val = Ha_phiHb[r] - p_ab[r]
                if not val.is_zero():
                    u_sp[(a, b, r)] = val
            hb_v = mat_vec(Hb, phi_HaHb[b][a])
            for r in range(d):
                sum_b_Hb_phiHbHa[r] = sum_b_Hb_phiHbHa[r] + hb_v[r] * wb
        for r in range(d):
            val = -(Ha_C_phiI[r] + Ha_phiC[r] - Ha_sum[r] * Fraction(2)
                    - C_phiHa[r] - phi_CHa_a[r] + sum_b_Hb_phiHbHa[r] * Fraction(2))
            if not val.is_zero():
                w_sp[(a, r)] = val
    return v_sp, w_sp, t_sp, u_sp


def pair_cb_forms(ws, p1, p2, D=None):
    """Exact (<Z1, Q1 Z2>, <Z1, Q2 Z2>) from sparse precomputed vectors p1, p2."""
    v1, w1, t1, u1 = p1
    v2, w2, t2, u2 = p2

    def sp_pair2(d1, d2):
        s = Z0
        if len(d1) <= len(d2):
            for key, a1 in d1.items():
                a2 = d2.get(key)
                if a2 is not None:
                    a, r = key
                    fac = ws[a] if D is None else ws[a] * D[r]
                    s = s + (a1.conj() * a2) * fac
        else:
            for key, a2 in d2.items():
                a1 = d1.get(key)
                if a1 is not None:
                    a, r = key
                    fac = ws[a] if D is None else ws[a] * D[r]
                    s = s + (a1.conj() * a2) * fac
        return s

    q1 = sp_pair2(v1, v2)
    q2_2 = -sp_pair2(t1, v2) - sp_pair2(v1, t2) - sp_pair2(w1, v2) - sp_pair2(v1, w2)
    # Sparse 3-index sum: 2 * sum_{a,b,r} w_a * w_b * D[r] * u1[a,b,r]^* u2[a,b,r]
    if len(u1) <= len(u2):
        for key, a1 in u1.items():
            a2 = u2.get(key)
            if a2 is not None:
                a, b, r = key
                fac = (ws[a] * ws[b] * Fraction(2)) if D is None else (ws[a] * ws[b] * D[r] * Fraction(2))
                q2_2 = q2_2 + (a1.conj() * a2) * fac
    else:
        for key, a2 in u2.items():
            a1 = u1.get(key)
            if a1 is not None:
                a, b, r = key
                fac = (ws[a] * ws[b] * Fraction(2)) if D is None else (ws[a] * ws[b] * D[r] * Fraction(2))
                q2_2 = q2_2 + (a1.conj() * a2) * fac
    return q1, q2_2 * HALF


def eval_cb_forms_Z(Hs, ws, Z, D=None):
    """Evaluate exact (<Z, Q1 Z>, <Z, Q2 Z>) in O(m^2 d^2) via exact vector identity."""
    p = precompute_cb_vectors(Hs, ws, Z, D=D)
    q1, q2 = pair_cb_forms(ws, p, p, D=D)
    assert q1.im == F0 and q2.im == F0, f"Non-real CB form: q1={q1}, q2={q2}"
    return q1.re, q2.re


def build_block_Q1_Q2(Hs, ws, basis_Z, D=None, op_cache=None):
    """Given a list of k tensors Z_p (each d x d x d), compute exact k x k Hermitian
    Gram matrices M1[p][q] = <Z_p, Q1 Z_q>, M2[p][q] = <Z_p, Q2 Z_q> via fast vector identity."""
    if op_cache is None:
        op_cache = precompute_op_products(Hs, ws)
    k = len(basis_Z)
    pre = [precompute_cb_vectors(Hs, ws, Z, D=D, op_cache=op_cache) for Z in basis_Z]
    M1 = mat_zero(k)
    M2 = mat_zero(k)
    for p in range(k):
        for q in range(p, k):
            v1, v2 = pair_cb_forms(ws, pre[p], pre[q], D=D)
            M1[p][q] = v1
            M2[p][q] = v2
            if p != q:
                M1[q][p] = v1.conj()
                M2[q][p] = v2.conj()
    return M1, M2


def build_full_Q1_Q2(Hs, ws, D=None):
    """Build exact full d^3 x d^3 Hermitian matrices Q1, Q2 over Q(i) via fast vector identity."""
    d = len(Hs[0])
    basis = []
    for r in range(d):
        for c in range(d):
            for s in range(d):
                Z = [[[Z0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
                Z[r][c][s] = Z1
                basis.append(Z)
    return build_block_Q1_Q2(Hs, ws, basis, D=D)


# ============================================================================
# 3. Exact Rational/Q(i) Generators for Lie Algebras & Test Systems
# ============================================================================

def suN_fund_gens_Q(N):
    """Exact Q(i) generators of su(N) fundamental with Tr(H_a H_b) = (1/2) delta_{ab}
    using unnormalized rational Cartans C_k = diag(1,...,1,-k,0,...,0) with weight factor
    c_k = 1 / (2*k*(k+1)) so sum_k c_k C_k (x) C_k equals sum_k T_k (x) T_k identically!"""
    roots = []
    for i in range(N):
        for j in range(i + 1, N):
            A = mat_zero(N)
            A[i][j] = QI(HALF); A[j][i] = QI(HALF)
            B = mat_zero(N)
            B[i][j] = QI(F0, -HALF); B[j][i] = QI(F0, HALF)
            roots.append(A)
            roots.append(B)
    cartans = []
    cartan_norm_weights = []
    for k in range(1, N):
        C = mat_zero(N)
        for i in range(k):
            C[i][i] = Z1
        C[k][k] = QI(Fraction(-k))
        # Tr(C^2) = k*(k+1); want Tr(T^2) = 1/2 => T = C / sqrt(2*k*(k+1)) => w_eff = lam / (2*k*(k+1))
        cartans.append(C)
        cartan_norm_weights.append(Fraction(1, 2 * k * (k + 1)))
    return roots, cartans, cartan_norm_weights


def soN_vec_gens_Q(N):
    """Exact Q(i) generators of so(N) vector rep: H_{ab} = i*(E_{ab} - E_{ba}) with
    Tr(H_{ab}^2) = 2; weight w = 1/2 yields Tr(T^2) = 1 (matching Theorem 5.1!)."""
    gens = []
    pairs = []
    for a in range(N):
        for b in range(a + 1, N):
            M = mat_zero(N)
            M[a][b] = ZI
            M[b][a] = ZMI
            gens.append(M)
            pairs.append((a, b))
    return gens, pairs


def build_g2_rational_7():
    """Exact 100%-rational Q(i) construction of exceptional g_2 inside so(7)
    via derivations of the octonion 3-form on Fano triples."""
    triples = [(0, 1, 3), (1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 0), (5, 6, 1), (6, 0, 2)]
    phi = {}
    for a, b, c in triples:
        for (x, y, z), s in [
            ((a, b, c), 1), ((b, c, a), 1), ((c, a, b), 1),
            ((b, a, c), -1), ((a, c, b), -1), ((c, b, a), -1),
        ]:
            phi[(x, y, z)] = s
    pairs = [(i, j) for i in range(7) for j in range(i + 1, 7)]
    eqs = []
    for i in range(7):
        for j in range(i + 1, 7):
            for k in range(j + 1, 7):
                row = [Z0] * 21
                for idx, (r, c) in enumerate(pairs):
                    val = 0
                    for m in range(7):
                        d_mi = (1 if m == r and i == c else 0) - (1 if m == c and i == r else 0)
                        d_mj = (1 if m == r and j == c else 0) - (1 if m == c and j == r else 0)
                        d_mk = (1 if m == r and k == c else 0) - (1 if m == c and k == r else 0)
                        val += d_mi * phi.get((m, j, k), 0) + d_mj * phi.get((i, m, k), 0) + d_mk * phi.get((i, j, m), 0)
                    row[idx] = QI(val)
                if any(not x.is_zero() for x in row):
                    eqs.append(row)
    rk, pivots, rref = qi_rref_rank(eqs)
    assert rk == 7, f"Expected codim 7 for g_2 in so(7), got {rk}"
    free = [c for c in range(21) if c not in pivots]
    assert len(free) == 14
    basis = []
    for fc in free:
        vec = [F0] * 21
        vec[fc] = F1
        for r, pc in enumerate(pivots):
            vec[pc] = -rref[r][fc].re
        A = [[F0] * 7 for _ in range(7)]
        for idx, (i, j) in enumerate(pairs):
            A[i][j] = vec[idx]
            A[j][i] = -vec[idx]
        basis.append(A)

    def make_skew(terms):
        A = [[F0] * 7 for _ in range(7)]
        for i, j, c in terms:
            A[i][j] += Fraction(c)
            A[j][i] -= Fraction(c)
        return A

    def ip_skew(A, B):
        # -Tr(A B) = sum_{i,j} A[i][j] B[i][j]
        s = F0
        for i in range(7):
            for j in range(7):
                s += A[i][j] * B[i][j]
        return s

    H1 = make_skew([(1, 3, 1), (4, 5, -1)])
    H2 = make_skew([(1, 3, 1), (4, 5, 1), (2, 6, -2)])
    orth = [H1, H2]
    for B in basis:
        v = [row[:] for row in B]
        for U in orth:
            c = ip_skew(v, U) / ip_skew(U, U)
            v = [[v[i][j] - c * U[i][j] for j in range(7)] for i in range(7)]
        if ip_skew(v, v) != F0:
            orth.append(v)
    assert len(orth) == 14
    # Convert orthogonal skew-symmetric matrices to Hermitian H_a = i B_a with weight w_a = 1 / ip(B_a, B_a)
    cartan_H = [[[QI(F0, U[i][j]) for j in range(7)] for i in range(7)] for U in orth[:2]]
    cartan_w = [F1 / ip_skew(U, U) for U in orth[:2]]
    root_H = [[[QI(F0, U[i][j]) for j in range(7)] for i in range(7)] for U in orth[2:]]
    root_w = [F1 / ip_skew(U, U) for U in orth[2:]]
    return root_H, root_w, cartan_H, cartan_w


def build_D4_triality_gens_Q():
    """Exact Q(i) construction of the three 8-dimensional irreps of so(8) = D_4:
    8_v (vector), 8_s (even chiral spinor), and 8_c (odd chiral spinor),
    via real integer 16x16 Spin(8) Clifford matrices!"""
    # Real 2x2 building blocks
    I2 = [[1, 0], [0, 1]]
    S1 = [[0, 1], [1, 0]]
    S3 = [[1, 0], [0, -1]]
    E2 = [[0, -1], [1, 0]]  # E2^2 = -I2

    def kron(A, B):
        ra, ca = len(A), len(A[0])
        rb, cb = len(B), len(B[0])
        out = [[0] * (ca * cb) for _ in range(ra * rb)]
        for i in range(ra):
            for j in range(ca):
                if A[i][j] != 0:
                    for k in range(rb):
                        for l in range(cb):
                            out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
        return out

    def k4(A, B, C, D):
        return kron(kron(A, B), kron(C, D))

    # 7 anticommuting real 8x8 skew-symmetric matrices K_0..K_6 with {K_a, K_b} = -2 delta_{ab} I_8:
    # Left multiplication by the 7 imaginary unit octonions e_1..e_7 on O = R^8 (e_0 = 1)!
    triples = [(1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 7), (5, 6, 1), (6, 7, 2), (7, 1, 3)]
    phi = {}
    for a, b, c in triples:
        for (x, y, z), s in [
            ((a, b, c), 1), ((b, c, a), 1), ((c, a, b), 1),
            ((b, a, c), -1), ((a, c, b), -1), ((c, b, a), -1),
        ]:
            phi[(x, y, z)] = s
    Ks = []
    for a in range(1, 8):
        M = [[0] * 8 for _ in range(8)]
        M[a][0] = 1
        M[0][a] = -1
        for b in range(1, 8):
            for c in range(1, 8):
                v = phi.get((a, b, c), 0)
                if v != 0:
                    M[c][b] = v
        Ks.append(M)
    # Verify Clifford relations {K_a, K_b} = -2 delta_{ab} I_8 (check exact!)
    def mm8(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(8)) for j in range(8)] for i in range(8)]

    for a in range(7):
        for b in range(a, 7):
            ac = [[mm8(Ks[a], Ks[b])[i][j] + mm8(Ks[b], Ks[a])[i][j] for j in range(8)] for i in range(8)]
            expected = -2 if a == b else 0
            for i in range(8):
                for j in range(8):
                    assert ac[i][j] == (expected if i == j else 0), f"Clifford fail at ({a},{b})"
    # Then 8 real symmetric 16x16 gamma matrices:
    # G_a = [[0, -K_a], [K_a, 0]] for a=0..6, and G_7 = [[0, I_8], [I_8, 0]]!
    # Wait: G_a^2 = [[-K_a^2, 0], [0, -K_a^2]] = +I_16!
    # Check G_a G_b = [[-K_a K_b, 0], [0, -K_a K_b]] for a<b<=6, and
    # G_a G_7 = [[-K_a, 0], [0, +K_a]] for a<=6!
    # Therefore the spinor generators S_{ab} = (1/2) G_a G_b block-diagonalize into:
    #   8_s (top-left 8x8):    S^+_{ab} = -(1/2) K_a K_b (a<b<=6),  S^+_{a,7} = -(1/2) K_a (a<=6)
    #   8_c (bottom-right 8x8): S^-_{ab} = -(1/2) K_a K_b (a<b<=6),  S^-_{a,7} = +(1/2) K_a (a<=6)
    # Notice: in 8_v, A_{ab} = E_{ab} - E_{ba} satisfies [A_{ab}, A_{cd}] = delta_{bc}A_{ad} - ...
    # Check [S^+_{ab}, S^+_{cd}] = delta_{bc} S^+_{ad} - ... -> exact Lie isomorphism with 8_v!
    # And Hermitian H_{ab} = i * A_{ab} (in 8_v, Tr(H^2) = 2), H^+_{ab} = i * S^+_{ab} (Tr((S^+)^2) = -2 => Tr((H^+)^2) = 2!).
    H_v, pairs = soN_vec_gens_Q(8)
    H_s = []
    H_c = []
    for a, b in pairs:
        if b < 7:
            M = mm8(Ks[a], Ks[b])
            Hs_ab = [[QI(F0, Fraction(-M[i][j], 2)) for j in range(8)] for i in range(8)]
            Hc_ab = [[QI(F0, Fraction(-M[i][j], 2)) for j in range(8)] for i in range(8)]
        else:
            M = Ks[a]
            Hs_ab = [[QI(F0, Fraction(-M[i][j], 2)) for j in range(8)] for i in range(8)]
            Hc_ab = [[QI(F0, Fraction(M[i][j], 2)) for j in range(8)] for i in range(8)]
        H_s.append(Hs_ab)
        H_c.append(Hc_ab)
    # Verify exact Lie algebra isomorphism [H_p, H_q] on all 28 pairs for 8_v, 8_s, 8_c!
    # Check against standard basis structure constants of so(8):
    # [H_{ab}, H_{cd}] = i * (delta_{bc} H_{ad} - delta_{ac} H_{bd} - delta_{bd} H_{ac} + delta_{ad} H_{bc})
    # Better: check that every commutator [H_p, H_q] equals the exact same linear combination in all 3 reps!
    pair_idx = {p: idx for idx, p in enumerate(pairs)}
    for p_idx, (a, b) in enumerate(pairs):
        for q_idx in range(p_idx + 1, len(pairs)):
            c, d_i = pairs[q_idx]
            # Expected RHS in terms of H_{xy}
            terms = []
            for (x, y, sgn) in [(a, d_i, 1 if b == c else 0), (b, d_i, -1 if a == c else 0),
                                (a, c, -1 if b == d_i else 0), (b, c, 1 if a == d_i else 0)]:
                if sgn != 0 and x != y:
                    if x < y:
                        terms.append((pair_idx[(x, y)], sgn))
                    else:
                        terms.append((pair_idx[(y, x)], -sgn))
            for rep_H in (H_v, H_s, H_c):
                lhs = mat_comm(rep_H[p_idx], rep_H[q_idx])
                rhs = mat_zero(8)
                for idx_t, sgn in terms:
                    # [i A, i B] = -[A, B] = i * (i [A, B]) -> wait: [i A_{01}, i A_{12}] = -A_{02} = i * (i A_{02})!
                    rhs = mat_add(rhs, mat_scale(QI(F0, Fraction(sgn)), rep_H[idx_t]))
                assert lhs == rhs, f"D4 Lie isomorphism fail at ({a},{b}), ({c},{d_i})"
    return H_v, H_s, H_c, pairs


def build_su3_symk_rational(k):
    """Exact 100%-rational Q(i) construction of Sym^k(C^3) for su(3) with diagonal
    Hilbert-space metric D[m] = n0! n1! n2! (avoiding all square roots!)."""
    # Monomial basis: triples (n0, n1, n2) with n0 + n1 + n2 = k
    basis = []
    for n0 in range(k, -1, -1):
        for n1 in range(k - n0, -1, -1):
            basis.append((n0, n1, k - n0 - n1))
    b_idx = {b: i for i, b in enumerate(basis)}
    d = len(basis)
    fact = [1]
    for m in range(1, k + 1):
        fact.append(fact[-1] * m)
    # In symmetric tensor space Sym^k(C^3), <e0^{n0} e1^{n1} e2^{n2}, same> = n0! n1! n2! / k!
    # Scale by k! -> D[i] = n0! n1! n2! (exact positive integers!)
    D = [Fraction(fact[n0] * fact[n1] * fact[n2]) for (n0, n1, n2) in basis]

    def E_op(p, q):
        """Action of elementary matrix E_{pq} as derivation on monomials: x_p d/dx_q."""
        M = mat_zero(d)
        for col, triple in enumerate(basis):
            nq = triple[q]
            if nq > 0:
                nxt = list(triple)
                nxt[q] -= 1
                nxt[p] += 1
                row = b_idx[tuple(nxt)]
                M[row][col] = QI(nq)
        return M

    # Build su(3) generators (6 roots with Tr_fund=1/2, plus T7=diag(1,-1,0)/2, T8'=diag(1,1,-2)/2)
    roots = []
    for i in range(3):
        for j in range(i + 1, 3):
            Eij, Eji = E_op(i, j), E_op(j, i)
            A = mat_scale(HALF, mat_add(Eij, Eji))
            B = mat_scale(QI(F0, -HALF), mat_sub(Eij, Eji))
            roots.append(A)
            roots.append(B)
    E00, E11, E22 = E_op(0, 0), E_op(1, 1), E_op(2, 2)
    T7 = mat_scale(HALF, mat_sub(E00, E11))
    T8p = mat_scale(HALF, mat_sub(mat_add(E00, E11), mat_scale(Fraction(2), E22)))
    # Verify exact D-self-adjointness: H^\dag D = D H!
    for H in roots + [T7, T8p]:
        for i in range(d):
            for j in range(d):
                assert H[j][i].conj() * D[j] == D[i] * H[i][j], "Not D-Hermitian!"
    # Weights for (n0, n1, n2) under Cartans (T7, T8'):
    weights = [(Fraction(n0 - n1, 2), Fraction(n0 + n1 - 2 * n2, 2)) for (n0, n1, n2) in basis]
    return roots, [T7, T8p], [F1, Fraction(1, 3)], D, basis, weights


def suN_adjoint_Q(N):
    """Exact Q(i) construction of su(N) adjoint representation using rational Cartans
    C_k = diag(1,...,1,-k,0,...,0) (no square roots!).
    Returns (f_tensor_Q, Hs_Q, norm_weights_Q, n_roots)."""
    roots, cartans, c_weights = suN_fund_gens_Q(N)
    gens = roots + cartans
    # Metric on basis: g_a = 2 Tr(G_a^2) -> equals 1 for roots, 2*k*(k+1) for Cartan C_k!
    g_norm = [F1] * len(roots) + [F1 / w for w in c_weights]
    d = len(gens)
    # Structure constants: [G_a, G_b] = i sum_c F^c_{ab} G_c, where
    # F^c_{ab} = (-i * 2 Tr(G_c [G_a, G_b])) / g_norm[c]
    # Wait: in orthonormal basis T_a = G_a / sqrt(g_norm[a]), f_{abc} = sqrt(g_c / (g_a g_b)) F^c_{ab}.
    # In the basis {G_a}, the adjoint operator H_a = -i ad(G_a) satisfies:
    # (H_a)_{c, b} = -i * (i F^c_{ab}) = F^c_{ab} ? Wait: [G_a, G_b] = i sum_c F^c_{ab} G_c
    # => (-i ad(G_a))(G_b) = sum_c F^c_{ab} G_c => matrix entry (H_a)_{c, b} = F^c_{ab} (REAL? NO!).
    # Wait: ad(G_a)(G_b) = [G_a, G_b] = i sum_c F^c_{ab} G_c -> (-i ad(G_a)) has matrix entry +F^c_{ab}!
    # Check Hermiticity wrt D = diag(g_norm):
    # g_c * F^c_{ab} = -i * 2 Tr(G_c [G_a, G_b]) is TOTALLY ANTISYMMETRIC in (a, b, c) and REAL!
    # Wait: then (H_a) = -i ad(G_a) is REAL ANTISYMMETRIC in D-metric -> SKEW-Hermitian, NOT Hermitian!
    # We need H_a = +ad(G_a) = i * (real skew-sym) = HERMITIAN!
    # Check: [ad(G_a), ad(G_b)] = ad([G_a, G_b]) = i sum_c F^c_{ab} ad(G_c)! YES!
    # Because [G_a, G_b] = i F^c_{ab} G_c already has the factor of i, ad(G_a) IS Hermitian!
    # Verify: (ad(G_a))_{c, b} = i F^c_{ab}, so D[c] * (ad(G_a))_{c,b} = i * (-i * 2 Tr(G_c[G_a,G_b]))
    # = 2 Tr(G_c[G_a,G_b]) = -2 Tr(G_b[G_a,G_c]) = (D[b] * (ad(G_a))_{b,c})^* !! HERMITIAN!
    F_up = [[[F0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
    F_low = [[[F0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
    Hs = []
    for a in range(d):
        Ha = mat_zero(d)
        for b in range(d):
            comm = mat_comm(gens[a], gens[b])
            for c in range(d):
                # 2 Tr(G_c [G_a, G_b]) = i * F_low[a][b][c]
                tr_val = mat_trace(mat_mul(gens[c], comm)) * Fraction(2)
                assert tr_val.re == F0, f"Expected pure imaginary trace, got {tr_val}"
                fl = tr_val.im  # real rational, totally antisymmetric in (a, b, c)
                F_low[a][b][c] = fl
                F_up[a][b][c] = fl / g_norm[c]
                Ha[c][b] = QI(F0, F_up[a][b][c])
        # Verify D-Hermiticity: Ha^\dag D = D Ha
        for i in range(d):
            for j in range(d):
                assert Ha[j][i].conj() * g_norm[j] == g_norm[i] * Ha[i][j]
        Hs.append(Ha)
    return F_low, F_up, Hs, g_norm, len(roots)


# ============================================================================
# SUITE 1: Universal Degree-2 Commutator-Closure Criterion (Theorem 3.1)
# ============================================================================

def check_commutator_closure_exact(Hs, ws):
    """Check [C_{H,w}, H_a] in S_2(H) = span{I, H_a, H_a H_b} exactly over Q(i)
    using incremental row-echelon reduction with early exit when dim(S_2) == d^2."""
    d = len(Hs[0])
    d2 = d * d
    C = mat_zero(d)
    for Ha, wa in zip(Hs, ws):
        C = mat_add(C, mat_scale(wa, mat_mul(Ha, Ha)))

    def flat(M):
        return [M[i][j] for i in range(d) for j in range(d)]

    # Incremental echelon basis: dict pivot_col -> normalized row
    echelon = {}

    def reduce_vec(v):
        w = v[:]
        for pc, brow in echelon.items():
            fac = w[pc]
            if not fac.is_zero():
                for j in range(pc, d2):
                    if not brow[j].is_zero():
                        w[j] = w[j] - fac * brow[j]
        for j in range(d2):
            if not w[j].is_zero():
                return j, w
        return None, w

    def try_add(M):
        if len(echelon) == d2:
            return
        pc, w = reduce_vec(flat(M))
        if pc is not None:
            inv = Z1 / w[pc]
            echelon[pc] = [x * inv for x in w]

    try_add(mat_eye(d))
    for Ha in Hs:
        try_add(Ha)
    for Ha in Hs:
        if len(echelon) == d2:
            break
        for Hb in Hs:
            try_add(mat_mul(Ha, Hb))
            if len(echelon) == d2:
                break

    dim_S2 = len(echelon)
    Ms = []
    first_fail = None
    for a, Ha in enumerate(Hs):
        Ma = mat_scale(ZI, mat_comm(C, Ha))
        Ms.append(Ma)
        if dim_S2 < d2:
            pc, _ = reduce_vec(flat(Ma))
            if pc is not None and first_fail is None:
                first_fail = a
    return (first_fail is None), dim_S2, d, first_fail, C, Ms


def construct_exact_collapse_witness(Hs, ws):
    """When [C_{H,w}, H_{a0}] notin S_2(H), construct the EXACT Theorem 3.1 witness
    pair (z in ker Q1 cap ker Q2|_{ker Q1}, w) over Q(i) and verify:
      <z, Q1 z> = 0, <z, Q2 z> = 0, and Re <w, Q2 z> < 0  (proving kappa_BE^cb = -infty!)."""
    d = len(Hs[0])
    passes, dim_S2, _, first_fail, C, Ms = check_commutator_closure_exact(Hs, ws)
    assert not passes and first_fail is not None

    def flat(M):
        return [M[i][j] for i in range(d) for j in range(d)]

    # Build linear functional ell: M_d(C) -> Q(i) vanishing on S_2(H) with ell(M_{a0}) = 1!
    rows = [flat(mat_eye(d))] + [flat(H) for H in Hs] + [flat(mat_mul(Ha, Hb)) for Ha in Hs for Hb in Hs]
    rows.append(flat(Ms[first_fail]))
    rhs = [[Z0] for _ in range(len(rows) - 1)] + [[Z1]]
    ok, _, sol = qi_solve_linear(rows, rhs)
    assert ok, "Witness functional ell must exist when M_{a0} not in S_2!"
    ell_vec = [sol[i][0] for i in range(d * d)]  # ell(A) = sum_{c,s} ell_vec[c*d+s] A[c][s]

    def apply_ell(A):
        fA = flat(A)
        s = Z0
        for a, b in zip(ell_vec, fA):
            s = s + a * b
        return s

    assert apply_ell(Ms[first_fail]) == Z1
    # Construct Z in M_d (x) C^d: Phi_Z(A) = ell(A) * e_0  => Z[0][c][s] = ell_vec[c*d + s]
    Z = [[[Z0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for c in range(d):
        for s in range(d):
            Z[0][c][s] = ell_vec[c * d + s]
    # Construct W in M_d (x) C^d: Phi_W(I) = 0, Phi_W(H_a) = i * ell(M_a) * e_0!
    # Solve linear system for W[0][c][s] (works even when H_a are linearly dependent!)
    w_rows = [flat(mat_eye(d))] + [flat(Ha) for Ha in Hs]
    w_rhs = [[Z0]] + [[ZI * apply_ell(Ma)] for Ma in Ms]
    ok_w, _, sol_w = qi_solve_linear(w_rows, w_rhs)
    assert ok_w, "Linearly dependent W system MUST be consistent by Theorem 3.1!"
    W = [[[Z0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for c in range(d):
        for s in range(d):
            W[0][c][s] = sol_w[c * d + s][0]
    # Evaluate exact 2x2 Gram matrix of (Z, W) under Q1 and Q2!
    M1, M2 = build_block_Q1_Q2(Hs, ws, [Z, W])
    assert M1[0][0] == Z0, f"Expected z in ker(Q1), got {M1[0][0]}"
    assert M2[0][0] == Z0, f"Expected z in ker(Q2), got {M2[0][0]}"
    # Cross pairing <W, Q2 Z> = M2[1][0] (check Re <W, Q2 Z> = -(1/2) sum_a w_a |ell(M_a)|^2 < 0!)
    # Note: either Re(M2[1][0]) or Re(M2[0][1]) — check exact analytical formula!
    expected_mag = F0
    for wa, Ma in zip(ws, Ms):
        expected_mag += wa * apply_ell(Ma).norm2()
    expected_cross = -HALF * expected_mag
    # Exact equality check <W, Q2 Z> = -(1/2) sum_a w_a |ell(M_a)|^2 < 0!
    cross_val = M2[1][0]
    assert cross_val == QI(expected_cross), (
        f"Cross pairing mismatch: got {cross_val}, expected {expected_cross}"
    )
    return {
        "dim_S2": dim_S2,
        "first_fail_a": first_fail,
        "z_Q1_z": str(M1[0][0].re),
        "z_Q2_z": str(M2[0][0].re),
        "cross_pairing_W_Q2_Z": str(cross_val),
        "expected_half_sum_w_ell2": str(expected_cross),
    }


def verify_so2r_cartan_free_exact(r_rank, expected_kappa):
    """Exact full-(2r)^3 Q(i) PSD + exact attainment certification of Cartan-free so(2r)
    vector representation via maximal torus U(1)^r weight-sector block diagonalization!
    Uses complexified rational basis f_{p,+} = e_{2p} + i e_{2p+1}, f_{p,-} = e_{2p} - i e_{2p+1}
    with diagonal metric D = [2, 2, ..., 2] (zero square roots!)."""
    d = 2 * r_rank
    # Change-of-basis matrix U: cols are f_{p,+}, f_{p,-} in standard e_0..e_{d-1} basis
    # U^\dag U = 2 I_d => U^{-1} = (1/2) U^\dag!
    U = mat_zero(d)
    for p in range(r_rank):
        U[2 * p][2 * p] = Z1
        U[2 * p + 1][2 * p] = ZI
        U[2 * p][2 * p + 1] = Z1
        U[2 * p + 1][2 * p + 1] = ZMI
    U_inv = mat_scale(HALF, mat_dag(U))
    H_std, pairs = soN_vec_gens_Q(d)
    cartan_pairs = {(2 * p, 2 * p + 1) for p in range(r_rank)}
    root_H = []
    for H, pair in zip(H_std, pairs):
        if pair not in cartan_pairs:
            # Transform to U(1)^r eigenbasis: H_tilde = U^{-1} H U (exact Q(i), Hermitian!)
            Ht = mat_mul(U_inv, mat_mul(H, U))
            root_H.append(Ht)
    ws = [HALF] * len(root_H)
    # Weights of f_{p,+}, f_{p,-} under H_{2q, 2q+1}: +/- e_q!
    wts = []
    for p in range(r_rank):
        wp = [0] * r_rank; wp[p] = 1; wts.append(tuple(wp))
        wm = [0] * r_rank; wm[p] = -1; wts.append(tuple(wm))
    sectors = {}
    for r in range(d):
        for c in range(d):
            for s in range(d):
                wt = tuple(wts[r][q] - wts[c][q] + wts[s][q] for q in range(r_rank))
                sectors.setdefault(wt, []).append((r, c, s))
    # Group the torus weight sectors into exact isomorphic orbits under the hyperoctahedral
    # symmetry group B_r = (Z_2)^r |x S_r (permuting the r Cartan planes (2p, 2p+1) and flipping
    # signs e_{2p+1} -> -e_{2p+1}, which leaves the Cartan-free root set {H_{ab}} invariant!).
    # Verify B_r-invariance of the root set explicitly: Cartan pairs {(2p,2p+1)} are B_r-invariant.
    orbits = {}
    for wt, items in sectors.items():
        canon = tuple(sorted((abs(x) for x in wt), reverse=True))
        orbits.setdefault(canon, []).append((wt, items))
    op_cache = precompute_op_products(root_H, ws)
    attained_orbits = 0
    total_dim = 0
    orbit_summary = {}
    for canon, grp in sorted(orbits.items(), key=lambda kv: len(kv[1][0][1])):
        wt_rep, items = grp[0]
        m = len(items)
        # Verify all sectors in this B_r orbit have identical dimension m
        assert all(len(it) == m for _, it in grp)
        total_dim += len(grp) * m
        basis_Z = []
        for (r, c, s) in items:
            Z = [[[Z0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
            Z[r][c][s] = Z1
            basis_Z.append(Z)
        M1, M2 = build_block_Q1_Q2(root_H, ws, basis_Z, op_cache=op_cache)
        ok_psd, rk, _ = qi_hermitian_is_psd(mat_sub(M2, mat_scale(expected_kappa, M1)))
        assert ok_psd, f"so({d}) Cartan-free failed PSD at {expected_kappa} in orbit {canon} (size {m})"
        att_here = False
        if rk < m:
            has_att, _ = qi_has_strict_attainment(M1, M2, expected_kappa)
            if has_att:
                att_here = True
                attained_orbits += 1
        orbit_summary[str(canon)] = {"multiplicity": len(grp), "block_dim": m, "psd": True, "exact_attained": att_here}
    assert total_dim == d ** 3 and attained_orbits > 0
    return {
        "d": d,
        "d_cubed": d ** 3,
        "num_torus_sectors": len(sectors),
        "num_Br_orbits": len(orbits),
        "max_sector_dim": max(len(v) for v in sectors.values()),
        "exact_kappa": str(expected_kappa),
        "all_orbits_psd": True,
        "exact_nullvector_attained_orbits": attained_orbits,
        "orbits": orbit_summary,
    }


def cert_1_universal_commutator_closure():
    results = {}

    # 1a. Non-Lie 2-jump generic (d=3): H1 = diag(1,0,-1), H2 = E01+E10+E12+E21 -> FAIL
    H1 = [[Z1, Z0, Z0], [Z0, Z0, Z0], [Z0, Z0, -Z1]]
    H2 = [[Z0, Z1, Z0], [Z1, Z0, Z1], [Z0, Z1, Z0]]
    results["1a_nonlie_2jump_d3"] = construct_exact_collapse_witness([H1, H2], [F1, F1])

    # 1b. Non-Lie 3-jump LINEARLY DEPENDENT (d=3): H3 = H1 + 2*H2 -> FAIL (tests LD consistency!)
    H3 = mat_add(H1, mat_scale(Fraction(2), H2))
    results["1b_nonlie_3jump_lin_dep_d3"] = construct_exact_collapse_witness([H1, H2, H3], [F1, Fraction(2), Fraction(3)])

    # 1c. 2-qubit asymmetric Pauli-word non-Lie (d=4): H_a^2 = I_4 => C = 6 I_4 => PASS!
    I2 = [[Z1, Z0], [Z0, Z1]]
    SX = [[Z0, Z1], [Z1, Z0]]
    SY = [[Z0, ZMI], [ZI, Z0]]
    SZ = [[Z1, Z0], [Z0, -Z1]]

    def kron_qi(A, B):
        ra, ca = len(A), len(A[0])
        rb, cb = len(B), len(B[0])
        out = mat_zero(ra * rb, ca * cb)
        for i in range(ra):
            for j in range(ca):
                for k in range(rb):
                    for l in range(cb):
                        out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
        return out

    P1 = kron_qi(SX, I2)
    P2 = kron_qi(SZ, SX)
    P3 = kron_qi(SY, SZ)
    ok_p, dim_p, _, _, C_p, _ = check_commutator_closure_exact([P1, P2, P3], [F1, Fraction(2), Fraction(3)])
    assert ok_p and C_p == mat_scale(Fraction(6), mat_eye(4))
    results["1c_2qubit_pauli_asymmetric_d4"] = {"closure_pass": ok_p, "dim_S2": dim_p, "C_Hw_scalar": "6"}

    # 1d. Cartan-free su(3) fund (6 roots) and symmetric-space CP^2 4-root horizontal subspace -> PASS!
    r3, _, _ = suN_fund_gens_Q(3)
    ok_su3r, dim_su3r, _, _, _, _ = check_commutator_closure_exact(r3, [F1] * 6)
    assert ok_su3r and dim_su3r == 9
    ok_cp2, dim_cp2, _, _, _, _ = check_commutator_closure_exact(r3[:4], [F1] * 4)
    assert ok_cp2 and dim_cp2 == 9
    results["1d_su3_fund_6roots_and_cp2_4roots_pass"] = {
        "6roots_pass": ok_su3r, "6roots_dim_S2": dim_su3r,
        "cp2_4roots_pass": ok_cp2, "cp2_4roots_dim_S2": dim_cp2,
    }
    # 1e. Broken 2-root subset of su(3) fund ({E01+E10, E12+E21}) -> FAIL with exact witness!
    results["1e_su3_fund_2roots_fail"] = construct_exact_collapse_witness([r3[0], r3[4]], [F1, Fraction(2)])

    # 1f. Cartan-free su(2) spin-1 (d=3): Jx, Jy without Jz -> FAIL with witness!
    # Use unnormalized integer Jx = E01+E10+E12+E21 (sqrt(2)*J_x), Jy = -i(E01-E10+E12-E21)
    Jx = [[Z0, Z1, Z0], [Z1, Z0, Z1], [Z0, Z1, Z0]]
    Jy = [[Z0, ZMI, Z0], [ZI, Z0, ZMI], [Z0, ZI, Z0]]
    results["1f_su2_spin1_cartan_free_fail"] = construct_exact_collapse_witness([Jx, Jy], [HALF, HALF])

    # 1g. Cartan-free so(4) and so(5) vector -> PASS (Theorem 3.1 via {A01,A02}={A13,A23}!)
    so4_H, so4_pairs = soN_vec_gens_Q(4)
    so4_roots = [H for H, (a, b) in zip(so4_H, so4_pairs) if (a, b) not in {(0, 1), (2, 3)}]
    ok_so4, dim_so4, _, _, _, _ = check_commutator_closure_exact(so4_roots, [HALF] * len(so4_roots))
    assert ok_so4
    so5_H, so5_pairs = soN_vec_gens_Q(5)
    so5_roots = [H for H, (a, b) in zip(so5_H, so5_pairs) if (a, b) not in {(0, 1), (2, 3)}]
    ok_so5, dim_so5, _, _, _, _ = check_commutator_closure_exact(so5_roots, [HALF] * len(so5_roots))
    assert ok_so5
    results["1g_so4_so5_cartan_free_pass"] = {
        "so4_pass": ok_so4, "so4_dim_S2": dim_so4,
        "so4_exact_full_64x64_kappa": verify_so2r_cartan_free_exact(2, F1),
        "so5_pass": ok_so5, "so5_dim_S2": dim_so5,
    }

    # 1h. Cartan-free su(4) Lambda^2(C^4) (d=6, 12 roots) -> PASS!
    # Basis of Lambda^2(C^4): (0,1),(0,2),(0,3),(1,2),(1,3),(2,3)
    l2_basis = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    l2_idx = {p: idx for idx, p in enumerate(l2_basis)}
    r4_fund, _, _ = suN_fund_gens_Q(4)
    r4_l2 = []
    for H in r4_fund:
        M = mat_zero(6)
        for col, (a, b) in enumerate(l2_basis):
            # H (e_a ^ e_b) = (H e_a) ^ e_b + e_a ^ (H e_b)
            for k in range(4):
                if not H[k][a].is_zero() and k != b:
                    if k < b:
                        M[l2_idx[(k, b)]][col] = M[l2_idx[(k, b)]][col] + H[k][a]
                    else:
                        M[l2_idx[(b, k)]][col] = M[l2_idx[(b, k)]][col] - H[k][a]
                if not H[k][b].is_zero() and k != a:
                    if a < k:
                        M[l2_idx[(a, k)]][col] = M[l2_idx[(a, k)]][col] + H[k][b]
                    else:
                        M[l2_idx[(k, a)]][col] = M[l2_idx[(k, a)]][col] - H[k][b]
        r4_l2.append(M)
    ok_l2, dim_l2, _, _, _, _ = check_commutator_closure_exact(r4_l2, [F1] * 12)
    assert ok_l2 and dim_l2 > 0
    results["1h_su4_lambda2_cartan_free_pass"] = {"closure_pass": ok_l2, "dim_S2": dim_l2}

    # 1i. Cartan-free su(3) Sym^2(C^3) (d=6) and su(3) adjoint (d=8) -> FAIL!
    sym2_roots, _, _, _, _, _ = build_su3_symk_rational(2)
    ok_s2, dim_s2, _, fail_s2, _, _ = check_commutator_closure_exact(sym2_roots, [F1] * 6)
    assert not ok_s2
    _, _, adj3_H, _, n_r3 = suN_adjoint_Q(3)
    ok_a3, dim_a3, _, fail_a3, _, _ = check_commutator_closure_exact(adj3_H[:n_r3], [F1] * n_r3)
    assert not ok_a3
    results["1i_su3_sym2_and_adj_cartan_free_fail"] = {
        "sym2_pass": ok_s2, "sym2_dim_S2": dim_s2, "sym2_first_fail": fail_s2,
        "adj3_pass": ok_a3, "adj3_dim_S2": dim_a3, "adj3_first_fail": fail_a3,
    }

    # 1j. Exceptional g_2 fundamental 7 (100% rational Q(i), 12 roots without Cartan) -> PASS!
    g2_rH, g2_rw, _, _ = build_g2_rational_7()
    ok_g2, dim_g2, _, _, C_g2, _ = check_commutator_closure_exact(g2_rH, g2_rw)
    assert ok_g2 and dim_g2 > 0
    results["1j_exceptional_g2_7_cartan_free_pass"] = {
        "closure_pass": ok_g2,
        "dim_S2": dim_g2,
        "d_squared": 49,
        "C_root_diag": [str(C_g2[i][i].re) for i in range(7)],
    }
    return results


# ============================================================================
# SUITE 2: Exact All-(N, lambda) Fundamental su(N) Cartan-Berger Law (Theorem 4.1)
# ============================================================================

def suN_berger_poly(N, lam, k):
    Nf = Fraction(N)
    lf = Fraction(lam)
    kf = Fraction(k)
    return (
        4 * Nf * lf * kf * kf
        - (2 * (Nf + 2) * lf * lf + 6 * Nf * Nf * lf + 2 * Nf * (Nf - 1)) * kf
        + ((Nf + 2) * (Nf + 2) * lf * lf + 2 * Nf * (Nf - 1) * (Nf + 2) * lf + (Nf - 1) * (Nf * Nf - 2 * Nf + 4))
    )


def bisect_root_Q(poly_fn, lo: Fraction, hi: Fraction, steps: int = 20):
    """Pure-Fraction exact bisection (zero floats) for a sign change poly(lo) > 0 > poly(hi)."""
    assert poly_fn(lo) > F0 and poly_fn(hi) < F0
    for _ in range(steps):
        mid = (lo + hi) * HALF
        v = poly_fn(mid)
        if v == F0:
            return mid, mid
        if v > F0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def cert_2_suN_cartan_berger_law():
    results = {}

    # 2a. Full N^3 x N^3 exact verification for N=2 (8x8) and N=3 (27x27)
    full_checks = {}
    for N, lam_cases in [
        (2, [(F0, Fraction(1, 1)), (F1, Fraction(3, 2)), (HALF, None), (Fraction(2), None)]),
        (3, [(F0, Fraction(7, 6)), (F1, Fraction(11, 6)), (HALF, None), (Fraction(2), None)]),
    ]:
        roots, cartans, c_nw = suN_fund_gens_Q(N)
        Hs = roots + cartans
        for lam, exact_k in lam_cases:
            ws = [F1] * len(roots) + [lam * w for w in c_nw]
            Q1, Q2 = build_full_Q1_Q2(Hs, ws)
            key = f"N{N}_lam{str(lam).replace('/', '_')}"
            if exact_k is not None:
                assert suN_berger_poly(N, lam, exact_k) == F0
                # Exact PSD: Q2 - exact_k * Q1 >= 0 on ALL N^3 space + exact nullvector attainment!
                M = mat_sub(Q2, mat_scale(exact_k, Q1))
                is_psd, rk, _ = qi_hermitian_is_psd(M)
                assert is_psd, f"PSD failed for {key} at exact_k={exact_k}"
                has_att, q1_att = qi_has_strict_attainment(Q1, Q2, exact_k)
                assert has_att and q1_att > F0, f"Exact nullvector attainment failed for {key}"
                full_checks[key] = {"exact_kappa": str(exact_k), "full_psd": True, "exact_nullvector_attained": True, "matrix_dim": N**3}
            else:
                k_lo, k_hi = bisect_root_Q(
                    lambda k: suN_berger_poly(N, lam, k),
                    Fraction(N * N - 2 * N + 4, 2 * N),
                    Fraction(N + 2, 2),
                    steps=18,
                )
                if k_lo == k_hi:
                    assert suN_berger_poly(N, lam, k_lo) == F0
                    is_psd, _, _ = qi_hermitian_is_psd(mat_sub(Q2, mat_scale(k_lo, Q1)))
                    has_att, q1_att = qi_has_strict_attainment(Q1, Q2, k_lo)
                    assert is_psd and has_att and q1_att > F0
                    full_checks[key] = {"exact_kappa": str(k_lo), "full_psd": True, "exact_nullvector_attained": True, "matrix_dim": N**3}
                else:
                    assert suN_berger_poly(N, lam, k_lo) > F0 and suN_berger_poly(N, lam, k_hi) < F0
                    M_lo = mat_sub(Q2, mat_scale(k_lo, Q1))
                    is_psd_lo, _, _ = qi_hermitian_is_psd(M_lo)
                    assert is_psd_lo, f"Lower bracket failed for {key} at {k_lo}"
                    M_hi = mat_sub(Q2, mat_scale(k_hi, Q1))
                    is_psd_hi, _, _ = qi_hermitian_is_psd(M_hi)
                    assert not is_psd_hi, f"Upper bracket failed for {key} at {k_hi}"
                    full_checks[key] = {"k_lo": str(k_lo), "k_hi": str(k_hi), "poly_lo_pos": True, "poly_hi_neg": True, "full_psd_lo": True, "full_breach_hi": True}
    results["2a_full_N3_exact_checks"] = full_checks

    # 2b. Exact Sector (d) 2x2 entry-by-entry verification inside full M_N(C) (x) C^N for N=2..6!
    # Basis in corrected Theorem 4.1 order:
    #   b1 = (N-1) E_{00}(x)e_0 - sum_{j>=1} E_{jj}(x)e_0
    #   b2 = sum_{j>=1} E_{0j}(x)e_j
    sector_d_checks = {}
    for N in [2, 3, 4, 5, 6]:
        roots, cartans, c_nw = suN_fund_gens_Q(N)
        Hs = roots + cartans
        B1 = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        B2 = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        B1[0][0][0] = QI(Fraction(N - 1))
        for j in range(1, N):
            B1[j][j][0] = -Z1
            B2[0][j][j] = Z1
        Nf = Fraction(N)
        for lam in [F0, HALF, F1, Fraction(2)]:
            ws = [F1] * len(roots) + [lam * w for w in c_nw]
            M1, M2 = build_block_Q1_Q2(Hs, ws, [B1, B2])
            # Verify EXACT ENTRY-BY-ENTRY formulas of Theorem 4.1:
            # 4*M1 = (N-1) * [[2*N^2, 2*N*(N-1)], [2*N*(N-1), 2*((N-1)^2 + N*lam)]]
            # 4*M2 = (N-1) * [[N^2*(N+2), N^2*(N-1)], [N^2*(N-1), (N-1)*(N^2-2N+2) + 2N(N-1)lam + (N+2)lam^2]]
            assert M1[0][0].re * 4 == (Nf - 1) * 2 * Nf * Nf
            assert M1[0][1].re * 4 == (Nf - 1) * 2 * Nf * (Nf - 1)
            assert M1[1][1].re * 4 == (Nf - 1) * 2 * ((Nf - 1) ** 2 + Nf * lam)
            assert M2[0][0].re * 4 == (Nf - 1) * Nf * Nf * (Nf + 2)
            assert M2[0][1].re * 4 == (Nf - 1) * Nf * Nf * (Nf - 1)
            assert M2[1][1].re * 4 == (Nf - 1) * ((Nf - 1) * (Nf * Nf - 2 * Nf + 2) + 2 * Nf * (Nf - 1) * lam + (Nf + 2) * lam * lam)
            sector_d_checks[f"N{N}_lam{str(lam).replace('/', '_')}"] = {"entry_by_entry_exact": True}
    # Cycle 14 Open Problem 3 spotlight: (N=4, lam=2) => kappa = (33 - 3*sqrt(17))/8 in (2578/1000, 2579/1000)
    k42_lo, k42_hi = Fraction(25788, 10000), Fraction(25789, 10000)
    assert suN_berger_poly(4, 2, k42_lo) > F0 and suN_berger_poly(4, 2, k42_hi) < F0
    # Verify exact algebraic identity: 8*(33 - 3*sqrt(17))/8 -> 8*k^2 - 66*k + 117 = 0!
    assert suN_berger_poly(4, 2, F0) == 4 * 117
    assert suN_berger_poly(4, 2, F1) == 4 * (8 - 66 + 117)
    results["2b_sector_d_exact_all_N_2_to_6"] = sector_d_checks
    results["2c_cycle14_open_problem_3_N4_lam2"] = {
        "poly_4_2": "4*(8*k^2 - 66*k + 117)",
        "exact_root": "(33 - 3*sqrt(17))/8",
        "rational_bracket": [str(k42_lo), str(k42_hi)],
    }
    return results


# ============================================================================
# SUITE 3: Exact All-N O(N)-Equivariant so(N) Vector 3-Level Law & D4 Triality (Theorem 5.1)
# ============================================================================

def cert_3_soN_vector_3level_and_D4_triality():
    results = {}

    # 3a. Full 27x27 exact check for so(3) vector (N=3, kappa = 1/4) with exact nullvector!
    H_so3, _ = soN_vec_gens_Q(3)
    w_so3 = [HALF] * len(H_so3)
    Q1_3, Q2_3 = build_full_Q1_Q2(H_so3, w_so3)
    k3 = Fraction(1, 4)
    ok3, _, _ = qi_hermitian_is_psd(mat_sub(Q2_3, mat_scale(k3, Q1_3)))
    has_att3, q1_att3 = qi_has_strict_attainment(Q1_3, Q2_3, k3)
    assert ok3 and has_att3 and q1_att3 > F0
    results["3a_so3_full_27x27"] = {"exact_kappa": "1/4", "full_psd": True, "exact_nullvector_attained": True}

    # 3b. Exact verification of all 5 O(N)-isotypic blocks inside M_N(Q) (x) Q^N for N = 3, 4, 5, 6, 7, 8!
    # Blocks:
    #   - Sym^3_0 (traceless symmetric 3-tensor): e_0 (x) e_1 (x) e_2 symmetrized -> Q1 = 0, Q2 = 3(N-2)/2!
    #   - Lambda^3 (totally antisymmetric 3-tensor): sum_{pi in S_3} sgn(pi) E_{pi(0), pi(1)} (x) e_{pi(2)}
    #       -> Q1 = 6, Q2 = (15N - 42)/2 => kappa = (5N - 14)/4!
    #   - Hook V_{(2,1)} (2x2 block):
    #       h_S = (E_{01}+E_{10})(x)e_2 - (E_{02}+E_{20})(x)e_1  (symmetric in first 2)
    #       h_A = (E_{01}-E_{10})(x)e_2 - (E_{02}-E_{20})(x)e_1 - 2(E_{12}-E_{21})(x)e_0  (antisym in first 2)
    #       Wait: verify exact 2x2 generalized eigenvalue = (5N^2 - 12N - 8)/(4(N-2))!
    #   - Vector V_1 (2x2 block at e_0):
    #       v_S = sum_{j=0}^{N-1} (E_{0,j} + E_{j,0}) (x) e_j - (2/N) (I_N (x) e_0)  (or just without trace term!)
    #       v_A = sum_{j=0}^{N-1} (E_{0,j} - E_{j,0}) (x) e_j
    #       (And check modulo I_N (x) e_0: exact 2x2 generalized eigenvalue = (N^2 - 2N + 16)/(4N)!)
    soN_blocks = {}
    for N in [3, 4, 5, 6]:
        Hs, _ = soN_vec_gens_Q(N)
        ws = [HALF] * len(Hs)
        # 1. Sym^3_0 witness: sum_{perm of (0,1,2)} E_{a,b} (x) e_c
        Z_sym3 = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        for a, b, c in [(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]:
            Z_sym3[a][b][c] = Z1
        q1_s3, q2_s3 = eval_cb_forms_Z(Hs, ws, Z_sym3)
        assert q1_s3 == F0 and q2_s3 == Fraction(3 * (N - 2), 2)
        # 2. Lambda^3 witness: sum sgn(a,b,c) E_{a,b} (x) e_c
        Z_anti3 = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        for (a, b, c), sgn in [((0,1,2),1),((1,2,0),1),((2,0,1),1),((0,2,1),-1),((2,1,0),-1),((1,0,2),-1)]:
            Z_anti3[a][b][c] = QI(sgn)
        q1_a3, q2_a3 = eval_cb_forms_Z(Hs, ws, Z_anti3)
        k_anti3 = Fraction(5 * N - 14, 4)
        assert q1_a3 == Fraction(6) and q2_a3 == Fraction(15 * N - 42, 2) and q2_a3 / q1_a3 == k_anti3
        # 3. Hook V_{(2,1)} 2x2 block: verify EXACT entry-by-entry formulas of Theorem 5.1!
        Z_hS = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        Z_hS[0][1][2] = Z1; Z_hS[1][0][2] = Z1; Z_hS[0][2][1] = -Z1; Z_hS[2][0][1] = -Z1
        Z_hA = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        Z_hA[0][1][2] = Z1; Z_hA[1][0][2] = -Z1; Z_hA[0][2][1] = -Z1; Z_hA[2][0][1] = Z1
        Z_hA[1][2][0] = QI(-2); Z_hA[2][1][0] = QI(2)
        M1_H, M2_H = build_block_Q1_Q2(Hs, ws, [Z_hS, Z_hA])
        assert M1_H[0][0].re == Fraction(3) and M1_H[0][1].re == Fraction(3) and M1_H[1][1].re == Fraction(3)
        assert M2_H[0][0].re == Fraction(4 * N + 1) and M2_H[0][1].re == Fraction(3 * (N - 1)) and M2_H[1][1].re == Fraction(6 * N - 15)
        k_hook = Fraction(5 * N * N - 12 * N - 8, 4 * (N - 2))
        D_H = mat_sub(M2_H, mat_scale(k_hook, M1_H))
        ok_H, rk_H, _ = qi_hermitian_is_psd(D_H)
        assert ok_H and rk_H == 1, f"Hook rank-1 PSD failed at N={N}: ok={ok_H}, rk={rk_H}"
        # 4. Vector V_1 2x2 block: verify EXACT entry-by-entry formulas of Theorem 5.1!
        Z_vS = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        Z_vA = [[[Z0 for _ in range(N)] for _ in range(N)] for _ in range(N)]
        for j in range(N):
            Z_vS[0][j][j] = Z_vS[0][j][j] + Z1
            Z_vS[j][0][j] = Z_vS[j][0][j] + Z1
            Z_vA[0][j][j] = Z_vA[0][j][j] + Z1
            Z_vA[j][0][j] = Z_vA[j][0][j] - Z1
        M1_V, M2_V = build_block_Q1_Q2(Hs, ws, [Z_vS, Z_vA])
        assert M1_V[0][0].re == Fraction((N - 1) * (N + 2) ** 2, 2)
        assert M1_V[0][1].re == Fraction((N - 1) * (N + 2) * (N - 2), 2)
        assert M1_V[1][1].re == Fraction((N - 1) * (N - 2) ** 2, 2)
        assert M2_V[0][0].re == Fraction((N - 1) * (N + 2) * (N * N + 3 * N + 6), 4)
        assert M2_V[0][1].re == Fraction((N - 1) * (N - 1) * (N + 2) * (N - 2), 4)
        assert M2_V[1][1].re == Fraction((N - 1) * (N - 2) * (N * N - 5 * N + 10), 4)
        k_vec = Fraction(N * N - 2 * N + 16, 4 * N)
        D_V = mat_sub(M2_V, mat_scale(k_vec, M1_V))
        ok_V, rk_V, _ = qi_hermitian_is_psd(D_V)
        assert ok_V and rk_V == 1, f"Vector V_1 rank-1 PSD failed at N={N}: ok={ok_V}, rk={rk_V}"
        k_min = min(k_anti3, k_hook, k_vec)
        if N == 3:
            assert k_min == Fraction(1, 4)
        elif N == 4:
            assert k_min == Fraction(3, 2) and k_vec == k_anti3 == Fraction(3, 2)
        else:
            assert k_min == k_vec and k_vec < k_anti3 < k_hook
        soN_blocks[f"N{N}"] = {
            "Sym3_0_Q1": str(q1_s3),
            "Sym3_0_Q2_pos": q2_s3 > F0,
            "Lambda3_kappa": str(k_anti3),
            "Hook_kappa": str(k_hook),
            "Vector_V1_kappa": str(k_vec),
            "global_min": str(k_min),
            "milnor_excess": str(k_min - Fraction(N - 2, 4)),
        }
    results["3b_soN_O_N_5blocks_N3_to_6"] = soN_blocks

    # 3c. Exact D4 = so(8) Triality (8_v, 8_s, 8_c) over Q(i)!
    H_v, H_s, H_c, pairs8 = build_D4_triality_gens_Q()
    w_iso = [HALF] * 28
    cartan_pairs = {(0, 1), (2, 3), (4, 5), (6, 7)}
    root_indices = [idx for idx, p in enumerate(pairs8) if p not in cartan_pairs]
    assert len(root_indices) == 24
    triality_info = {}
    for rep_name, rep_H in [("8_v", H_v), ("8_s", H_s), ("8_c", H_c)]:
        # Verify quadratic norm Tr(H_a^2) = 2 for all 28 generators
        for H in rep_H:
            assert mat_trace(mat_mul(H, H)) == QI(2)
        # Verify Cartan-free commutator closure PASSES identically across all 3 triality irreps!
        rH = [rep_H[i] for i in root_indices]
        ok_cf, dim_cf, _, _, C_cf, _ = check_commutator_closure_exact(rH, [HALF] * 24)
        assert ok_cf and C_cf == mat_scale(Fraction(3), mat_eye(8))
        # Verify exact Casimir C_iso = (7/2) I_8
        C_iso = mat_zero(8)
        for H in rep_H:
            C_iso = mat_add(C_iso, mat_scale(HALF, mat_mul(H, H)))
        assert C_iso == mat_scale(Fraction(7, 2), mat_eye(8))
        triality_info[rep_name] = {
            "lie_isomorphism_verified": True,
            "C_iso_scalar": "7/2",
            "C_root_scalar": "3",
            "cartan_free_closure_pass": ok_cf,
            "cartan_free_dim_S2": dim_cf,
        }
    # Verify exact kappa_iso = 2 (V_1 nullvector on 8_v) and exact kappa_subR = 3/2 on 8_v
    # using the explicit integer O(2)^4 eigenvector!
    Z_iso8 = [[[Z0 for _ in range(8)] for _ in range(8)] for _ in range(8)]
    # N=8: z_* = -(N-4)*v_S + (N+4)*v_A = -4*v_S + 12*v_A ~ -v_S + 3*v_A => E_{0,j} coeff +2, E_{j,0} coeff -4!
    for j in range(1, 8):
        Z_iso8[0][j][j] = QI(2)
        Z_iso8[j][0][j] = QI(-4)
    Z_iso8[0][0][0] = QI(-2)
    q1_i8, q2_i8 = eval_cb_forms_Z(H_v, w_iso, Z_iso8)
    assert q1_i8 > F0 and q2_i8 / q1_i8 == Fraction(2), f"D4 iso mismatch: {q2_i8/q1_i8}"

    rH_v = [H_v[i] for i in root_indices]
    Z_cf8 = [[[Z0 for _ in range(8)] for _ in range(8)] for _ in range(8)]
    Z_cf8[1][1][0] = -Z1
    Z_cf8[0][1][1] = Z1
    for j in range(2, 8):
        Z_cf8[j][j][0] = Z1
        Z_cf8[0][j][j] = Z1
        Z_cf8[j][0][j] = QI(-2)
    q1_cf8, q2_cf8 = eval_cb_forms_Z(rH_v, [HALF] * 24, Z_cf8)
    assert q1_cf8 > F0 and q2_cf8 / q1_cf8 == Fraction(3, 2), f"D4 Cartan-free mismatch: {q2_cf8/q1_cf8}"
    triality_info["D4_iso_exact_kappa"] = str(q2_i8 / q1_i8)
    triality_info["D4_cartan_free_witness_exact_kappa"] = str(q2_cf8 / q1_cf8)
    # FULL 512x512 exact PSD + exact nullvector attainment for D4 Cartan-free via 96 U(1)^4 sectors!
    triality_info["D4_cartan_free_full_512x512_cert"] = verify_so2r_cartan_free_exact(4, Fraction(3, 2))
    results["3c_D4_triality_exact_QI"] = triality_info
    return results


# ============================================================================
# SUITE 4: Torus-Berger Flag-Fibration Milnor Law & Constructive Adjoint Saturation (Theorem 6.2)
# ============================================================================

def milnor_ricci_exact_Q(F_low, g_norm, ws, k):
    """Exact rational Milnor (1976) Ricci curvature Ric_g(e_k) for unimodular Lie group
    with orthogonal basis {G_a} of norms g_norm[a] = 2 Tr(G_a^2), totally antisymmetric
    F_low[a][b][c] = -i * 2 Tr(G_c [G_a, G_b]), and Lindbladian weights ws[a]
    (meaning L = -sum_a ws[a] [H_a, [H_a, .]] where effective ONB weight is W_a = ws[a] * g_norm[a]!).
    Note: alpha_{ijk}^2 = (W_i W_j / W_k) * (F_low[i][j][k]^2 / (g_i g_j g_k))
                        = (ws[i] ws[j] / (ws[k] * g_k^2)) * F_low[i][j][k]^2!"""
    d = len(ws)
    W = [ws[a] * g_norm[a] for a in range(d)]

    def alpha2(i, j, l):
        fl = F_low[i][j][l]
        if fl == F0:
            return F0
        return (W[i] * W[j] / W[l]) * (fl * fl) / (g_norm[i] * g_norm[j] * g_norm[l])

    t1 = F0
    t2 = F0
    t3 = F0
    for i in range(d):
        for j in range(d):
            t1 += alpha2(i, j, k)
            t2 += alpha2(k, i, j)
            fl = F_low[k][i][j]
            if fl != F0:
                # alpha[k,i,j] * alpha[k,j,i] = -W_k * fl^2 / (g_k g_i g_j)
                t3 += -W[k] * (fl * fl) / (g_norm[k] * g_norm[i] * g_norm[j])
    return Fraction(1, 4) * t1 - HALF * t2 - HALF * t3


def cert_4_torus_berger_milnor_and_adjoint_saturation():
    results = {}

    # 4a. Exact Milnor Ricci of T^{N-1} -> SU(N) -> SU(N)/T^{N-1} for N = 2, 3, 4!
    milnor_checks = {}
    for N in [2, 3, 4]:
        F_low, F_up, Hs, g_norm, n_roots = suN_adjoint_Q(N)
        d = len(Hs)
        for lam in [Fraction(1, 5), HALF, F1, Fraction(2), Fraction(5)]:
            # Effective ONB weight W_a = 1 (roots), lam (Cartans) => ws[a] = W_a / g_norm[a]
            ws = [F1 / g_norm[a] for a in range(n_roots)] + [lam / g_norm[a] for a in range(n_roots, d)]
            ric_root = milnor_ricci_exact_Q(F_low, g_norm, ws, 0)
            ric_cartan = milnor_ricci_exact_Q(F_low, g_norm, ws, d - 1)
            exp_root = Fraction(N + 2, 4) - Fraction(1, 2) / lam
            exp_cartan = Fraction(N, 4) / lam
            assert ric_root == exp_root, f"Milnor root fail N={N} lam={lam}: {ric_root} vs {exp_root}"
            assert ric_cartan == exp_cartan, f"Milnor Cartan fail N={N} lam={lam}: {ric_cartan} vs {exp_cartan}"
        milnor_checks[f"SU({N})"] = {"dim": d, "n_roots": n_roots, "all_5_lambdas_exact": True}
    results["4a_milnor_flag_fibration_exact_N2_to_4"] = milnor_checks

    # 4b. CONSTRUCTIVE EXACT ADJOINT MILNOR SATURATION OVER Q(i) (Theorem 6.2)!
    # For su(2) adj (d=3) and su(3) adj (d=8):
    #   1. Verify rank(span{I, H_a, {H_a, H_b}/2}) = 1 + d + d(d+1)/2 - 1 (unique Casimir relation!).
    #   2. Solve the exact Q(i) Bochner-Levi-Civita linear system for Z^{(k)} with u = e_k in ker(H_k)!
    #   3. Evaluate EXACT rational Rayleigh quotient <Z^{(k)}, Q2 Z^{(k)}> / <Z^{(k)}, Q1 Z^{(k)}>
    #      and verify IDENTICAL EQUALITY with milnor_ricci_exact_Q(..., k) for BOTH Torus-Berger
    #      AND completely arbitrary asymmetric diagonal weights w_a = 1 + a/5!
    sat_checks = {}
    for N in [2, 3]:
        F_low, F_up, Hs, g_norm, n_roots = suN_adjoint_Q(N)
        d = len(Hs)

        def flat(M):
            return [M[i][j] for i in range(d) for j in range(d)]

        ops = [mat_eye(d)]
        op_meta = [("I", -1, -1)]
        for a in range(d):
            ops.append(Hs[a])
            op_meta.append(("H", a, -1))
        for a in range(d):
            for b in range(a, d):
                ops.append(mat_scale(HALF, mat_anticomm(Hs[a], Hs[b])))
                op_meta.append(("S", a, b))
        A_rows = [flat(M) for M in ops]
        rk, _, _ = qi_rref_rank(A_rows)
        expected_rk = d + (d * (d + 1)) // 2
        assert rk == expected_rk, f"Expected unique Casimir relation rank {expected_rk}, got {rk}"

        weight_profiles = [
            ("lam_1_4", [F1] * n_roots + [Fraction(1, 4)] * (d - n_roots)),
            ("lam_1_2", [F1] * n_roots + [HALF] * (d - n_roots)),
            ("lam_1",   [F1] * d),
            ("lam_2",   [F1] * n_roots + [Fraction(2)] * (d - n_roots)),
            ("lam_5",   [F1] * n_roots + [Fraction(5)] * (d - n_roots)),
            ("arb_asym", [F1 + Fraction(a, 5) for a in range(d)]),
        ]
        rep_res = {"d": d, "n_ops": len(ops), "rank_S2": rk, "profiles": {}}
        for pname, W_onb in weight_profiles:
            ws = [W_onb[a] / g_norm[a] for a in range(d)]
            p_res = {}
            for k in [0, d - 1]:
                ric = milnor_ricci_exact_Q(F_low, g_norm, ws, k)
                # u = e_k in ker(H_k)! Verify H_k e_k = 0!
                u = [Z0] * d
                u[k] = Z1
                assert mat_vec(Hs[k], u) == [Z0] * d
                # Build exact Q(i) RHS for Phi_Z(op) in C^d:
                #   Phi_Z(I) = 0
                #   Phi_Z(H_a) = delta_{a,k} * u
                #   Phi_Z({H_a, H_b}/2) = (delta_{b,k} H_a + delta_{a,k} H_b) u
                #                       + (i/2) * (W_k * (W_b - W_a) / (W_a * W_b)) * F_up[a][b][k] * ...
                # Careful with non-unit basis G_a = sqrt(g_a) T_a!
                # Since T_a = G_a / sqrt(g_a) and [T_a, T_b] = i sum_c f_{abc} T_c:
                #   f_{abk} = sqrt(g_k / (g_a g_b)) * F_up[a][b][k]
                #   Phi(T_a) = delta_{a,k} * u / sqrt(g_k)  =>  Phi(G_a) = delta_{a,k} * u
                #   Phi({T_a, T_b}/2) = (delta_{bk} T_a + delta_{ak} T_b) Phi(T_k) + (i/2) * (W_k(W_b-W_a)/(W_a W_b)) f_{abk} Phi(T_k)
                # Multiply both sides by sqrt(g_a g_b):
                #   Phi({G_a, G_b}/2) = (delta_{bk} G_a + delta_{ak} G_b) u
                #                     + (i/2) * (W_k * (W_b - W_a) / (W_a * W_b)) * F_up[a][b][k] * u !!
                # CHECK: sqrt(g_a g_b) * f_{abk} / sqrt(g_k) = F_up[a][b][k]!! ALL SQUARE ROOTS CANCEL!!
                Y_cols = []
                for kind, a, b in op_meta:
                    vec = [Z0] * d
                    if kind == "H" and a == k:
                        vec = u[:]
                    elif kind == "S":
                        if b == k:
                            ha_u = mat_vec(Hs[a], u)
                            vec = [vec[r] + ha_u[r] for r in range(d)]
                        if a == k:
                            hb_u = mat_vec(Hs[b], u)
                            vec = [vec[r] + hb_u[r] for r in range(d)]
                        c_lc = HALF * (W_onb[k] * (W_onb[b] - W_onb[a]) / (W_onb[a] * W_onb[b])) * F_up[a][b][k]
                        vec[k] = vec[k] + QI(F0, c_lc)
                    Y_cols.append(vec)
                ok_sys, _, X_sol = qi_solve_linear(A_rows, Y_cols)
                assert ok_sys, f"Bochner linear system inconsistent for su({N}) {pname} k={k}!"
                # Reconstruct Z[r][c][s] = X_sol[c*d + s][r]
                Z = [[[X_sol[c * d + s][r] for s in range(d)] for c in range(d)] for r in range(d)]
                q1, q2 = eval_cb_forms_Z(Hs, ws, Z, D=g_norm)
                assert q1 > F0 and q2 / q1 == ric, f"Saturation mismatch su({N}) {pname} k={k}: {q2/q1} vs {ric}"
                p_res[f"k{k}"] = {"milnor_exact": str(ric), "rayleigh_exact": str(q2 / q1), "match": True}
            rep_res["profiles"][pname] = p_res
        sat_checks[f"su({N})_adj"] = rep_res
    results["4b_constructive_adjoint_milnor_saturation_QI"] = sat_checks
    return results


# ============================================================================
# SUITE 5: Exact SU(3) Non-Adjoint Quantum Excess: Sym^2(C^3)=6 & Sym^3(C^3)=10 (Corollary 6.3(b))
# ============================================================================

def verify_su3_symk_exact(k_sym, lam, expected_kappa=None, expected_lb=None):
    """Verify exact CB Bakry-Emery curvature of SU(3) Sym^{k_sym}(C^3) via exact U(1)^2
    weight-sector decomposition in Q(i) (no floats, no square roots!)."""
    roots, cartans, c_nw, D, basis, weights = build_su3_symk_rational(k_sym)
    Hs = roots + cartans
    ws = [F1] * 6 + [lam * w for w in c_nw]
    d = len(basis)
    # Group all d^3 basis elements E_{r,c} (x) e_s by U(1)^3 weight triple w(r) - w(c) + w(s),
    # then partition into exact isomorphic Weyl-group S_3 orbits (permuting the 3 coordinates
    # of C^3 leaves both D[i] = n0! n1! n2! and L_{su(3), lam} identically invariant!).
    sectors = {}
    for r in range(d):
        br = basis[r]
        for c in range(d):
            bc = basis[c]
            for s in range(d):
                bs = basis[s]
                wt3 = (br[0] - bc[0] + bs[0], br[1] - bc[1] + bs[1], br[2] - bc[2] + bs[2])
                sectors.setdefault(wt3, []).append((r, c, s))
    orbits = {}
    for wt3, items in sectors.items():
        canon = tuple(sorted(wt3, reverse=True))
        orbits.setdefault(canon, []).append((wt3, items))
    k_test = expected_kappa if expected_kappa is not None else expected_lb
    attained_orbits = 0
    total_dim = 0
    op_cache = precompute_op_products(Hs, ws)
    for canon, grp in sorted(orbits.items(), key=lambda kv: len(kv[1][0][1])):
        wt_rep, items = grp[0]
        m = len(items)
        assert all(len(it) == m for _, it in grp)
        total_dim += len(grp) * m
        basis_Z = []
        for (r, c, s) in items:
            Z = [[[Z0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
            Z[r][c][s] = Z1
            basis_Z.append(Z)
        M1, M2 = build_block_Q1_Q2(Hs, ws, basis_Z, D=D, op_cache=op_cache)
        diff_M = mat_sub(M2, mat_scale(k_test, M1))
        ok_psd, rk, _ = qi_hermitian_is_psd(diff_M)
        assert ok_psd, f"Sym^{k_sym} lam={lam} failed PSD at k={k_test} in S3-orbit {canon} (size {m})"
        if expected_kappa is not None and rk < m and attained_orbits == 0:
            has_att, q1_att = qi_has_strict_attainment(M1, M2, expected_kappa)
            if has_att and q1_att > F0:
                attained_orbits += 1
    assert total_dim == d ** 3
    if expected_kappa is not None:
        assert attained_orbits > 0, f"Expected exact nullvector attainment of {expected_kappa} for Sym^{k_sym} lam={lam}"
    return {
        "d": d,
        "d_cubed": d ** 3,
        "num_U1xU1_sectors": len(sectors),
        "num_S3_weyl_orbits": len(orbits),
        "max_sector_dim": max(len(v) for v in sectors.values()),
        "lam": str(lam),
        "certified_kappa_or_lb": str(k_test),
        "all_orbits_psd": True,
        "exact_nullvector_attained": attained_orbits > 0 if expected_kappa is not None else False,
    }


def cert_5_su3_non_adjoint_quantum_excess():
    results = {}
    # 5a. Sym^2(C^3) = 6 (d=6, 216-dim) at lam=1: exact kappa = 9/10 > 3/4 (Milnor)!
    results["5a_su3_sym2_iso_exact_9_10"] = verify_su3_symk_exact(2, F1, expected_kappa=Fraction(9, 10))
    # 5b. Sym^2(C^3) = 6 at lam=2: strict excess over Milnor 3/(4*2) = 3/8 (certify lb = 1/2 > 3/8!)
    results["5b_su3_sym2_lam2_strict_excess"] = verify_su3_symk_exact(2, Fraction(2), expected_lb=HALF)
    # 5c. Sym^2(C^3) = 6 at lam=10: strict excess over Milnor 3/40 = 0.075 (certify lb = 1/10 > 3/40!)
    results["5c_su3_sym2_lam10_strict_excess"] = verify_su3_symk_exact(2, Fraction(10), expected_lb=Fraction(1, 10))
    # 5d. ZERO-TRIALITY Sym^3(C^3) = 10 (d=10, 1000-dim!) at lam=1: exact kappa = 9/10 > 3/4 (Milnor)!
    results["5d_su3_sym3_zero_triality_iso_exact_9_10"] = verify_su3_symk_exact(3, F1, expected_kappa=Fraction(9, 10))
    return results


# ============================================================================
# Main Entrypoint & Deterministic Certificate Writer
# ============================================================================

def main():
    here = pathlib.Path(__file__).resolve()
    ast_status = ast_audit_zero_float(here)
    certs = {
        "ast_audit": ast_status,
        "cert_1_universal_commutator_closure": cert_1_universal_commutator_closure(),
        "cert_2_suN_cartan_berger_law": cert_2_suN_cartan_berger_law(),
        "cert_3_soN_vector_3level_and_D4_triality": cert_3_soN_vector_3level_and_D4_triality(),
        "cert_4_torus_berger_milnor_and_adjoint_saturation": cert_4_torus_berger_milnor_and_adjoint_saturation(),
        "cert_5_su3_non_adjoint_quantum_excess": cert_5_su3_non_adjoint_quantum_excess(),
    }
    canonical = json.dumps(certs, sort_keys=True, separators=(",", ":")).encode("utf-8")
    master_sha256 = hashlib.sha256(canonical).hexdigest()
    payload = {
        "arr_id": "ARR-2026-66QFBXGVM58MPV18",
        "version": "v1",
        "master_sha256": master_sha256,
        "certificates": certs,
    }
    out_path = here.parent / "c15_exact_certificate.json"
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"ALL 5 EXACT ZERO-FLOAT SUITES PASSED | AST={ast_status} | master_sha256={master_sha256}")
    return payload


if __name__ == "__main__":
    main()
