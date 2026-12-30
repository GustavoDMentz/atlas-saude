"""Logístico com dois interceptos aleatórios (tribunal, vara): Newton penalizado + EM de Laplace para as variâncias."""
import numpy as np
def ajusta(y, X, t, v, it=60, tol=1e-3):
    """X inclui intercepto; t, v são códigos 0..k. Devolve (dp_t, dp_v, beta, b_t)"""
    n, p = X.shape; nt, nv = t.max() + 1, v.max() + 1; K = p + nt + nv; th = np.zeros(K); s = np.array([.3, .3]); ix = np.arange(n); ct, cv = p + t, p + nt + v
    for i in range(it):
        pen = np.r_[np.full(p, 1e-4), np.full(nt, 1 / s[0]), np.full(nv, 1 / s[1])]
        for _ in range(8):
            eta = np.clip(X @ th[:p] + th[ct] + th[cv], -15, 15); m = 1 / (1 + np.exp(-eta)); w = m * (1 - m); r = y - m; G = np.r_[X.T @ r, np.bincount(t, r, nt), np.bincount(v, r, nv)] - pen * th; H = np.zeros((K, K)); XW = X * w[:, None]; H[:p, :p] = X.T @ XW
            for a, c, k in ((p, t, nt), (p + nt, v, nv)):
                B = np.zeros((k, p)); np.add.at(B, c, XW); H[a:a + k, :p] = B; H[:p, a:a + k] = B.T; H[np.arange(a, a + k), np.arange(a, a + k)] = np.bincount(c, w, k)
            Q = np.zeros((nv, nt)); np.add.at(Q, (v, t), w); H[p + nt:, p:p + nt] = Q; H[p:p + nt, p + nt:] = Q.T; H[np.arange(K), np.arange(K)] += pen; d = np.linalg.solve(H, G); th += d
            if np.abs(d).max() < 1e-4: break
        D = np.diag(np.linalg.inv(H)); bt, bv = th[p:p + nt], th[p + nt:]; s1 = np.array([(bt ** 2 + D[p:p + nt]).mean(), (bv ** 2 + D[p + nt:]).mean()]).clip(1e-4)
        if np.abs(np.sqrt(s1) - np.sqrt(s)).max() < tol: s = s1; break
        s = s1
    return np.sqrt(s[0]), np.sqrt(s[1]), th[:p], bt
if __name__ == "__main__":
    g = np.random.default_rng(1)
    for st, sv in ((.6, .8), (.2, 1.0), (.9, .3)):
        o = []
        for r in range(6): nv = 900; tv = g.integers(0, 25, nv); v = g.integers(0, nv, 6000); u, v = np.unique(v, return_inverse=True); t = tv[u][v]; _, t = np.unique(t, return_inverse=True); X = np.c_[np.ones(6000), g.normal(size=6000)]; e = .8 + .5 * X[:, 1] + g.normal(0, st, 25)[t] + g.normal(0, sv, len(u))[v]; y = (g.random(6000) < 1 / (1 + np.exp(-e))).astype(float); o.append(ajusta(y, X, t, v, 40)[:2])
        print("verdadeiro", (st, sv), "estimado", np.mean(o, 0).round(2), "±", np.std(o, 0).round(2))
