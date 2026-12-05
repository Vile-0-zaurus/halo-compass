"""Halo Compass blueprint sheet 02: teardown / exploded assembly with step balloons.
Step numbers come from looks.STEPS, the same list the demo's 'Take it apart' mode uses."""
import math, sys, datetime
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
from build123d import Pos
from halo import build, COLORS
from looks import STEPS, part_meta, KIND_INFO
from render import mesh, shade, subdivide

INK, BLUE = "#13202f", "#1f5fa8"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})

def moved(p, dist, dz=0.0):
    return Pos(math.cos(p.radial) * dist, math.sin(p.radial) * dist, dz) * p.solid

def draw(ax, items, balloons, elev, azim, lo, hi, max_edge=7.0):
    polys, fcs, lines = [], [], []
    for solid, kind, ghost in items:
        v, t = mesh(solid)
        base = COLORS.get(kind, (0.7, 0.7, 0.72))
        if ghost:
            for e in solid.edges():
                pts = [(q.X, q.Y, q.Z) for q in (e.position_at(s) for s in np.linspace(0, 1, 10))]
                lines += [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
            continue
        for tri in t:
            pts = v[tri]; n = np.cross(pts[1] - pts[0], pts[2] - pts[0]); ln = np.linalg.norm(n)
            if ln == 0:
                continue
            c = shade(base, n / ln)
            for sub in subdivide(pts, max_edge):
                polys.append(sub); fcs.append((*c, 1.0))
    ax.add_collection3d(Poly3DCollection(polys, facecolors=fcs, edgecolors=fcs, linewidths=0.3))
    if lines:
        ax.add_collection3d(Line3DCollection(lines, colors="#55606b", linewidths=0.6))
    lo, hi = np.array(lo, float), np.array(hi, float)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(tuple(hi - lo)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    ax.figure.canvas.draw()
    for (x, y, z), num, (ox, oy) in balloons:
        X, Y, _ = proj3d.proj_transform(x, y, z, ax.get_proj())
        ax.annotate(str(num), xy=(X, Y), xytext=(ox, oy), textcoords="offset points", ha="center", va="center",
                    fontsize=9, weight="bold", color=INK,
                    bbox=dict(boxstyle="circle,pad=0.32", fc="white", ec=INK, lw=0.9),
                    arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkA=7, shrinkB=1))

def main(out="out"):
    parts, info = build(900, "1200")
    meta = part_meta(parts)
    byname = {p.name: p for p in parts}
    fig = plt.figure(figsize=(16.54, 11.69), dpi=150, facecolor="white")
    fr = fig.add_axes([0, 0, 1, 1]); fr.axis("off"); fr.set_xlim(0, 1); fr.set_ylim(0, 1)
    fr.add_patch(plt.Rectangle((0.012, 0.015), 0.976, 0.97, fill=False, lw=1.4, ec=INK))

    # ---------- main pod, exploded outward by layer ----------
    D = 42.0
    pod_names = [n for n, m in meta.items() if 1 <= m["step"] <= 11]
    items, balloons, seen = [], [], set()
    offs = {1: (0, 60), 2: (30, 55), 3: (-10, 62), 4: (-30, -60), 5: (40, 58), 6: (-60, 30), 7: (-10, -62),
            8: (-55, 45), 9: (45, -55), 10: (70, 45), 11: (75, -20)}
    for n in pod_names:
        p, m = byname[n], meta[n]
        dist = m["layer"] * D if n != "lra_back" else -22.0
        s = moved(p, dist)
        items.append((s, p.kind, False))
        if m["step"] not in seen:
            seen.add(m["step"]); c = s.center()
            balloons.append(((c.X, c.Y, c.Z), m["step"], offs.get(m["step"], (40, 30))))
    ax = fig.add_axes([0.02, 0.36, 0.62, 0.58], projection="3d")
    draw(ax, items, balloons, elev=26, azim=-18, lo=(-100, -330, -45), hi=(100, -105, 45))
    fig.text(0.03, 0.935, "1  MAIN POD, EXPLODED (outward from the body)  ·  balloons = teardown step",
             fontsize=9.5, weight="bold", color=INK)

    # ---------- motor pod detail (steps 11), buckle (12) ----------
    det = []
    mp, lr, cl, gp = byname["motor_pod0"], byname["lra0"], byname["clip0"], byname["grip0"]
    det.append((moved(mp, 0), "motor_pod", False)); det.append((moved(lr, 16), "lra", False))
    det.append((moved(cl, -14), "clip", False)); det.append((moved(gp, -7), "grip", False))
    c = moved(mp, 0).center()
    ax2 = fig.add_axes([0.64, 0.56, 0.34, 0.36], projection="3d")
    draw(ax2, det, [((c.X, c.Y, c.Z), 12, (55, 35))], elev=20, azim=35,
         lo=(-30, 125, -28), hi=(30, 180, 28), max_edge=3.0)
    fig.text(0.65, 0.935, "2  MOTOR POD ×7 (pod, motor, clip, grip pad)  ·  step 12", fontsize=9.5, weight="bold", color=INK)
    fig.text(0.65, 0.57, "Motor pulled out of the pod (outward); grip pad and clip pulled off (toward the body).\n"
             "Step 13: buckle off; the strap is left.", fontsize=7.8, color=INK)

    # ---------- step table ----------
    ax5 = fig.add_axes([0.03, 0.08, 0.94, 0.27]); ax5.axis("off")
    fig.text(0.03, 0.36, "3  TEARDOWN STEPS (reverse order = assembly)  ·  same numbers as the demo's 'Take it apart' mode",
             fontsize=9.5, weight="bold", color=INK)
    cols = ["Step", "Action", "Parts", "Qty", "Part no."]
    xs = [0.0, 0.05, 0.42, 0.78, 0.83]
    y = 0.95
    for x, c_ in zip(xs, cols):
        ax5.text(x, y, c_, fontsize=8, weight="bold", color=INK, transform=ax5.transAxes)
    ax5.plot([0, 1], [y - 0.035, y - 0.035], color=INK, lw=0.8, transform=ax5.transAxes)
    for i, (text, names) in enumerate(STEPS):
        y -= 0.068
        kinds = sorted({meta[n]["kind"] for n in names})
        titles = ", ".join(dict.fromkeys(KIND_INFO[k][0] for k in kinds))
        partnos = ", ".join(dict.fromkeys(KIND_INFO[k][2] for k in kinds if KIND_INFO[k][2] != "design")) or "design"
        cnt = [sum(meta[n]["kind"] == k for n in names) for k in kinds]
        if len(kinds) == 1:
            qty = cnt[0]
        elif len(set(cnt)) == 1:
            qty = f"{cnt[0]} set" + ("s" if cnt[0] > 1 else "")
        else:
            qty = " + ".join(str(c) for c in cnt)
        for x, v in zip(xs, [str(i + 1), text, titles, str(qty), partnos]):
            ax5.text(x, y, v[:70], fontsize=7.6, color=INK, transform=ax5.transAxes)
        ax5.plot([0, 1], [y - 0.03, y - 0.03], color="#c9cfd6", lw=0.5, transform=ax5.transAxes)

    tb = fig.add_axes([0.62, 0.02, 0.365, 0.045]); tb.axis("off"); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    tb.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, ec=INK, lw=1.1))
    tb.text(0.02, 0.6, "HALO COMPASS  ·  Teardown / exploded assembly", fontsize=9, weight="bold", color=INK)
    tb.text(0.02, 0.16, f"Sheet 02 · Rev C · {datetime.date(2026, 12, 5)} · concept design, not prototype-validated · halo.py + looks.py",
            fontsize=7, color=INK)
    fig.savefig(f"{out}/halo_sheet02_teardown.png", facecolor="white")
    fig.savefig(f"{out}/halo_sheet02_teardown.pdf", facecolor="white")
    print("sheet 02 saved")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
