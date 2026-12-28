"""Numba kernels of the synthetic pixel path of scripts/local_dq_l14.py (programme L, L2; PILOTA_R1 P1 / PILOTA_R2).

Fused perturbation + bitmap + mask + strong-pixel sums, and the separable Gaussian smoothing of field_proxies (L0) with the
same arithmetic as scipy.ndimage.gaussian_filter(mode='reflect', truncate=4): axis 0 then axis 1, symmetric weights.
They replace no frozen routine: equivalence with field_proxies (L0) and measure_v84 (P1) is checked by
local_dq_l14.check_equivalence within |x_fast - x_ref| <= 1e-8 + 1e-6 |x_ref| (integers and missing values identical).
Requires numba (0.68.1, llvmlite 0.50.0).
"""
import math
import numpy as np
from numba import njit

THR, MAXB = 100.0, 10000.0


@njit(cache=True)
def _refl(j, n):
    if j < 0:
        return -j - 1
    if j >= n:
        return 2 * n - j - 1
    return j


@njit(cache=True)
def smooth_abs_on_mask(img, w, mask):
    """|gaussian_filter(img)| gathered on mask (C order). Axis 0 then axis 1, symmetric weights as scipy correlate1d.
    Requires both dimensions > radius (true for every map box)."""
    ny, nx = img.shape
    r = (w.size - 1) // 2
    tmp = np.empty((ny, nx))
    for j in range(ny):
        for i in range(nx):
            tmp[j, i] = img[j, i] * w[r]
        for k in range(1, r + 1):
            jm = _refl(j - k, ny)
            jp = _refl(j + k, ny)
            wk = w[r + k]
            for i in range(nx):
                tmp[j, i] += (img[jm, i] + img[jp, i]) * wk
    n = 0
    for j in range(ny):
        for i in range(nx):
            if mask[j, i]:
                n += 1
    out = np.empty(n)
    q = 0
    for j in range(ny):
        for i in range(nx):
            if mask[j, i]:
                acc = tmp[j, i] * w[r]
                for k in range(1, r + 1):
                    acc += (tmp[j, _refl(i - k, nx)] + tmp[j, _refl(i + k, nx)]) * w[r + k]
                out[q] = abs(acc)
                q += 1
    return out


@njit(cache=True)
def zfield_stats(wco, coarse, cny, cnx):
    """Mean and population SD of the bilinear interpolation of the coarse field on the compact box (corr_field)."""
    s = 0.0
    for r in range(cny):
        yi = r / coarse
        i0 = int(yi)
        fy = yi - i0
        for q in range(cnx):
            xi = q / coarse
            j0 = int(xi)
            fx = xi - j0
            za = wco[i0, j0] * (1 - fy) + wco[i0 + 1, j0] * fy
            zb = wco[i0, j0 + 1] * (1 - fy) + wco[i0 + 1, j0 + 1] * fy
            s += za * (1 - fx) + zb * fx
    m = s / (cny * cnx)
    v = 0.0
    for r in range(cny):
        yi = r / coarse
        i0 = int(yi)
        fy = yi - i0
        for q in range(cnx):
            xi = q / coarse
            j0 = int(xi)
            fx = xi - j0
            za = wco[i0, j0] * (1 - fy) + wco[i0 + 1, j0] * fy
            zb = wco[i0, j0 + 1] * (1 - fy) + wco[i0 + 1, j0 + 1] * fy
            d = za * (1 - fx) + zb * fx - m
            v += d * d
    return m, math.sqrt(v / (cny * cnx))


@njit(cache=True)
def perturb_mask_sums(br, gain, se, use_z, wco, coarse, zm, zs, oy, ox, cny, cnx,
                      xs, ys, cx, cy, a, b, hk, hc, hph, use_harm, fin, ux, uy, uz, brp, mask):
    """brp = br * gain * (1 + se * z) (z standardised correlated field on the compact box, 0 outside); mask = bitmap
    inside & |brp| <= 10 kG; sums over strong pixels (mask & |brp| >= 100 G & finite lon/lat).
    Returns npix, npos, nneg, Sp, Sn, Vp(3), Vn(3) with Vn = sum(-b u) over negatives."""
    ny, nx = br.shape
    amax = 0.0
    for t in range(hc.size):
        amax += abs(hc[t])
    lo2 = (1 - amax) ** 2
    hi2 = (1 + amax) ** 2
    npix = 0
    npos = 0
    nneg = 0
    Sp = 0.0
    Sn = 0.0
    Vp = np.zeros(3)
    Vn = np.zeros(3)
    for j in range(ny):
        yn = (ys[j] - cy) / b
        rr = j - oy
        inz_r = use_z and rr >= 0 and rr < cny
        if inz_r:
            yi = rr / coarse
            i0 = int(yi)
            fy = yi - i0
        for i in range(nx):
            v = br[j, i] * gain
            if use_z:
                zz = 0.0
                qq = i - ox
                if inz_r and qq >= 0 and qq < cnx:
                    xi = qq / coarse
                    j0 = int(xi)
                    fx = xi - j0
                    za = wco[i0, j0] * (1 - fy) + wco[i0 + 1, j0] * fy
                    zb = wco[i0, j0 + 1] * (1 - fy) + wco[i0 + 1, j0 + 1] * fy
                    zz = ((za * (1 - fx) + zb * fx) - zm) / zs
                v = v * (1 + se * zz)
            brp[j, i] = v
            xn = (xs[i] - cx) / a
            r2 = xn * xn + yn * yn
            if use_harm:
                if r2 <= lo2:
                    ins = True
                elif r2 <= hi2:
                    th = math.atan2(yn, xn)
                    rho = 1.0
                    for t in range(hc.size):
                        rho += hc[t] * math.cos(hk[t] * th + hph[t])
                    ins = r2 <= rho * rho
                else:
                    ins = False
            else:
                ins = r2 <= 1.0
            av = abs(v)
            m = ins and av <= MAXB
            mask[j, i] = m
            if m:
                npix += 1
                if av >= THR and fin[j, i]:
                    if v >= THR:
                        npos += 1
                        Sp += v
                        Vp[0] += v * ux[j, i]
                        Vp[1] += v * uy[j, i]
                        Vp[2] += v * uz[j, i]
                    else:
                        nneg += 1
                        Sn += v
                        Vn[0] -= v * ux[j, i]
                        Vn[1] -= v * uy[j, i]
                        Vn[2] -= v * uz[j, i]
    return npix, npos, nneg, Sp, Sn, Vp, Vn


# ------------------------------------------------------------------ L1 model fit (same algorithm as local_dq_l14.fit)
@njit(cache=True)
def _parts_nb(th, u, v, X, bcode, nb):
    n = u.size
    den = np.empty(n)
    G = np.empty(n)
    for i in range(n):
        den[i] = 1.0 + th[0] * u[i] + th[1 + bcode[i]] * v[i]
        G[i] = 1.0 + X[i, 0] * th[1 + nb] + X[i, 1] * th[2 + nb] + X[i, 2] * th[3 + nb]
    return den, G


@njit(cache=True)
def _feasible_nb(th, u, v, X, bcode, nb, ref_u, ref_v, eps, w):
    """Positivity on the rows with positive weight and at the references (as local_dq_l14._feasible)."""
    den, G = _parts_nb(th, u, v, X, bcode, nb)
    m = np.inf
    for i in range(den.size):
        if w[i] > 0:
            m = min(m, den[i], G[i])
    for j in range(nb):
        for k in range(ref_u.size):
            m = min(m, 1.0 + th[0] * ref_u[k] + th[1 + j] * ref_v[k])
    return m > eps, m


@njit(cache=True)
def _sse_nb(th, y, u, v, X, grp, ng, bcode, nb, w):
    den, G = _parts_nb(th, u, v, X, bcode, nb)
    n = y.size
    f = G / den
    Sff = np.zeros(ng)
    Sfy = np.zeros(ng)
    for i in range(n):
        Sff[grp[i]] += w[i] * f[i] * f[i]
        Sfy[grp[i]] += w[i] * f[i] * y[i]
    e = np.zeros(ng)
    for g in range(ng):
        if Sff[g] > 0:
            e[g] = Sfy[g] / Sff[g]
    r = np.empty(n)
    s = 0.0
    for i in range(n):
        r[i] = y[i] - e[grp[i]] * f[i]
        s += w[i] * r[i] * r[i]
    return s, r, e, f, den, G, Sff


@njit(cache=True)
def fit_nb(y, u, v, X, grp, ng, bcode, nb, w, ref_u, ref_v, free_idx, th0, eps_pos, max_iter, tol):
    """Levenberg-Marquardt with variable projection (Kaufman Jacobian), positivity by step control: the algorithm of
    local_dq_l14.fit, compiled. Returns theta, sse, iterations, converged, margin."""
    th = th0.copy()
    ok, _ = _feasible_nb(th, u, v, X, bcode, nb, ref_u, ref_v, eps_pos, w)
    if not ok:
        th[:] = 0.0
    sse, r, e, f, den, G, Sff = _sse_nb(th, y, u, v, X, grp, ng, bcode, nb, w)
    lam = 1e-3
    conv = False
    n = y.size
    p = free_idx.size
    it = 0
    rel = 0.0
    for it in range(max_iter):
        J = np.empty((n, p))
        for c in range(p):
            j = free_idx[c]
            vv = np.empty(n)
            for i in range(n):
                if j == 0:
                    df = -G[i] * u[i] / (den[i] * den[i])
                elif j <= nb:
                    df = -G[i] * v[i] / (den[i] * den[i]) if bcode[i] == j - 1 else 0.0
                else:
                    df = X[i, j - 1 - nb] / den[i]
                vv[i] = e[grp[i]] * df
            proj = np.zeros(ng)
            for i in range(n):
                proj[grp[i]] += w[i] * f[i] * vv[i]
            for g in range(ng):
                proj[g] = proj[g] / (Sff[g] if Sff[g] > 0 else 1.0)
            for i in range(n):
                J[i, c] = -(vv[i] - f[i] * proj[grp[i]])
        A = np.zeros((p, p))
        gr = np.zeros(p)
        for i in range(n):
            for a_ in range(p):
                wa = w[i] * J[i, a_]
                gr[a_] += wa * r[i]
                for b_ in range(p):
                    A[a_, b_] += wa * J[i, b_]
        improved = False
        for _ in range(30):
            M = A.copy()
            for a_ in range(p):
                M[a_, a_] += lam * (A[a_, a_] + 1e-12)
            step = -np.linalg.solve(M, gr)
            tn = th.copy()
            for c in range(p):
                tn[free_idx[c]] += step[c]
            okn, _ = _feasible_nb(tn, u, v, X, bcode, nb, ref_u, ref_v, eps_pos, w)
            if okn:
                sn, rn, en, fn, denn, Gn, Sffn = _sse_nb(tn, y, u, v, X, grp, ng, bcode, nb, w)
                if sn < sse:
                    rel = (sse - sn) / max(sse, 1e-300)
                    th = tn
                    sse, r, e, f, den, G, Sff = sn, rn, en, fn, denn, Gn, Sffn
                    lam = max(lam / 10, 1e-12)
                    improved = True
                    break
            lam *= 10
        if not improved or rel < tol:
            conv = True
            break
    _, margin = _feasible_nb(th, u, v, X, bcode, nb, ref_u, ref_v, -np.inf, w)
    return th, sse, e, it + 1, conv, margin
