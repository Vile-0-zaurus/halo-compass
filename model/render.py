"""Render Halo Compass views to PNG (CPU only, matplotlib)."""
import math, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
from matplotlib.patches import Patch
from build123d import Pos
from halo import build, COLORS

BG = "#f7f7f5"
LABELS = [("lra", "Vibration motor (LRA)"), ("drv", "Driver DRV2605L ×8"),
          ("feather", "Feather ESP32-S3"), ("bno", "Compass/IMU BNO085"),
          ("mux", "I2C mux TCA9548A"), ("battery", "LiPo battery"),
          ("motor_pod", "Motor pod"), ("shell", "Main pod shell"), ("strap", "Strap (design choice)")]
LIGHT = np.array([-0.4, -0.6, 0.7]); LIGHT /= np.linalg.norm(LIGHT)

def mesh(solid, tol=0.15):
    v, t = solid.tessellate(tol, 0.3)
    v = np.array([[p.X, p.Y, p.Z] for p in v])
    return v, np.array(t)

def subdivide(pts, max_edge=6.0):
    a, b, c = pts
    if max(np.linalg.norm(a - b), np.linalg.norm(b - c), np.linalg.norm(c - a)) <= max_edge:
        return [pts]
    ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
    out = []
    for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
        out += subdivide(np.array(t), max_edge)
    return out

def shade(rgb, n):
    k = 0.45 + 0.55 * max(0.0, float(np.dot(n, LIGHT)))
    return tuple(min(1, c * k + 0.06) for c in rgb)

def render(parts, path, title, subtitle, elev, azim, focus=None, ghost=("shell", "shell_inner", "shell_cover"),
           show_kinds=None, legend_kinds=None, size=(16, 10), zoom=1.0, max_edge=6.0):
    fig = plt.figure(figsize=size, dpi=110, facecolor=BG)
    ax = fig.add_axes([0, 0.06, 1, 0.84], projection="3d")
    ax.set_facecolor(BG)
    polys, fcs = [], []
    lines = []
    for p in parts:
        if show_kinds and p.kind not in show_kinds:
            continue
        v, t = mesh(p.solid)
        base = COLORS[p.kind]
        is_ghost = p.kind in ghost
        for tri in ([] if is_ghost else t):
            pts = v[tri]
            n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            ln = np.linalg.norm(n)
            if ln == 0:
                continue
            n = n / ln
            c = shade(base, n)
            for sub in subdivide(pts, max_edge):
                polys.append(sub)
                fcs.append((*c, 1.0))
        if is_ghost or p.kind in ("motor_pod",):
            for e in p.solid.edges():
                pts = [e.position_at(s) for s in np.linspace(0, 1, 12)]
                pts = [(q.X, q.Y, q.Z) for q in pts]
                lines += [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    pc = Poly3DCollection(polys, facecolors=fcs, edgecolors=fcs, linewidths=0.35)
    ax.add_collection3d(pc)
    if lines:
        ax.add_collection3d(Line3DCollection(lines, colors="#3d4247", linewidths=0.9, alpha=0.85))
    allpts = np.concatenate(polys)
    if focus is not None:
        lo, hi = focus
    else:
        lo, hi = allpts.min(0), allpts.max(0)
    lo, hi = np.array(lo, float), np.array(hi, float)
    rng = np.maximum(hi - lo, 1e-6)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(tuple(rng), zoom=zoom)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.text(0.02, 0.95, title, fontsize=19, color="#1d1f22", weight="semibold")
    fig.text(0.02, 0.915, subtitle, fontsize=12, color="#5b6066")
    kinds = legend_kinds or [k for k, _ in LABELS]
    handles = [Patch(facecolor=COLORS[k], edgecolor="#888", label=l) for k, l in LABELS if k in kinds]
    fig.legend(handles=handles, loc="lower center", ncol=min(5, len(handles)), frameon=False, fontsize=11)
    fig.savefig(path, facecolor=BG)
    plt.close(fig)

def explode(parts, dist):
    """Move main-pod parts outward from the body, by layer."""
    out = []
    for p in parts:
        k = dist.get(p.kind)
        if k is None:
            out.append(p); continue
        dx, dy = math.cos(p.radial) * k[0], math.sin(p.radial) * k[0]
        dz = k[1]
        if p.kind == "drv" and int(p.name[3:]) >= 4:
            dz -= 10   # separate the two driver rows
        p2 = type(p)(p.name, p.kind, Pos(dx, dy, dz) * p.solid, p.radial)
        out.append(p2)
    return out

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    note = "Concept design, not prototype-validated. Dimensions from official datasheets; strap and shell are design choices."
    parts, info = build(900, "1200")
    dims = f"main pod {info['pod_len_arc']:.0f} × {info['pod_height']:.0f} × {info['pod_thick']:.1f} mm"
    render(parts, f"{out}/halo_belt_w90.png", f"Halo Compass, waist 90 cm, 1200 mAh: {dims}",
           note, elev=24, azim=-62, zoom=1.25, max_edge=12.0)
    pod = [p for p in parts if p.kind not in ("strap", "motor_pod", "clip", "buckle", "grip") and not
           (p.kind == "lra" and p.name != "lra_back")]
    lo = np.array([-72, -172, -26]); hi = np.array([72, -128, 26])
    render(pod, f"{out}/halo_main_pod_w90.png", f"Main pod (centre back): {dims}",
           "Seen from outside, shell as outline. Boards follow the waist curve; the back motor sits behind them, against the body.",
           elev=28, azim=-112, focus=(lo, hi), zoom=1.0,
           legend_kinds=["lra", "drv", "feather", "bno", "mux", "battery", "shell"])
    ex = explode(pod, {"shell_cover": (70, 0), "lightpipe": (55, 0), "plunger": (55, 0), "shell_inner": (0, 0), "drv": (40, 0), "bno": (40, 0),
                       "feather": (0, 0), "mux": (0, 0), "battery": (0, 0), "lra": (-18, 0),
                       "deck": (20, 0), "stake": (20, 0), "pin": (0, 0)})
    lo2 = np.array([-80, -240, -38]); hi2 = np.array([80, -110, 26])
    render(ex, f"{out}/halo_main_pod_exploded.png", "Main pod, exploded (outward from the body)",
           "Nearest the body: back motor. Layer 1: Feather + mux, battery. Layer 2: 8 drivers + IMU. Outside: shell.",
           elev=40, azim=-108, focus=(lo2, hi2), zoom=1.0,
           legend_kinds=["lra", "drv", "feather", "bno", "mux", "battery", "shell"])
    print("rendered")
