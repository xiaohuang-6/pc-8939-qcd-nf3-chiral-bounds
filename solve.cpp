// 3D U(3)_L x U(3)_R / SU(3)_L x SU(3)_R Landau-Ginzburg-Wilson Matrix Model
// Lattice Monte Carlo solver for PC-008939:
//   "Universality class of a continuous three-flavor QCD chiral transition"
//
// Hamiltonian on a 3D simple cubic lattice of volume V = L^3 (periodic BCs):
//   H = -2 * kappa * sum_<x,y> Re Tr(Phi_x^dagger Phi_y)
//       + sum_x [ Tr(Phi_x^dagger Phi_x)
//               + u1 * (Tr(Phi_x^dagger Phi_x))^2
//               + u2 * Tr((Phi_x^dagger Phi_x)^2)
//               - c  * (det Phi_x + det Phi_x^dagger)
//               + v6 * (Tr(Phi_x^dagger Phi_x))^3 ]
//
// Order parameter: 3x3 complex matrix Phi_x (18 real components per site).
//   - c = 0, u2 = 0: exact O(18) symmetry (benchmark universality class)
//   - c = 0, u2 != 0: U(3)_L x U(3)_R chiral matrix model
//   - c > 0: SU(3)_L x SU(3)_R with explicit U(1)_A axial anomaly (cubic det term)
//
// Build:
//   g++ -O3 -march=native -fopenmp -std=c++17 solve.cpp -o solve

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>

static constexpr double PI = 3.1415926535897932384626433832795;

// 3x3 complex matrix stored as 18 doubles: re[9], im[9] in row-major order.
struct Mat3 {
    double re[9];
    double im[9];

    inline void zero() {
        for (int i = 0; i < 9; ++i) { re[i] = 0.0; im[i] = 0.0; }
    }

    inline double norm2() const {
        double s = 0.0;
        for (int i = 0; i < 9; ++i) s += re[i] * re[i] + im[i] * im[i];
        return s;
    }

    // Tr((Phi^dagger Phi)^2) = sum_{i,j} |(Phi^dagger Phi)_{ij}|^2
    inline double tr_pdp2() const {
        double sum = 0.0;
        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 3; ++j) {
                double ar = 0.0, ai = 0.0;
                for (int k = 0; k < 3; ++k) {
                    int ik = k * 3 + i; // Phi^dagger_{ik} = conj(Phi_{ki})
                    int kj = k * 3 + j; // Phi_{kj}
                    // conj(a) * b = (ar*br + ai*bi) + i(ar*bi - ai*br)
                    ar += re[ik] * re[kj] + im[ik] * im[kj];
                    ai += re[ik] * im[kj] - im[ik] * re[kj];
                }
                sum += ar * ar + ai * ai;
            }
        }
        return sum;
    }

    // 2 * Re(det Phi) = det Phi + det Phi^dagger
    inline double two_re_det() const {
        auto cmul_re = [&](int a, int b) { return re[a] * re[b] - im[a] * im[b]; };
        auto cmul_im = [&](int a, int b) { return re[a] * im[b] + im[a] * re[b]; };

        // Cofactors for row 0: (4,8)-(5,7), (5,6)-(3,8), (3,7)-(4,6)
        double c0r = cmul_re(4, 8) - cmul_re(5, 7);
        double c0i = cmul_im(4, 8) - cmul_im(5, 7);
        double c1r = cmul_re(5, 6) - cmul_re(3, 8);
        double c1i = cmul_im(5, 6) - cmul_im(3, 8);
        double c2r = cmul_re(3, 7) - cmul_re(4, 6);
        double c2i = cmul_im(3, 7) - cmul_im(4, 6);

        double d_re = (re[0] * c0r - im[0] * c0i)
                    + (re[1] * c1r - im[1] * c1i)
                    + (re[2] * c2r - im[2] * c2i);
        return 2.0 * d_re;
    }

    // |det Phi|^2
    inline double abs2_det() const {
        auto cmul_re = [&](int a, int b) { return re[a] * re[b] - im[a] * im[b]; };
        auto cmul_im = [&](int a, int b) { return re[a] * im[b] + im[a] * re[b]; };
        double c0r = cmul_re(4, 8) - cmul_re(5, 7);
        double c0i = cmul_im(4, 8) - cmul_im(5, 7);
        double c1r = cmul_re(5, 6) - cmul_re(3, 8);
        double c1i = cmul_im(5, 6) - cmul_im(3, 8);
        double c2r = cmul_re(3, 7) - cmul_re(4, 6);
        double c2i = cmul_im(3, 7) - cmul_im(4, 6);
        double dr = (re[0] * c0r - im[0] * c0i) + (re[1] * c1r - im[1] * c1i) + (re[2] * c2r - im[2] * c2i);
        double di = (re[0] * c0i + im[0] * c0r) + (re[1] * c1i + im[1] * c1r) + (re[2] * c2i + im[2] * c2r);
        return dr * dr + di * di;
    }

    inline double re_tr_dag(const Mat3& other) const {
        double s = 0.0;
        for (int i = 0; i < 9; ++i) s += re[i] * other.re[i] + im[i] * other.im[i];
        return s;
    }
};

struct Params {
    double u1 = 0.5;
    double u2 = 0.0;
    double c  = 0.0;
    double v6 = 0.0;
    double kappa = 0.16;
};

inline double local_potential(const Mat3& phi, const Params& p, double& n2_out, double& pdp2_out, double& det2_out) {
    double n2 = phi.norm2();
    double pdp2 = (p.u2 != 0.0) ? phi.tr_pdp2() : 0.0;
    double d2 = (p.c != 0.0) ? phi.two_re_det() : 0.0;
    n2_out = n2;
    pdp2_out = pdp2;
    det2_out = d2;
    double v = n2 + p.u1 * n2 * n2;
    if (p.u2 != 0.0) v += p.u2 * pdp2;
    if (p.c  != 0.0) v -= p.c * d2;
    if (p.v6 != 0.0) v += p.v6 * n2 * n2 * n2;
    return v;
}

inline double local_potential_only(const Mat3& phi, const Params& p) {
    double n2, pdp2, d2;
    return local_potential(phi, p, n2, pdp2, d2);
}

struct ObservableAccum {
    double n = 0.0;
    double sum_M = 0.0, sum_M2 = 0.0, sum_M4 = 0.0;
    double sum_G0 = 0.0, sum_Gp = 0.0;
    double sum_ehop = 0.0, sum_ehop2 = 0.0;
    double sum_rho1 = 0.0, sum_rho2 = 0.0, sum_rho1sq = 0.0;
    double sum_A = 0.0, sum_A2 = 0.0;
    double sum_det2 = 0.0;
    double sum_accept = 0.0;
    double n_sweeps_acc = 0.0;

    void add_bin(const ObservableAccum& o) {
        n += o.n;
        sum_M += o.sum_M; sum_M2 += o.sum_M2; sum_M4 += o.sum_M4;
        sum_G0 += o.sum_G0; sum_Gp += o.sum_Gp;
        sum_ehop += o.sum_ehop; sum_ehop2 += o.sum_ehop2;
        sum_rho1 += o.sum_rho1; sum_rho2 += o.sum_rho2; sum_rho1sq += o.sum_rho1sq;
        sum_A += o.sum_A; sum_A2 += o.sum_A2;
        sum_det2 += o.sum_det2;
        sum_accept += o.sum_accept; n_sweeps_acc += o.n_sweeps_acc;
    }
};

struct DerivedObs {
    double M, M2, chi_M, chi_sym, R4, xi_over_L;
    double e_hop, C_hop, rho1, aniso_ratio;
    double A, chi_A, abs2_det, accept_rate;
};

inline DerivedObs compute_derived(const ObservableAccum& a, int L) {
    double V = static_cast<double>(L) * L * L;
    double inv = (a.n > 0.0) ? (1.0 / a.n) : 0.0;
    DerivedObs d{};
    d.M = a.sum_M * inv;
    d.M2 = a.sum_M2 * inv;
    double M4 = a.sum_M4 * inv;
    d.chi_M = V * std::max(0.0, d.M2 - d.M * d.M);
    d.chi_sym = a.sum_G0 * inv;
    d.R4 = (d.M2 > 1e-30) ? (M4 / (d.M2 * d.M2)) : 0.0;
    double G0 = a.sum_G0 * inv;
    double Gp = a.sum_Gp * inv;
    if (Gp > 1e-30 && G0 > Gp) {
        double s = std::sin(PI / static_cast<double>(L));
        d.xi_over_L = std::sqrt(G0 / Gp - 1.0) / (2.0 * s * static_cast<double>(L));
    } else {
        d.xi_over_L = 0.0;
    }
    d.e_hop = a.sum_ehop * inv;
    double eh2 = a.sum_ehop2 * inv;
    d.C_hop = V * std::max(0.0, eh2 - d.e_hop * d.e_hop);
    d.rho1 = a.sum_rho1 * inv;
    double r1sq = a.sum_rho1sq * inv;
    double r2 = a.sum_rho2 * inv;
    d.aniso_ratio = (r1sq > 1e-30) ? (r2 / r1sq) : 0.0;
    d.A = a.sum_A * inv;
    double A2 = a.sum_A2 * inv;
    d.chi_A = V * std::max(0.0, A2 - d.A * d.A);
    d.abs2_det = a.sum_det2 * inv;
    d.accept_rate = (a.n_sweeps_acc > 0.0) ? (a.sum_accept / a.n_sweeps_acc) : 0.0;
    return d;
}

struct PointResult {
    int L = 0;
    double kappa = 0.0;
    int therm_sweeps = 0;
    int prod_sweeps = 0;
    int meas_every = 1;
    int n_bins = 0;
    double step_size = 0.0;
    DerivedObs mean{};
    DerivedObs err{};
    double tau_int_M2 = 1.0;
    std::vector<int> hist_M;
    double hist_M_min = 0.0, hist_M_max = 1.0;
};

struct Lattice {
    int L;
    int V;
    std::vector<Mat3> phi;
    std::vector<int> xp, xm, yp, ym, zp, zm;
    std::vector<double> cos_k, sin_k;

    explicit Lattice(int L_) : L(L_), V(L_ * L_ * L_), phi(V),
        xp(V), xm(V), yp(V), ym(V), zp(V), zm(V), cos_k(L_), sin_k(L_) {
        for (int z = 0; z < L; ++z) {
            for (int y = 0; y < L; ++y) {
                for (int x = 0; x < L; ++x) {
                    int idx = (z * L + y) * L + x;
                    xp[idx] = (z * L + y) * L + ((x + 1) % L);
                    xm[idx] = (z * L + y) * L + ((x + L - 1) % L);
                    yp[idx] = (z * L + ((y + 1) % L)) * L + x;
                    ym[idx] = (z * L + ((y + L - 1) % L)) * L + x;
                    zp[idx] = (((z + 1) % L) * L + y) * L + x;
                    zm[idx] = (((z + L - 1) % L) * L + y) * L + x;
                }
            }
        }
        for (int k = 0; k < L; ++k) {
            double ang = 2.0 * PI * k / static_cast<double>(L);
            cos_k[k] = std::cos(ang);
            sin_k[k] = std::sin(ang);
        }
    }

    void init_random(std::mt19937_64& rng, double amp = 0.3) {
        std::normal_distribution<double> nd(0.0, amp);
        for (int i = 0; i < V; ++i) {
            for (int c = 0; c < 9; ++c) {
                phi[i].re[c] = nd(rng);
                phi[i].im[c] = nd(rng);
            }
        }
    }

    inline void neighbor_sum(int i, Mat3& s) const {
        const Mat3 &a = phi[xp[i]], &b = phi[xm[i]],
                   &c = phi[yp[i]], &d = phi[ym[i]],
                   &e = phi[zp[i]], &f = phi[zm[i]];
        for (int k = 0; k < 9; ++k) {
            s.re[k] = a.re[k] + b.re[k] + c.re[k] + d.re[k] + e.re[k] + f.re[k];
            s.im[k] = a.im[k] + b.im[k] + c.im[k] + d.im[k] + e.im[k] + f.im[k];
        }
    }

    // One full Metropolis sweep (updating every site once). Returns acceptance rate.
    double metropolis_sweep(const Params& p, double step, std::mt19937_64& rng) {
        std::uniform_real_distribution<double> u01(0.0, 1.0);
        std::uniform_real_distribution<double> usym(-step, step);
        int accepted = 0;
        const double two_k = 2.0 * p.kappa;

        for (int i = 0; i < V; ++i) {
            Mat3 nsum;
            neighbor_sum(i, nsum);
            Mat3& cur = phi[i];
            double old_pot = local_potential_only(cur, p);
            double old_hop = -two_k * cur.re_tr_dag(nsum);

            Mat3 prop;
            for (int k = 0; k < 9; ++k) {
                prop.re[k] = cur.re[k] + usym(rng);
                prop.im[k] = cur.im[k] + usym(rng);
            }
            double new_pot = local_potential_only(prop, p);
            double new_hop = -two_k * prop.re_tr_dag(nsum);

            double dH = (new_pot + new_hop) - (old_pot + old_hop);
            if (dH <= 0.0 || u01(rng) < std::exp(-dH)) {
                cur = prop;
                ++accepted;
            }
        }
        return static_cast<double>(accepted) / static_cast<double>(V);
    }

    // Exact microcanonical reflection overrelaxation for the O(18) benchmark (u2 == 0, c == 0)
    // and Metropolis-corrected reflection about the local neighbor sum for general (u2, c).
    void overrelax_sweep(const Params& p, std::mt19937_64& rng) {
        const double two_k = 2.0 * p.kappa;
        const bool exact_o18 = (p.u2 == 0.0 && p.c == 0.0);
        std::uniform_real_distribution<double> u01(0.0, 1.0);

        for (int i = 0; i < V; ++i) {
            Mat3 nsum;
            neighbor_sum(i, nsum);
            double ns2 = nsum.norm2();
            if (ns2 < 1e-24) continue;
            Mat3& cur = phi[i];
            double proj = cur.re_tr_dag(nsum) / ns2;
            Mat3 prop;
            double scale = 2.0 * proj;
            for (int k = 0; k < 9; ++k) {
                prop.re[k] = scale * nsum.re[k] - cur.re[k];
                prop.im[k] = scale * nsum.im[k] - cur.im[k];
            }
            if (exact_o18) {
                // Preserves norm2 and re_tr_dag(nsum) identically: dH == 0.
                cur = prop;
            } else {
                double dH = local_potential_only(prop, p) - local_potential_only(cur, p);
                if (dH <= 0.0 || u01(rng) < std::exp(-dH)) {
                    cur = prop;
                }
            }
        }
    }

    // Measure observables on current configuration.
    void measure(const Params& p, double& M_out, double& G0_out, double& Gp_out,
                 double& ehop_out, double& rho1_out, double& rho2_out,
                 double& A_out, double& det2_out) const {
        double sum_re[9] = {}, sum_im[9] = {};
        double fx_c_re[9] = {}, fx_c_im[9] = {}, fx_s_re[9] = {}, fx_s_im[9] = {};
        double fy_c_re[9] = {}, fy_c_im[9] = {}, fy_s_re[9] = {}, fy_s_im[9] = {};
        double fz_c_re[9] = {}, fz_c_im[9] = {}, fz_s_re[9] = {}, fz_s_im[9] = {};

        double hop_sum = 0.0;
        double r1_sum = 0.0, r2_sum = 0.0, r1sq_sum = 0.0;
        double A_sum = 0.0, d2_sum = 0.0;

        for (int z = 0; z < L; ++z) {
            double cz = cos_k[z], sz = sin_k[z];
            for (int y = 0; y < L; ++y) {
                double cy = cos_k[y], sy = sin_k[y];
                for (int x = 0; x < L; ++x) {
                    int idx = (z * L + y) * L + x;
                    double cx = cos_k[x], sx = sin_k[x];
                    const Mat3& m = phi[idx];

                    double n2 = 0.0;
                    for (int k = 0; k < 9; ++k) {
                        double rr = m.re[k], ii = m.im[k];
                        n2 += rr * rr + ii * ii;
                        sum_re[k] += rr; sum_im[k] += ii;
                        // e^{-i k.x} * (rr + i ii) = (rr cos + ii sin) + i(ii cos - rr sin)
                        fx_c_re[k] += rr * cx; fx_c_im[k] += ii * cx;
                        fx_s_re[k] += rr * sx; fx_s_im[k] += ii * sx;
                        fy_c_re[k] += rr * cy; fy_c_im[k] += ii * cy;
                        fy_s_re[k] += rr * sy; fy_s_im[k] += ii * sy;
                        fz_c_re[k] += rr * cz; fz_c_im[k] += ii * cz;
                        fz_s_re[k] += rr * sz; fz_s_im[k] += ii * sz;
                    }
                    r1_sum += n2;
                    r1sq_sum += n2 * n2;
                    r2_sum += m.tr_pdp2();
                    A_sum += m.two_re_det();
                    d2_sum += m.abs2_det();

                    // Forward bonds only (+x, +y, +z) so each bond counted once
                    hop_sum += m.re_tr_dag(phi[xp[idx]])
                             + m.re_tr_dag(phi[yp[idx]])
                             + m.re_tr_dag(phi[zp[idx]]);
                }
            }
        }

        double G0 = 0.0;
        for (int k = 0; k < 9; ++k) G0 += sum_re[k] * sum_re[k] + sum_im[k] * sum_im[k];
        G0 /= static_cast<double>(V);

        auto mode_power = [&](const double* cr, const double* ci, const double* sr, const double* si) {
            double s = 0.0;
            for (int k = 0; k < 9; ++k) {
                double re_p = cr[k] + si[k];
                double im_p = ci[k] - sr[k];
                s += re_p * re_p + im_p * im_p;
            }
            return s;
        };
        double Gp = (mode_power(fx_c_re, fx_c_im, fx_s_re, fx_s_im)
                   + mode_power(fy_c_re, fy_c_im, fy_s_re, fy_s_im)
                   + mode_power(fz_c_re, fz_c_im, fz_s_re, fz_s_im)) / (3.0 * static_cast<double>(V));

        double invV = 1.0 / static_cast<double>(V);
        G0_out = G0;
        Gp_out = Gp;
        M_out = std::sqrt(G0 * invV);
        ehop_out = -hop_sum / (3.0 * static_cast<double>(V));
        rho1_out = r1_sum * invV;
        rho2_out = r2_sum * invV;
        // Store mean of local rho1^2 via caller? We track rho1^2 in caller.
        (void)r1sq_sum;
        A_out = A_sum * invV;
        det2_out = d2_sum * invV;
    }
};

// Estimate integrated autocorrelation time via Sokal's windowing on M^2 time series.
static double estimate_tau_int(const std::vector<double>& x) {
    size_t N = x.size();
    if (N < 32) return 1.0;
    double mean = 0.0;
    for (double v : x) mean += v;
    mean /= static_cast<double>(N);
    double var = 0.0;
    for (double v : x) { double d = v - mean; var += d * d; }
    var /= static_cast<double>(N);
    if (var < 1e-30) return 1.0;

    size_t max_lag = std::min(N / 4, static_cast<size_t>(200));
    double tau = 0.5;
    for (size_t t = 1; t <= max_lag; ++t) {
        double cov = 0.0;
        for (size_t i = 0; i < N - t; ++i) cov += (x[i] - mean) * (x[i + t] - mean);
        double rho = (cov / static_cast<double>(N - t)) / var;
        if (rho <= 0.0) break;
        tau += rho;
        if (static_cast<double>(t) >= 6.0 * tau) break;
    }
    return std::max(0.5, tau);
}

static PointResult run_point(const Params& p, int L, int therm_sweeps, int prod_sweeps,
                             int meas_every, int n_bins, uint64_t seed) {
    std::mt19937_64 rng(seed);
    Lattice lat(L);
    lat.init_random(rng, 0.25);

    double step = 0.35;
    int tune_iters = std::min(therm_sweeps / 2, 400);
    int tune_chunk = std::max(10, tune_iters / 10);
    int done_therm = 0;
    while (done_therm < tune_iters) {
        double acc_sum = 0.0;
        int n = std::min(tune_chunk, tune_iters - done_therm);
        for (int s = 0; s < n; ++s) {
            acc_sum += lat.metropolis_sweep(p, step, rng);
            lat.overrelax_sweep(p, rng);
        }
        done_therm += n;
        double acc = acc_sum / n;
        if (acc < 0.38) step *= 0.85;
        else if (acc > 0.52) step *= 1.15;
        step = std::clamp(step, 0.005, 5.0);
    }
    for (int s = done_therm; s < therm_sweeps; ++s) {
        lat.metropolis_sweep(p, step, rng);
        lat.overrelax_sweep(p, rng);
    }

    int total_meas = std::max(n_bins, prod_sweeps / std::max(1, meas_every));
    int meas_per_bin = std::max(1, total_meas / n_bins);
    int actual_bins = total_meas / meas_per_bin;
    std::vector<ObservableAccum> bins(actual_bins);
    std::vector<double> m2_series;
    m2_series.reserve(std::min(total_meas, 20000));
    std::vector<double> m_hist_samples;
    m_hist_samples.reserve(std::min(total_meas, 20000));

    for (int b = 0; b < actual_bins; ++b) {
        ObservableAccum& acc = bins[b];
        for (int m = 0; m < meas_per_bin; ++m) {
            double a_sum = 0.0;
            for (int s = 0; s < meas_every; ++s) {
                a_sum += lat.metropolis_sweep(p, step, rng);
                lat.overrelax_sweep(p, rng);
            }
            double M, G0, Gp, ehop, r1, r2, A, d2;
            lat.measure(p, M, G0, Gp, ehop, r1, r2, A, d2);
            double M2 = M * M;
            acc.n += 1.0;
            acc.sum_M += M;
            acc.sum_M2 += M2;
            acc.sum_M4 += M2 * M2;
            acc.sum_G0 += G0;
            acc.sum_Gp += Gp;
            acc.sum_ehop += ehop;
            acc.sum_ehop2 += ehop * ehop;
            acc.sum_rho1 += r1;
            acc.sum_rho1sq += r1 * r1;
            acc.sum_rho2 += r2;
            acc.sum_A += A;
            acc.sum_A2 += A * A;
            acc.sum_det2 += d2;
            acc.sum_accept += a_sum;
            acc.n_sweeps_acc += static_cast<double>(meas_every);

            if (m2_series.size() < 20000) {
                m2_series.push_back(M2);
                m_hist_samples.push_back(M);
            }
        }
    }

    ObservableAccum total;
    for (const auto& b : bins) total.add_bin(b);

    PointResult res;
    res.L = L;
    res.kappa = p.kappa;
    res.therm_sweeps = therm_sweeps;
    res.prod_sweeps = actual_bins * meas_per_bin * meas_every;
    res.meas_every = meas_every;
    res.n_bins = actual_bins;
    res.step_size = step;
    res.mean = compute_derived(total, L);
    res.tau_int_M2 = estimate_tau_int(m2_series) * meas_every;

    // Leave-one-out jackknife errors
    if (actual_bins >= 2) {
        std::vector<DerivedObs> jk(actual_bins);
        for (int b = 0; b < actual_bins; ++b) {
            ObservableAccum sub = total;
            sub.n -= bins[b].n;
            sub.sum_M -= bins[b].sum_M; sub.sum_M2 -= bins[b].sum_M2; sub.sum_M4 -= bins[b].sum_M4;
            sub.sum_G0 -= bins[b].sum_G0; sub.sum_Gp -= bins[b].sum_Gp;
            sub.sum_ehop -= bins[b].sum_ehop; sub.sum_ehop2 -= bins[b].sum_ehop2;
            sub.sum_rho1 -= bins[b].sum_rho1; sub.sum_rho1sq -= bins[b].sum_rho1sq;
            sub.sum_rho2 -= bins[b].sum_rho2;
            sub.sum_A -= bins[b].sum_A; sub.sum_A2 -= bins[b].sum_A2;
            sub.sum_det2 -= bins[b].sum_det2;
            sub.sum_accept -= bins[b].sum_accept; sub.n_sweeps_acc -= bins[b].n_sweeps_acc;
            jk[b] = compute_derived(sub, L);
        }
        auto jk_err = [&](auto getter) {
            double m = 0.0;
            for (int b = 0; b < actual_bins; ++b) m += getter(jk[b]);
            m /= static_cast<double>(actual_bins);
            double s = 0.0;
            for (int b = 0; b < actual_bins; ++b) {
                double d = getter(jk[b]) - m;
                s += d * d;
            }
            return std::sqrt((static_cast<double>(actual_bins - 1) / actual_bins) * s);
        };
        res.err.M = jk_err([](const DerivedObs& d) { return d.M; });
        res.err.M2 = jk_err([](const DerivedObs& d) { return d.M2; });
        res.err.chi_M = jk_err([](const DerivedObs& d) { return d.chi_M; });
        res.err.chi_sym = jk_err([](const DerivedObs& d) { return d.chi_sym; });
        res.err.R4 = jk_err([](const DerivedObs& d) { return d.R4; });
        res.err.xi_over_L = jk_err([](const DerivedObs& d) { return d.xi_over_L; });
        res.err.e_hop = jk_err([](const DerivedObs& d) { return d.e_hop; });
        res.err.C_hop = jk_err([](const DerivedObs& d) { return d.C_hop; });
        res.err.rho1 = jk_err([](const DerivedObs& d) { return d.rho1; });
        res.err.aniso_ratio = jk_err([](const DerivedObs& d) { return d.aniso_ratio; });
        res.err.A = jk_err([](const DerivedObs& d) { return d.A; });
        res.err.chi_A = jk_err([](const DerivedObs& d) { return d.chi_A; });
        res.err.abs2_det = jk_err([](const DerivedObs& d) { return d.abs2_det; });
    }

    // Order parameter histogram (32 bins) for bimodality / first-order check
    if (!m_hist_samples.empty()) {
        double mn = *std::min_element(m_hist_samples.begin(), m_hist_samples.end());
        double mx = *std::max_element(m_hist_samples.begin(), m_hist_samples.end());
        if (mx <= mn) mx = mn + 1e-6;
        const int n_h = 32;
        res.hist_M.assign(n_h, 0);
        res.hist_M_min = mn;
        res.hist_M_max = mx;
        double inv_w = n_h / (mx - mn);
        for (double v : m_hist_samples) {
            int idx = static_cast<int>((v - mn) * inv_w);
            idx = std::clamp(idx, 0, n_h - 1);
            res.hist_M[idx]++;
        }
    }
    return res;
}

static void write_json(const std::string& path,
                       int task_id,
                       const Params& base_p,
                       double kappa_c_est,
                       double elapsed_sec,
                       const std::string& status,
                       const std::vector<PointResult>& coarse,
                       const std::vector<PointResult>& prod) {
    std::string tmp_path = path + ".tmp";
    std::ofstream out(tmp_path);
    if (!out) {
        std::cerr << "ERROR: cannot open " << tmp_path << "\n";
        return;
    }
    out << std::setprecision(10);
    auto dump_pt = [&](const PointResult& r, bool with_hist) {
        out << "    {\"L\": " << r.L
            << ", \"kappa\": " << r.kappa
            << ", \"therm\": " << r.therm_sweeps
            << ", \"prod\": " << r.prod_sweeps
            << ", \"bins\": " << r.n_bins
            << ", \"step\": " << r.step_size
            << ", \"accept\": " << r.mean.accept_rate
            << ", \"tau_int_M2\": " << r.tau_int_M2
            << ", \"M\": " << r.mean.M << ", \"M_err\": " << r.err.M
            << ", \"M2\": " << r.mean.M2 << ", \"M2_err\": " << r.err.M2
            << ", \"chi_M\": " << r.mean.chi_M << ", \"chi_M_err\": " << r.err.chi_M
            << ", \"chi_sym\": " << r.mean.chi_sym << ", \"chi_sym_err\": " << r.err.chi_sym
            << ", \"R4\": " << r.mean.R4 << ", \"R4_err\": " << r.err.R4
            << ", \"xi_over_L\": " << r.mean.xi_over_L << ", \"xi_over_L_err\": " << r.err.xi_over_L
            << ", \"e_hop\": " << r.mean.e_hop << ", \"e_hop_err\": " << r.err.e_hop
            << ", \"C_hop\": " << r.mean.C_hop << ", \"C_hop_err\": " << r.err.C_hop
            << ", \"rho1\": " << r.mean.rho1 << ", \"rho1_err\": " << r.err.rho1
            << ", \"aniso_ratio\": " << r.mean.aniso_ratio << ", \"aniso_ratio_err\": " << r.err.aniso_ratio
            << ", \"A\": " << r.mean.A << ", \"A_err\": " << r.err.A
            << ", \"chi_A\": " << r.mean.chi_A << ", \"chi_A_err\": " << r.err.chi_A
            << ", \"abs2_det\": " << r.mean.abs2_det << ", \"abs2_det_err\": " << r.err.abs2_det;
        if (with_hist && !r.hist_M.empty()) {
            out << ", \"hist_M_min\": " << r.hist_M_min
                << ", \"hist_M_max\": " << r.hist_M_max
                << ", \"hist_M\": [";
            for (size_t i = 0; i < r.hist_M.size(); ++i) {
                if (i) out << ",";
                out << r.hist_M[i];
            }
            out << "]";
        }
        out << "}";
    };

    out << "{\n";
    out << "  \"problem\": \"PC-008939\",\n";
    out << "  \"model\": \"3D_U3xU3_SU3xSU3_LGW_matrix\",\n";
    out << "  \"task_id\": " << task_id << ",\n";
    out << "  \"status\": \"" << status << "\",\n";
    out << "  \"elapsed_sec\": " << elapsed_sec << ",\n";
    out << "  \"omp_threads\": " << omp_get_max_threads() << ",\n";
    out << "  \"params\": {\n";
    out << "    \"u1\": " << base_p.u1 << ", \"u2\": " << base_p.u2
        << ", \"c\": " << base_p.c << ", \"v6\": " << base_p.v6 << "\n";
    out << "  },\n";
    out << "  \"kappa_c_est_coarse\": " << kappa_c_est << ",\n";
    out << "  \"coarse_scan\": [\n";
    for (size_t i = 0; i < coarse.size(); ++i) {
        if (i) out << ",\n";
        dump_pt(coarse[i], false);
    }
    out << "\n  ],\n";
    out << "  \"production\": [\n";
    for (size_t i = 0; i < prod.size(); ++i) {
        if (i) out << ",\n";
        dump_pt(prod[i], true);
    }
    out << "\n  ]\n";
    out << "}\n";
    out.close();
    std::rename(tmp_path.c_str(), path.c_str());
}

static std::vector<int> parse_int_list(const std::string& s) {
    std::vector<int> v;
    std::stringstream ss(s);
    std::string item;
    while (std::getline(ss, item, ',')) {
        if (!item.empty()) v.push_back(std::stoi(item));
    }
    return v;
}

int main(int argc, char** argv) {
    Params base;
    int task_id = 0;
    std::string out_path = "results_0.json";
    std::vector<int> sizes = {8, 12, 16, 20, 24, 32};
    double k_min = 0.08, k_max = 0.42;
    int n_coarse = 64;
    int n_fine = 32;
    double half_width = 0.035;
    int coarse_therm = 1500, coarse_prod = 6000, coarse_meas = 3;
    int prod_therm = 6000, prod_prod = 48000, prod_meas = 6;
    int n_bins = 20;
    int n_replicas = 4;
    uint64_t seed_base = 89390001ULL;

    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto need = [&](const char* name) {
            if (i + 1 >= argc) { std::cerr << "Missing value for " << name << "\n"; std::exit(1); }
            return std::string(argv[++i]);
        };
        if (a == "--task-id") task_id = std::stoi(need("--task-id"));
        else if (a == "--out") out_path = need("--out");
        else if (a == "--u1") base.u1 = std::stod(need("--u1"));
        else if (a == "--u2") base.u2 = std::stod(need("--u2"));
        else if (a == "--c") base.c = std::stod(need("--c"));
        else if (a == "--v6") base.v6 = std::stod(need("--v6"));
        else if (a == "--sizes") sizes = parse_int_list(need("--sizes"));
        else if (a == "--k-min") k_min = std::stod(need("--k-min"));
        else if (a == "--k-max") k_max = std::stod(need("--k-max"));
        else if (a == "--n-coarse") n_coarse = std::stoi(need("--n-coarse"));
        else if (a == "--n-fine") n_fine = std::stoi(need("--n-fine"));
        else if (a == "--half-width") half_width = std::stod(need("--half-width"));
        else if (a == "--coarse-therm") coarse_therm = std::stoi(need("--coarse-therm"));
        else if (a == "--coarse-prod") coarse_prod = std::stoi(need("--coarse-prod"));
        else if (a == "--prod-therm") prod_therm = std::stoi(need("--prod-therm"));
        else if (a == "--prod-prod") prod_prod = std::stoi(need("--prod-prod"));
        else if (a == "--prod-meas") prod_meas = std::stoi(need("--prod-meas"));
        else if (a == "--bins") n_bins = std::stoi(need("--bins"));
        else if (a == "--replicas") n_replicas = std::stoi(need("--replicas"));
        else if (a == "--seed") seed_base = std::stoull(need("--seed"));
        else { std::cerr << "Unknown arg: " << a << "\n"; return 1; }
    }

    auto t0 = std::chrono::steady_clock::now();
    std::cout << "PC-008939 3D U(3)xU(3)/SU(3)xSU(3) LGW Monte Carlo | task=" << task_id
              << " u1=" << base.u1 << " u2=" << base.u2 << " c=" << base.c << " v6=" << base.v6
              << " threads=" << omp_get_max_threads() << std::endl;

    // Stage 1: Coarse kappa scan on smallest lattice size to bracket pseudo-critical kappa_c
    int L_coarse = sizes.front();
    std::vector<PointResult> coarse_results(n_coarse);
    #pragma omp parallel for schedule(dynamic, 1)
    for (int i = 0; i < n_coarse; ++i) {
        Params p = base;
        p.kappa = (n_coarse > 1)
            ? (k_min + (k_max - k_min) * static_cast<double>(i) / static_cast<double>(n_coarse - 1))
            : 0.5 * (k_min + k_max);
        uint64_t seed = seed_base + static_cast<uint64_t>(task_id) * 1000003ULL + i * 7919ULL;
        coarse_results[i] = run_point(p, L_coarse, coarse_therm, coarse_prod, coarse_meas, n_bins, seed);
    }

    // Locate pseudo-critical kappa_c from peak of chi_M (chiral susceptibility)
    int best_idx = 0;
    double best_chi = -1.0;
    for (int i = 0; i < n_coarse; ++i) {
        if (std::isfinite(coarse_results[i].mean.chi_M) && coarse_results[i].mean.chi_M > best_chi) {
            best_chi = coarse_results[i].mean.chi_M;
            best_idx = i;
        }
    }
    double kappa_c_est = coarse_results[best_idx].kappa;
    double t_c = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::cout << "Stage 1 complete (" << t_c << "s): L=" << L_coarse
              << " kappa_c_est=" << kappa_c_est << " chi_M_peak=" << best_chi << std::endl;

    std::vector<PointResult> prod_results;
    write_json(out_path, task_id, base, kappa_c_est, t_c, "running_stage2", coarse_results, prod_results);

    // Stage 2: High-statistics multi-size FSS around kappa_c_est
    double fine_min = std::max(0.01, kappa_c_est - half_width);
    double fine_max = kappa_c_est + half_width;
    for (int L : sizes) {
        int n_jobs = n_fine * n_replicas;
        // Scale sweeps modestly for larger L to balance runtime and critical slowing down
        double L_scale = std::sqrt(static_cast<double>(sizes.front()) / static_cast<double>(L));
        int therm_L = std::max(2000, static_cast<int>(prod_therm * (0.7 + 0.3 * L / sizes.front())));
        int prod_L  = std::max(4000, static_cast<int>(prod_prod * L_scale));

        std::vector<PointResult> layer(n_jobs);
        #pragma omp parallel for schedule(dynamic, 1)
        for (int j = 0; j < n_jobs; ++j) {
            int ik = j / n_replicas;
            int ir = j % n_replicas;
            Params p = base;
            p.kappa = (n_fine > 1)
                ? (fine_min + (fine_max - fine_min) * static_cast<double>(ik) / static_cast<double>(n_fine - 1))
                : kappa_c_est;
            uint64_t seed = seed_base + 50000000ULL
                          + static_cast<uint64_t>(task_id) * 1000003ULL
                          + static_cast<uint64_t>(L) * 10007ULL
                          + static_cast<uint64_t>(j) * 7919ULL
                          + static_cast<uint64_t>(ir) * 104729ULL;
            layer[j] = run_point(p, L, therm_L, prod_L, prod_meas, n_bins, seed);
        }
        prod_results.insert(prod_results.end(), layer.begin(), layer.end());
        double t_now = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "Stage 2 finished L=" << L << " (" << n_jobs << " chains, elapsed=" << t_now << "s)" << std::endl;
        write_json(out_path, task_id, base, kappa_c_est, t_now, "running_stage2", coarse_results, prod_results);
    }

    double t_end = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    write_json(out_path, task_id, base, kappa_c_est, t_end, "completed", coarse_results, prod_results);
    std::cout << "DONE in " << t_end << "s -> " << out_path << std::endl;
    return 0;
}
