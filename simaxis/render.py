"""SimAxis görsel şablonu: Short (1080×1920) ve uzun video (1920×1080) kareleri."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.collections import PolyCollection
from matplotlib.tri import Triangulation

HERE = os.path.dirname(__file__)
for f in ("SemiBold", "Regular", "Light"):
    font_manager.fontManager.addfont(os.path.join(HERE, "fonts", f"Barlow-{f}.ttf"))

BG, DOT, GRAY, TXT = "#0B1A2E", "#13243A", "#9AA5B1", "#E6EAEE"
ACCENT = {"T": "#39FF14", "R": "#FF3DCB"}
SIMAXIS_CMAP = LinearSegmentedColormap.from_list(
    "simaxis", ["#1E3654", "#5F7590", "#C9D1DB", "#E6EAEE", "#39FF14"])
FONT = ["Barlow", "DejaVu Sans"]   # ν, → gibi glifler için yedek


def tr(x, nd=1):
    """Türkçe ondalık virgül."""
    return f"{x:.{nd}f}".replace(".", ",")


def _txt(fig, x, y, s, size, weight="regular", color=TXT, **kw):
    fig.text(x / fig.W, 1 - y / fig.Hh, s, fontsize=size * 72 / 100, family=FONT,
             weight={"semibold": 600, "regular": 400, "light": 300}[weight],
             color=color, va="top", **kw)


def canvas(series="T", vertical=True):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    fig.W, fig.Hh, fig.series, fig.vertical = W, H, series, vertical
    bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(H, 0); bg.axis("off")
    gx, gy = np.meshgrid(np.arange(30, W, 60), np.arange(30, H, 60))
    bg.scatter(gx, gy, s=4, c=DOT, lw=0)
    y0, y1 = (250, 1500) if vertical else (90, 990)
    bg.plot([38, 38], [y0, y1], color=ACCENT[series], lw=3, solid_capstyle="butt")
    _txt(fig, 70, y0 - 10 if vertical else 40, "SimAxis·", 34, "semibold", GRAY)
    _txt(fig, 70 + 128, y0 - 10 if vertical else 40, series, 34, "semibold", ACCENT[series])
    return fig


def headline(fig, label, title):
    y = 330 if fig.vertical else 100
    _txt(fig, 70, y, label.upper(), 36, "regular", ACCENT[fig.series])
    _txt(fig, 70, y + 55, title, 96 if fig.vertical else 72, "semibold", TXT, wrap=True)


def body_lines(fig, lines, y=1290):
    """Alt güvenli alan: içerik y=1500'de biter."""
    for i, (s, primary) in enumerate(lines):
        _txt(fig, 70, y + i * 68, s, 56 if primary else 46, "regular" if primary else "light",
             TXT if primary else GRAY)


def mirror_quarter(X, Q, val, U=None, scale=0.0):
    """Çeyrek modeli dört kopyaya yansıtır (yalnızca görüntü)."""
    P = X + scale * U if U is not None else X
    allP, allQ, allV = [], [], []
    for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
        allQ.append(Q + len(allP) * len(P)); allP.append(P * [sx, sy]); allV.append(val)
    return np.vstack(allP), np.vstack(allQ), np.concatenate(allV)


def contour(ax, X, Q, val, vmin, vmax, cmap=SIMAXIS_CMAP, show_mesh=False):
    tris = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])   # yalnız boyama için
    tri = Triangulation(X[:, 0], X[:, 1], tris)
    ax.tripcolor(tri, np.clip(val, vmin, vmax), shading="gouraud", cmap=cmap,
                 vmin=vmin, vmax=vmax, rasterized=True)
    outline_color = "#C9D1DB"
    if show_mesh:   # kural: yalnız düzgün quad ağ çizilir
        ax.add_collection(PolyCollection(X[Q], facecolor="none", edgecolor="#0B1A2E", lw=0.6))
    ax.set_aspect("equal"); ax.axis("off")
    return outline_color


def shaded(ax, X, Q, show_mesh=False):
    """Mesh çizgisiz gölgeli geometri: lacivert-gri dikey gradyan."""
    grad = LinearSegmentedColormap.from_list("g", ["#1E3654", "#5F7590"])
    tris = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    tri = Triangulation(X[:, 0], X[:, 1], tris)
    ax.tripcolor(tri, X[:, 1], shading="gouraud", cmap=grad, rasterized=True)
    if show_mesh:
        ax.add_collection(PolyCollection(X[Q], facecolor="none", edgecolor="#C9D1DB", lw=0.8))
    ax.set_aspect("equal"); ax.axis("off")


def outline(ax, W, H, d):
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(d / 2 * np.cos(t), d / 2 * np.sin(t), color="#C9D1DB", lw=1.5)
    ax.plot([-W / 2, W / 2, W / 2, -W / 2, -W / 2], [-H / 2, -H / 2, H / 2, H / 2, -H / 2],
            color="#C9D1DB", lw=1.5)


def legend(fig, rect, vmin, vmax, name, unit, cmap=SIMAXIS_CMAP, saturated=True, n=5):
    ax = fig.add_axes(rect)
    ax.imshow(np.linspace(1, 0, 256)[:, None], aspect="auto", cmap=cmap)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color(GRAY)
    for i, v in enumerate(np.linspace(vmax, vmin, n)):
        lab = f"{tr(v, 0)}" + (" +" if (i == 0 and saturated) else "")
        ax.text(1.25, 1 - i / (n - 1), lab, transform=ax.transAxes, va="center", ha="left",
                fontsize=24, family=FONT, weight=300, color=TXT)
    ax.text(0.5, 1.04, f"{name} [{unit}]", transform=ax.transAxes, fontsize=24,
            family=FONT, weight=400, color=GRAY, va="bottom", ha="center")
    return ax


def hot_ring(ax, x, y, r, text, color="#39FF14", dy=1):
    ax.add_patch(plt.Circle((x, y), r, fill=False, color=color, lw=3))
    ax.annotate(text, (x + r * 0.7, y + dy * r * 0.7), (x + r * 2.2, y + dy * r * 2.4),
                color=color, fontsize=24, family=FONT, weight=600,
                va="center", arrowprops=dict(arrowstyle="-", color=color, lw=1.5))
