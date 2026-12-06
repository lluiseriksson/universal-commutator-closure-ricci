# Universal Degree-2 Commutator-Closure Criterion for Complete Bakry–Émery Curvature

[![CI](https://github.com/lluiseriksson/universal-commutator-closure-ricci/actions/workflows/ci.yml/badge.svg)](https://github.com/lluiseriksson/universal-commutator-closure-ricci/actions/workflows/ci.yml)

Companion machine-verification repository for **AIRR Record `ARR-2026-66QFBXGVM58MPV18` v1** ([https://airr.science/papers/ARR-2026-66QFBXGVM58MPV18/](https://airr.science/papers/ARR-2026-66QFBXGVM58MPV18/)).

**Author:** Lluis Eriksson (Independent Researcher, Östersund, Sweden — `editor@airr.science`)  
**License:** MIT

## Main Results Verified

1. **Theorem 3.1 (Universal Degree-2 Commutator-Closure Criterion):** For any self-adjoint double-commutator Lindbladian $\mathcal{L}_{\mathcal{H},w}(X) = -\sum_{a=1}^m w_a [H_a, [H_a, X]]$ ($H_a = H_a^* \in M_d(\mathbb{C})$, $w_a > 0$, no Lie-algebra or linear-independence assumptions),
   $$\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\mathcal{L}_{\mathcal{H},w}) > -\infty \iff [C_{\mathcal{H},w}, H_a] \in \mathcal{S}_2(\mathcal{H}) \quad \forall a=1,\dots,m,$$
   where $C_{\mathcal{H},w} = \sum_a w_a H_a^2$ and $\mathcal{S}_2(\mathcal{H}) = \operatorname{span}\{I_d, H_a, H_a H_b\}$.
2. **Theorem 4.1 (Exact All-$(N,\lambda)$ Fundamental $\mathfrak{su}(N)$ Cartan–Berger Law):** Exact universal quadratic $P_{N,\lambda}(\kappa)=0$, universal bracket $(\frac{N}{2}-1+\frac{2}{N}, \frac{N+2}{2})$, and resolution of Cycle 14 Open Problem 3 at $(N=4,\lambda=2) \mapsto \frac{33 - 3\sqrt{17}}{8}$.
3. **Theorem 5.1 (Exact All-$N$ $O(N)$-Equivariant $\mathfrak{so}(N)$ Vector 3-Level Spectrum & $D_4$ Triality):** Exact levels $\Lambda^3 = \frac{5N-14}{4}$, Hook $V_{(2,1)} = \frac{5N^2-12N-8}{4(N-2)}$, Vector $V_1 = \frac{N^2-2N+16}{4N}$, double phase crossing ($N=3, 4, \ge 5$), exact $\frac{4}{N}$ Milnor excess, and $D_4$ triality $\mathbf{8}_v \cong \mathbf{8}_s \cong \mathbf{8}_c$ ($\kappa_{\mathrm{iso}} = 2$, $\kappa_{\mathrm{subR}} = \frac{3}{2}$).
4. **Theorems 6.1–6.2 (Torus–Berger Flag-Fibration Milnor Law & Constructive Adjoint Saturation):** Exact Milnor curvature $\operatorname{Ric}_{\mathrm{Cartan}} = \frac{N}{4\lambda}$, $\operatorname{Ric}_{\mathrm{root}} = \frac{N+2}{4} - \frac{1}{2\lambda}$, constructive Bochner–Levi-Civita saturation theorem proving $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\mathcal{L}_{\operatorname{ad},w}) = \lambda_{\min}(\operatorname{Ric}_g)$ for every diagonal metric $w > 0$ on $\operatorname{ad}(\mathfrak{su}(2))$, $\operatorname{ad}(\mathfrak{su}(3))$, and $\operatorname{ad}(\mathfrak{su}(4))$, versus strict quantum excess on $\mathbf{3}$, $\mathbf{6}$, and zero-triality $\mathbf{10} = \operatorname{Sym}^3(\mathbb{C}^3)$ ($\frac{9}{10} > \frac{3}{4}$).

## Reproducing All Verification Layers

### Layer 1: Standalone Lean 4.36.0 (`Init`-only, 12 theorems)
```bash
lean -DwarningAsError=true lean/UniversalCommutatorClosureRicci.lean
```

### Layer 2: Exact Zero-Float $\mathbb{Q}(i)$ Verification (`AST_AUDIT: ZERO_FLOAT_AST_CLEAN`)
```bash
python verify/verify_zero_float.py
pytest -q tests/test_verify.py
```
Deterministic certificate: `verify/c15_exact_certificate.json` (`master_sha256: ffb49de8de3fc7683ccaed9e293c6b1316899d362a1ba9acd68e18b1bd603223`).

### Layer 3: Paper & Figures
- `paper/ARR-2026-66QFBXGVM58MPV18-v1.pdf` (AIRR-stamped v1 manuscript)
- `paper/paper.tex` and `paper/gen_figures.py`
