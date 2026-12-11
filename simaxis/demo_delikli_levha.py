"""Örnek: delikli çekme levhası. Çözer, ağ yakınsamasını kontrol eder, kareleri üretir."""
import os
import numpy as np
import matplotlib.pyplot as plt
from fea import plate_with_hole_mesh, solve_plate, heywood_kt_gross
from render import *
from render import _txt

OUT = os.path.join(os.path.dirname(__file__), "out"); os.makedirs(OUT, exist_ok=True)
W, H, d, t = 100.0, 300.0, 20.0, 1.0          # mm
E, nu, sig = 210000.0, 0.3, 100.0              # MPa (çelik), uzak alan çekme
NOTE = "2B düzlem gerilme · çelik E = 210 GPa, ν = 0,3 · uzak alan çekme 100 MPa · W = 100, d = 20 mm"

# --- ağ yakınsaması
levels = [(2, 4), (3, 6), (4, 8), (6, 12), (8, 16), (12, 24)]
conv = []
for m, nr in levels:
    X, Q = plate_with_hole_mesh(W, H, d, m, nr, ny=12)
    U, S, vm = solve_plate(X, Q, E, nu, t, sig, W, H)
    conv.append((8 * m, len(Q), vm.max()))
    print(f"delik çevresi {8*m:3d} quad | {len(Q)*4:5d} eleman (tam model) | pik σvM = {tr(vm.max())} MPa")
kt_ref = heywood_kt_gross(W, d)
print(f"Heywood referansı: {tr(kt_ref * sig)} MPa")

# Kartlar için orta ağ: delik çevresinde 32 quad (kural: 12-16 ve üstü, çift)
X, Q = plate_with_hole_mesh(W, H, d, 4, 8, ny=12)
U, S, vm = solve_plate(X, Q, E, nu, t, sig, W, H)
Xf, Qf, Vf = mirror_quarter(X, Q, vm, U, 0)
# ince ağ değeri (ekrana yazılan sayı yakınsamış modelden)
Xf_, Qf_ = plate_with_hole_mesh(W, H, d, *levels[-1], ny=12)
Uf_, _, vmf_ = solve_plate(Xf_, Qf_, E, nu, t, sig, W, H)
peak = vmf_.max()
VMIN, VMAX = 0.0, 300.0


def result_short(cmap, name, fname, scale=200):
    fig = canvas("T")
    headline(fig, "Gerilme yığılması", "Delik gerilmeyi\n3 katına çıkarır")
    ax = fig.add_axes([0.10, 0.42, 0.62, 0.24])
    Xd, Qd, Vd = mirror_quarter(Xf_, Qf_, vmf_, Uf_, scale)   # pik değerin geldiği ince ağ
    contour(ax, Xd, Qd, Vd, VMIN, VMAX, cmap)
    ax.set_xlim(-W * 0.62, W * 0.62); ax.set_ylim(-H * 0.36, H * 0.36)
    hot_ring(ax, d / 2, 0, 7, f"{tr(peak, 0)} MPa")
    legend(fig, [0.78, 0.44, 0.035, 0.20], VMIN, VMAX, "von Mises", "MPa", cmap)
    _txt(fig, 70, 1120, f"Deformasyon ölçeği ×{scale}", 30, "light", GRAY)
    _txt(fig, 70, 1160, NOTE.replace(" · W", "\nW"), 30, "light", GRAY)
    body_lines(fig, [("Uzak alanda 100 MPa", True),
                     (f"Delik kenarında {tr(peak, 0)} MPa", True),
                     ("Kt ≈ 3: Kirsch çözümü", False)])
    fig.savefig(os.path.join(OUT, fname), facecolor=BG); plt.close(fig)


result_short(SIMAXIS_CMAP, "simaxis", "short_sonuc_simaxis.png")
result_short(plt.get_cmap("turbo"), "rainbow", "short_sonuc_rainbow.png")

# --- quad ağ kartı (kural: tria yok, delik çevresi çift sayıda eşit quad)
fig = canvas("T")
headline(fig, "Ağ kuralı", "Delik çevresinde\nçift sayıda quad")
ax = fig.add_axes([0.12, 0.36, 0.76, 0.32])
Xm, Qm, _ = mirror_quarter(X, Q, vm)
shaded(ax, Xm, Qm, show_mesh=True)
ax.set_xlim(-W * 0.55, W * 0.55); ax.set_ylim(-W * 0.55, W * 0.55)
hot_ring(ax, 0, 0, d * 0.75, "32 quad")
body_lines(fig, [("Kritik delik: 12-16 ve üstü, çift sayı", True),
                 ("Kenarda üçgen yok", True),
                 ("En az 2 katman pul bölgesi", False)])
fig.savefig(os.path.join(OUT, "short_mesh_kurali.png"), facecolor=BG); plt.close(fig)

# --- uzun video: yakınsama grafiği
fig = canvas("T", vertical=False)
headline(fig, "Ağ yakınsaması", "Pik gerilme ağa bağlı mı?")
ax = fig.add_axes([0.08, 0.18, 0.48, 0.55], facecolor="none")
n_ = [c[0] for c in conv]; p_ = [c[2] for c in conv]
ax.axhline(kt_ref * sig, color=GRAY, ls="--", lw=1.5)
ax.text(n_[-1], kt_ref * sig - 8, f"Heywood: {tr(kt_ref * sig, 0)} MPa", ha="right",
        color=GRAY, family=FONT, fontsize=20, weight=300)
ax.plot(n_, p_, "-o", color=ACCENT["T"], lw=3, ms=9)
for s in ax.spines.values(): s.set_color(GRAY)
ax.spines[["top", "right"]].set_visible(False)
ax.tick_params(colors=TXT, labelsize=18)
ax.yaxis.set_major_formatter(lambda v, _: tr(v, 0))
ax.set_xlabel("Delik çevresindeki quad sayısı", color=GRAY, family=FONT, fontsize=22, weight=300)
ax.set_ylabel("Pik von Mises [MPa]", color=GRAY, family=FONT, fontsize=22, weight=300)
for i, (nq, ne, pv) in enumerate(conv):
    _txt(fig, 1200, 330 + i * 70, f"{nq:>3d} quad   →   {tr(pv, 1)} MPa", 44,
         "regular", TXT if i else GRAY)
_txt(fig, 1200, 330 + len(conv) * 70 + 30,
     "Düzgün delik tekil değildir:\ndeğer ağ sıklaştıkça yakınsar.", 36, "light", GRAY)
_txt(fig, 90, 1010, NOTE, 26, "light", GRAY)
fig.savefig(os.path.join(OUT, "uzun_yakinsama.png"), facecolor=BG); plt.close(fig)
print("çıktılar:", sorted(os.listdir(OUT)))
