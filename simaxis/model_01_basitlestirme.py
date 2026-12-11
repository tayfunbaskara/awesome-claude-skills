"""Konu 01 · Geometri basitleştirme. Kademeli lama, yarım model (y=0 simetri).

Geniş bölüm: x 0-100 mm, yükseklik 60 mm. Dar bölüm: x 100-200 mm, yükseklik 40 mm.
Omuz radyüsü r (0 = keskin köşe). Geniş bölümde, simetri ekseni üzerinde Ø8 mm delik (x=40).
Kalınlık 5 mm, çelik E=210 GPa ν=0,3, dar uçta 100 MPa çekme, x=0'da u_x=0.
"""
import json, os, sys
import numpy as np
from fea2d import quad_mesh, solve, edge_traction_x, jacobian_ratio

E, NU, T, SIG = 210000.0, 0.3, 5.0, 100.0
HX, HR = 40.0, 4.0


def build(r, hole):
    def f(occ):
        P = lambda x, y: occ.addPoint(x, y, 0)
        pts = []
        if hole:
            a, b, c = P(0, 0), P(HX - HR, 0), P(HX + HR, 0); cen = P(HX, 0)
            top = P(HX, HR)
            seg = [occ.addLine(a, b), occ.addCircleArc(b, cen, top), occ.addCircleArc(top, cen, c)]
            start = c
        else:
            a = P(0, 0); start = a; seg = []
        p1, p2 = P(200, 0), P(200, 20)
        seg += [occ.addLine(start, p1), occ.addLine(p1, p2)]
        if r > 0:
            q1, q2, cf = P(100 + r, 20), P(100, 20 + r), P(100 + r, 20 + r)
            seg += [occ.addLine(p2, q1), occ.addCircleArc(q1, cf, q2)]; last = q2
        else:
            q = P(100, 20); seg += [occ.addLine(p2, q)]; last = q
        p5, p6 = P(100, 30), P(0, 30)
        seg += [occ.addLine(last, p5), occ.addLine(p5, p6), occ.addLine(p6, a)]
        cl = occ.addCurveLoop(seg); occ.addPlaneSurface([cl])
    return f


def run(r, hole, h=4.0, hf=0.5):
    refine = [(100 + r * 0.3, 20 + r * 0.3, hf, max(3 * r, 4))]
    if hole:
        refine.append((HX, 0, hf, 3 * HR))
    X, Q = quad_mesh(build(r, hole), h, refine)
    tol = 1e-6
    fx = np.where(abs(X[:, 0]) < tol)[0]
    sym = np.where((abs(X[:, 1]) < tol))[0]
    fixed = np.concatenate([2 * fx, 2 * sym + 1])
    F = edge_traction_x(X, np.where(abs(X[:, 0] - 200) < tol)[0], SIG, T)
    U, S, vm = solve(X, Q, E, NU, T, fixed, F)
    near_f = np.hypot(X[:, 0] - 100, X[:, 1] - 20) < r + 6
    near_h = np.hypot(X[:, 0] - HX, X[:, 1]) < HR + 4
    res = dict(r=r, hole=hole, hf=hf, n_el=len(Q), n_dof=2 * len(X),
               peak_fillet=float(vm[near_f].max()),
               peak_hole=float(vm[near_h].max()) if hole else None,
               u_tip=float(U[abs(X[:, 0] - 200) < tol, 0].mean()),
               jac_min=float(jacobian_ratio(X, Q).min()))
    return res, (X, Q, U, S, vm)


if __name__ == "__main__":
    out = {}
    for name, r, hole in [("A_tam", 6, True), ("B_deliksiz", 6, False), ("C_keskin", 0, False)]:
        out[name] = []
        for hf in [2.0, 1.0, 0.5, 0.25, 0.125]:
            res, _ = run(r, hole, hf=hf)
            out[name].append(res)
            print(name, json.dumps({k: (round(v, 4) if isinstance(v, float) else v)
                                    for k, v in res.items()}, ensure_ascii=False))
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "out", "model_01.json"), "w"),
              indent=1)
