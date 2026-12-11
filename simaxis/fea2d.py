"""Genel 2B düzlem gerilme çözücüsü (Q4) + tamamen quad ağ üretimi.

Ağ: geometri çekirdeği ile serbest ağ → quad birleştirme → alt bölme (üçgen kalmaz).
Bu modül yalnızca hesap içindir; ekranda hiçbir araç adı geçmez.
"""
import numpy as np
import gmsh
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from fea import _B, _GP


def quad_mesh(build, h, refine=None):
    """build(occ) → yüzey etiketleri. refine: [(x, y, h_local, yarıçap)] yerel sıklaştırma."""
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.model.add("m")
    build(gmsh.model.occ); gmsh.model.occ.synchronize()
    fields = []
    for k, (x, y, hl, R) in enumerate(refine or []):
        f = gmsh.model.mesh.field.add("Ball")
        for n, v in dict(XCenter=x, YCenter=y, ZCenter=0, Radius=R, VIn=hl, VOut=h,
                         Thickness=R).items():
            gmsh.model.mesh.field.setNumber(f, n, v)
        fields.append(f)
    if fields:
        fm = gmsh.model.mesh.field.add("Min")
        gmsh.model.mesh.field.setNumbers(fm, "FieldsList", fields)
        gmsh.model.mesh.field.setAsBackgroundMesh(fm)
    for k, v in {"Mesh.MeshSizeMax": h, "Mesh.Algorithm": 8, "Mesh.RecombineAll": 1,
                 "Mesh.RecombinationAlgorithm": 1, "Mesh.SubdivisionAlgorithm": 1,
                 "Mesh.MeshSizeFromPoints": 0, "Mesh.MeshSizeExtendFromBoundary": 0,
                 "Mesh.Smoothing": 10}.items():
        gmsh.option.setNumber(k, v)
    # alt bölme boyutu yarıya indirir → hedef boyutu ikiyle çarp
    gmsh.option.setNumber("Mesh.MeshSizeFactor", 2.0)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    types, _, conn = gmsh.model.mesh.getElements(2)
    gmsh.finalize()
    assert list(types) == [3], f"üçgen kaldı: {types}"
    m = {t: i for i, t in enumerate(tags)}
    X = xyz.reshape(-1, 3)[:, :2]
    Q = np.vectorize(m.get)(conn[0].reshape(-1, 4))
    used = np.unique(Q); remap = -np.ones(len(X), int); remap[used] = np.arange(len(used))
    X, Q = X[used], remap[Q]
    for e in range(len(Q)):                      # saat yönü tersine
        p = X[Q[e]]
        if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
            Q[e] = Q[e][::-1]
    return X, Q


def jacobian_ratio(X, Q):
    """Köşelerde min/max det(J) (Q4 için yaygın tanım)."""
    out = []
    for q in Q:
        p = X[q]
        d = [_B(p, xi, eta)[1] for xi, eta in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        out.append(min(d) / max(d))
    return np.array(out)


def solve(X, Q, E, nu, t, fixed, F):
    D = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    n = len(X); r_, c_, v_ = [], [], []
    for q in Q:
        p = X[q]; k = np.zeros((8, 8))
        for xi, eta in _GP:
            B, dJ = _B(p, xi, eta); k += B.T @ D @ B * dJ * t
        dofs = np.ravel([[2 * i, 2 * i + 1] for i in q])
        r_.append(np.repeat(dofs, 8)); c_.append(np.tile(dofs, 8)); v_.append(k.ravel())
    K = coo_matrix((np.concatenate(v_), (np.concatenate(r_), np.concatenate(c_))),
                   shape=(2 * n, 2 * n)).tocsr()
    free = np.setdiff1d(np.arange(2 * n), fixed)
    U = np.zeros(2 * n); U[free] = spsolve(K[free][:, free], F[free])
    S = np.zeros((n, 3)); cnt = np.zeros(n)
    a, b, c = 1 + np.sqrt(3) / 2, -0.5, 1 - np.sqrt(3) / 2
    E4 = np.array([np.roll([a, b, c, b], k) for k in range(4)]); perm = [0, 1, 3, 2]
    for q in Q:
        p = X[q]; ue = U[np.ravel([[2 * i, 2 * i + 1] for i in q])]
        sg = np.array([D @ _B(p, xi, eta)[0] @ ue for xi, eta in _GP])[perm]
        S[q] += E4 @ sg; cnt[q] += 1
    S /= cnt[:, None]
    vm = np.sqrt(S[:, 0] ** 2 - S[:, 0] * S[:, 1] + S[:, 1] ** 2 + 3 * S[:, 2] ** 2)
    return U.reshape(-1, 2), S, vm


def edge_traction_x(X, nodes, sigma, t):
    """x yönünde düzgün çekme, düz kenardaki düğümlere tutarlı dağıtım."""
    F = np.zeros(2 * len(X)); nodes = nodes[np.argsort(X[nodes, 1])]
    for a, b in zip(nodes[:-1], nodes[1:]):
        f = sigma * t * abs(X[b, 1] - X[a, 1]) / 2
        F[2 * a] += f; F[2 * b] += f
    return F
