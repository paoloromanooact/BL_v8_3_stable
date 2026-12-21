/* Equation (8), dynamo fit D-L (docs/PROTOCOL_EQ8_D_L_DRAFT.md): unscented Kalman quasi-likelihood and latent simulator
 * for the reduced Babcock-Leighton model with the note's Eqs. (1)-(2) on the BL source:
 *   s   = alpha_eff * b,  alpha_eff = alpha0 / (1 + q b^2 + r bdot^2)   (r = 0: form 1, Eq. 1; r > 0: form 2, Eq. 2)
 *   da/dt = -s_d - a / tau_a + sig xi         (s_d: source after an Erlang chain of n stages, mean T_BL)
 *   db/dt = omega a_d - b / tau_b             (a_d: poloidal after an Erlang chain of n stages, mean T_Om)
 *   bdot  = omega a_d - b / tau_b             (evaluated on the state: no derivative of the data)
 * Sign convention of the data (protocol rev. 4): bdot = +Omega a and da/dt = -k b + ... (MWO SINDy S0-S25, M-AQ); this is
 * rev. 3 with a -> -a, same dynamics of b and same characteristic equation.
 * Observations: b_obs = b + u_b + e_b;  a_obs = c_j a + u_a + e_a  (u: OU discrepancies, c_j: static block scales).
 * State x = (a, b, s_1..s_n, g_1..g_n, u_b, u_a, c_0..c_{J-1}). Sequential scalar updates (b first, then a).
 * Build: gcc -O2 -shared -fPIC -o eq8_dl_filter.so eq8_dl_filter.c -lm
 */
#include <math.h>
#include <string.h>

#define NMAX 8
#define MMAX 40
#define BIGB 200.0
#define BIGA 50.0

enum { AL0, OMG, TA, TB, TBL, TOM, Q_, R_, SIG, SB, LB, SA, LA, SIGB, NPAR };

/* deterministic drift of the dynamical part y = (a, b, s_1..s_n, g_1..g_n), dimension 2 + 2n */
static void drift(const double *p, int n, const double *y, double *dy) {
    double a = y[0], b = y[1];
    const double *s = y + 2, *g = y + 2 + n;
    double bdot = p[OMG] * g[n - 1] - b / p[TB];
    double alpha = p[AL0] / (1.0 + p[Q_] * b * b + p[R_] * bdot * bdot);
    double ks = n / p[TBL], kg = n / p[TOM];
    dy[0] = -s[n - 1] - a / p[TA];
    dy[1] = bdot;
    dy[2] = ks * (alpha * b - s[0]);
    for (int k = 1; k < n; k++) dy[2 + k] = ks * (s[k - 1] - s[k]);
    dy[2 + n] = kg * (a - g[0]);
    for (int k = 1; k < n; k++) dy[2 + n + k] = kg * (g[k - 1] - g[k]);
}

static int diverged(const double *y) { return !(fabs(y[0]) < BIGA) || !(fabs(y[1]) < BIGB); }

/* deterministic Heun over span with nsub substeps on y (dimension 2 + 2n); 1 if the point diverges */
static int heun_det(const double *p, int n, double *y, double span, int nsub) {
    int d = 2 + 2 * n;
    double h = span / nsub, k1[2 + 2 * NMAX], k2[2 + 2 * NMAX], yp[2 + 2 * NMAX];
    for (int st = 0; st < nsub; st++) {
        drift(p, n, y, k1);
        for (int i = 0; i < d; i++) yp[i] = y[i] + h * k1[i];
        drift(p, n, yp, k2);
        for (int i = 0; i < d; i++) y[i] += 0.5 * h * (k1[i] + k2[i]);
        if (diverged(y)) return 1;
    }
    return 0;
}

static int cholesky(int m, const double *P, double *L) {
    memset(L, 0, sizeof(double) * m * m);
    for (int i = 0; i < m; i++) {
        for (int j = 0; j <= i; j++) {
            double s = P[i * m + j];
            for (int k = 0; k < j; k++) s -= L[i * m + k] * L[j * m + k];
            if (i == j) {
                if (s < 1e-14) s = 1e-14;
                L[i * m + i] = sqrt(s);
            } else {
                L[i * m + j] = s / L[j * m + j];
            }
        }
    }
    for (int i = 0; i < m * m; i++) if (!isfinite(L[i])) return 1;
    return 0;
}

static void sigma_points(int m, const double *x, const double *L, double *X) {
    double c = sqrt((double)m);
    for (int i = 0; i < m; i++)
        for (int k = 0; k < m; k++) {
            X[(2 * i) * m + k] = x[k] + c * L[k * m + i];
            X[(2 * i + 1) * m + k] = x[k] - c * L[k * m + i];
        }
}

static void symmetrize(int m, double *P) {
    for (int i = 0; i < m; i++)
        for (int j = 0; j < i; j++) {
            double s = 0.5 * (P[i * m + j] + P[j * m + i]);
            P[i * m + j] = P[j * m + i] = s;
        }
}

static void update_linear(int m, double *x, double *P, const double *H, double y, double R, double *ll, double *z) {
    double PH[MMAX], S = R, yh = 0.0;
    for (int i = 0; i < m; i++) {
        PH[i] = 0.0;
        for (int j = 0; j < m; j++) PH[i] += P[i * m + j] * H[j];
        S += H[i] * PH[i];
        yh += H[i] * x[i];
    }
    double nu = y - yh;
    for (int i = 0; i < m; i++) x[i] += PH[i] * nu / S;
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++) P[i * m + j] -= PH[i] * PH[j] / S;
    symmetrize(m, P);
    *ll += -0.5 * (log(2.0 * M_PI * S) + nu * nu / S);
    *z = nu / sqrt(S);
}

/* initial source of the chain at (a0, b0): alpha_eff(b0, bdot0) b0 with bdot0 = omega a0 - b0 / tau_b (protocol 4) */
static double source0(const double *p, double a0, double b0) {
    double bdot = p[OMG] * a0 - b0 / p[TB];
    return p[AL0] * b0 / (1.0 + p[Q_] * b0 * b0 + p[R_] * bdot * bdot);
}

/* Quasi-log-likelihood. Returns 0 on success, 1 on divergence or numerical failure. innov_*: standardized innovations.
 * noise_steps = 0: the process noise sig^2 * span is added once at the end of each interval between events (primary,
 * protocol rev. 5); noise_steps = 1: the interval is split at every integration step, with new sigma points and
 * sig^2 * h added at each step (convergence check of D0). */
int ukf_loglik(int n_ev, const double *t, const int *has_b, const double *yb, const int *has_a, const double *ya,
               const double *sda, const int *blk, int J, const double *sdc, const double *p, int nst, double dtmax,
               int noise_steps, double *out_ll, double *innov_b, double *innov_a) {
    int d = 2 + 2 * nst, iub = d, iua = d + 1, ic = d + 2, m = d + 2 + J;
    if (nst < 1 || nst > NMAX || m > MMAX) return 1;
    static double x[MMAX], P[MMAX * MMAX], L[MMAX * MMAX], X[2 * MMAX * MMAX], Dt[2 * MMAX * MMAX];
    double W = 1.0 / (2.0 * m), ll = 0.0;
    memset(x, 0, sizeof(double) * MMAX);
    memset(P, 0, sizeof(double) * MMAX * MMAX);
    int fb_ = -1, fa_ = -1;
    for (int i = 0; i < n_ev; i++) { if (fb_ < 0 && has_b[i]) fb_ = i; if (fa_ < 0 && has_a[i]) fa_ = i; }
    double b0 = fb_ >= 0 ? yb[fb_] : 0.0, a0 = (fa_ >= 0 && fa_ == fb_) ? ya[fa_] : 0.0;
    x[0] = a0; P[0] = 1.5 * 1.5;
    x[1] = b0; P[1 * m + 1] = p[SIGB] * p[SIGB] + 100.0;
    double s0 = source0(p, a0, b0);
    for (int k = 0; k < nst; k++) {
        x[2 + k] = s0; P[(2 + k) * m + 2 + k] = 0.25;
        x[2 + nst + k] = a0; P[(2 + nst + k) * m + 2 + nst + k] = 1.5 * 1.5;
    }
    P[iub * m + iub] = p[SB] * p[SB];
    P[iua * m + iua] = p[SA] * p[SA];
    for (int j = 0; j < J; j++) { x[ic + j] = 1.0; P[(ic + j) * m + ic + j] = sdc[j] * sdc[j]; }
    double tprev = t[0];
    for (int i = 0; i < n_ev; i++) {
        double span = t[i] - tprev;
        int nsub = span > 0 ? (int)ceil(span / dtmax) : 0, nseg = noise_steps ? nsub : (span > 0);
        for (int sg = 0; sg < nseg; sg++) {
            double seg = span / nseg;
            int nint = noise_steps ? 1 : nsub;
            if (cholesky(m, P, L)) return 1;
            sigma_points(m, x, L, X);
            double fb = exp(-seg / p[LB]), fa = exp(-seg / p[LA]);
            /* L is lower triangular and the dynamical block comes first: the sigma points of columns i >= d leave the
             * dynamical components at their mean, so that common deterministic path is integrated once (same arithmetic) */
            double ym[2 + 2 * NMAX];
            memcpy(ym, x, sizeof(double) * d);
            if (heun_det(p, nst, ym, seg, nint)) return 1;
            for (int s = 0; s < 2 * m; s++) {
                double *Xs = X + s * m;
                if (s < 2 * d) {
                    if (heun_det(p, nst, Xs, seg, nint)) return 1;
                } else {
                    memcpy(Xs, ym, sizeof(double) * d);
                }
                Xs[iub] *= fb;
                Xs[iua] *= fa;
            }
            for (int k = 0; k < m; k++) { x[k] = 0.0; for (int s = 0; s < 2 * m; s++) x[k] += W * X[s * m + k]; }
            for (int k = 0; k < m; k++)
                for (int s = 0; s < 2 * m; s++) Dt[k * 2 * MMAX + s] = X[s * m + k] - x[k];
            for (int a = 0; a < m; a++)
                for (int c = 0; c <= a; c++) {
                    const double *da = Dt + a * 2 * MMAX, *dc = Dt + c * 2 * MMAX;
                    double acc = 0.0;
                    for (int s = 0; s < 2 * m; s++) acc += W * da[s] * dc[s];
                    P[a * m + c] = P[c * m + a] = acc;
                }
            P[0] += p[SIG] * p[SIG] * seg;                           /* additive noise on a (protocol 4) */
            P[iub * m + iub] += p[SB] * p[SB] * (1.0 - fb * fb);
            P[iua * m + iua] += p[SA] * p[SA] * (1.0 - fa * fa);
        }
        tprev = t[i];
        if (innov_b) innov_b[i] = NAN;
        if (innov_a) innov_a[i] = NAN;
        if (has_b[i]) {
            double H[MMAX] = {0}, z;
            H[1] = 1.0; H[iub] = 1.0;
            update_linear(m, x, P, H, yb[i], p[SIGB] * p[SIGB], &ll, &z);
            if (innov_b) innov_b[i] = z;
        }
        if (has_a[i]) {
            double R = sda[i] * sda[i], z;
            if (blk[i] < 0) {
                double H[MMAX] = {0};
                H[0] = 1.0; H[iua] = 1.0;
                update_linear(m, x, P, H, ya[i], R, &ll, &z);
            } else {
                int jc = ic + blk[i];
                double Y[2 * MMAX], ym = 0.0, S = R, Pxy[MMAX];
                if (cholesky(m, P, L)) return 1;
                sigma_points(m, x, L, X);
                for (int s = 0; s < 2 * m; s++) {
                    const double *Xs = X + s * m;
                    Y[s] = Xs[jc] * Xs[0] + Xs[iua];
                    ym += W * Y[s];
                }
                for (int k = 0; k < m; k++) Pxy[k] = 0.0;
                for (int s = 0; s < 2 * m; s++) {
                    double dy = Y[s] - ym;
                    S += W * dy * dy;
                    for (int k = 0; k < m; k++) Pxy[k] += W * (X[s * m + k] - x[k]) * dy;
                }
                double nu = ya[i] - ym;
                for (int k = 0; k < m; k++) x[k] += Pxy[k] * nu / S;
                for (int a = 0; a < m; a++)
                    for (int c = 0; c < m; c++) P[a * m + c] -= Pxy[a] * Pxy[c] / S;
                symmetrize(m, P);
                ll += -0.5 * (log(2.0 * M_PI * S) + nu * nu / S);
                z = nu / sqrt(S);
            }
            if (innov_a) innov_a[i] = z;
        }
        if (!isfinite(ll)) return 1;
    }
    *out_ll = ll;
    return 0;
}

/* Latent simulation (stochastic Heun, additive noise on a) at the event times. Deterministic spin-up of `spin` years from
 * (a, b) = (0, b0) with chains at equilibrium, burn-in of `burn` years with noise, then the events. z: standard normals,
 * one per noisy step (burn-in, then each event interval). Outputs a, b and bdot at the events. 0, or 1 on divergence. */
int sim_latent(int n_ev, const double *t, const double *p, int nst, double dtmax, double spin, double burn, double b0,
               const double *z, double *out_a, double *out_b, double *out_bdot) {
    if (nst < 1 || nst > NMAX) return 1;
    int d = 2 + 2 * nst;
    double y[2 + 2 * NMAX], k1[2 + 2 * NMAX], k2[2 + 2 * NMAX], yp[2 + 2 * NMAX];
    y[0] = 0.0; y[1] = b0;
    double s0 = source0(p, 0.0, b0);
    for (int k = 0; k < nst; k++) { y[2 + k] = s0; y[2 + nst + k] = 0.0; }
    int nsp = (int)ceil(spin / dtmax);
    if (nsp > 0 && heun_det(p, nst, y, spin, nsp)) return 1;
    long iz = 0;
    for (int i = -1; i < n_ev; i++) {
        double span = i < 0 ? burn : (i == 0 ? 0.0 : t[i] - t[i - 1]);
        if (span > 0) {
            int ns = (int)ceil(span / dtmax);
            double h = span / ns, sq = p[SIG] * sqrt(h);
            for (int st = 0; st < ns; st++) {
                double xi = sq * z[iz++];
                drift(p, nst, y, k1);
                for (int q = 0; q < d; q++) yp[q] = y[q] + h * k1[q];
                yp[0] += xi;
                drift(p, nst, yp, k2);
                for (int q = 0; q < d; q++) y[q] += 0.5 * h * (k1[q] + k2[q]);
                y[0] += xi;
                if (diverged(y)) return 1;
            }
        }
        if (i >= 0) {
            out_a[i] = y[0]; out_b[i] = y[1];
            out_bdot[i] = p[OMG] * y[1 + 2 * nst] - y[1] / p[TB];
        }
    }
    return 0;
}

/* Long deterministic + noisy run on a regular grid (admissibility, amplitude matching): writes b and bdot every `every`
 * steps after a deterministic spin-up. Returns 0, or 1 on divergence. */
int sim_grid(const double *p, int nst, double dt, double spin, int nsteps, int every, double b0, const double *z,
             double *out_b, double *out_bdot) {
    if (nst < 1 || nst > NMAX) return 1;
    int d = 2 + 2 * nst;
    double y[2 + 2 * NMAX], k1[2 + 2 * NMAX], k2[2 + 2 * NMAX], yp[2 + 2 * NMAX];
    y[0] = 0.0; y[1] = b0;
    double s0 = source0(p, 0.0, b0);
    for (int k = 0; k < nst; k++) { y[2 + k] = s0; y[2 + nst + k] = 0.0; }
    int nsp = (int)ceil(spin / dt);
    if (nsp > 0 && heun_det(p, nst, y, spin, nsp)) return 1;
    double sq = p[SIG] * sqrt(dt);
    int o = 0;
    for (int st = 0; st < nsteps; st++) {
        double xi = sq * z[st];
        drift(p, nst, y, k1);
        for (int q = 0; q < d; q++) yp[q] = y[q] + dt * k1[q];
        yp[0] += xi;
        drift(p, nst, yp, k2);
        for (int q = 0; q < d; q++) y[q] += 0.5 * dt * (k1[q] + k2[q]);
        y[0] += xi;
        if (diverged(y)) return 1;
        if ((st + 1) % every == 0) {
            out_b[o] = y[1];
            out_bdot[o] = p[OMG] * y[1 + 2 * nst] - y[1] / p[TB];
            o++;
        }
    }
    return 0;
}
