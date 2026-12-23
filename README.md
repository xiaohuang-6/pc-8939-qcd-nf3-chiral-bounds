# PC-008939: Universality class of a continuous three-flavor QCD chiral transition (partial result)

This package provides a rigorous analytical, computer-assisted (`flint.arb`, 120-digit outward-rounded interval arithmetic), and forensic numerical audit package addressing **PC-008939** (*Universality class of a continuous three-flavor QCD chiral transition*).

## Claim Type and Scope

- **Claim type:** `partial_result` (the continuum $N_f = 3$ chiral-transition universality class remains genuinely **open** across the 2021–2026 primary literature, including Cuteri–Philipsen–Sciarra 2021, Kousvos–Stergiou 2023, Fejős–Hatsuda 2024, D'Ambrosio et al. 2026, Chen–Cherman–Pisarski 2026, and Zhang et al. 2026).
- **What is proved/certified here:**
  1. **Theorem 1 (LGW Matrix Invariants, Coercivity, and Global Mean-Field Coexistence):** Exact singular-value anisotropy bound $\frac{1}{3} \le \rho_2/\rho_1^2 \le 1$, sharp conditioned determinant bound $|D| \le 2\rho_1^{3/2} f(r)$ with $f(1)=0$, coercivity verification for all 16 lattice-MC parameter sets, exact Wishart ($3/5$, $2/3$) and Gaussian Binder ($10/9$) benchmarks, and certified global mean-field first-order coexistence enclosures for tasks 10–15 ($c > 0, v_6 = 0.01$, $\kappa_{\mathrm{MF}} = (1 - m_c^2)/6$ verified against the Hamiltonian $1 - 6\kappa_{\mathrm{MF}} = m_c^2$ and proved globally minimal across all $\mathbb{C}^{3\times 3}$ singular-value shapes; e.g., task 12 $\kappa_{\mathrm{MF}} \in [0.16657407, 0.16657408]$; refuting the $u_2 < 0$ README label inversion and showing $c = 0, u_2 < 0$ first-order transitions are absent in mean field).
  2. **Theorem 2 (`U(3)×U(3)` Tensor Algebra, `O(18)` Instability, and 3-/6-Loop $n^+(3,d)$):** Explicit 18-dimensional basis verification of all six Kousvos–Stergiou (2023) group-theory invariants ($a=96/25$, $b=8/5$, $e^u h_u = 440/51$, $e^u f_u{}^v h_v = 16/3$, $\mathcal{A}=256/625$, $c=-1596/125$), exact 1-loop complex-FP proof restricted to the anisotropic $U_\pm$ pair ($R_{nn} = 8(3-n^2) < 0$ for all $n \ge 2$; Gaussian and unstable $O(18)$ remain real), certified 1/2/3-loop $O(18)$ instability ($\lambda_3 \in [-0.0048040460, -0.0048040459]$, $[\varepsilon^2]$–$[\varepsilon^4]$ $\beta_\lambda$ residuals verified to contain $0$, $\omega_g^{(1)} = -7/13$, $\omega_g^{(3)} \in [-0.02514500, -0.02514499]$, $\omega_g|_{\varepsilon=1} \in [-0.678764, -0.678763]$ at 3 loops), exact Sylvester-resultant $\mathbb{R}^2$ root count (`2` nontrivial real FPs at 2L, `3` at 3L) and Krawczyk-certified classification of all five naive unresummed 2-loop/3-loop real fixed points at $\varepsilon=1, m=n=3$ (none is both IR-stable and bounded below), exact formal power-series (jet mod $\varepsilon^5$) implicit Taylor-coefficient calculation of $n_2^+(3) \in [6.556555724988, 6.556555724989]$ matching Adzhemyan et al. (2022), and replication of the 6-loop Padé tables yielding $n^+(3,3) = 7.230(22) > 3$.
  3. **Theorem 3 (Exact Watson Integral & Large-$N$/Hartree `O(18)` $\kappa_c$):** Closed-form Glasser–Zucker evaluation of $I_W \in [0.505462019717326006, 0.505462019717326007]$, exact `O(18)` ($u_1 = 0.5$) critical-coupling benchmarks $\kappa_c^{\text{large-}N} \in [0.704655278247, 0.704655278248]$ and $\kappa_c^{\text{Hartree}} \in [0.737674829960, 0.737674829961]$ (both strictly above the Monte Carlo upper scan boundary $\kappa_{\max} = 0.685$), plus certified $\kappa = 0$ single-site expectation $\langle\phi^2\rangle \in [2.4744576793, 2.4744576794]$.
  4. **Theorem 4 (Certified `(2+ε)D` `SU(N_f)` PCM Padé–Borel Resummation & Conditional Scaling):** Exact rational/ball verification of all Borel–Padé approximants from Chen–Cherman–Pisarski (PRL 137, 061903, 2026; arXiv:2603.09977), reproducing $\Delta_E(1)$ ($N_f=2..5$) and $\Delta_U(1)$ ($N_f=2..7$), **identifying and correcting the copy-paste typo in Supplemental Material Table S3** (where `0.54, 0.64, 0.67` were printed instead of `[1/1]=0.69847`, `[2/1]=0.73093`, `[1/2]=0.74147`), propagating conditional 3D hyperscaling intervals for $\mathrm{SU}(3)_0$ ($\nu \in [0.52356, 1.75439]$, $\eta \in [0.23999, 0.32001]$, $\beta \in [0.29999, 1.15790]$, $\gamma \in [0.83034, 3.08772]$, $\alpha \in [-3.26316, 0.42932]$, $\delta \in [3.54545, 3.83871]$), verifying the $(N_c,N_f)=(3,3)$ free-fermion anomalon obstruction, and synthesizing the four competing universality scenarios (including the fate of axial $U(1)_A$ breaking).
  5. **Theorem 5 (Solver & 16-Shard Lattice-MC Data Audit):** Line-by-line audit of `solve.cpp` (included at repo root and verified on disk by `verify.py`: 32,674 B, SHA-256 `6999eee3...b41d`, 0 private tokens, seed formulas matched), RNG seed disjointness (`15360/15360` unique seeds under the Wave-5 `--seed=89390001+tid*1000003` launch convention), SHA-256 and schema verification of all 16 deterministically gzipped shards (`data/results_0..15.json.gz`, 15.43 MB raw $\to$ 4.12 MB gzip-9, 1,024 coarse + 14,336 production runs, 0 non-finite values, 0 private tokens), independent-seed `O(18)` validation (Tasks 0 vs 1, $N=896$ pairs, $\chi^2/\text{dof} \in [1.0090, 1.0896]$), finite-volume inference ($L \le 40$) that all 9 $u_2 \ge 0$ scans stayed in the disordered regime ($\kappa_{\max} \le 0.685$, $R_4(L=40) \approx 10/9$, saturated $\xi$, $\kappa_c^{\text{lin}} > \kappa_{\max}$), task-specific finite-volume evidence of sharp changes and local anisotropy (not global rank or established thermodynamic first-order transitions) across the 7 $u_2 < 0$ tasks with severe non-ergodicity (`28` chains hitting $\tau_{\text{int}} \ge 1900$, `62` chains with bin width $< 10\tau_{\text{int}}$, `27` bimodal histograms with $\chi_M > 20$ across **only 4/7 tasks**: 7, 8, 9, and 15; $R_4$ up to `7.391`, $C_{\text{hop}}$ up to `47207.5`), and `11/11` tamper tests rejected.

## Package Contents

- `README.md` — this overview
- `proof.md` — complete proofs, derivations, solver/data audit tables, and literature synthesis
- `verify.py` — self-contained verification script (Python stdlib + `python-flint`)
- `verify.sh` — runner (`sh verify.sh`)
- `check_output.txt` — exact stdout of `sh verify.sh` (exit `0`, byte-exact deterministic replay)
- `log.md` — concise verification and audit log
- `candidate.json` — machine-readable summary and SHA-256 manifest
- `solve.cpp` — audited C++ lattice Monte Carlo solver (verified on disk against `SOLVER_CPP_SHA256` and `SOLVER_CPP_BYTES`)
- `data/results_0.json.gz` … `data/results_15.json.gz` — deterministic (`mtime=0`) gzip-9 archives of all 16 lattice-MC shards

## Reproducing Verification

```sh
sh verify.sh
```

Expected exit code: `0`, matching `check_output.txt` byte-for-byte. Requires Python 3 with `python-flint` (`flint` 0.9.0 tested). No network access or external files are required.

## Reproduction and provenance

Run `sh verify.sh` in this directory. The recorded output is in [check_output.txt](check_output.txt). The derivation is in [proof.md](proof.md) and the research summary in [log.md](log.md).

[Timestamped research trajectory](trace/events.jsonl) includes the recoverable research tool calls, their outputs and final verification. Each row is one pair. Timestamps are in UTC. Earlier screening results need not be part of the proof. Event names beginning with A refer to Antigravity and C to Codex. The last row records a fresh run of the packaged check. Failed attempts are retained where logged. The source harness may have truncated output. External works may be represented by their locators. Private conversation, internal reasoning, unrelated operations, local identifiers and access details are excluded or redacted. Historical commands depend on session state and should not be executed.

Original text and data are offered under CC BY 4.0 and original code under Apache-2.0. External sources remain subject to their own terms.
