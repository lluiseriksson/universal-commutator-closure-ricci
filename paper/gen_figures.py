#!/usr/bin/env python3
"""
Generate publication-grade vector PDF figures (and PNG previews) for Cycle 15
(ARR-2026-66QFBXGVM58MPV18 v1).
Ensures Type3_fonts = 0 via pdf.fonttype = 42 and ps.fonttype = 42.
Run on OVH Limburgo with OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1.
"""

import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "serif",
    "font.serif": ["DejaVu Serif", "Times New Roman"],
    "mathtext.fontset": "cm",
    "font.size": 9.5,
    "axes.titlesize": 10.2,
    "axes.labelsize": 9.5,
    "legend.fontsize": 8.2,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.linewidth": 0.8,
})

OUT = pathlib.Path(__file__).resolve().parent


def kappa_suN_berger(N, lam):
    """Exact smaller root of P_{N,lam}(k) = 0 from Theorem 4.1."""
    lam = np.asarray(lam, dtype=float)
    out = np.empty_like(lam)
    zero_mask = lam == 0.0
    pos_mask = ~zero_mask
    out[zero_mask] = (N * N - 2 * N + 4) / (2.0 * N)
    l = lam[pos_mask]
    a = 4.0 * N * l
    b = -(2.0 * (N + 2) * l * l + 6.0 * N * N * l + 2.0 * N * (N - 1))
    c = (N + 2) ** 2 * l * l + 2.0 * N * (N - 1) * (N + 2) * l + (N - 1) * (N * N - 2 * N + 4)
    disc = np.maximum(b * b - 4.0 * a * c, 0.0)
    out[pos_mask] = (-b - np.sqrt(disc)) / (2.0 * a)
    return out


def make_fig1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.35), gridspec_kw={"width_ratios": [1.18, 1.0]})

    # --- Panel (a): Exact all-(N, lam) su(N) fundamental Cartan-Berger law ---
    lams = np.linspace(0.0, 6.0, 400)
    colors = {2: "#1b9e77", 3: "#2b5c8f", 4: "#d95f02", 5: "#7570b3", 6: "#c51b7d"}
    for N in [2, 3, 4, 5, 6]:
        kvals = kappa_suN_berger(N, lams)
        ax1.plot(lams, kvals, color=colors[N], lw=2.0, label=rf"$\mathfrak{{su}}({N})$ fund.")
        # Horizontal asymptote (N+2)/2
        ax1.axhline((N + 2) / 2.0, color=colors[N], ls=":", lw=0.9, alpha=0.55)
        # Mark lambda=0 and lambda=1 exact rational points
        ax1.scatter([0.0, 1.0], [kappa_suN_berger(N, 0.0), kappa_suN_berger(N, 1.0)],
                    color=colors[N], s=22, zorder=5, edgecolors="white", linewidths=0.5)

    # Spotlight Cycle 14 Open Problem 3: (N=4, lam=2) -> (33 - 3*sqrt(17))/8
    k42 = (33.0 - 3.0 * np.sqrt(17.0)) / 8.0
    ax1.scatter([2.0], [k42], marker="*", s=115, color="#d95f02", edgecolors="black", linewidths=0.7, zorder=8)
    ax1.annotate(
        r"$(N=4,\,\lambda=2)$" + "\n" + r"$\frac{33-3\sqrt{17}}{8}\approx 2.579$",
        xy=(2.0, k42), xytext=(3.15, 1.28),
        fontsize=8.0, color="#9e3d00",
        bbox=dict(boxstyle="round,pad=0.25", fc="#fff8f0", ec="#d95f02", lw=0.7),
        arrowprops=dict(arrowstyle="->", color="#9e3d00", lw=0.9, connectionstyle="arc3,rad=-0.12"),
    )

    # Classical SU(4) Torus-Berger Milnor curve for comparison
    lpos = np.linspace(0.32, 6.0, 300)
    mil4 = np.minimum(1.0 / lpos, 1.5 - 0.5 / lpos)
    ax1.plot(lpos, mil4, color="#555555", ls="--", lw=1.4, label=r"$\mathrm{SU}(4)$ Milnor $\lambda_{\min}(\mathrm{Ric}_g)$")

    ax1.axvline(1.0, color="#aaaaaa", ls="-.", lw=0.8, alpha=0.6)
    ax1.text(1.05, 0.15, r"isotropic $\lambda=1$", fontsize=7.6, color="#666666")
    ax1.set_xlim(-0.12, 6.05)
    ax1.set_ylim(0.0, 4.25)
    ax1.set_xlabel(r"Cartan weight $\lambda \geq 0$ (roots weight $1$)")
    ax1.set_ylabel("Complete Bakry–Émery curvature " + r"$\kappa_{\mathrm{BE}}^{\mathrm{cb}}$")
    ax1.set_title("(a) Exact All-" + r"$(N,\lambda)$ $\mathfrak{su}(N)$" + " Fundamental Cartan–Berger Law")
    ax1.grid(True, alpha=0.25, lw=0.5)
    ax1.legend(loc="lower right", ncol=2, frameon=True, framealpha=0.92)

    # --- Panel (b): Universal Commutator-Closure Landscape (Theorem 3.1) ---
    # Exact verified ratios dim(S_2)/d^2 and pass/fail status
    items = [
        (r"$\mathfrak{su}(3)$ fund (6r)",            9 / 9,   True,  "9/9"),
        (r"$\mathfrak{su}(4)$ $\Lambda^2$ (12r)",   36 / 36,  True,  "36/36"),
        (r"$\mathfrak{g}_2$ fund $\mathbf{7}$ (12r)", 42 / 49, True, "42/49"),
        (r"$\mathfrak{so}(4)$ vec (4r)",            11 / 16,  True,  "11/16"),
        (r"2-qubit Pauli (3j)",                      7 / 16,  True,  "7/16"),
        (r"$\mathfrak{su}(3)$ $\mathrm{Sym}^2$ (6r)", 30 / 36, False, "30/36"),
        (r"$\mathfrak{su}(2)$ $j=1$ (2r)",           7 / 9,   False, "7/9"),
        (r"2-jump non-Lie ($d=3$)",                  7 / 9,   False, "7/9"),
        (r"$\mathfrak{su}(3)$ adj $\mathbf{8}$ (6r)", 30 / 64, False, "30/64"),
    ]
    y_pos = np.arange(len(items))
    vals = [it[1] for it in items]
    cols = ["#1b7837" if it[2] else "#b2182b" for it in items]
    bars = ax2.barh(y_pos, vals, color=cols, height=0.62, alpha=0.88, edgecolor="black", linewidth=0.5)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([it[0] for it in items], fontsize=8.1)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, 1.35)
    ax2.set_xlabel(r"Degree-2 operator span ratio $\dim\mathcal{S}_2(\mathcal{H}) / d^2$")
    ax2.set_title(r"(b) Degree-2 Closure Criterion: $[C_{\mathcal{H},w}, H_a] \in \mathcal{S}_2(\mathcal{H})$")
    ax2.grid(True, axis="x", alpha=0.25, lw=0.5)

    for idx, (bar, it) in enumerate(zip(bars, items)):
        tag = "FINITE" if it[2] else r"$-\infty$"
        ax2.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height() / 2.0,
                 f"{it[3]} ({tag})", va="center", ha="left", fontsize=7.6,
                 color="#0f4d21" if it[2] else "#7f0000", fontweight="bold")

    ax2.axhline(4.5, color="#444444", ls="--", lw=0.8, alpha=0.7)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(OUT / "fig1_commutator_closure_and_suN_curve.pdf", bbox_inches="tight")
    fig.savefig(OUT / "fig1_preview.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.35), gridspec_kw={"width_ratios": [1.05, 1.12]})

    # --- Panel (a): Exact All-N so(N) Vector 3-Level Spectrum & Phase Crossing ---
    Ns = np.arange(3, 13)
    N_cont = np.linspace(3.0, 12.0, 300)
    k_V1 = (N_cont ** 2 - 2 * N_cont + 16) / (4.0 * N_cont)
    k_A3 = (5 * N_cont - 14) / 4.0
    k_H = (5 * N_cont ** 2 - 12 * N_cont - 8) / (4.0 * (N_cont - 2))
    k_mil = (N_cont - 2) / 4.0

    ax1.plot(N_cont, k_V1, color="#2b5c8f", lw=2.1, label=r"Vector $V_1$: $\frac{N^2-2N+16}{4N}$")
    ax1.plot(N_cont, k_A3, color="#d95f02", lw=1.9, ls="-.", label=r"$\Lambda^3$: $\frac{5N-14}{4}$")
    ax1.plot(N_cont, k_H,  color="#7570b3", lw=1.8, ls="--", label=r"Hook $V_{(2,1)}$: $\frac{5N^2-12N-8}{4(N-2)}$")
    ax1.plot(N_cont, k_mil, color="#555555", lw=1.3, ls=":", label=r"Bi-inv. Milnor: $\frac{N-2}{4}$")

    # Mark exact integer minima
    k_min_pts = [min((n**2 - 2*n + 16)/(4*n), (5*n - 14)/4, (5*n**2 - 12*n - 8)/(4*(n-2))) for n in Ns]
    ax1.scatter(Ns, k_min_pts, color="black", s=26, zorder=6, label=r"Exact $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\mathfrak{so}(N)\text{ vec})$")

    # Annotate N=3, N=4 crossing, and N=8 D4 triality
    ax1.annotate(r"$N=3$: $\frac{1}{4}$" + "\n" + r"($\Lambda^3 = \mathrm{Hook}$)",
                 xy=(3, 0.25), xytext=(4.1, 0.15), fontsize=7.8,
                 bbox=dict(boxstyle="round,pad=0.20", fc="white", ec="#888888", lw=0.5, alpha=0.92),
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="#333333"))
    ax1.annotate(r"$N=4$ crossing: $\frac{3}{2}$" + "\n" + r"($V_1 = \Lambda^3 < 3$)",
                 xy=(4, 1.5), xytext=(4.45, 2.55), fontsize=7.8,
                 bbox=dict(boxstyle="round,pad=0.22", fc="#fff8f0", ec="#d95f02", lw=0.6),
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="#d95f02"))
    ax1.scatter([8], [2.0], marker="*", s=115, color="#1b9e77", edgecolors="black", linewidths=0.7, zorder=8)
    ax1.annotate(r"$D_4$ triality ($N=8$)" + "\n" + r"$\mathbf{8}_v \cong \mathbf{8}_s \cong \mathbf{8}_c:\ \kappa=2$",
                 xy=(8, 2.0), xytext=(7.8, 0.62), fontsize=7.8, color="#0f5c43",
                 bbox=dict(boxstyle="round,pad=0.22", fc="#f0fbf6", ec="#1b9e77", lw=0.7),
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="#1b9e77"))

    ax1.set_xlim(2.6, 12.4)
    ax1.set_ylim(-0.05, 6.2)
    ax1.set_xticks(Ns)
    ax1.set_xlabel(r"Dimension $N$ of $\mathfrak{so}(N)$ vector representation")
    ax1.set_ylabel(r"Generalized eigenvalue / curvature")
    ax1.set_title("(a) Exact All-" + r"$N$ $\mathfrak{so}(N)$" + " 3-Level Spectrum & Phase Crossing")
    ax1.grid(True, alpha=0.25, lw=0.5)
    ax1.legend(loc="upper left", fontsize=7.6, frameon=True, framealpha=0.92)

    # --- Panel (b): SU(3) Torus-Berger Flag Fibration: Adjoint Saturation vs Non-Adjoint Excess ---
    l_mil = np.linspace(0.22, 5.0, 500)
    ric_root = 1.25 - 0.5 / l_mil
    ric_cartan = 0.75 / l_mil
    mil_min = np.minimum(ric_root, ric_cartan)

    # Shaded negative-Milnor region (0 < lam < 2/5)
    ax2.axvspan(0.0, 0.4, color="#fde0dd", alpha=0.45, label=r"$\mathrm{Ric}_g < 0$ ($\lambda < 2/5$)")
    ax2.axhline(0.0, color="#666666", lw=0.7)

    # Exact Milnor curve = Adjoint 8 = (1,1) exact curve!
    ax2.plot(l_mil, mil_min, color="black", lw=2.3,
             label=r"$\mathbf{8}=(1,1)$ adj. $=$ Milnor $\min(\frac{5}{4}-\frac{1}{2\lambda},\frac{3}{4\lambda})$")
    ax2.plot(l_mil, ric_root, color="#888888", ls=":", lw=0.9)
    ax2.plot(l_mil, ric_cartan, color="#888888", ls=":", lw=0.9)

    # Exact fundamental 3 = (1,0) curve (Theorem 4.1)
    l_f = np.linspace(0.0, 5.0, 400)
    k_3 = kappa_suN_berger(3, l_f)
    ax2.plot(l_f, k_3, color="#2b5c8f", lw=2.0, label=r"$\mathbf{3}=(1,0)$ fund. (Theorem 4.1)")
    ax2.axhline(2.5, color="#2b5c8f", ls=":", lw=0.8, alpha=0.55)

    # Exact verified points for Sym^2 = 6 = (2,0) (from Cycle 15 exact/SVD sweeps)
    sym2_lams = np.array([0.25, 0.5, 1.0, 2.0, 3.0, 5.0])
    # Exact/verified values: lam=1 -> 9/10=0.9; lam=2 -> >0.5 (~0.56); use exact verified points
    # Note: plot exact certified points (lam=1 exact 9/10) + certified lower bounds for lam=2, and Sym^3 = 10 at lam=1!
    ax2.scatter([1.0], [0.9], color="#d95f02", s=58, zorder=7, marker="o", edgecolors="black", linewidths=0.7,
                label=r"$\mathbf{6}=\mathrm{Sym}^2$ & $\mathbf{10}=\mathrm{Sym}^3$ ($\lambda=1$: $\frac{9}{10} > \frac{3}{4}$)")
    ax2.scatter([2.0], [0.5], color="#d95f02", s=46, zorder=7, marker="^", edgecolors="black", linewidths=0.6,
                label=r"$\mathbf{6}$ certified LB ($\lambda=2$: $\geq \frac{1}{2} > \frac{3}{8}$)")

    # Mark exact Milnor points verified over Q(i) on adjoint 8
    adj_pts_l = [0.25, 0.5, 1.0, 2.0, 5.0]
    adj_pts_k = [min(1.25 - 0.5/x, 0.75/x) for x in adj_pts_l]
    ax2.scatter(adj_pts_l, adj_pts_k, color="black", s=24, zorder=8)

    # Annotations
    ax2.annotate(r"Bi-inv. cusp $(\lambda=1,\ \frac{3}{4})$",
                 xy=(1.0, 0.75), xytext=(2.15, 0.76), fontsize=7.8,
                 bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#666666", lw=0.5, alpha=0.92),
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="black"))
    ax2.annotate(r"Zero-triality $\mathbf{10}=(3,0)$" + "\n" + r"still exceeds Milnor ($\frac{9}{10}>\frac{3}{4}$)",
                 xy=(1.0, 0.9), xytext=(1.7, 1.38), fontsize=7.7, color="#9e3d00",
                 bbox=dict(boxstyle="round,pad=0.22", fc="#fff8f0", ec="#d95f02", lw=0.6),
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="#d95f02"))
    ax2.text(0.50, -0.68, r"$\mathbf{8}\to-\infty$ at $\lambda=0$", fontsize=7.6, color="#7f0000",
             bbox=dict(boxstyle="round,pad=0.18", fc="#fff5f5", ec="#b2182b", lw=0.5))

    ax2.set_xlim(-0.08, 5.1)
    ax2.set_ylim(-0.95, 2.68)
    ax2.set_xlabel(r"Cartan weight $\lambda$ on $T^2 \hookrightarrow \mathrm{SU}(3) \to \mathrm{SU}(3)/T^2$")
    ax2.set_ylabel(r"Complete curvature $\kappa_{\mathrm{BE}}^{\mathrm{cb}}$ / Milnor $\mathrm{Ric}_g$")
    ax2.set_title(r"(b) $\mathrm{SU}(3)$ Flag Fibration: Adjoint Saturation vs Quantum Excess")
    ax2.grid(True, alpha=0.25, lw=0.5)
    ax2.legend(loc="upper right", fontsize=7.2, frameon=True, framealpha=0.92)

    fig.tight_layout(w_pad=2.0)
    fig.savefig(OUT / "fig2_soN_3level_and_su3_torus_berger.pdf", bbox_inches="tight")
    fig.savefig(OUT / "fig2_preview.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    print("Generated fig1 and fig2 PDFs + PNG previews successfully.")
