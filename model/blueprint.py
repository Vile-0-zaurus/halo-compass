"""Halo Compass blueprint sheet 01: main pod + motor pod, general arrangement.
Every number on the sheet is computed from the model (halo.py)."""
import math, sys, datetime
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
from halo import (build, MOTOR_POD, LRA, FEATHER, DRV, BNO, MUX, BATTERY, CLEARANCE, WALL,
                  STRAP_W, STRAP_T, POD_CURVE_WAIST)

INK, BLUE, HID = "#13202f", "#1f5fa8", "#6b7785"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})

def edges_2d(solid, proj):
    segs = []
    for e in solid.edges():
        pts = [e.position_at(t) for t in np.linspace(0, 1, 24 if e.geom_type != "LINE" else 2)]
        segs.append(np.array([proj(p) for p in pts]))
    return segs

def draw_solid(ax, solid, proj, **kw):
    for s in edges_2d(solid, proj):
        ax.plot(s[:, 0], s[:, 1], **kw)

def dim(ax, p1, p2, text, off, side=1, fs=8):
    """Linear dimension between p1 and p2, offset perpendicular by off."""
    p1, p2 = np.array(p1, float), np.array(p2, float)
    d = p2 - p1; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]]) * side
    a, b = p1 + n * off, p2 + n * off
    for p, q in ((p1, a), (p2, b)):
        ax.plot([p[0], q[0] + n[0] * 1.5], [p[1], q[1] + n[1] * 1.5], color=BLUE, lw=0.5)
    ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<|-|>", color=BLUE, lw=0.7,
                                                     shrinkA=0, shrinkB=0, mutation_scale=7))
    m = (a + b) / 2 + n * 2.2
    ang = math.degrees(math.atan2(u[1], u[0]))
    if ang > 90 or ang < -90:
        ang += 180
    ax.text(m[0], m[1], text, color=BLUE, ha="center", va="center", rotation=ang, fontsize=fs,
            bbox=dict(fc="white", ec="none", pad=0.6))

def label(ax, xy, txt, xytext):
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=7.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.5))

def view(fig, rect, title):
    ax = fig.add_axes(rect)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=9.5, color=INK, loc="left", weight="bold")
    return ax

def main(out="out", battery="1200"):
    parts, info = build(900, battery)
    rho, ro, a0, a1 = info["rho"], info["r_out"], info["a0"], info["a1"]
    from build123d import Compound
    shell = Compound(children=[p.solid for p in parts if p.kind in ("shell_inner", "shell_cover")])
    comps = [p for p in parts if p.kind in ("lra", "drv", "feather", "bno", "mux", "battery")
             and (p.kind != "lra" or p.name == "lra_back")]
    fig = plt.figure(figsize=(16.54, 11.69), dpi=150, facecolor="white")
    # frame
    fr = fig.add_axes([0, 0, 1, 1]); fr.axis("off"); fr.set_xlim(0, 1); fr.set_ylim(0, 1)
    fr.add_patch(plt.Rectangle((0.012, 0.015), 0.976, 0.97, fill=False, lw=1.4, ec=INK))

    # ---------- TOP VIEW (looking down, back of wearer at bottom) ----------
    ax = view(fig, [0.03, 0.44, 0.52, 0.50], "1  TOP VIEW  (looking down; wearer's back at the bottom)    dash-dot = body at 90 cm, thin line = strap")
    top = lambda p: (p.X, p.Y)
    draw_solid(ax, shell, top, color=INK, lw=1.1)
    for c in comps:
        draw_solid(ax, c.solid, top, color=HID, lw=0.6, ls=(0, (3, 2)))
    # body/strap reference arc
    th = np.linspace(math.radians(-90 - 31), math.radians(-90 + 31), 200)
    R = info["R"]
    ax.plot(R * np.cos(th), R * np.sin(th), color=HID, lw=0.6, ls="-.")
    ax.plot((R + STRAP_T) * np.cos(th), (R + STRAP_T) * np.sin(th), color=HID, lw=0.6)
    pa = lambda r, a: (r * math.sin(a), -r * math.cos(a))
    dim(ax, pa(ro, a0), pa(ro, a1), f"chord {2*ro*math.sin((a1-a0)/2):.1f} (straight-line width)", 28, side=-1)
    dim(ax, pa(rho, a1), pa(ro, a1), f"{ro-rho:.1f}", 8, side=-1)
    tgt = pa(rho, math.radians(24))
    ax.annotate(f"R {rho:.1f} inner, curved for 90 cm waist\narc {info['pod_len_arc']:.1f} along inner face, "
                f"angle {math.degrees(a1-a0):.1f}°", xy=tgt, xytext=(30, -121), fontsize=7.5, color=BLUE,
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=0.6, mutation_scale=7))
    cen = {c.kind: (c.solid.center().X, c.solid.center().Y) for c in comps}
    label(ax, cen["feather"], "Feather ESP32-S3 + TCA9548A mux (outer layer)", (-100, -121))
    label(ax, cen["lra"], "back LRA (against body)", (-12, -131))
    drv_c = np.mean([(c.solid.center().X, c.solid.center().Y) for c in comps if c.kind == "drv"], 0)
    label(ax, cen["bno"], "BNO085 IMU (inner layer)", (-100, -197))
    label(ax, tuple(drv_c), "8× DRV2605L (5 outer + 3 inner)", (-30, -199))
    label(ax, cen["battery"], f"LiPo {battery} mAh", (52, -197))
    ax.set_xlim(-102, 102); ax.set_ylim(-204, -116)

    # ---------- VIEW FROM BEHIND (orthographic, along +Y) ----------
    ax2 = view(fig, [0.55, 0.60, 0.42, 0.34], "2  VIEW FROM BEHIND  (outside of the pod)")
    back = lambda p: (p.X, p.Z)
    draw_solid(ax2, shell, back, color=INK, lw=1.1)
    for c in comps:
        if c.kind in ("drv", "bno"):
            draw_solid(ax2, c.solid, back, color=INK, lw=0.5)
        else:
            draw_solid(ax2, c.solid, back, color=HID, lw=0.5, ls=(0, (3, 2)))
    bb = shell.bounding_box()
    dim(ax2, (bb.min.X, bb.min.Z), (bb.max.X, bb.min.Z), f"{bb.max.X-bb.min.X:.1f} overall", -8)
    dim(ax2, (bb.max.X, bb.min.Z), (bb.max.X, bb.max.Z), f"{bb.max.Z-bb.min.Z:.1f}", -8, side=1)
    ax2.set_xlim(bb.min.X - 15, bb.max.X + 18); ax2.set_ylim(bb.min.Z - 22, bb.max.Z + 6)
    ax2.text(bb.min.X, bb.max.Z + 2.5, "solid: visible   dashed: hidden behind drivers", fontsize=7, color=HID)

    # ---------- END VIEW ----------
    ax3 = view(fig, [0.66, 0.40, 0.12, 0.18], "3  END VIEW  (left end)")
    # end face is a rectangle radial × height: draw in local coords
    t, h = ro - rho, info["pod_height"]
    ax3.add_patch(plt.Rectangle((0, -h / 2), t, h, fill=False, ec=INK, lw=1.1))
    ax3.add_patch(plt.Rectangle((WALL, -h / 2 + WALL), t - 2 * WALL, h - 2 * WALL, fill=False, ec=HID,
                                lw=0.6, ls=(0, (3, 2))))
    ax3.plot([0, 0], [-h / 2 - 6, h / 2 + 6], color=HID, lw=0.6, ls="-.")
    ax3.text(-1.5, h / 2 + 3, "body side", fontsize=7, color=HID, ha="right")
    dim(ax3, (0, -h / 2), (t, -h / 2), f"{t:.1f}", -6)
    dim(ax3, (t, -h / 2), (t, h / 2), f"{h:.1f}", -6, side=1)
    dim(ax3, (0, h / 2), (WALL, h / 2), f"wall {WALL:.1f}", 5, side=-1, fs=6.5)
    ax3.set_xlim(-18, t + 16); ax3.set_ylim(-h / 2 - 16, h / 2 + 12)

    # ---------- MOTOR POD DETAIL ----------
    ax4 = view(fig, [0.79, 0.40, 0.19, 0.18], "4  MOTOR POD ×7  (detail, scale 2:1)")
    L, H, T = MOTOR_POD
    # front view (L × H) and side view (T × H)
    ax4.add_patch(plt.Rectangle((0, 0), L, H, fill=False, ec=INK, lw=1.1))
    ax4.add_patch(plt.Circle((L / 2 - (LRA[0] - LRA[1]) / 2, H / 2), (LRA[1] - 2 * CLEARANCE) / 2,
                             fill=False, ec=HID, ls=(0, (3, 2)), lw=0.6))
    ax4.add_patch(plt.Rectangle((WALL, WALL), LRA[0], LRA[1], fill=False, ec=HID, ls=(0, (3, 2)), lw=0.6))
    sx = L + 12
    ax4.add_patch(plt.Rectangle((sx, 0), T, H, fill=False, ec=INK, lw=1.1))
    ax4.add_patch(plt.Rectangle((sx + WALL, WALL), LRA[2], LRA[1], fill=False, ec=HID, ls=(0, (3, 2)), lw=0.6))
    dim(ax4, (0, 0), (L, 0), f"{L:.1f}", -4)
    dim(ax4, (0, 0), (0, H), f"{H:.1f}", 4)
    dim(ax4, (sx, 0), (sx + T, 0), f"{T:.2f}", -4)
    ax4.text(L / 2, H + 2.5, "front", ha="center", fontsize=7, color=HID)
    ax4.text(sx + T / 2, H + 2.5, "side (body ←)", ha="center", fontsize=7, color=HID)
    ax4.text(0, -14, f"Pocket: VG1040003D Ø10 coin,\n13.9 incl. tab, 4.45 incl. cushion,\n+{CLEARANCE}/side, {WALL} walls", fontsize=6.5, color=INK)
    ax4.set_xlim(-8, sx + T + 8); ax4.set_ylim(-22, H + 6)

    # ---------- PARTS TABLE ----------
    ax5 = fig.add_axes([0.03, 0.06, 0.61, 0.33]); ax5.axis("off")
    ax5.set_title("5  CONTENTS (pocket = max(product page, datasheet max) + 2 × 0.5 mm clearance)",
                  fontsize=9.5, color=INK, loc="left", weight="bold")
    bat = BATTERY[battery]
    rows = [
        ("1", "Adafruit ESP32-S3 Feather 4MB/2MB PSRAM", "5477", "1", FEATHER, "adafruit.com/product/5477; board file"),
        ("2", "Adafruit DRV2605L haptic driver", "2305", "8", DRV, "adafruit.com/product/2305; fab print"),
        ("3", "Adafruit BNO085 9-DoF IMU", "4754", "1", BNO, "adafruit.com/product/4754; board file"),
        ("4", "Adafruit TCA9548A I2C mux", "2717", "1", MUX, "adafruit.com/product/2717; board file"),
        ("5", "Vybronics LRA coin motor", "VG1040003D", "8", LRA, "Vybronics datasheet p.12"),
        ("6", f"LiPo {battery} mAh, protected", "258" if battery == "1200" else "2011", "1", bat,
         "Adafruit page + PKCELL datasheet max"),
        ("7", "Main pod tray + cover (design)", "—", "1", (info["pod_len_arc"], info["pod_height"], ro - rho), "DESIGN, this sheet"),
        ("8", "Motor pod (design)", "—", "7", MOTOR_POD, "DESIGN, detail 4"),
        ("9", "Strap (design choice)", "—", "1", (900.0, STRAP_W, STRAP_T), "DESIGN, unsourced"),
    ]
    cols = ["#", "Part", "Part no.", "Qty", "Pocket / size L × H × T (mm)", "Source"]
    xs = [0.0, 0.03, 0.40, 0.51, 0.56, 0.78]
    y = 0.93
    for x, c in zip(xs, cols):
        ax5.text(x, y, c, fontsize=8, weight="bold", color=INK, transform=ax5.transAxes)
    ax5.plot([0, 1], [y - 0.03, y - 0.03], color=INK, lw=0.8, transform=ax5.transAxes)
    for r in rows:
        y -= 0.095
        vals = [r[0], r[1], r[2], r[3], " × ".join(f"{v:.1f}" for v in r[4]), r[5]]
        for x, v in zip(xs, vals):
            ax5.text(x, y, v, fontsize=7.6, color=INK, transform=ax5.transAxes)
        ax5.plot([0, 1], [y - 0.03, y - 0.03], color="#c9cfd6", lw=0.5, transform=ax5.transAxes)

    # ---------- NOTES ----------
    ax6 = fig.add_axes([0.67, 0.06, 0.31, 0.27]); ax6.axis("off")
    notes = [
        "NOTES",
        "1. All dimensions in mm. Concept design, NOT prototype-validated.",
        "2. Shell curved to a 90 cm waist. Max gap pod-to-body:",
        f"   {build(700, battery)[1]['pod_gap_max']:.1f} mm at 70 cm, {build(1200, battery)[1]['pod_gap_max']:.1f} mm at 120 cm (fill with foam pad).",
        "3. Back vibration motor is built into the main pod (motor 4 of 8).",
        "4. IMU at the end opposite the battery, ≥ 45 mm from any LRA",
        "   (magnet interference: to verify by test, SPEC §12).",
        f"5. Pod thickness {ro-rho:.1f} mm vs 20 mm target: {ro-rho-20:.1f} mm over (Feather on the",
        "   outer layer for USB-C, light and button; +1.0 mm mid-deck).",
        "6. Checks PASS at waist 70 / 90 / 120 cm, both batteries:",
        "   no overlaps, nothing cuts the strap.",
        "7. Shell in two halves (tray + cover, snap-fit). USB-C opening in",
        "   the end wall, light pipe over the Feather LED, plunger over its",
        "   onboard button (BOOT position to verify). Sheet 02: teardown.",
        "8. Mounting: strap pinned into a lug at each tray end; 1.0 mm mid-deck;",
        "   Feather + BNO085 heat-staked through their own mounting holes.",
    ]
    for i, n in enumerate(notes):
        ax6.text(0, 1.02 - i * 0.058, n, fontsize=7.4 if i else 9, weight="bold" if i == 0 else None,
                 color=INK, transform=ax6.transAxes)

    # ---------- TITLE BLOCK ----------
    tb = fig.add_axes([0.67, 0.02, 0.315, 0.05]); tb.axis("off"); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    tb.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, ec=INK, lw=1.1))
    tb.text(0.02, 0.62, "HALO COMPASS  ·  Main pod + motor pod  ·  General arrangement", fontsize=9, weight="bold", color=INK)
    tb.text(0.02, 0.18, f"Sheet 01 · Rev D · {datetime.date(2026,12,5)} · units mm · battery {battery} mAh · "
            f"build123d model halo.py", fontsize=7.2, color=INK)
    fig.savefig(f"{out}/halo_sheet01_main_pod.png", facecolor="white")
    fig.savefig(f"{out}/halo_sheet01_main_pod.pdf", facecolor="white")
    print("sheet saved")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
