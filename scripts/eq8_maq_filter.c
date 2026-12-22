/* Equation (8), dynamo fit M-AQ with the extended observation law (docs/PROTOCOL_EQ8_D_MAQ_DRAFT.md): unscented Kalman
 * quasi-likelihood and latent simulators for the M-AQ family with decay, forms 1 (r = 0) and 2 (r > 0) of Eq. (8):
 *   db = v dt,  dv = [-k Om b + (mu / D - lam) v] dt + Om sig dW,  D = 1 + q b^2 + r v^2.
 * Observations: b_obs = b + u_b + w_b + e_b;  a_obs = c_j v / Om + u_a + w_a + e_a
 * (u: long OU discrepancies, w: short OU discrepancies, c_j: static block scales; the white sd's are already scaled by the
 * kappa factors on the Python side: p[SIGB] = kappa_b sigma_b, sda[i] = kappa_g(i) sd_a,i).
 * State x = (b, v, u_b, w_b, u_a, w_a, c_0 .. c_{J-1}). Sequential scalar updates (b first, then a). New file: the M-AQ
 * draft filter scripts/eq8_d_filter.c and the D-L filter are not modified.
 * Build: gcc -O2 -shared -fPIC -o eq8_maq_filter.so eq8_maq_filter.c -lm
 */
#include <math.h>
#include <string.h>

#define MMAX 20
#define BIG 200.0

enum { K_, MU, OM, SIG, LAM, Q_, R_, SUB, LUB, SWB, LWB, SUA, LUA, SWA, LWA, SIGB, NPAR };
enum { IB, IV, IUB, IWB, IUA, IWA, IC };          /* state indices; block scales from IC */

static void drift(const double *p, double b, double v, double *db, double *dv) {
    double den = 1.0 + p[Q_] * b * b + p[R_] * v * v;
    *db = v;
    *dv = -p[K_] * p[OM] * b + (p[MU] / den - p[LAM]) * v;
}

static int diverged(double b, double v) { return !(fabs(b) < BIG) || !(fabs(v) < BIG); }

/* deterministic Heun over span with nsub substeps; returns 1 if the point diverges */
static int heun_det(const double *p, double *b, double *v, double span, int nsub) {
    double h = span / nsub;
    for (int s = 0; s < nsub; s++) {
        double db1, dv1, db2, dv2;
        drift(p, *b, *v, &db1, &dv1);
        double bp = *b + h * db1, vp = *v + h * dv1;
        drift(p, bp, vp, &db2, &dv2);
        *b += 0.5 * h * (db1 + db2);
        *v += 0.5 * h * (dv1 + dv2);
        if (diverged(*b, *v)) return 1;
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
                if (s < 1e-14) s = 1e-14;          /* jitter: zero-variance states (e.g. a discrepancy switched off) */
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

/* linear scalar update with observation row H (length m) */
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

/* Quasi-log-likelihood. Returns 0 on success, 1 on divergence or numerical failure. innov_b, innov_a (length n):
 * standardized innovations (NAN where no observation); may be NULL.
 * noise_steps = 0 (primary): one set of sigma points per interval between events; at its end the covariance of the
 * integrated process noise is added, Var v += Q h, Cov(b, v) += Q h^2 / 2, Var b += Q h^3 / 3 with Q = (Om sig)^2.
 * noise_steps = 1 (D0 check): the interval is split at every integration step, with new sigma points and the same
 * covariance with h = step. */
int ukf_loglik(int n, const double *t, const int *has_b, const double *yb, const int *has_a, const double *ya,
               const double *sda, const int *blk, int J, const double *sdc, const double *p, double dtmax,
               int noise_steps, double *out_ll, double *innov_b, double *innov_a) {
    int m = IC + J;
    if (m > MMAX) return 1;
    double x[MMAX], P[MMAX * MMAX], L[MMAX * MMAX], X[2 * MMAX * MMAX];
    double W = 1.0 / (2.0 * m), ll = 0.0, Qn = p[OM] * p[OM] * p[SIG] * p[SIG];
    memset(x, 0, sizeof x);
    memset(P, 0, sizeof P);
    int first = -1;
    for (int i = 0; i < n; i++) if (has_b[i]) { first = i; break; }
    x[IB] = first >= 0 ? yb[first] : 0.0;
    P[IB * m + IB] = p[SIGB] * p[SIGB] + 100.0;
    P[IV * m + IV] = 25.0;
    P[IUB * m + IUB] = p[SUB] * p[SUB];
    P[IWB * m + IWB] = p[SWB] * p[SWB];
    P[IUA * m + IUA] = p[SUA] * p[SUA];
    P[IWA * m + IWA] = p[SWA] * p[SWA];
    for (int j = 0; j < J; j++) { x[IC + j] = 1.0; P[(IC + j) * m + IC + j] = sdc[j] * sdc[j]; }
    double tprev = t[0];
    for (int i = 0; i < n; i++) {
        double span = t[i] - tprev;
        int nsub = span > 0 ? (int)ceil(span / dtmax) : 0, nseg = noise_steps ? nsub : (span > 0);
        for (int sg = 0; sg < nseg; sg++) {
            double h = span / nseg;
            int nint = noise_steps ? 1 : nsub;
            if (cholesky(m, P, L)) return 1;
            sigma_points(m, x, L, X);
            for (int s = 0; s < 2 * m; s++)                       /* divergent sigma point before integration (Codex R1) */
                if (diverged(X[s * m + IB], X[s * m + IV])) return 1;
            double fub = exp(-h / p[LUB]), fwb = exp(-h / p[LWB]), fua = exp(-h / p[LUA]), fwa = exp(-h / p[LWA]);
            /* L is lower triangular and (b, v) come first: the sigma points of columns i >= 2 leave (b, v) at their mean,
             * so that common deterministic path is integrated once (same arithmetic) */
            double bm = x[IB], vm = x[IV];
            if (heun_det(p, &bm, &vm, h, nint)) return 1;
            for (int s = 0; s < 2 * m; s++) {
                double *Xs = X + s * m;
                if (s < 4) {
                    if (heun_det(p, &Xs[IB], &Xs[IV], h, nint)) return 1;
                } else {
                    Xs[IB] = bm; Xs[IV] = vm;
                }
                Xs[IUB] *= fub; Xs[IWB] *= fwb; Xs[IUA] *= fua; Xs[IWA] *= fwa;
            }
            for (int k = 0; k < m; k++) { x[k] = 0.0; for (int s = 0; s < 2 * m; s++) x[k] += W * X[s * m + k]; }
            for (int a = 0; a < m; a++)
                for (int c = 0; c <= a; c++) {
                    double acc = 0.0;
                    for (int s = 0; s < 2 * m; s++) acc += W * (X[s * m + a] - x[a]) * (X[s * m + c] - x[c]);
                    P[a * m + c] = P[c * m + a] = acc;
                }
            P[IV * m + IV] += Qn * h;
            P[IB * m + IV] += Qn * h * h / 2.0;
            P[IV * m + IB] += Qn * h * h / 2.0;
            P[IB * m + IB] += Qn * h * h * h / 3.0;
            P[IUB * m + IUB] += p[SUB] * p[SUB] * (1.0 - fub * fub);
            P[IWB * m + IWB] += p[SWB] * p[SWB] * (1.0 - fwb * fwb);
            P[IUA * m + IUA] += p[SUA] * p[SUA] * (1.0 - fua * fua);
            P[IWA * m + IWA] += p[SWA] * p[SWA] * (1.0 - fwa * fwa);
        }
        tprev = t[i];
        if (innov_b) innov_b[i] = NAN;
        if (innov_a) innov_a[i] = NAN;
        if (has_b[i]) {
            double H[MMAX] = {0}, z;
            H[IB] = 1.0; H[IUB] = 1.0; H[IWB] = 1.0;
            update_linear(m, x, P, H, yb[i], p[SIGB] * p[SIGB], &ll, &z);
            if (innov_b) innov_b[i] = z;
        }
        if (has_a[i]) {
            double R = sda[i] * sda[i], z;
            if (blk[i] < 0) {
                double H[MMAX] = {0};
                H[IV] = 1.0 / p[OM]; H[IUA] = 1.0; H[IWA] = 1.0;
                update_linear(m, x, P, H, ya[i], R, &ll, &z);
            } else {
                int jc = IC + blk[i];
                double Y[2 * MMAX], ym = 0.0, S = R, Pxy[MMAX];
                if (cholesky(m, P, L)) return 1;
                sigma_points(m, x, L, X);
                for (int s = 0; s < 2 * m; s++) {
                    const double *Xs = X + s * m;
                    Y[s] = Xs[jc] * Xs[IV] / p[OM] + Xs[IUA] + Xs[IWA];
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

/* one stochastic Heun step with additive noise xi on v */
static void heun_noisy(const double *p, double *b, double *v, double h, double xi) {
    double db1, dv1, db2, dv2;
    drift(p, *b, *v, &db1, &dv1);
    double bp = *b + h * db1, vp = *v + h * dv1 + xi;
    drift(p, bp, vp, &db2, &dv2);
    *b += 0.5 * h * (db1 + db2);
    *v += 0.5 * h * (dv1 + dv2) + xi;
}

/* Latent simulation at the event times. Deterministic spin-up of `spin` years from (b0, 0), burn-in of `burn` years with
 * noise, then the events. z: standard normals, one per noisy step (burn-in, then each event interval). 0, or 1 on
 * divergence. */
int sim_latent(int n, const double *t, const double *p, double dtmax, double spin, double burn, double b0,
               const double *z, double *out_b, double *out_v) {
    double b = b0, v = 0.0;
    int nsp = (int)ceil(spin / dtmax);
    if (nsp > 0 && heun_det(p, &b, &v, spin, nsp)) return 1;
    long iz = 0;
    for (int i = -1; i < n; i++) {
        double span = i < 0 ? burn : (i == 0 ? 0.0 : t[i] - t[i - 1]);
        if (span > 0) {
            int ns = (int)ceil(span / dtmax);
            double h = span / ns, sq = p[OM] * p[SIG] * sqrt(h);
            for (int s = 0; s < ns; s++) {
                heun_noisy(p, &b, &v, h, sq * z[iz++]);
                if (diverged(b, v)) return 1;
            }
        }
        if (i >= 0) { out_b[i] = b; out_v[i] = v; }
    }
    return 0;
}

/* Long run on a regular grid (admissibility, amplitude matching): deterministic spin-up of `spin` years from (b0, 0), then
 * nsteps noisy steps of dt; writes b and v every `every` steps. 0, or 1 on divergence. */
int sim_grid(const double *p, double dt, double spin, int nsteps, int every, double b0, const double *z, double *out_b,
             double *out_v) {
    double b = b0, v = 0.0;
    int nsp = (int)ceil(spin / dt);
    if (nsp > 0 && heun_det(p, &b, &v, spin, nsp)) return 1;
    double sq = p[OM] * p[SIG] * sqrt(dt);
    int o = 0;
    for (int st = 0; st < nsteps; st++) {
        heun_noisy(p, &b, &v, dt, sq * z[st]);
        if (diverged(b, v)) return 1;
        if ((st + 1) % every == 0) { out_b[o] = b; out_v[o] = v; o++; }
    }
    return 0;
}
