# Audit and Verification Log — PC-008939

- **Date:** 2026-12-21
- **Duplicate check:** Live GitHub issue search on `OpenRSI-Foundation/physics-commons` returned `total_count: 0` for `8939`, `PC-8939`, and `PC-008939`. Local `accepted.json` archives across rounds 3–7 contained zero PC-8939 entries.
- **Primary sources read directly (arXiv `.tex` + Crossref HTTP 200 DOIs):**
  - `2107.12739` (Cuteri, Philipsen, Sciarra, JHEP 11 (2021) 141)
  - `2209.02837` (Kousvos & Stergiou, SciPost Phys. 15, 075 (2023)) + ancillary files listed
  - `2512.15418` (D'Ambrosio, Fromm, Kaiser, Philipsen, EPJC 86, 859 (2026))
  - `2603.09977` (Chen, Cherman, Pisarski, PRL 137, 061903 (2026)) + Supplemental Material
  - `2606.28086` (Zhang et al., PRD 114, 074514 (2026))
  - `2104.12195` (Adzhemyan et al., Nucl. Phys. B 975, 115680 (2022))
  - `2201.07909` (Fejős, PRD 105, L071506 (2022))
  - `2404.00554` (Fejős & Hatsuda, PRD 110, 016021 (2024))
  - `2111.12599` (Dini et al., PRD 105, 034510 (2022))
  - `hep-ph/0307036` (Butti, Pelissetto, Vicari, JHEP 08 (2003) 029)
  - `hep-ph/0403140` (Calabrese & Parruccini, JHEP 05 (2004) 018)
  - `1309.5446` (Pelissetto & Vicari, PRD 88, 105018 (2013)) — Crossref HTTP 200
  - Pisarski & Wilczek, PRD 29, 338 (1984) — Crossref HTTP 200 (pre-arXiv)
- **Solver & HPC data audit:**
  - Audited `solve.cpp` (32,674 B, SHA-256 `6999eee3aaa29265f004d93015642f491ff63449a99df8a6343fedab5dd5b41d`): verified `Mat3`, detailed balance, overrelaxation involution, Fourier convention, jackknife variance, OpenMP thread safety, and `15360/15360` disjoint RNG seeds.
  - Caught 5 audit findings (initial wording superseded by Revision 1 below): (A1) `k_max = 0.65` boundary miss on all 9 $u_2 \ge 0$ tasks (confirmed by $R_4 \approx 10/9$, saturated $\xi$, and exact Watson-integral large-$N$/Hartree $\kappa_c$); (A2) README physics-label inversion ($u_2 < 0$ is rank-1, not isotropic $\Phi \propto I_3$); (A3) strong first-order coexistence and non-ergodicity on all 7 $u_2 < 0$ tasks (28 chains with $\tau_{\text{int}} \ge 1900$, 62 with bin width $< 10\tau_{\text{int}}$, 27 bimodal histograms with $\chi_M > 20$); (A4) `aniso_ratio` denominator volume-averaging and $L^{-1/2}$ sweep scaling; (A5) benign double-offset of `task_id * 1000003` in RNG seed.
  - Archived all 16 JSON shards deterministically (`gzip -9`, `mtime=0`, empty filename): 15,425,748 B raw $\to$ 4,117,411 B gzip-9 (3.75× ratio). Zero private tokens.
- **Issues resolved during verification build:**
  1. Converted `flint.arb` `man_exp()` `fmpz` outputs to Python `int` before constructing `Fraction` for exact outward rounding.
  2. Replaced `arb.__pow__` with explicit multiplication inside `_ks_betas_arb` and `Dual.__pow__` to avoid `nan` on interval balls containing zero ($g = [0 \pm 10^{-25}]$ at the 3-loop `O(18)` FP).
  3. Corrected `python-flint` `expint` argument order to `acb(z).expint(acb(s))` ($E_s(z)$), cross-checked against direct `acb.integral` along $\delta = t e^{0.25i}$.
  4. Corrected Adzhemyan et al. (2022) Padé table orientation (`M\L` = denominator \ numerator).
  5. Synced exact SHA-256 digests from `manifest.json` after fixing a 1-character copy typo in task 1.
  6. Added explicit descriptive assertion messages for tamper tests `T3`, `T7`, and `T8`.
- **Source errata discovered and documented:**
  - `arXiv:2603.09977` Supplemental Material Table S3 (`tab:Pade_sums_U`) prints `0.54±0.02, 0.64±0.02, 0.67±0.02` instead of the normalized values `[1/1]=0.69847, [2/1]=0.73093, [1/2]=0.74147`; Table S1 `Nf=3 [1/3]` truncates `0.0166` to `0.01`, and `Nf=4 [1/3]` truncates `1.7755` to `1.77`.
  - `arXiv:2104.12195` Eq. (22) (and Appendix A.2 Eq. (30)) prints `38.975` for $n_0^+(4)$ whereas exact $20+2\sqrt{90} = 38.9737$ (used in Table A.5).
- **Referee revision round (2026-12-21):**
  - Fixed 5 citation/numeric defects flagged by independent referee review: `arXiv:2104.12195` `Eq. (27)` $\to$ `Eq. (22)` (and `Eq. (30)` in App. A.2) and `Table 1` $\to$ `Table 7` (`tab:n_+_final`); `arXiv:2603.09977` `Eq. S2.1` $\to$ `Eq. (S2.3)`; `README.md` `chi^2/dof` range `[1.009, 1.089]` $\to$ `[1.0090, 1.0896]` (now printing all 10 observables in `verify.py`); and bimodal valley suppression `up to 800×` $\to$ `up to 1433.5×` (`min(peak1, peak2)/valley_min` at task 8, $L=12$, $\kappa=0.588061956$).
  - Applied minor cleanups: clarified Table S4 (`Nf=2–7`) vs PRL Table I (`Nf=2–5`); added Table S1 `Nf=4 [1/3]` truncation note; changed `"every real zero"` $\to$ `"every nontrivial real zero"` in `proof.md`; updated `KS 2023 Eqs. (5.6)–(5.7)` and `[0, 60]` comments in `verify.py`; tightened `z_cert` radius to `|y - z| + sqrt(2) * q_fac * r_rad`; softened `"proof"` $\to$ `"strong numerical evidence"` for rank-1 first-order behavior across the 7 $u_2 < 0$ tasks in `README.md` and `candidate.json`.
- **Final status:** `sh verify.sh > check_output.txt` exit `0`, byte-exact replay, `139/139` bracketed intervals strictly ordered (`lo < hi` in arbitrary-precision `Decimal`), `9/9` tamper tests rejected.
- **Revision 1 (2026-12-22, addressing `issuecomment-7962552170`):**
  1. **Theorem 1 (`kappa_MF` sign fix, Hamiltonian check, global coexistence):** Corrected `k_mf = (1 + mc2)/6` $\to$ `(1 - mc2)/6` across tasks 10–15 (task 12 `[0.16657407, 0.16657408]`, task 15 `[0.16656378, 0.16656379]`, $v_6 = 0$ benchmark `[0.16656378, 0.16656379]`), propagated through `proof.md`, `README.md`, `candidate.json`, `verify.py`, and `check_output.txt`; added direct Hamiltonian check `1 - 6*k_MF == m_c^2` and complex $3\times 3$ matrix evaluations; proved global minimality of isotropic coexistence over all $\mathbb{C}^{3\times 3}$ singular-value shapes for all coercive $c > 0, v_6 \ge 0$ potentials (tasks 10–15); fixed `proof.md` task 13–15 `aniso_ratio` upper end `0.826` $\to$ `0.787`; added tamper test `T9_kappa_MF_sign_error`.
  2. **Theorem 2 (exact jet $n_2^+(3)$, complete $\mathbb{R}^2$ root count, 1-loop scope):** Replaced the $\varepsilon = 10^{-20}$ finite-difference calculation of $n_2^+(3)$ with an exact formal power-series (jet mod $\varepsilon^5$) implicit Taylor-coefficient calculation in 120-digit `flint.arb` (`[6.556555724988, 6.556555724989]`); added exact univariate `arb` Sylvester-resultant + conjugation-symmetric 1D Krawczyk + Vieta completeness proofs over all of $\mathbb{R}^2$ (2L: `0` nontrivial real $O(18)$ + `2` anisotropic = `2`; 3L: `1` real $O(18)$ + `2` anisotropic = `3`; total `5` matched 1-to-1 to the 2D Krawczyk enclosures); restricted the 1-loop non-existence statement to the anisotropic ($g \neq 0$) $U_\pm$ pair (verifying Gaussian `(0, 0)` and $O(18)$ `(1/26, 0)` remain real).
  3. **Theorem 5 (finite-volume scoping):** Reframed all 9 $u_2 \ge 0$ scan misses as finite-volume inferences ($L \le 40$) and all 7 $u_2 < 0$ jumps as task-specific finite-volume evidence of sharp changes and **local** anisotropy (`aniso_ratio` is site-averaged, not singular values of $\bar{\Phi}$); added per-task `bim`, `tau>=1900`, and `bin<10*tau` counts in `verify.py` and `proof.md` explicitly showing the bimodality criterion flags only `4/7` $u_2 < 0$ tasks (`7, 8, 9, 15`; `0` in `6, 13, 14`). No edits to `data/` or `trace/`.
  4. Re-ran `sh verify.sh` twice (exit `0`, byte-identical, saved to `check_output.txt`; `139/139` strictly ordered intervals `lo < hi`; `9/9` tamper tests rejected).
