"""SimAxis 2B düzlem gerilme çözücüsü (Q4, yapılandırılmış quad ağ).

Yalnız numpy/scipy kullanır. Örnek model: ortasında delik olan çekme levhası
(çeyrek simetri). Delik çevresinde O-ızgara, eşit aralıklı ve çift sayıda quad.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


# ---------------------------------------------------------------- ağ
def plate_with_hole_mesh(W, H, d, m=4, nr=8, ny=10, grade=1.15):
    """Çeyrek model: x∈[0,W/2], y∈[0,H/2], delik yarıçapı d/2 orijinde.

    m  : çeyrek yayın yarısındaki eleman sayısı → delik çevresinde 8·m quad
    nr : radyal katman sayısı (deliğe doğru sıklaşır)
    ny : üst dikdörtgen bloktaki satır sayısı
    """
    L, Lh, a = W / 2, H / 2, d / 2
    assert Lh > L > a
    nodes, idx = [], {}

    def nid(p):
        key = (round(p[0], 9), round(p[1], 9))
        if key not in idx:
            idx[key] = len(nodes)
            nodes.append(p)
        return idx[key]

    nt = 2 * m
    # radyal dağılım: geometrik, deliğe yakın ince
    w = grade ** np.arange(nr)
    s = np.concatenate([[0], np.cumsum(w) / w.sum()])
    grid = np.empty((nt + 1, nr + 1), dtype=int)
    for i in range(nt + 1):
        th = i / nt * np.pi / 2
        pin = np.array([a * np.cos(th), a * np.sin(th)])
        pout = np.array([L, L * i / m]) if i <= m else np.array([L * (nt - i) / m, L])
        for j in range(nr + 1):
            grid[i, j] = nid(pin + s[j] * (pout - pin))
    quads = [[grid[i, j], grid[i, j + 1], grid[i + 1, j + 1], grid[i + 1, j]]
             for i in range(nt) for j in range(nr)]
    # üst blok
    wy = 1.12 ** np.arange(ny)
    ys = L + (Lh - L) * np.concatenate([[0], np.cumsum(wy) / wy.sum()])
    xs = L * np.arange(m + 1) / m
    g2 = np.array([[nid(np.array([x, y])) for x in xs] for y in ys])
    for r in range(ny):
        for c in range(m):
            quads.append([g2[r, c], g2[r, c + 1], g2[r + 1, c + 1], g2[r + 1, c]])
    X = np.array(nodes)
    Q = np.array(quads)
    # saat yönü tersine sırala
    for e in range(len(Q)):
        p = X[Q[e]]
        area = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        if area < 0:
            Q[e] = Q[e][::-1]
    return X, Q


# ---------------------------------------------------------------- çözüm
_G = np.array([-1, 1]) / np.sqrt(3)
_GP = [(x, y) for y in _G for x in _G]
_NAT = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])


def _dN(xi, eta):
    return 0.25 * np.array([_NAT[:, 0] * (1 + _NAT[:, 1] * eta),
                            _NAT[:, 1] * (1 + _NAT[:, 0] * xi)])


def _B(p, xi, eta):
    dn = _dN(xi, eta)
    J = dn @ p
    dx = np.linalg.solve(J, dn)
    B = np.zeros((3, 8))
    B[0, 0::2] = dx[0]; B[1, 1::2] = dx[1]
    B[2, 0::2] = dx[1]; B[2, 1::2] = dx[0]
    return B, np.linalg.det(J)


def solve_plate(X, Q, E, nu, t, sigma, W, H):
    D = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    n = len(X)
    rows, cols, vals = [], [], []
    for q in Q:
        p = X[q]
        k = np.zeros((8, 8))
        for xi, eta in _GP:
            B, dJ = _B(p, xi, eta)
            k += B.T @ D @ B * dJ * t
        dofs = np.ravel([[2 * i, 2 * i + 1] for i in q])
        rows.append(np.repeat(dofs, 8)); cols.append(np.tile(dofs, 8)); vals.append(k.ravel())
    K = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                   shape=(2 * n, 2 * n)).tocsr()
    F = np.zeros(2 * n)
    Lh = H / 2
    top = np.where(np.isclose(X[:, 1], Lh))[0]
    top = top[np.argsort(X[top, 0])]
    for a_, b_ in zip(top[:-1], top[1:]):           # tutarlı düğüm yükleri
        f = sigma * t * (X[b_, 0] - X[a_, 0]) / 2
        F[2 * a_ + 1] += f; F[2 * b_ + 1] += f
    fixed = np.concatenate([2 * np.where(np.isclose(X[:, 0], 0))[0],
                            2 * np.where(np.isclose(X[:, 1], 0))[0] + 1])
    free = np.setdiff1d(np.arange(2 * n), fixed)
    U = np.zeros(2 * n)
    U[free] = spsolve(K[free][:, free], F[free])
    # Gauss noktası gerilmeleri → düğüme ekstrapolasyon → ortalama
    S = np.zeros((n, 3)); cnt = np.zeros(n)
    ext = np.array([[1 + np.sqrt(3) / 2, -0.5, 1 - np.sqrt(3) / 2, -0.5]])
    E4 = np.array([np.roll(ext[0], k) for k in range(4)])  # köşe ← GP
    # GP sırası (-,-),(+,-),(-,+),(+,+) → köşe sırası (-,-),(+,-),(+,+),(-,+)
    perm = [0, 1, 3, 2]
    for q in Q:
        p = X[q]; ue = U[np.ravel([[2 * i, 2 * i + 1] for i in q])]
        sg = np.array([D @ _B(p, xi, eta)[0] @ ue for xi, eta in _GP])[perm]
        S[q] += E4 @ sg; cnt[q] += 1
    S /= cnt[:, None]
    vm = np.sqrt(S[:, 0] ** 2 - S[:, 0] * S[:, 1] + S[:, 1] ** 2 + 3 * S[:, 2] ** 2)
    return U.reshape(-1, 2), S, vm


def heywood_kt_gross(W, d):
    """Sonlu genişlikte delikli şerit: Heywood yaklaşımı, brüt kesite göre."""
    return (2 + (1 - d / W) ** 3) * W / (W - d)
