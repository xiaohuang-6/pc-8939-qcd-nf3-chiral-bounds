# Certified LGW/RG Obstructions, `(2+ε)D` Padé–Borel Verification, Conditional Scaling Predictions, and 15,360-Run Lattice-MC Audit for Three-Flavor Chiral Criticality (PC-008939)

**Claim classification:** `partial_result`. We do **not** claim to have definitively identified the continuum infrared (IR) fixed point of massless $N_f = 3$ SU(3) QCD at zero chemical potential—that question remains explicitly open across all primary literature through October 2026 [5, 9, 10, 11, 12, 13]. Instead, we establish rigorous, `flint.arb`-certified (120 decimal digits, strictly outward-rounded via `arf.man_exp()`) analytical and computer-assisted results covering: (i) the 3D `U(3)_L×U(3)_R` / `SU(3)_L×SU(3)_R` Landau–Ginzburg–Wilson (LGW) effective potential, (ii) 1-, 2-, 3-, and 6-loop `d = 4 - ε` renormalization-group (RG) structure and `O(18)` instability, (iii) exact Watson-integral large-$N$/Hartree critical-coupling benchmarks, (iv) independent verification (and erratum discovery) of the `(2+ε)D` `SU(N_f)` principal chiral model (PCM) Padé–Borel resummation and conditional 3D hyperscaling predictions, and (v) a complete code and raw-data forensic audit of the 16-shard (15,360-run, 15.43 MB raw) 3D lattice Monte Carlo dataset archived in `data/results_0..15.json.gz`.

All numerical intervals `[lo, hi]` below are certified strictly outward (`lo < hi`, containing the exact mathematical value) and are reproduced byte-for-byte by `sh verify.sh` (`check_output.txt`, exit code `0`).

---

## 1. Problem Context and Status of Competing Scenarios

For continuum 4D $\mathrm{SU}(3)$ QCD with $N_f = 3$ massless fundamental Dirac quarks at $\mu_B = 0$, the exact continuous global symmetry (modulo $\mathbb{Z}_3$ center/baryon quotients) is $[U(1)_B \times SU(3)_L \times SU(3)_R]/\mathbb{Z}_3$ (classical $U(1)_A$ is broken by the axial anomaly). Assuming chiral restoration at $T_\chi$ is continuous, the order parameter $\Phi \sim \bar{\psi}_L \psi_R \in \mathbb{C}^{3\times 3}$ breaks $SU(3)_L \times SU(3)_R \to SU(3)_V$.

Four candidate scenarios appear in the primary literature read directly for this package:

| Scenario | Effective degrees of freedom / UV theory | Fate of $U(1)_A$ at $T_\chi$ | Current status (through Oct. 2026) |
|---|---|---|---|
| **1. Standard Landau $\phi^4$ (`U(3)×U(3)` or `SU(3)×SU(3)`)** | $\mathbb{C}^{3\times 3}$ linear sigma model, quartic + cubic $\det\Phi$ [1] | Either broken ($\det\Phi$) or emergent ($c=0$) | **Disfavored** for continuous transition: no real 1-loop anisotropic $U_\pm$ FP ($R_{33}=-48<0$; Gaussian and unstable $O(18)$ remain real); 6-loop $\varepsilon$-exp gives $n^+(3,3)=7.230(22)>3$ [7]; 3D 6-loop perturbative RG finds no stable FP [2]; $c\neq 0$ drives MF first-order transition [1]. |
| **2. `d=3` $\phi^6$ FRG (LPA)** | Same $\Phi\in\mathbb{C}^{3\times 3}$ including all 9 relevant/marginal $d=3$ operators up to $\mathcal{O}(\phi^6)$ [8, 10] | Vanishing $U(1)_A$ required for $\tilde{C}_2^3$; anomalous $A_{1*}^3$ has complex stability eigenvalues | **Tentative / truncation-dependent**: in Fejős–Hatsuda (2024) [10], $\tilde{C}_2^3$ has **2** relevant directions when $U(1)_A$ is broken (first-order unless $U(1)_A$ vanishes identically), while $A_{1*}^3$ has 1 relevant direction (complex eigenvalues in LPA, wave-function renormalization omitted). |
| **3. Beyond-Landau conformal manifold `SU(3)_{θ_B}`** | 3D CFT matching the $\theta_B$-periodicity 't Hooft anomaly via an exactly marginal operator $\mathcal{O}_B \sim \rho_B$; putative `(2+ε)D` `SU(3)` PCM avatar [12] | $U(1)_A$ **not** restored ($\det U = 1$ in PCM target space; anomaly-matched by $[SU(3)_L\times SU(3)_R]/\mathbb{Z}_3$) | **Conjectural, anomaly-consistent**: only minimal scenario consistent with a natural continuous line in $(T,\theta_B)$ [12]; rough bootstrap kink reported at $\Delta_U = 0.62 \pm 0.01$ [9, 12]; existence of the 3D `SU(3)_0` CFT remains unproved. |
| **4. Weakly first-order transition** | Walking / complex CFTs or nonzero anomaly-induced jump | Broken (or weakly broken) | **Not excluded**: lattice QCD with staggered [5, 11], HISQ [6], and Möbius domain-wall fermions [13] shows shrinking/absent first-order regions ($m_\pi^c \lesssim 137\text{ MeV}$ at $N_t=12$ in [13]), but cannot rule out an extremely weak first-order transition [12, 13]. |

*Note on founding sources:* Cuteri, Philipsen & Sciarra (2021) [5] and D'Ambrosio et al. (2026) [11] argue via tricritical scaling that coarse-lattice first-order regions vanish before the continuum limit at zero and imaginary $\mu_B$, leaving the universality class open. Zhang et al. (2026) [13] study $N_f = 3$ Möbius domain-wall fermions at $a = 0.1361(20)\text{ fm}$ ($N_t = 6, 8, 12$) and explicitly restate the chiral-limit order and universality class as open.

---

## 2. Theorem 1: Exact Matrix-Invariant Bounds, Coercivity, and Mean-Field Structure

Consider the lattice LGW Hamiltonian simulated in the audited solver (`solve.cpp`):
$$H = -2\kappa \sum_{\langle x,y\rangle} \operatorname{Re}\operatorname{Tr}(\Phi_x^\dagger \Phi_y) + \sum_x V(\Phi_x),$$
$$V(\Phi) = \rho_1 + u_1 \rho_1^2 + u_2 \rho_2 - c D + v_6 \rho_1^3,$$
where $\Phi \in \mathbb{C}^{3\times 3}$, $\rho_1 = \operatorname{Tr}(\Phi^\dagger\Phi)$, $\rho_2 = \operatorname{Tr}((\Phi^\dagger\Phi)^2)$, $D = \det\Phi + \det\Phi^\dagger = 2\operatorname{Re}\det\Phi$, and $\langle x,y\rangle$ runs over unordered nearest-neighbor bonds (3 forward bonds per site on a 3D simple cubic lattice).

### Statement

Let $s_1 \ge s_2 \ge s_3 \ge 0$ be the singular values of $\Phi$, $x_i = s_i^2$, and for $\Phi \neq 0$ define the anisotropy ratio $r = \rho_2 / \rho_1^2 \in \mathbb{R}$. Then:

1. **Sharp anisotropy bounds (symmetry-breaking selection):**
   $$\frac{1}{3} \le r = \frac{\rho_2}{\rho_1^2} \le 1,$$
   with $r = 1/3$ iff $s_1 = s_2 = s_3$ (isotropic/unitary manifold $\Phi \propto U \in U(3)$, the QCD chiral-breaking pattern $U(3)_L\times U(3)_R \to U(3)_V$, **favored by $u_2 > 0$**), and $r = 1$ iff $s_2 = s_3 = 0$ (rank-1 manifold $\Phi = u v^\dagger$, **favored by $u_2 < 0$**).

2. **Sharp determinant bound conditioned on $r$:**
   With $t = \sqrt{(3r - 1)/2} \in [0, 1]$,
   $$|D| \le 2\rho_1^{3/2} f(r), \qquad f(r) = \sqrt{\frac{1 - 3t^2 + 2t^3}{27}} \le \frac{1}{3\sqrt{3}},$$
   with $f(1/3) = 3^{-3/2}$ (isotropic) and $f(1) = 0$ (rank-1 matrices have $\det\Phi = 0$ identically).

3. **Exact coercivity criterion:**
   For $v_6 = 0, c = 0$, the quartic potential $u_1\rho_1^2 + u_2\rho_2$ is coercive ($\to +\infty$ as $\|\Phi\| \to \infty$) iff $u_1 + u_2/3 > 0$ when $u_2 \ge 0$ and $u_1 + u_2 > 0$ when $u_2 < 0$. All 16 Wave-5 parameter sets satisfy coercivity (smallest quartic margin $u_1 + u_2 = 1/10$ at task 7; tasks 10–15 have $v_6 = 0.01 > 0$).

4. **Disordered-phase Wishart and Gaussian Binder benchmarks:**
   For i.i.d. $\mathcal{CN}(0,1)$ entries of an $m\times n$ matrix $\Phi$ ($N = 2mn$ real components), $W = \Phi^\dagger\Phi$ satisfies $\mathbb{E}[\operatorname{Tr} W] = mn$, $\mathbb{E}[\operatorname{Tr}(W^2)] = mn(m+n)$, $\mathbb{E}[(\operatorname{Tr} W)^2] = mn(mn+1)$. Hence:
   - Fixed-norm $S^{2mn-1}$ ratio: $\mathbb{E}[\rho_2]/\rho_1^2 = \frac{m+n}{mn+1} = \frac{3}{5} = 0.600$ at $m=n=3$.
   - Infinite-volume spatial-average ratio $\langle V^{-1}\sum_x \rho_2(x)\rangle / \langle (V^{-1}\sum_x \rho_1(x))^2\rangle \to \frac{mn(m+n)}{(mn)^2} = \frac{m+n}{mn} = \frac{2}{3}$ in the Gaussian ($\kappa=0, u_1=u_2=c=v_6=0$) limit.
   - Symmetric-phase Gaussian Binder ratio for $M = \|V^{-1}\sum_x \Phi_x\|_F$: since $M^2/\sigma^2 \sim \chi^2_N$,
     $$R_4^{\mathrm{Gauss}}(N) = \frac{\langle M^4\rangle}{\langle M^2\rangle^2} = \frac{N+2}{N} = \frac{20}{18} = \frac{10}{9} \approx 1.111111.$$

5. **Global mean-field first-order coexistence for $c > 0$ vs. fluctuation-induced transition for $c = 0, u_2 < 0$:**
   On a uniform field $\Phi_x = \Phi$ on the 3D simple cubic lattice (3 unordered forward bonds per site), $H/V_{\mathrm{lat}} = -2\kappa \cdot 3\rho_1 + V(\Phi) = m^2\rho_1 + u_1\rho_1^2 + u_2\rho_2 - cD + v_6\rho_1^3$, giving the exact mass-to-hopping dictionary
   $$m^2 = 1 - 6\kappa \iff \kappa = \frac{1 - m^2}{6}.$$
   Along the isotropic ray $\Phi = \sigma I_3$ ($\sigma \ge 0$ for $c > 0$), $V_{\mathrm{iso}}(\sigma) = 3m^2 \sigma^2 - 2c\sigma^3 + A_4\sigma^4 + A_6\sigma^6$ with $A_4 = 9u_1 + 3u_2 > 0$ and $A_6 = 27v_6 \ge 0$. Coexistence $V_{\mathrm{iso}}(\sigma_c) = V'_{\mathrm{iso}}(\sigma_c) = 0$ reduces to the strictly monotone cubic $2A_6 \sigma_c^3 + A_4 \sigma_c - c = 0$ (unique positive root $\sigma_c > 0$), with $m_c^2 = (2c\sigma_c - A_4\sigma_c^2 - A_6\sigma_c^4)/3 > 0$, $\kappa_{\mathrm{MF}} = (1 - m_c^2)/6 < 1/6$, and $V''_{\mathrm{iso}}(\sigma_c) > 0$. **Global comparison over all singular-value shapes:** whenever $c > 0$, $v_6 \ge 0$, and the quartic coupling is coercive ($u_1 + u_2/3 > 0$ for $u_2 \ge 0$; $u_1 + u_2 > 0$ for $u_2 < 0$), at $m^2 = m_c^2$ the uniform-field potential satisfies $V_{\mathrm{MF}}(\Phi) \ge 0$ for **all** $\Phi \in \mathbb{C}^{3\times 3}$, with equality **if and only if** $\Phi = 0$ or $\Phi = \sigma_c U$ with $U \in \mathrm{SU}(3)$ (so isotropic coexistence is the exact global minimum across all singular-value shapes for all six tasks 10–15, including $u_2 = -0.60$). At $v_6 = 0$, this yields closed-form $\sigma_c = \frac{c}{3(3u_1+u_2)}$ and $m_c^2 = \frac{c^2}{9(3u_1+u_2)}$. By contrast, for $c = 0, v_6 = 0, u_2 < 0$, the rank-1 potential $V_{\mathrm{r1}}(\tau) = m^2 \tau^2 + (u_1+u_2)\tau^4$ is strictly second-order at $m^2 = 0$ in mean field.

### Proof Sketch and Certified Mean-Field Enclosures

(1) Cauchy–Schwarz gives $(\sum_{i=1}^3 x_i)^2 \le 3\sum_{i=1}^3 x_i^2$, with equality iff $x_1=x_2=x_3$; nonnegativity $x_i \ge 0$ gives $\sum x_i^2 \le (\sum x_i)^2$, with equality iff at most one $x_i > 0$. (2) By Lagrange multipliers on $\sum x_i = 1, \sum x_i^2 = r$, any interior maximizer of $P = x_1 x_2 x_3$ obeys $P/x_i = \lambda + 2\mu x_i$, a quadratic in $x_i$, so at most two distinct positive eigenvalues occur. Comparing the two branches ($x_1 = (1+2t)/3, x_2=x_3=(1-t)/3$ vs. $x_1=x_2=(1+t)/3, x_3=(1-2t)/3$ with $t = \sqrt{(3r-1)/2}$) gives $P_A - P_B = 4t^3/27 \ge 0$, so $P_A = (1 - 3t^2 + 2t^3)/27$ is the global maximum; `verify.py` confirms this across 5,000 samples (max excess $-1.37\times 10^{-12}$). (3)–(4) Direct from (1), Wishart Wick contractions ($\sum_{i,j,k,l}\mathbb{E}[\Phi^*_{ki}\Phi_{kj}\Phi^*_{lj}\Phi_{li}] = mn^2 + m^2n$), and $\chi^2_N$ moments. (5) Eliminating $m^2$ between $V_{\mathrm{iso}}/\sigma_c^2 = 0$ and $V'_{\mathrm{iso}}/\sigma_c = 0$ yields $2A_6\sigma_c^3 + A_4\sigma_c - c = 0$; since $g'(\sigma) = 6A_6\sigma^2 + A_4 > 0$, the positive root is unique and enclosed by certified bisection in `flint.arb`. For the global comparison over all singular-value shapes, set $y = \sqrt{\rho_1} \ge 0$ and $t = \sqrt{(3r-1)/2} \in [0, 1]$ (with $u_0 = u_1 + u_2/3 > 0$, $b_0 = 2c/(3\sqrt{3}) > 0$, and $y_c = \sqrt{3}\sigma_c > 0$). By part (2), $V_{\mathrm{MF}}(\Phi) \ge y^2 h(y, t)$ where $h(y, t) = m_c^2 - b(t)y + (u_0 + \frac{2}{3}u_2 t^2)y^2 + v_6 y^4$ and $b(t) = b_0\sqrt{1 - 3t^2 + 2t^3}$ (equality holds iff $s_1^2 = y^2(1+2t)/3$, $s_2^2 = s_3^2 = y^2(1-t)/3$, and $\det\Phi \ge 0$). From $h(y_c, 0) = \partial_y h(y_c, 0) = 0$ we obtain $b_0 = 2u_0 y_c + 4v_6 y_c^3 \ge 2u_0 y_c$, $m_c^2 = u_0 y_c^2 + 3v_6 y_c^4 > 0$, and the exact factorization $h(y, 0) = (y - y_c)^2[u_0 + v_6(y^2 + 2y_c y + 3y_c^2)] \ge u_0(y - y_c)^2$. Moreover, $(1 - t^2)^2 - (1 - 3t^2 + 2t^3) = t^2(1 - t)^2 \ge 0$ implies $b_0 - b(t) \ge b_0 t^2$ on $[0, 1]$. Therefore, for every $y > 0$ and $t \in (0, 1]$: if $u_2 \ge 0$, then $h(y, t) \ge h(y, 0) + b_0 t^2 y > 0$; if $u_2 < 0$, then $h(y, t) \ge u_0(y - y_c)^2 + 2u_0 y_c t^2 y - \frac{2}{3}|u_2|t^2 y^2 = (u_0 - \frac{2}{3}|u_2|t^2)y^2 - 2u_0 y_c(1-t^2)y + u_0 y_c^2 > 0$, because the leading coefficient is $\ge u_0 - \frac{2}{3}|u_2| = u_1 + u_2 > 0$ and the reduced discriminant equals $-u_0 y_c^2 t^2[u_0(2 - t^2) - \frac{2}{3}|u_2|] \le -u_0 y_c^2 t^2(u_1 + u_2) < 0$. Hence $V_{\mathrm{MF}}(\Phi) = 0$ iff $\Phi = 0$ or $y = y_c, t = 0, \det\Phi = \sigma_c^3$, i.e., $\Phi = \sigma_c U$ with $U \in \mathrm{SU}(3)$. `verify.py` also directly checks $1 - 6\kappa_{\mathrm{MF}} = m_c^2$ and evaluates the uniform-field Hamiltonian per site on explicit complex $3\times 3$ matrices across singular-value shapes:

| Task | $(u_1, u_2, c, v_6)$ | $\sigma_c$ | $\Delta M_{\mathrm{iso}} = \sqrt{3}\,\sigma_c$ | $m_c^2$ | $\kappa_{\mathrm{MF}} = (1-m_c^2)/6$ |
|---:|---|---:|---:|---:|---:|
| 10 | $(0.5, 0.5, 0.01, 0.01)$ | `[0.00166666, 0.00166667]` | `[0.00288675, 0.00288676]` | `[0.0000055555, 0.0000055556]` | `[0.16666574, 0.16666575]` |
| 11 | $(0.5, 0.5, 0.05, 0.01)$ | `[0.00833328, 0.00833329]` | `[0.01443366, 0.01443367]` | `[0.0001388884, 0.0001388885]` | `[0.16664351, 0.16664352]` |
| 12 | $(0.5, 0.5, 0.10, 0.01)$ | `[0.01666625, 0.01666626]` | `[0.02886679, 0.02886680]` | `[0.0005555486, 0.0005555487]` | `[0.16657407, 0.16657408]` |
| 13 | $(0.8, -0.6, 0.01, 0.01)$ | `[0.00185185, 0.00185186]` | `[0.00320750, 0.00320751]` | `[0.0000061728, 0.0000061729]` | `[0.16666563, 0.16666564]` |
| 14 | $(0.8, -0.6, 0.05, 0.01)$ | `[0.00925917, 0.00925918]` | `[0.01603736, 0.01603737]` | `[0.0001543203, 0.0001543204]` | `[0.16664094, 0.16664095]` |
| 15 | $(0.8, -0.6, 0.10, 0.01)$ | `[0.01851788, 0.01851789]` | `[0.03207391, 0.03207392]` | `[0.0006172733, 0.0006172734]` | `[0.16656378, 0.16656379]` |

For the $v_6 = 0$ benchmark at $(0.8, -0.6, 0.10)$, $m_c^2 = 1/1620 \in [0.0006172839, 0.0006172840]$ and $\kappa_{\mathrm{MF}} = 1619/9720 \in [0.16656378, 0.16656379]$. Note that in the finite-volume Wave-5 scans for tasks 13–15 ($u_2 = -0.6 < 0$), the sharp jump in $M$ occurs at $\kappa \in [0.6404, 0.6427]$ at $L = 40$ (well above the exact mean-field global coexistence value $\kappa_{\mathrm{MF}} \approx 0.1666$) and is accompanied by a rise in the local `aniso_ratio` from `0.737` to `0.786–0.787` (Section 6), consistent with local anisotropy rather than the isotropic mean-field branch (without establishing thermodynamic $\kappa_c$ or the global rank of the spatially averaged order parameter).

---

## 3. Theorem 2: Exact `U(3)×U(3)` Tensor Algebra, `O(18)` Instability, and 3-/6-Loop $n^+(3,d)$

In the Kousvos–Stergiou (2023) [9] real-field parametrization $\Phi_{ar} = T_{ar}{}^i \phi_i$ ($N = 2mn$, $\mathscr{L} = \frac{1}{2}(\partial\phi)^2 + \frac{1}{8}\lambda(\phi^2)^2 + \frac{1}{24}g\zeta_{ijkl}\phi_i\phi_j\phi_k\phi_l$, Eqs. `lambdagLag`–`fourzetas` of Sec. 3), the quartic coupling dictionary to our Hamiltonian is $u_1 = \frac{1}{2}(\lambda - \frac{m+n}{mn+1}g)$, $u_2 = \frac{1}{2}g$, so at $m=n=3$ ($N=18$), $u_1 = \frac{1}{2}(\lambda - \frac{3}{5}g)$, $u_2 = \frac{1}{2}g$.

### Verified Results (`verify.py`, `flint.arb` 120 dps)

1. **Exact explicit basis verification ($m=n=3, N=18$):** Constructing all 18 basis matrices $T^i$ explicitly and contracting the resulting sparse symmetric traceless tensor $\zeta_{ijkl}$ (2,664 nonzero entries) verifies every invariant entering the 3-loop $\beta$-functions of [9] (Sec. 4, Eqs. `betasOne`–`betasThree`):
   $$a = \frac{96}{25}, \qquad b = \frac{8}{5}, \qquad e^u h_u = \frac{440}{51}, \qquad e^u f_u{}^v h_v = \frac{16}{3}, \qquad \mathcal{A} = \frac{256}{625}, \qquad c = -\frac{1596}{125}$$
   (all matching to $< 10^{-9}$ in floating-point tensor contraction).

2. **Exact 1-loop non-existence of real anisotropic $U_\pm$ fixed points for all $n \ge 2$:**
   At 1 loop, the Gaussian fixed point $(0, 0)$ and isotropic $O(2n^2)$ fixed point $(\varepsilon/(2n^2+8), 0)$ remain real for all $n \ge 1$ (with the $O(18)$ point verified directly in `verify.py` as an exact zero of $(\beta_\lambda^{(1)}, \beta_g^{(1)})$ at $(1/26, 0)$). Restricting to the anisotropic ($g \neq 0$) $U_\pm$ fixed-point pair from Eq. `couploc`–`mnstuff` of [9], the discriminant $R_{mn} = m^2 + n^2 - 10mn + 24$ reduces on the diagonal $m = n$ to $R_{nn} = 8(3 - n^2) < 0$ for every integer $n \ge 2$. At $n = 3$, $R_{33} = -48$, $A_{33} = 288$, $B_{33} = 24$, $D_{33} = 144$, giving the exact complex-conjugate $U_\pm$ pair:
   $$\lambda_\pm^{(1)} = \left(\frac{1}{20} \pm \frac{i}{20\sqrt{3}}\right)\varepsilon, \qquad g_\pm^{(1)} = \left(\frac{1}{12} \mp \frac{i\sqrt{3}}{24}\right)\varepsilon,$$
   enclosed at $\varepsilon = 1$ as $\lambda_+^{(1)} \in [0.04999999, 0.05000001] + i[0.02886751, 0.02886752]$, $g_+^{(1)} \in [0.08333333, 0.08333334] - i[0.07216878, 0.07216879]$, and verified as an exact zero of $(\beta_\lambda^{(1)}, \beta_g^{(1)})$ in `flint.acb`.

3. **Exact instability of the `O(18)` fixed point through 3 loops:**
   Solving $\beta_\lambda(\lambda_*(\varepsilon), 0) = 0$ order-by-order in $\varepsilon$ at $N = 18$ gives $\lambda_1 = 1/26$, $\lambda_2 = 51/4394$, and $\lambda_3 = -7537/5940688 - 84\zeta(3)/28561 \in [-0.0048040460, -0.0048040459]$ (note: Revision 2 restores the $-(N+8)\lambda_2^2 = -26\lambda_2^2$ term omitted from the $[\varepsilon^4]\beta_\lambda = 0$ solve in Revision 1, and `verify.py` now asserts all $[\varepsilon^2]$–$[\varepsilon^4]$ residuals contain $0$, cross-checked directly through `_ks_betas_arb` via formal power-series jets mod $\varepsilon^5$). Linearizing $\beta_g^{(1)} = -\varepsilon g + 12\lambda g + 3bg^2$ at the $O(N)$ fixed point ($\lambda_*^{(1)} = \varepsilon/(N+8)$, $g_*^{(1)}=0$) gives $\omega_{g, O(N)}^{(1)} = \frac{4 - N}{N + 8}\varepsilon < 0$ for all $N > 4$ (all $N_f \ge 2$). At $N = 18$ ($N_f = 3$), using Eqs. `betasOne`–`betasThree` of [9]:
   $$\omega_{g, O(18)}(\varepsilon) \in [-0.53846154, -0.53846153]\varepsilon + [-0.11515704, -0.11515703]\varepsilon^2 + [-0.02514500, -0.02514499]\varepsilon^3 + \mathcal{O}(\varepsilon^4),$$
   with exact leading coefficient $-7/13$, second coefficient $-253/2197$, and third coefficient $1488\zeta(3)/28561 - 130355/1485172 \approx -0.0251449967$. At $\varepsilon = 1$:
   - 1-loop: `[-0.538462, -0.538461]`
   - 2-loop: `[-0.653619, -0.653618]`
   - 3-loop: `[-0.678764, -0.678763]`
   Thus the $u_2$ chiral-anisotropy coupling is **strongly RG-relevant** at $O(18)$ (negative eigenvalue in the convention $\beta_i \sim \omega_i \delta g_i$ growing toward the IR).

4. **Complete $\mathbb{R}^2$ root count and Krawczyk-certified classification of all naive unresummed 2- and 3-loop real fixed points ($\varepsilon = 1, m = n = 3$):**
   Decomposing $(\beta_\lambda, \beta_g) = (0, 0)$ into the isotropic line $g = 0$ ($\beta_\lambda(\lambda, 0) = \lambda\,p_{O(18)}(\lambda) = 0$) and the anisotropic branch $g \neq 0$ ($\beta_\lambda = 0$, $\tilde{\beta}_g := \beta_g/g = 0$), `verify.py` certifies a **complete root count over all of $\mathbb{R}^2$**: in both orders, the leading coefficients in $g$ of $\beta_\lambda$ and $\tilde{\beta}_g$ are nonzero real constants (so no solutions escape to $g = \infty$), and exact univariate `flint.arb` Sylvester resultants $\operatorname{Res}_g(\beta_\lambda, \tilde{\beta}_g)$ achieve their full Bézout degrees (`6 = 3×2` at 2 loops, `12 = 4×3` at 3 loops). Every complex root of $p_{O(18)}$, $\operatorname{Res}_g$, and the corresponding fiber $\tilde{\beta}_g(\lambda_*, g) = 0$ is isolated in pairwise-disjoint 1D Krawczyk boxes (conjugation-symmetric on $\mathbb{R}$ for real candidates, strictly off $\mathbb{R}$ for complex roots) and verified via Vieta's sum and product identities:
   - **2-loop:** $p_{O(18)}(\lambda)$ has degree 2 with **0 real roots** (complex-conjugate pair; no nontrivial real $O(18)$ FP exists at 2 loops, $\varepsilon = 1$); $\operatorname{Res}_g$ has degree 6 with **2 real $\lambda$-roots** yielding **2** anisotropic real FPs (total: **2** nontrivial real FPs in $\mathbb{R}^2$).
   - **3-loop:** $p_{O(18)}(\lambda)$ has degree 3 with **1 real root** (the $O(18)$ FP); $\operatorname{Res}_g$ has degree 12 with **2 real $\lambda$-roots** yielding **2** anisotropic real FPs (total: **3** nontrivial real FPs in $\mathbb{R}^2$).

   Matched 1-to-1 against dual-number 2D Krawczyk contractions (`rad = 1e-25`) in `flint.arb`, every one of the **5** nontrivial real fixed points in $\mathbb{R}^2$ is certified as either unbounded from below (`margin < 0`) or IR-unstable:

   | Order | $\lambda_*$ | $g_*$ | Stability margin ($\min(u_1+\frac{u_2}{3}, u_1+u_2)$) | Stability eigenvalues ($\partial\beta/\partial(\lambda,g)$) | Verdict |
   |---|---|---|---|---|---|
   | 2-loop | `[0.0143656, 0.0143657]` | `[0.1482360, 0.1482361]` | `[-0.012582, -0.012581]` | `[-2.805989, -2.805988]`, `[1.145156, 1.145157]` | Unbounded + unstable saddle |
   | 2-loop | `[0.0691222, 0.0691223]` | `[-0.3166770, -0.3166769]` | `[-0.028775, -0.028774]` | `[-11.563146, -11.563145]`, `[2.438019, 2.438020]` | Unbounded + unstable saddle |
   | 3-loop | `[0.0383075, 0.0383076]` | `[-0.0000001, 0.0000001]` | `[0.019153, 0.019154]` | `[-0.608871, -0.608870]`, `[1.307372, 1.307373]` | $O(18)$ FP: unstable |
   | 3-loop | `[0.0366666, 0.0366667]` | `[-0.1172111, -0.1172110]` | `[-0.005109, -0.005108]` | `[2.617795, 2.617796] ± i[1.387111, 1.387112]` | Complex IR-stable **but unbounded below** ($u_2 < 0$) |
   | 3-loop | `[0.0014107, 0.0014108]` | `[-0.1580395, -0.1580394]` | `[-0.030903, -0.030902]` | `[-6.676044, -6.676043]`, `[3.136572, 3.136573]` | Unbounded + unstable saddle |

   *Crucial subtlety:* the naive 3-loop fixed point at $(\lambda_*, g_*) \approx (0.03667, -0.11721)$ appears IR-stable in linearized eigenvalues (`Re > 0`), yet lies in the unphysical unbounded-below region $u_1 + u_2 \approx -0.00511 < 0$ (and has $u_2 < 0$, wrong breaking pattern) and is absent at 2 loops—confirming it is a truncation artifact.

5. **Cross-validation of $n^+(3, 4-\varepsilon)$ between [9] and 6-loop Adzhemyan et al. (2022) [7]:**
   Expanding $(\lambda, g, n)$ as formal power series (jets modulo $\varepsilon^5$) in 120-digit `flint.arb` gives an exact implicit Taylor-coefficient calculation without finite differences: at order $\varepsilon^2$, $(\lambda_1, g_1, n_0)$ satisfies $\beta^{(1)} = 0$ and $\det J_1 = 0$ with exact left null vector $u^T J_1 = 0$; contracting $[\varepsilon^3]\beta = 0$ with $u^T$ eliminates $(\lambda_2, g_2)$ and reproduces the closed-form $n_1^+(3)$ identically; solving $[\varepsilon^3](\beta_\lambda, \det J) = (0, 0)$ yields exact $(\lambda_2, g_2)$; and contracting $[\varepsilon^4]\beta = 0$ with $u^T$ eliminates $(\lambda_3, g_3)$ directly (4-loop terms begin at $\mathcal{O}(\varepsilon^5)$ and do not enter $n_2^+(3)$), certifying:
   - $n_0^+(3) = 15 + 8\sqrt{3} \in [28.8564064605, 28.8564064606]$
   - $n_1^+(3) = -15 - \frac{209}{8\sqrt{3}} \in [-30.0832757826, -30.0832757825]$
   - $n_2^+(3) \in [6.556555724988, 6.556555724989]$
   matching Adzhemyan et al. (2022) [7] Sec. 4 (`eq:n_+_m_3`): $n^+(3, 4-\varepsilon) = 28.856 - 30.083\varepsilon + 6.557\varepsilon^2 + 3.406\varepsilon^3 - 0.796\varepsilon^4 - 1.451\varepsilon^5 + \mathcal{O}(\varepsilon^6)$.
   *(Minor source check: for $m=4$, exact $n_0^+(4) = 20 + 2\sqrt{90} \in [38.97366596, 38.97366597]$, matching Table A.5's `38.9737`, whereas Eq. (22) and Appendix A.2 Eq. (30) print `38.975`.)*
   Replicating Adzhemyan et al. (2022) Appendix A.1 Padé triangles (using their convention `M\L` = denominator degree `M`, numerator degree `L`) matches to $\le 4\times 10^{-4}$:
   - Initial series: `[1/3] = 7.2211` (paper `7.2207`), `[2/3] = 7.2101` (`7.2097`), `[1/4] = 7.2098` (`7.2094`).
   - Biased series ($n^+ = 1 + (2-\varepsilon)a$): `[1/3] = 7.3566` (`7.3568`), `[2/3] = 7.2978` (`7.2979`), `[3/2] = 7.2004` (`7.2006`).
   Their final 6-loop estimate is $n^+(3, 3) = 7.230(22) > 3$ (Table 7 of [7], `tab:n_+_final`; five-loop Calabrese–Parruccini [3] gives $7.6(8)$). Note the caveat: this excludes `U_+` in the resummed $\varepsilon$-expansion, assuming smoothness in $d$ and Borel/Padé reliability—it does not rule out a nonperturbative CFT disconnected from $d = 4 - \varepsilon$ [9, 10, 12].

---

## 4. Theorem 3: Exact Watson Integral and Large-$N$/Hartree `O(18)` Critical Coupling

For the `O(18)` Hamiltonian ($u_2 = c = v_6 = 0$), the lattice momentum-space quadratic term is $\sum_q [m_{\mathrm{eff}}^2 - 2\kappa(\cos q_x + \cos q_y + \cos q_z)]|\tilde{\phi}_q|^2 = \frac{1}{2}\sum_q [2(m_{\mathrm{eff}}^2 - 6\kappa) + 4\kappa(3 - \sum_\mu \cos q_\mu)]|\tilde{\phi}_q|^2$, giving $\langle\phi_a^2\rangle = I_W / (4\kappa)$ at criticality $m_{\mathrm{eff}}^2 = 6\kappa_c$, where Watson's triple integral (Glasser–Zucker closed form) is:
$$I_W = \int_{[0,2\pi]^3} \frac{d^3k}{(2\pi)^3} \frac{1}{3 - \cos k_x - \cos k_y - \cos k_z} = \frac{\sqrt{6}}{96\pi^3}\,\Gamma\!\left(\tfrac{1}{24}\right)\Gamma\!\left(\tfrac{5}{24}\right)\Gamma\!\left(\tfrac{7}{24}\right)\Gamma\!\left(\tfrac{11}{24}\right).$$
The self-consistent gap equation $6\kappa_c = 1 + 2u_1 N_{\mathrm{eff}} I_W / (4\kappa_c)$ yields $12\kappa_c^2 - 2\kappa_c - u_1 N_{\mathrm{eff}} I_W = 0$, i.e., $\kappa_c = \frac{1 + \sqrt{1 + 12 u_1 N_{\mathrm{eff}} I_W}}{12}$. Certified 120-digit `flint.arb` evaluation gives:

- $I_W \in [0.505462019717326006, 0.505462019717326007]$
- Large-$N$ ($N_{\mathrm{eff}} = 18, u_1 = 0.5$): $\kappa_c^{\text{large-}N} \in [0.704655278247, 0.704655278248]$ ($\rho_{1,c} \in [3.22793166, 3.22793167]$)
- Hartree ($N_{\mathrm{eff}} = N+2 = 20, u_1 = 0.5$): $\kappa_c^{\text{Hartree}} \in [0.737674829960, 0.737674829961]$
- Exact $\kappa = 0$ single-site `O(18)` integral ($u_1 = 0.5$, via `acb.integral` on $[0,10]$ with tail $< e^{-4900}$): $\langle\phi^2\rangle \in [2.4744576793, 2.4744576794]$, yielding leading high-temperature estimate $\chi_{\mathrm{sym}}(0.10) \approx \langle\phi^2\rangle / (1 - \frac{12\kappa}{N}\langle\phi^2\rangle) \in [2.963294, 2.963295]$ (directly confirming the Monte Carlo coarse measurement $\rho_1 = 2.4810$, $\chi_{\mathrm{sym}} = 2.9835$ at $\kappa = 0.10$).

Both $\kappa_c^{\text{large-}N}$ and $\kappa_c^{\text{Hartree}}$ strictly exceed the Wave-5 fine-scan upper endpoint $\kappa_{\max} = 0.685$ (and $u_2 > 0$ shifts $\kappa_c$ even higher, Section 6).

---

## 5. Theorem 4: Certified `(2+ε)D` `SU(N_f)` PCM Padé–Borel Resummation and Conditional Predictions

In Chen, Cherman & Pisarski (PRL 137, 061903, 2026; arXiv:2603.09977 [12]), the 3D anomaly of $S^1$-compactified massless QCD under $\theta_B \to \theta_B + 2\pi$ (`eq:anomaly_3D`) rules out a single uniform CFT along the critical line $T_c(\theta_B)$ and leaves three minimal scenarios, of which only the conformal-manifold scenario (`SU(N_f)_{θ_B}`) is not disfavored for $N_f \ge 3$. From the 4-loop `(2+ε)D` `SU(N_f)` PCM beta function and 3-loop anomalous dimension (Supplemental Material Sec. S4, `eq:Delta_energy`, `eq:Delta_U`):
$$\mathcal{B}[\Delta_E](\delta) = 2 - \frac{\delta^2}{4} - \frac{\delta^3}{24} - \left(\frac{5}{16} + \frac{9\zeta_3}{4N_f^2}\right)\frac{\delta^4}{24} + \mathcal{O}(\delta^5), \qquad \frac{\mathcal{B}[\Delta_U](\delta)}{1 - N_f^{-2}} = \delta - \frac{\delta^2}{4} + \frac{\delta^3}{12} + \mathcal{O}(\delta^4).$$

Using certified `flint.arb` Padé coefficients, Krawczyk-certified `acb` denominator roots (Vieta-verified), and exact partial-fraction Borel–Laplace integrals ($\int_{0^+ e^{i0^+}}^\infty \frac{e^{-\delta}}{\delta - a}\,d\delta = -e^{-a}(\mathrm{Ei}(a) + i\pi)$ for $a>0$, $e^{|a|}E_1(|a|)$ for $a<0$, and $e^{-a}E_1(-a)$ for complex $a$, cross-checked against direct `acb.integral` along the rotated ray $\delta = t e^{0.25i}$ to $<10^{-10}$), we obtain:

| Observable | Padé | Certified $\mathrm{Re}$ | Certified $|\mathrm{Im}|$ | Positive-real poles | Paper [12] |
|---|---|---:|---:|---|---:|
| $\Delta_E(1)$, $N_f=2$ | `[3/1]` | `[1.63948197, 1.63948198]` | `[0.04982861, 0.04982862]` | `[1.01147313, 1.01147314]` | `1.64±0.05` |
| $\Delta_E(1)$, $N_f=2$ | `[2/2]` | `[1.94306562, 1.94306563]` | `[0.55687970, 0.55687971]` | `[2.16108127, 2.16108128]` | `1.94±0.56` |
| $\Delta_E(1)$, $N_f=2$ | `[1/3]` | `[1.76027235, 1.76027236]` | `[0.00758176, 0.00758177]` | `[0.57737057, 0.57737058]` | `1.76±0.01` |
| **$\Delta_E(1)$, $N_f=3$** | **`[3/1]`** | **`[1.71391073, 1.71391074]`** | **`[0.18138400, 0.18138401]`** | `[1.63128351, 1.63128352]` | `1.71±0.18` |
| **$\Delta_E(1)$, $N_f=3$** | **`[2/2]`** | **`[1.76127113, 1.76127114]`** | **`[0.67223425, 0.67223426]`** | `[2.71350181, 2.71350182]` | `1.76±0.67` |
| **$\Delta_E(1)$, $N_f=3$** | **`[1/3]`** | **`[1.77068604, 1.77068605]`** | **`[0.01661391, 0.01661392]`** | `[0.73945270, 0.73945271]` | `1.77±0.01`\* |
| $\Delta_U(1)/(1-N_f^{-2})$ | `[1/1]` | `[0.6984696015, 0.6984696016]` | `0` (exact) | none | `0.54±0.02`\*\* |
| $\Delta_U(1)/(1-N_f^{-2})$ | `[2/1]` | `[0.7309347532, 0.7309347533]` | `0` (exact) | none | `0.64±0.02`\*\* |
| $\Delta_U(1)/(1-N_f^{-2})$ | `[1/2]` | `[0.7414725876, 0.7414725877]` | `[0.0000323539, 0.0000323540]` | `[15.165, ...]` | `0.67±0.02`\*\* |

*\*Truncated from `0.0166` to `0.01` in Table S1 of [12] (Table S1 $N_f = 4$ `[1/3]` also truncates `1.7755` to `1.77`).*
*\*\*Verified erratum in Supplemental Material Table S3 (`tab:Pade_sums_U`) of [12]: the authors inadvertently pasted the $N_f = 2, 3, 4$ values of $\Delta_U(1)$ (`0.54±0.02, 0.64±0.02, 0.67±0.02`) into the row labeled $\Delta_U(1)/(1-N_f^{-2})$ (and wrote "`[1/1]`, `[2/1]`, and `[2/1]`" on the following text line). The true normalized values `[0.69847, 0.74147]` have envelope `[0.719971, 0.719972] ± [0.021501, 0.021502]`, which upon multiplying by $1 - N_f^{-2}$ reproduces **every single entry** of Table S4 ($N_f = 2\text{--}7$) and PRL Table I ($N_f = 2\text{--}5$) (`0.54, 0.64, 0.67, 0.69, 0.70, 0.71`; for $N_f = 3$, `[0.63997, 0.63998] ± 0.02`).*

(All $N_f = 4, 5$ rows of $\Delta_E(1)$ are also verified in `verify.py` and agree with [12] Table S1 to $\le 0.01$.)

### Conditional 3D Hyperscaling Predictions for $\mathrm{SU}(3)_0$

**Conditional on** the existence of the conjectured 3D $\mathrm{SU}(3)_0$ CFT and the Padé–Borel estimates $\Delta_E \in [1.09, 2.43]$ ($1.76 \pm 0.67$) and $\Delta_U \in [0.62, 0.66]$ ($0.64 \pm 0.02$), exact 3D hyperscaling ($\nu = 1/(3-\Delta_E)$, $\eta = 2\Delta_U - 1$, $\beta = \nu\Delta_U$, $\gamma = \nu(3-2\Delta_U)$, $\alpha = 2-3\nu$, $\delta = (3-\Delta_U)/\Delta_U$) yields outward-rounded intervals:

- Order-parameter scaling: $M \sim |T_\chi - T|^\beta$ with $\beta \in [0.29999, 1.15790]$ (and $M(T_\chi, m_q) \sim m_q^{1/\delta}$ with $\delta \in [3.54545, 3.83871]$).
- Chiral susceptibility scaling: $\chi \sim |T_\chi - T|^{-\gamma}$ with $\gamma \in [0.83034, 3.08772]$; finite-size scaling at $T_\chi$: $M(L) \sim L^{-\beta/\nu}$ with $\beta/\nu = \Delta_U \in [0.61999, 0.66001]$, $\chi(L) \sim L^{\gamma/\nu}$ with $\gamma/\nu = 3 - 2\Delta_U \in [1.67999, 1.76001]$, and anomalous dimension $\eta \in [0.23999, 0.32001]$.
- Correlation length and specific heat: $\nu \in [0.52356, 1.75439]$, $\alpha \in [-3.26316, 0.42932]$.
- Note the sharp diagnostic contrast against standard Landau models: the conjectured $\mathrm{SU}(3)_0$ CFT predicts a **much larger** anomalous dimension $\eta \approx 0.24\text{–}0.32$ (consistent with the rough bootstrap kink $\Delta_U = 0.62 \pm 0.01 \Rightarrow \eta \approx 0.24 \pm 0.02$ cited in [12]) than multi-scalar $O(N)$ or $U(3)\times U(3)$ models ($\eta \sim 0.02\text{–}0.04$).
- Free-fermion anomalon obstruction (Eq. (S2.3) of [12]): matching the $\theta_B = \pi$ anomaly via two $N_f$-flavor free 3D Dirac fermions requires $N_c \equiv 1 \pmod{N_f}$ and $N_c \equiv 1 \pmod 2$; physical $(N_c, N_f) = (3, 3)$ fails since $3 \bmod 3 = 0 \neq 1$.
- For comparison, uncontrolled evaluation of the leading $1/n$ `U(3)×U(3)` formulas of [9] (Sec. 5, Eqs. (5.6)–(5.7)) at $m = n = 3$ yields $\Delta_{\phi,+} \in [0.567547, 0.567548]$, $\Delta_{S,+} \in [1.459620, 1.459621]$, and $\Delta_{\phi,-} \in [0.560042, 0.560043]$ (uncontrolled because $m/n = 1$).

---

## 6. Theorem 5: Solver Code and 16-Shard Lattice-MC Data Audit

### 6.1 Audit of `solve.cpp` (included at repo root; SHA-256 `6999eee3aaa29265f004d93015642f491ff63449a99df8a6343fedab5dd5b41d`, 32,674 B)

`solve.cpp` is included verbatim at the repository root and verified directly on disk by `verify.py` (exact SHA-256, byte count, zero private tokens, and exact Stage-1/Stage-2 RNG seed-formula snippets). The solver simulates the Hamiltonian of Section 2 on 3D cubic lattices $L \in \{8, 12, 16, 20, 24, 32, 40\}$ (periodic BCs) with single-site Metropolis-Hastings plus reflection overrelaxation; the Wave-5 run parameters (overriding `solve.cpp` defaults `k_min=0.08, k_max=0.42, bins=20`) use a 64-point coarse scan ($\kappa \in [0.10, 0.65]$ at $L=8$) and a 32-point fine scan ($\kappa \in [\hat{\kappa}_c - 0.035, \hat{\kappa}_c + 0.035]$) with 4 independent replicas per $\kappa$ and 25 leave-one-out jackknife bins.

- **Verified correct kernels:** `Mat3::norm2`, `Mat3::tr_pdp2`, `Mat3::two_re_det` (cofactor signs verified), `Mat3::re_tr_dag`; Metropolis detailed balance (symmetric proposal, exact 6-neighbor hopping sum `-2*kappa*ReTr(Phi_i^dag nsum)`); reflection overrelaxation (exact involution, Jacobian $1$, exact $\Delta H = 0$ when $u_2 = c = 0$, Metropolis-corrected otherwise); Fourier sign convention in `measure` (`e^{-ik\cdot x}` exact) and second-moment $\xi_L/L = \sqrt{G_0/G_p - 1}/(2L\sin(\pi/L))$; forward-bond-only `e_hop`; leave-one-out jackknife factor $\sqrt{(B-1)/B}$; OpenMP thread safety (local `mt19937_64` per chain, disjoint `layer[j]` writes, no shared mutable state); **exact RNG seed disjointness** (`15360/15360` unique seeds verified across all 16 tasks, 64 coarse + 896 production chains each).
- **Independent-seed validation (Tasks 0 vs 1, exact `O(18)`, $N = 896$ matched pairs):**
  Across all 10 observables (`M`, `M2`, `chi_M`, `chi_sym`, `R4`, `xi_over_L`, `e_hop`, `C_hop`, `rho1`, `aniso_ratio`), $\chi^2/\mathrm{dof} \in [1.0090, 1.0896]$ (rounds to `[1.009, 1.090]`; e.g., `M`: $\bar z = -0.009, \chi^2/\mathrm{dof} = 1.0425$; `chi_M`: $\bar z = -0.044, \chi^2/\mathrm{dof} = 1.0896$; `chi_sym`: $\bar z = -0.013, \chi^2/\mathrm{dof} = 1.0536$; `R4`: $\bar z = -0.052, \chi^2/\mathrm{dof} = 1.0673$; `e_hop`: $\bar z = +0.029, \chi^2/\mathrm{dof} = 1.0090$; `rho1`: $\bar z = +0.005, \chi^2/\mathrm{dof} = 1.0106$), confirming zero OpenMP race conditions and well-calibrated jackknife errors in the ergodic disordered regime.

### 6.2 Five Concrete Audit Findings

1. **A1 (Critical — Finite-volume scan-range miss inference for all 9 tasks with $u_2 \ge 0$):** Tasks 0–5 and 10–12 (both `O(18)` benchmarks and every physical $u_2 > 0$ chiral run) hit the hard coarse-scan ceiling `k_max = 0.65` (or flat-noise `0.63254` in task 5), leaving Stage-2 windows bounded by $\kappa_{\max} \le 0.685$ (`0.6675` in task 5). As a **finite-volume inference** (at $L \le 40$, without thermodynamic extrapolation), every one of these 9 scans displays $R_4(L=40)$ close to Gaussian $10/9 \approx 1.111111$, saturated finite-volume $\xi(\kappa_{\max})$ for $L \in [16, 40]$, and linear $1/\chi_{\mathrm{sym}}$ extrapolation $\kappa_c^{\mathrm{lin}} \approx 0.702\text{–}1.103 > \kappa_{\max}$ (consistent with Watson large-$N$/Hartree $\kappa_c \approx 0.7047\text{–}0.7377$ for $u_2 = 0$, though the thermodynamic transition locations are not established by the archived data).
2. **A2 (Critical — Physics-label inversion in solver README):** The original job documentation labeled tasks 6–9 ($u_2 < 0$) as the "isotropic/diagonal $\Phi \propto I_3$ region". By Theorem 1(1), $u_2 < 0$ favors **rank-1** configurations ($r = \rho_2/\rho_1^2 \to 1$, $\det\Phi = 0$), whereas $u_2 > 0$ favors the QCD isotropic chiral manifold ($r \to 1/3$). Because `aniso_ratio` measures the **local** site-averaged ratio $\langle V^{-1}\sum_x \rho_2(x)\rangle / \langle(V^{-1}\sum_x \rho_1(x))^2\rangle$ rather than the singular values of the spatially averaged order parameter $\bar{\Phi} = V^{-1}\sum_x \Phi_x$, the archived data provide evidence of **local anisotropy** (`aniso_ratio` rising to `0.694–0.889` across the sharp-change brackets for $u_2 < 0$, vs. `0.5838` at $L=40, \kappa_{\max}$ for $u_2 = 2.00$), not a direct determination of global rank.
3. **A3 (Major — Task-specific sharp changes, bimodality in 4/7 tasks, and severe non-ergodicity for $u_2 < 0$):** Across tasks 6–9 and 13–15, `28` production chains hit/near the hard Sokal window cap (`max_lag = 200` measurements $\times$ `meas_every = 10` = `2000` sweeps; $\tau_{\mathrm{int}}(M^2) \ge 1900$) and `62` chains have bin width $< 10\tau_{\mathrm{int}}$ (`0` have $< 2\tau_{\mathrm{int}}$ only because the estimator itself caps at `2000`), so jackknife error bars near the jumps are **severely underestimated**. The bimodality criterion ($\chi_M > 20$, two peaks $> 15\%$ max separated by $\ge 4$ bins, valley $< 50\%$ of smaller peak) flags `27` histograms across **only 4 of the 7** $u_2 < 0$ tasks: task 7 (`5`), task 8 (`7`), task 9 (`14`), and task 15 (`1`), with **`0`** in tasks 6, 13, and 14 (max valley suppression `1433.5×` at task 8, $L=12$, $\kappa=0.588061956$, peaks `2867` and `2993` at bins `3` and `28`, valley `2`). Because the archive lacks equilibration proofs, systematic finite-size scaling (e.g., task 8's single-step $\Delta M_L$ decreases from `1.126` at $L=20$ to `0.939` at $L=24$, `0.761` at $L=32$, and `0.642` at $L=40$), bracket uncertainty analysis, and singular values of $\bar{\Phi}$, we report the $u_2 < 0$ jumps strictly as **task-specific finite-volume evidence of sharp changes and local anisotropy**, rather than established thermodynamic first-order transitions or global rank-1 order. On the high-$\kappa$ side of task 6's jump ($L=40, \kappa = 0.59228$), the ratio check yields $\chi_{\mathrm{sym}}/(VM^2) = 1.00169$.
4. **A4 (Minor — Observable definition & scaling caveats):** `aniso_ratio` accumulates $(V^{-1}\sum_x \rho_1(x))^2$ in the denominator (instead of $V^{-1}\sum_x \rho_1(x)^2$), explaining its approach toward $2/3$ rather than $3/5$ in the disordered Gaussian limit; `chi_M = V\mathrm{Var}(|M|)` differs from `chi_sym = V\langle|M|^2\rangle` by $V\langle M\rangle^2$; and `prod_L` scales as $L^{-1/2}$, reducing sweep count at larger $L$ despite critical slowing down.
5. **A5 (Minor — Benign seed double-offset):** `solve.cpp` adds `task_id * 1000003ULL` in both Stage 1 (line 733) and Stage 2 (lines 773–777); under the Wave-5 launch flag `--seed (89390001 + task_id * 1000003)` (the launch script is omitted from the package because it contains HPC paths/account metadata), `task_id * 1000003` is applied twice, yet all 15,360 seeds remain strictly disjoint.

### 6.3 Complete 16-Shard Summary (`data/results_0..15.json.gz`, 15,425,748 B raw $\to$ 4,117,411 B gzip-9, 0 non-finite, 0 private tokens)

All acceptance rates lie in `[0.3212, 0.4627]`.

**Finite-volume disordered-phase tasks ($u_2 \ge 0$, scan-miss inferences at $L \le 40$):**

| Task | $(u_1, u_2, c, v_6)$ | $\kappa_{\max}$ | $R_4(L=40)$ (vs $10/9$) | $\kappa_c^{\mathrm{lin}}$ ($1/\chi_{\mathrm{sym}}$) | $\xi(\kappa_{\max})$ at $L = 16,20,24,32,40$ |
|---:|---|---:|---:|---:|---|
| 0 | $(0.50, 0.00, 0, 0)$ | `0.6850` | `1.110461 ± 0.000135` | `0.7019` | `3.558, 3.596, 3.599, 3.579, 3.591` |
| 1 | $(0.50, 0.00, 0, 0)$ | `0.6850` | `1.111014 ± 0.000135` | `0.7019` | `3.555, 3.596, 3.587, 3.599, 3.594` |
| 2 | $(0.50, 0.25, 0, 0)$ | `0.6850` | `1.111120 ± 0.000137` | `0.7648` | `1.407, 1.401, 1.402, 1.402, 1.462` |
| 3 | $(0.50, 0.50, 0, 0)$ | `0.6850` | `1.111029 ± 0.000132` | `0.8250` | `1.020, 1.032, 1.038, 1.040, 1.025` |
| 4 | $(0.50, 1.00, 0, 0)$ | `0.6850` | `1.111195 ± 0.000138` | `0.9256` | `0.756, 0.750, 0.789, 0.750, 0.691` |
| 5 | $(0.50, 2.00, 0, 0)$ | `0.6675` | `1.111000 ± 0.000135` | `1.1034` | `0.529, 0.541, 0.539, 0.532, 0.335` |
| 10 | $(0.50, 0.50, 0.01, 0.01)$ | `0.6850` | `1.111062 ± 0.000136` | `0.8415` | `0.966, 0.961, 0.980, 0.980, 0.926` |
| 11 | $(0.50, 0.50, 0.05, 0.01)$ | `0.6850` | `1.110906 ± 0.000134` | `0.8380` | `0.975, 0.984, 0.949, 0.977, 0.991` |
| 12 | $(0.50, 0.50, 0.10, 0.01)$ | `0.6850` | `1.111117 ± 0.000137` | `0.8399` | `0.964, 0.969, 0.985, 0.954, 0.969` |

**Sharp-jump / local-anisotropy tasks ($u_2 < 0$, finite-volume $L \le 40$; bimodality criterion flags 4/7 tasks):**

| Task | $(u_1, u_2, c, v_6)$ | $\Delta M_{L=40}$ | Bracket $[\kappa_1, \kappa_2]$ | $R_{4,\max}$ | $\chi_{M,\max}$ | $C_{\mathrm{hop},\max}$ | $\tau_{\mathrm{int},\max}$ | `bim` | `τ≥1900` | `b<10τ` | local `aniso` | $A$ |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 6 | $(0.50, -0.25, 0, 0)$ | `0.399` | `[0.5900, 0.5923]` | `1.219` | `44.9` | `11.1` | `619.5` | `0` | `0` | `4` | `0.687→0.694` | `-0.0000` |
| 7 | $(0.50, -0.40, 0, 0)$ | `1.641` | `[0.4681, 0.4704]` | `2.901` | `6748.0` | `17843.9` | `1975.6` | `5` | `5` | `7` | `0.765→0.889` | `0.0000` |
| 8 | $(0.80, -0.60, 0, 0)$ | `0.642` | `[0.5948, 0.5971]` | `4.219` | `10439.9` | `13535.3` | `1985.0` | `7` | `4` | `12` | `0.801→0.851` | `-0.0000` |
| 9 | $(1.00, -0.80, 0, 0)$ | `1.117` | `[0.6097, 0.6120]` | `7.391` | `26353.0` | `47207.5` | `1989.2` | `14` | `17` | `21` | `0.780→0.881` | `0.0000` |
| 13 | $(0.80, -0.60, 0.01, 0.01)$ | `0.878` | `[0.6404, 0.6427]` | `1.360` | `17.7` | `19.7` | `1173.7` | `0` | `0` | `6` | `0.737→0.787` | `0.0026` |
| 14 | $(0.80, -0.60, 0.05, 0.01)$ | `0.877` | `[0.6404, 0.6427]` | `1.357` | `2756.6` | `1646.7` | `1946.3` | `0` | `1` | `6` | `0.737→0.786` | `0.0131` |
| 15 | $(0.80, -0.60, 0.10, 0.01)$ | `0.877` | `[0.6404, 0.6427]` | `1.628` | `279.8` | `155.6` | `1910.7` | `1` | `1` | `6` | `0.737→0.786` | `0.0262` |

*(For tasks 13–15, the local average $A \propto c$ linearly across the shared $L=40$ sharp-jump bracket `[0.6404, 0.6427]` with $\Delta M_{L=40} \approx 0.877\text{--}0.878$, finite-volume behavior consistent with the sharp change being driven primarily by the $u_2 = -0.60$ coupling rather than the small $c$ term; thermodynamic transition locations, order, and global rank of $\bar{\Phi}$ are not established by these scans.)*

---

## 7. Honest Limits and Open Question

1. This package does **not** settle PC-008939: it neither proves nor disproves the existence of a unitary 3D $\mathrm{SU}(3)_0$ CFT with an exactly marginal baryon-density operator, nor does it prove whether continuum massless $N_f = 3$ QCD undergoes a second-order or weakly first-order transition.
2. The Wave-5 classical LGW simulation does **not** contain 4D gauge fields, fermions, or the $\theta_B$-periodicity 't Hooft anomaly. Its finite-volume scans ($L \le 40$) appear to fall short of the transition for all 9 $u_2 \ge 0$ tasks (finite-volume inference), and its $u_2 < 0$ sharp jumps lack equilibration proofs, systematic finite-size scaling, bracket uncertainty analysis, and singular values of $\bar{\Phi}$ (with the bimodality criterion flagging only 4 of the 7 $u_2 < 0$ tasks). A follow-up `u_2 > 0` LGW scan would require $\kappa \in [0.68, 1.35]$ with adaptive histogram reweighting / multicanonical updates.
3. The `(2+ε)D` Padé–Borel estimates carry large uncontrolled systematic uncertainties in extrapolating to $\varepsilon = 1$ (especially $\Delta_E = 1.76 \pm 0.67$, whose positive-real Borel poles produce wide $\pm 0.67$ imaginary ambiguities).
4. The 6-loop $\varepsilon$-expansion result $n^+(3,3) = 7.230(22) > 3$ [7] rests on Borel–Padé resummation smoothness assumptions in $d$, and does not exclude nonperturbative CFTs disconnected from $d = 4 - \varepsilon$.

---

## 8. Verification and Tamper Tests

Running `sh verify.sh` (Python 3 + `flint` 0.9.0, 120 dps, zero network access) verifies Theorems 1–5 (including `1 - 6*k_MF == m_c^2` and global shape comparison, `O(18)` $[\varepsilon^2]$–$[\varepsilon^4]$ $\beta_\lambda$ residuals and jet cross-check against `_ks_betas_arb`, exact $\mathbb{R}^2$ Sylvester-resultant root counts, and exact jet-based $n_2^+(3)$), `solve.cpp` SHA-256/byte count/privacy/seed formulas on disk, all 16 archive SHA-256 checksums, zero private tokens, zero non-finite entries, exact RNG disjointness, and **11/11 rejected tamper tests**: `T1` (coercivity sign inversion), `T2` (mutated tensor invariant $a = 96/26$), `T3` (false `O(18)` stability claim), `T4` (corrupted Padé coefficient in $\Delta_E$ `[2/2]`), `T5` (corrupted Watson integral $I_W + 10^{-12}$), `T6` (1-byte flip in `data/results_0.json.gz`), `T7` (injected fake $R_4 = 0.99$ in task 0), `T8` (asserting the erratum `0.54` in Table S3 of [12]), `T9` (wrong sign $\kappa_{\mathrm{MF}} = (1 + m_c^2)/6$ caught by the Hamiltonian check), `T10` (1-byte flip in `solve.cpp`), and `T11` (omitting `-(N+8)*l2^2` in the `O(18)` $[\varepsilon^4]\beta_\lambda = 0$ solve for $\lambda_3$).

---

## References

1. R. D. Pisarski and F. Wilczek, *Remarks on the chiral phase transition in chromodynamics*, Phys. Rev. D **29**, 338–341 (1984), [doi:10.1103/PhysRevD.29.338](https://doi.org/10.1103/PhysRevD.29.338).
2. A. Butti, A. Pelissetto, and E. Vicari, *On the nature of the finite-temperature transition in QCD*, JHEP **08** (2003) 029, [arXiv:hep-ph/0307036](https://arxiv.org/abs/hep-ph/0307036), [doi:10.1088/1126-6708/2003/08/029](https://doi.org/10.1088/1126-6708/2003/08/029).
3. P. Calabrese and P. Parruccini, *Five-loop $\varepsilon$ expansion for $U(n)\times U(m)$ models: finite-temperature phase transition in light QCD*, JHEP **05** (2004) 018, [arXiv:hep-ph/0403140](https://arxiv.org/abs/hep-ph/0403140), [doi:10.1088/1126-6708/2004/05/018](https://doi.org/10.1088/1126-6708/2004/05/018).
4. A. Pelissetto and E. Vicari, *Relevance of the axial anomaly at the finite-temperature chiral transition in QCD*, Phys. Rev. D **88**, 105018 (2013), [arXiv:1309.5446](https://arxiv.org/abs/1309.5446), [doi:10.1103/PhysRevD.88.105018](https://doi.org/10.1103/PhysRevD.88.105018).
5. F. Cuteri, O. Philipsen, and A. Sciarra, *On the order of the QCD chiral phase transition for different numbers of quark flavours*, JHEP **11** (2021) 141, [arXiv:2107.12739](https://arxiv.org/abs/2107.12739), [doi:10.1007/JHEP11(2021)141](https://doi.org/10.1007/JHEP11(2021)141).
6. L. Dini, P. Hegde, F. Karsch, A. Lahiri, C. Schmidt, and S. Sharma, *Chiral phase transition in three-flavor QCD from lattice QCD*, Phys. Rev. D **105**, 034510 (2022), [arXiv:2111.12599](https://arxiv.org/abs/2111.12599), [doi:10.1103/PhysRevD.105.034510](https://doi.org/10.1103/PhysRevD.105.034510).
7. L. T. Adzhemyan, E. V. Ivanova, M. V. Kompaniets, A. Kudlis, and A. I. Sokolov, *Six-loop $\varepsilon$ expansion of three-dimensional $U(n)\times U(m)$ models*, Nucl. Phys. B **975**, 115680 (2022), [arXiv:2104.12195](https://arxiv.org/abs/2104.12195), [doi:10.1016/j.nuclphysb.2022.115680](https://doi.org/10.1016/j.nuclphysb.2022.115680).
8. G. Fejős, *Second-order chiral phase transition in three-flavor quantum chromodynamics?*, Phys. Rev. D **105**, L071506 (2022), [arXiv:2201.07909](https://arxiv.org/abs/2201.07909), [doi:10.1103/PhysRevD.105.L071506](https://doi.org/10.1103/PhysRevD.105.L071506).
9. S. R. Kousvos and A. Stergiou, *CFTs with $U(m)\times U(n)$ global symmetry in 3D and the chiral phase transition of QCD*, SciPost Phys. **15**, 075 (2023), [arXiv:2209.02837](https://arxiv.org/abs/2209.02837), [doi:10.21468/SciPostPhys.15.2.075](https://doi.org/10.21468/SciPostPhys.15.2.075).
10. G. Fejős and T. Hatsuda, *Order of the $SU(N_f)\times SU(N_f)$ chiral transition via the functional renormalization group*, Phys. Rev. D **110**, 016021 (2024), [arXiv:2404.00554](https://arxiv.org/abs/2404.00554), [doi:10.1103/PhysRevD.110.016021](https://doi.org/10.1103/PhysRevD.110.016021).
11. A. D'Ambrosio, M. Fromm, R. Kaiser, and O. Philipsen, *On the nature of the QCD chiral phase transition with imaginary chemical potential*, Eur. Phys. J. C **86**, 859 (2026), [arXiv:2512.15418](https://arxiv.org/abs/2512.15418), [doi:10.1140/epjc/s10052-026-15947-y](https://doi.org/10.1140/epjc/s10052-026-15947-y).
12. S. Chen, A. Cherman, and R. D. Pisarski, *Does hot QCD have a conformal manifold in the chiral limit?*, Phys. Rev. Lett. **137**, 061903 (2026), [arXiv:2603.09977](https://arxiv.org/abs/2603.09977), [doi:10.1103/nvtc-jw59](https://doi.org/10.1103/nvtc-jw59).
13. Y. Zhang, Y. Aoki, J. Goswami, S. Hashimoto, I. Kanamori, T. Kaneko, and Y. Nakamura, *QCD phase diagram for three-flavor Möbius domain-wall fermions*, Phys. Rev. D **114**, 074514 (2026), [arXiv:2606.28086](https://arxiv.org/abs/2606.28086), [doi:10.1103/dfrh-vxwm](https://doi.org/10.1103/dfrh-vxwm).
