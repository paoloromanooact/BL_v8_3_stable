/* Equation (8), step D (docs/PROTOCOL_EQ8_D_DYNAMO.md): unscented Kalman quasi-likelihood and latent simulator for the
 * M-AQ dynamo family with decay, forms 1 (r = 0) and 2 (r > 0) of Eq. (8):
 *   db = v dt,  dv = [-k Om b + (mu / D - lam) v] dt + Om sig dW,  D = 1 + q b^2 + r v^2.
 * Observations: b_obs = b + u_b + e_b;  a_obs = c_j v / Om + u_a + e_a  (u: OU discrepancies, c_j: static block scales).
 * State x = (b, v, u_b, u_a, c_0 .. c_{J-1}). Sequential scalar updates (b first, then a). Called from Python via ctypes.
 * Build: gcc -O2 -shared -fPIC -o eq8_d_filter.so eq8_d_filter.c -lm
 */
#include <math.h>
#include <string.h>

#define MMAX 16
#define BIG 200.0

enum { K_, MU, OM, SIG, LAM, Q_, R_, SB, LB, SA, LA, SIGB, NPAR };

static void drift(const double *p, double b, double v, double *db, double *dv) {
    double den = 1.0 + p[Q_] * b * b + p[R_] * v * v;
    *db = v;
    *dv = -p[K_] * p[OM] * b + (p[MU] / den - p[LAM]) * v;
}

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
        if (!(fabs(*b) < BIG) || !(fabs(*v) < BIG)) return 1;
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
                if (s < 1e-14) s = 1e-14;          /* jitter: zero-variance states (e.g. s_b = 0) */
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
    for (int i = 0; i < m; i++) {
        for (int k = 0; k < m; k++) {
            X[(2 * i) * m + k] = x[k] + c * L[k * m + i];
            X[(2 * i + 1) * m + k] = x[k] - c * L[k * m + i];
        }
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

/* Quasi-log-likelihood. Returns 0 on success, 1 on divergence or numerical failure.
 * innov_b, innov_a (length n): standardized innovations (NAN where no observation); may be NULL. */
int ukf_loglik(int n, const double *t, const int *has_b, const double *yb, const int *has_a, const double *ya,
               const double *sda, const int *blk, int J, const double *sdc, const double *p, double dtmax,
               double *out_ll, double *innov_b, double *innov_a) {
    int m = 4 + J;
    if (m > MMAX) return 1;
    double x[MMAX], P[MMAX * MMAX], L[MMAX * MMAX], X[2 * MMAX * MMAX];
    double W = 1.0 / (2.0 * m);
    double ll = 0.0;
    memset(x, 0, sizeof x);
    memset(P, 0, sizeof P);
    int first = -1;
    for (int i = 0; i < n; i++) if (has_b[i]) { first = i; break; }
    x[0] = first >= 0 ? yb[first] : 0.0;
    P[0] = p[SIGB] * p[SIGB] + 100.0;
    P[1 * m + 1] = 25.0;
    P[2 * m + 2] = p[SB] * p[SB];
    P[3 * m + 3] = p[SA] * p[SA];
    for (int j = 0; j < J; j++) { x[4 + j] = 1.0; P[(4 + j) * m + 4 + j] = sdc[j] * sdc[j]; }
    double tprev = t[0];
    for (int i = 0; i < n; i++) {
        double span = t[i] - tprev;
        if (span > 0) {
            int nsub = (int)ceil(span / dtmax);
            if (cholesky(m, P, L)) return 1;
            sigma_points(m, x, L, X);
            double fb = exp(-span / p[LB]), fa = exp(-span / p[LA]);
            for (int s = 0; s < 2 * m; s++) {
                double *Xs = X + s * m;
                if (heun_det(p, &Xs[0], &Xs[1], span, nsub)) return 1;
                Xs[2] *= fb;
                Xs[3] *= fa;
            }
            for (int k = 0; k < m; k++) { x[k] = 0.0; for (int s = 0; s < 2 * m; s++) x[k] += W * X[s * m + k]; }
            for (int a = 0; a < m; a++)
                for (int c = 0; c <= a; c++) {
                    double acc = 0.0;
                    for (int s = 0; s < 2 * m; s++) acc += W * (X[s * m + a] - x[a]) * (X[s * m + c] - x[c]);
                    P[a * m + c] = P[c * m + a] = acc;
                }
            P[1 * m + 1] += p[OM] * p[OM] * p[SIG] * p[SIG] * span;
            P[2 * m + 2] += p[SB] * p[SB] * (1.0 - fb * fb);
            P[3 * m + 3] += p[SA] * p[SA] * (1.0 - fa * fa);
        }
        tprev = t[i];
        if (innov_b) innov_b[i] = NAN;
        if (innov_a) innov_a[i] = NAN;
        if (has_b[i]) {
            double H[MMAX] = {0}, z;
            H[0] = 1.0; H[2] = 1.0;
            update_linear(m, x, P, H, yb[i], p[SIGB] * p[SIGB], &ll, &z);
            if (innov_b) innov_b[i] = z;
        }
        if (has_a[i]) {
            double R = sda[i] * sda[i], z;
            if (blk[i] < 0) {
                double H[MMAX] = {0};
                H[1] = 1.0 / p[OM]; H[3] = 1.0;
                update_linear(m, x, P, H, ya[i], R, &ll, &z);
            } else {
                int jc = 4 + blk[i];
                double Y[2 * MMAX], ym = 0.0, S = R, Pxy[MMAX];
                if (cholesky(m, P, L)) return 1;
                sigma_points(m, x, L, X);
                for (int s = 0; s < 2 * m; s++) {
                    const double *Xs = X + s * m;
                    Y[s] = Xs[jc] * Xs[1] / p[OM] + Xs[3];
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

/* Latent simulation (stochastic Heun, additive noise on v) at the event times.
 * Spin-up of `spin` years without noise from (b0, 0), burn-in of `burn` years with noise, then the events.
 * z: standard normals, one per noisy step, in order (burn-in steps, then the steps of each event interval);
 * the caller sizes it with d_steps(). Returns 0, or 1 on divergence. */
int sim_latent(int n, const double *t, const double *p, double dtmax, double spin, double burn, double b0,
               const double *z, double *out_b, double *out_v) {
    double b = b0, v = 0.0;
    int nsp = (int)ceil(spin / dtmax);
    if (nsp > 0 && heun_det(p, &b, &v, spin, nsp)) return 1;
    long iz = 0;
    double spans_first = burn;
    for (int i = -1; i < n; i++) {
        double span = i < 0 ? spans_first : (i == 0 ? 0.0 : t[i] - t[i - 1]);
        if (span > 0) {
            int ns = (int)ceil(span / dtmax);
            double h = span / ns, sq = p[OM] * p[SIG] * sqrt(h);
            for (int s = 0; s < ns; s++) {
                double xi = sq * z[iz++];
                double db1, dv1, db2, dv2;
                drift(p, b, v, &db1, &dv1);
                double bp = b + h * db1, vp = v + h * dv1 + xi;
                drift(p, bp, vp, &db2, &dv2);
                b += 0.5 * h * (db1 + db2);
                v += 0.5 * h * (dv1 + dv2) + xi;
                if (!(fabs(b) < BIG) || !(fabs(v) < BIG)) return 1;
            }
        }
        if (i >= 0) { out_b[i] = b; out_v[i] = v; }
    }
    return 0;
}
