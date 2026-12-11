"""Konu 01 kareleri: üç model aynı skala, alt alta; keskin köşe yakınsama grafiği."""
import os, json
import numpy as np
import matplotlib.pyplot as plt
from render import (canvas, headline, body_lines, contour, legend, hot_ring, tr, BG, GRAY,
                    TXT, ACCENT, SIMAXIS_CMAP, _txt)
from model_01_basitlestirme import run

OUT = os.path.join(os.path.dirname(__file__), "out")
data = json.load(open(os.path.join(OUT, "model_01.json")))
VMAX = 200.0
NOTE = "2B düzlem gerilme · çelik E = 210 GPa, ν = 0,3 · t = 5 mm · dar uçta 100 MPa çekme"


def mirror(X, Q, v):
    Xm = X * [1, -1]; Qm = Q[:, ::-1] + len(X)
    return np.vstack([X, Xm]), np.vstack([Q, Qm]), np.concatenate([v, v])


def outline(ax, r, hole):
    t = np.linspace(np.pi / 2, 0, 30)
    xs = [0, 100, 100] + ([] if r == 0 else list(100 + r - r * np.sin(t))) + [200, 200]
    ys = [30, 30, 20 + r] + ([] if r == 0 else list(20 + r - r * np.cos(t)))[:] + [20, 0]
    if r == 0: xs = [0, 100, 100, 200, 200]; ys = [30, 30, 20, 20, 0]
    xs, ys = np.array(xs), np.array(ys)
    ax.plot(np.r_[xs, xs[::-1]], np.r_[ys, -ys[::-1]], color="#C9D1DB", lw=1.2)
    ax.plot([0, 0], [-30, 30], color="#C9D1DB", lw=1.2)
    if hole:
        c = np.linspace(0, 2 * np.pi, 80); ax.plot(40 + 4 * np.cos(c), 4 * np.sin(c), color="#C9D1DB", lw=1.2)


models = {k: run(*p, hf=0.125) for k, p in
          [("A_tam", (6, True)), ("B_deliksiz", (6, False)), ("C_keskin", (0, False))]}

# --- Short karesi: A ve B alt alta, aynı skala
fig = canvas("T")
headline(fig, "Geometri basitleştirme", "Deliği silersen\nneyi kaybedersin?")
rows = [("A_tam", "A · Tam geometri"), ("B_deliksiz", "B · Ø8 delik silindi")]
for i, (k, lab) in enumerate(rows):
    res, (X, Q, U, S, vm) = models[k]
    ax = fig.add_axes([0.07, 0.53 - i * 0.135, 0.70, 0.12])
    contour(ax, *mirror(X, Q, vm), 0, VMAX); outline(ax, 6, res["hole"])
    ax.set_xlim(-2, 202); ax.set_ylim(-33, 33)
    _txt(fig, 70, 700 + i * 259, lab, 34, "regular", TXT)
    hot_ring(ax, 100 + 1.8, 20 + 1.8, 6, f"{tr(res['peak_fillet'], 0)}")
    if res["hole"]:
        hot_ring(ax, 40, 0, 7, f"{tr(res['peak_hole'], 0)}", dy=-1)
legend(fig, [0.84, 0.40, 0.03, 0.22], 0, VMAX, "von Mises", "MPa")
_txt(fig, 70, 1150, "Deformasyon gösterilmiyor · değerler MPa", 28, "light", GRAY)
_txt(fig, 70, 1190, NOTE.replace(" · t", "\nt"), 28, "light", GRAY)
body_lines(fig, [(f"Omuz: {tr(models['A_tam'][0]['peak_fillet'])} → {tr(models['B_deliksiz'][0]['peak_fillet'])} MPa", True),
                 ("Ama en yüksek gerilme silindi", True),
                 ("Uzak ≠ önemsiz", False)])
fig.savefig(os.path.join(OUT, "01_short_karsilastirma.png"), facecolor=BG); plt.close(fig)

# --- Short karesi: keskin köşe
fig = canvas("T")
headline(fig, "Keskin köşe", "Ağ inceldikçe\ngerilme büyür")
res, (X, Q, U, S, vm) = models["C_keskin"]
ax = fig.add_axes([0.07, 0.53, 0.70, 0.14])
contour(ax, *mirror(X, Q, vm), 0, VMAX); outline(ax, 0, False)
ax.set_xlim(70, 140); ax.set_ylim(-5, 35)
hot_ring(ax, 100, 20, 3, "ağa bağlı, güvenilmez")
legend(fig, [0.84, 0.53, 0.03, 0.14], 0, VMAX, "von Mises", "MPa")
ax2 = fig.add_axes([0.16, 0.33, 0.64, 0.14], facecolor="none")
C = data["C_keskin"]; B = data["B_deliksiz"]
h = [c["hf"] for c in C]
ax2.plot(h, [c["peak_fillet"] for c in C], "-o", color=ACCENT["T"], lw=3, ms=8, label="r = 0")
ax2.plot(h, [c["peak_fillet"] for c in B], "-o", color=GRAY, lw=3, ms=8, label="r = 6 mm")
ax2.set_xscale("log", base=2); ax2.invert_xaxis()
ax2.set_xticks(h, [tr(v, 3).rstrip("0").rstrip(",") for v in h])
for s in ax2.spines.values(): s.set_color(GRAY)
ax2.spines[["top", "right"]].set_visible(False); ax2.tick_params(colors=TXT, labelsize=20)
ax2.set_xlabel("Köşedeki eleman boyu [mm]", color=GRAY, fontsize=22, family="Barlow", weight=300)
ax2.set_ylabel("Pik [MPa]", color=GRAY, fontsize=22, family="Barlow", weight=300)
ax2.legend(frameon=False, labelcolor=TXT, fontsize=20, loc="upper left")
body_lines(fig, [(f"{tr(C[0]['peak_fillet'], 0)} → {tr(C[-1]['peak_fillet'], 0)} MPa, durmuyor", True),
                 (f"Uç yer değiştirmesi: {tr(C[0]['u_tip'], 4)} → {tr(C[-1]['u_tip'], 4)} mm", False)],
           y=1395)
fig.savefig(os.path.join(OUT, "01_short_keskin_kose.png"), facecolor=BG); plt.close(fig)
print("ok")
