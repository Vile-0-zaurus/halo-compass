"""Halo Compass step 3: parts list (BOM), sheet 03 (motor ring layout), sheet 04 (wiring diagram).
All geometry comes from halo.py; prices are as seen on the dates given, never estimated."""
import csv, math, sys, datetime
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Wedge, Arc
from halo import (build, BUCKLE_BEARING, STRAP_W, STRAP_T, FEATHER, DRV, BNO, MUX, LRA, BATTERY, MOTOR_POD)

INK, BLUE, RED, MUTE = "#13202f", "#1f5fa8", "#d62f33", "#6b7785"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
TODAY = datetime.date(2026, 12, 5)

# ---------------------------------------------------------------- BOM
# price: (low, high) in USD as seen, or None = TBD. seen = date and where.
BOM = [
    # ref, part, part no., qty, price, seen/source, note
    ("U1", "Adafruit ESP32-S3 Feather 4MB Flash 2MB PSRAM", "5477", 1, (17.50, 17.50), "2026-11-29, adafruit.com/product/5477", "USB-C charging + battery gauge built in"),
    ("U2-U9", "Adafruit DRV2605L haptic motor driver", "2305", 8, (7.95, 7.95), "2026-11-01, adafruit.com/product/2305 (SPEC research)", "one per motor"),
    ("U10", "Adafruit BNO085 9-DoF IMU (STEMMA QT)", "4754", 1, (29.50, 29.50), "2026-11-01, adafruit.com/product/4754 (SPEC research)", "compass / heading"),
    ("U11", "Adafruit TCA9548A 1-to-8 I2C multiplexer", "2717", 1, (6.95, 6.95), "2026-11-01, adafruit.com/product/2717 (store page, to verify)", "DRV2605L address is fixed"),
    ("M0-M7", "Vybronics LRA coin motor", "VG1040003D", 8, (4.18, 6.50), "2026-11-29, DigiKey: $4.18 in a search result, $6.50 via an agent's page reader", "conflicting readings: range shown"),
    ("B1", "LiPo 3.7 V 1200 mAh, protected, JST-PH", "Adafruit 258", 1, (9.95, 9.95), "2026-11-29, adafruit.com/product/258", "or 2000 mAh: Adafruit 2011, $12.50 (2026-11-29)"),
    ("W1", "STEMMA QT / Qwiic JST-SH cables (Feather-mux, mux-drivers, IMU)", "TBD", None, None, "TBD", "count and lengths depend on final board placement"),
    ("W2", "Motor wire, 2-core, to the 7 motor pods", "TBD", None, None, "TBD", "lengths on sheet 04; gauge TBD"),
    ("H1", "Main pod tray", "design", 1, None, "DESIGN", "printed or moulded; material TBD"),
    ("H2", "Main pod cover (with engraved logo)", "design", 1, None, "DESIGN", "printed or moulded; material TBD"),
    ("H3", "Light pipe, Ø2.4 mm", "design", 1, None, "DESIGN", "clear; over the Feather RGB LED"),
    ("H4", "Button plunger, Ø3.0 mm", "design", 1, None, "DESIGN", "over the Feather onboard button (BOOT, to verify)"),
    ("H5", "Motor pod", "design", 7, None, "DESIGN", "18.9 x 15 x 9.45 mm"),
    ("H6", "Strap clip", "design", 7, None, "DESIGN", "5 mm wide"),
    ("H9", "Mid-deck, 1.0 mm, with 4 heat-stake posts", "design", 1, None, "DESIGN", "carries the Feather + outer drivers; posts through the Feather's mounting holes"),
    ("H10", "Heat-stake posts in the tray floor", "design", 4, None, "DESIGN", "through the BNO085 mounting holes; moulded into the tray"),
    ("H11", "Strap pin (spring bar), Ø1.8 x 42 mm", "TBD", 2, None, "TBD", "watch-style; strap ends sewn into loops round them"),
    ("H12", "Silicone grip pad, 0.45 mm", "design", 7, None, "DESIGN", "inside each strap clip; holds the motor pod in place"),
    ("H7", "Strap, 38 x 2 mm", "design", 1, None, "DESIGN, unsourced", "two sewn end loops for the pins; sewn wire channel"),
    ("H8", "Buckle", "design", 1, None, "DESIGN", "between motor 0 and motor 1"),
]

def write_bom(out):
    lo = hi = 0.0
    with open(f"{out}/bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ref", "part", "part_no", "qty", "unit_price_usd_low", "unit_price_usd_high",
                    "line_total_low", "line_total_high", "price_seen_source", "note"])
        for ref, part, pn, qty, price, src, note in BOM:
            if price and qty:
                l, h = price[0] * qty, price[1] * qty; lo += l; hi += h
                w.writerow([ref, part, pn, qty, f"{price[0]:.2f}", f"{price[1]:.2f}", f"{l:.2f}", f"{h:.2f}", src, note])
            else:
                w.writerow([ref, part, pn, qty if qty else "TBD", "TBD", "TBD", "TBD", "TBD", src, note])
    with open(f"{out}/bom.md", "w") as f:
        f.write(f"# Halo Compass parts list (BOM)\n\nConcept design, not prototype-validated. Generated {TODAY} by model/step3.py.\n"
                "Prices are as seen on the date given, not re-checked today. Verify before any purchase.\n\n"
                "| Ref | Part | Part no. | Qty | Unit price (USD) | Seen / source | Note |\n|---|---|---|---|---|---|---|\n")
        for ref, part, pn, qty, price, src, note in BOM:
            p = "TBD" if not price else (f"{price[0]:.2f}" if price[0] == price[1] else f"{price[0]:.2f}–{price[1]:.2f}")
            f.write(f"| {ref} | {part} | {pn} | {qty if qty else 'TBD'} | {p} | {src} | {note} |\n")
        f.write(f"\n**Electronics with known prices: ${lo:.2f}–${hi:.2f}** (LRA price conflict gives the range). "
                "Not included: cables, motor wire, housings, strap, buckle, shipping, tax. Total cost: TBD.\n")
    return lo, hi

# ---------------------------------------------------------------- sheet frame
def sheet(title, number, rev="A"):
    fig = plt.figure(figsize=(16.54, 11.69), dpi=150, facecolor="white")
    fr = fig.add_axes([0, 0, 1, 1]); fr.axis("off"); fr.set_xlim(0, 1); fr.set_ylim(0, 1)
    fr.add_patch(plt.Rectangle((0.012, 0.015), 0.976, 0.97, fill=False, lw=1.4, ec=INK))
    tb = fig.add_axes([0.62, 0.02, 0.365, 0.045]); tb.axis("off"); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    tb.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, ec=INK, lw=1.1))
    tb.text(0.02, 0.6, f"HALO COMPASS  ·  {title}", fontsize=9, weight="bold", color=INK)
    tb.text(0.02, 0.16, f"Sheet {number} · Rev {rev} · {TODAY} · units mm · concept design, not prototype-validated",
            fontsize=7, color=INK)
    return fig

MOTOR_NAMES = ["front (navel)", "front-right", "right", "back-right", "back (in main pod)", "back-left", "left", "front-left"]

def wire_run(R, k):
    """Strap arc from the back (driver location) to motor k, along the side that avoids the buckle."""
    return R * math.radians(min(abs(180 - 45 * k), 360 - abs(180 - 45 * k)))

# ---------------------------------------------------------------- sheet 03
def sheet03(out):
    fig = sheet("Motor ring layout at 70 / 90 / 120 cm", "03")
    fig.text(0.03, 0.94, "1  TOP VIEWS, wearer seen from above, front up. Same scale for all three.", fontsize=9.5, weight="bold", color=INK)
    Rmax = 1200 / (2 * math.pi) + 30
    for i, w in enumerate((700, 900, 1200)):
        parts, info = build(w, "1200")
        R = w / (2 * math.pi)
        ax = fig.add_axes([0.02 + i * 0.32, 0.42, 0.31, 0.49]); ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-Rmax - 40, Rmax + 40); ax.set_ylim(-Rmax - 40, Rmax + 55)
        ax.add_patch(Circle((0, 0), R, fill=False, ec=MUTE, lw=0.6, ls="-."))
        ax.add_patch(Circle((0, 0), R + STRAP_T, fill=False, ec=INK, lw=1.4))
        # main pod arc at the back
        a0, a1 = math.degrees(info["a0"]), math.degrees(info["a1"])
        ax.add_patch(Wedge((0, -info["yc"] if False else 0), R + STRAP_T + info["pod_thick"], 270 + a0, 270 + a1,
                           width=info["pod_thick"], fc="#e7eaee", ec=INK, lw=1.0))
        for k in range(8):
            th = math.radians(k * 45)            # clockwise from front
            x, y = math.sin(th), math.cos(th)
            r0 = R + STRAP_T
            if k != 4:
                L, H, T = MOTOR_POD
                ax.add_patch(plt.Rectangle((-L / 2, r0), L, T, angle=0, fc="white", ec=INK, lw=1.0,
                                           transform=matplotlib.transforms.Affine2D().rotate(-th) + ax.transData))
            ax.plot([x * (R - 10)], [y * (R - 10)], "o", ms=6, color=RED if k == 0 else INK)
            ax.text(x * (R - 32), y * (R - 32), str(k), ha="center", va="center", fontsize=9, weight="bold",
                    color=RED if k == 0 else INK)
        # buckle
        tb = math.radians(BUCKLE_BEARING)
        ax.plot([math.sin(tb) * (R - 4), math.sin(tb) * (R + 10)], [math.cos(tb) * (R - 4), math.cos(tb) * (R + 10)], color=INK, lw=3)
        ax.text(math.sin(tb) * (R + 26), math.cos(tb) * (R + 22), "buckle", fontsize=7, color=MUTE, ha="left")
        # spacing dimension between motor 1 and 2
        sp = w / 8
        ax.add_patch(Arc((0, 0), 2 * (R + 30), 2 * (R + 30), theta1=90 - 90, theta2=90 - 45, color=BLUE, lw=0.8))
        ma = math.radians(67.5)
        ax.text(math.sin(ma) * (R + 52), math.cos(ma) * (R + 52), f"{sp:.1f} arc", color=BLUE, fontsize=8,
                ha="center", va="center", rotation=-67.5 + 90)
        ax.text(0, Rmax + 40, f"Waist {w / 10:.0f} cm", ha="center", fontsize=11, weight="bold", color=INK)
        ax.text(0, Rmax + 18, f"R {R:.1f} · spacing {sp:.1f} mm (C/8) · pod gap max {info['pod_gap_max']:.1f}",
                ha="center", fontsize=7.5, color=MUTE)
        ax.text(0, 0, "body", ha="center", va="center", color=MUTE, fontsize=8)
    # table
    ax5 = fig.add_axes([0.03, 0.08, 0.94, 0.30]); ax5.axis("off")
    fig.text(0.03, 0.39, "2  MOTOR POSITIONS (bearing clockwise from the navel) AND WIRE RUNS FROM THE DRIVERS IN THE MAIN POD",
             fontsize=9.5, weight="bold", color=INK)
    cols = ["Motor", "Position", "Bearing", "Mux ch", "Wire side", "Run @70", "Run @90", "Run @120"]
    xs = [0.0, 0.07, 0.25, 0.33, 0.41, 0.56, 0.68, 0.80]
    y = 0.95
    for x, c in zip(xs, cols):
        ax5.text(x, y, c, fontsize=8, weight="bold", color=INK, transform=ax5.transAxes)
    ax5.plot([0, 1], [y - 0.04, y - 0.04], color=INK, lw=0.8, transform=ax5.transAxes)
    for k in range(8):
        y -= 0.095
        side = "inside pod" if k == 4 else ("right (via 135°)" if k in (1, 2, 3) else "left (via 225°)")
        runs = [wire_run(w / (2 * math.pi), k) for w in (700, 900, 1200)]
        vals = [str(k), MOTOR_NAMES[k], f"{45 * k}°", str(k), side] + [("—" if r == 0 else f"{r:.0f} mm") for r in runs]
        for x, v in zip(xs, vals):
            ax5.text(x, y, v, fontsize=7.8, color=INK, transform=ax5.transAxes)
        ax5.plot([0, 1], [y - 0.035, y - 0.035], color="#c9cfd6", lw=0.5, transform=ax5.transAxes)
    ax5.text(0, y - 0.13, "Runs = strap arc from the back to the motor, 2 conductors each, before slack. Routing motors 1–3 on the right and 0, 5–7 on the "
             "left keeps every wire clear of the buckle at 22.5°.\nPods slide along the strap to fit the waist, so each wire needs a slack loop sized "
             "for the 120 cm case (TBD).", fontsize=7.6, color=INK, transform=ax5.transAxes)
    fig.savefig(f"{out}/halo_sheet03_motor_ring.png", facecolor="white")
    fig.savefig(f"{out}/halo_sheet03_motor_ring.pdf", facecolor="white")

# ---------------------------------------------------------------- sheet 04
def box(ax, x, y, w, h, title, sub="", fc="#f4f6f8"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2", fc=fc, ec=INK, lw=1.1))
    ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="top", fontsize=8.5, weight="bold", color=INK)
    if sub:
        ax.text(x + w / 2, y + h - 7.6, sub, ha="center", va="top", fontsize=6.8, color=MUTE, linespacing=1.35)

def wire(ax, pts, color=INK, lw=1.2, label=None, lpos=None, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round")
    if label:
        lx, ly = lpos or pts[len(pts) // 2]
        ax.text(lx, ly, label, fontsize=6.6, color=color, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.4))

def sheet04(out):
    fig = sheet("Wiring diagram (block level)", "04")
    fig.text(0.03, 0.94, "1  BLOCK WIRING  ·  I2C over STEMMA QT (3.3 V, GND, SDA, SCL)  ·  motor pairs: OUT+ / OUT−",
             fontsize=9.5, weight="bold", color=INK)
    ax = fig.add_axes([0.02, 0.36, 0.96, 0.56]); ax.set_xlim(0, 200); ax.set_ylim(0, 100); ax.axis("off")
    # power
    box(ax, 4, 74, 26, 16, "USB-C 5 V", "charging input\n(on the Feather)")
    box(ax, 4, 46, 26, 18, "B1  LiPo 3.7 V", "1200 mAh, protected\nJST-PH 2-pin")
    box(ax, 44, 46, 34, 44, "U1  Feather ESP32-S3", "Adafruit 5477\nBLE to the phone app\ncharger + battery gauge\nonboard RGB LED → light pipe\nonboard BOOT button ← plunger\n3.3 V regulator", fc="#eaf1fb")
    wire(ax, [(30, 82), (44, 82)], label="USB-C", lpos=(37, 84.5))
    wire(ax, [(30, 55), (44, 55)], color=RED, label="BAT (JST-PH)", lpos=(37, 57.5))
    # main bus
    box(ax, 92, 72, 30, 18, "U10  BNO085 IMU", "Adafruit 4754\naddr 0x4A (default)\nheading for the band")
    box(ax, 92, 40, 30, 22, "U11  TCA9548A mux", "Adafruit 2717\naddr 0x70 (default)\n8 channels ch0–ch7")
    wire(ax, [(78, 80), (92, 80)], color=BLUE, label="I2C main bus", lpos=(85, 82.5))
    wire(ax, [(84, 80), (84, 51), (92, 51)], color=BLUE)
    # drivers and motors
    for k in range(8):
        y = 92 - k * 11.3
        ax.add_patch(FancyBboxPatch((140, y - 7), 24, 8.6, boxstyle="round,pad=0.6,rounding_size=1.2", fc="#f4f6f8", ec=INK, lw=1.1))
        ax.text(152, y - 1.6, f"U{2 + k}  DRV2605L", ha="center", va="center", fontsize=8, weight="bold", color=INK)
        ax.text(152, y - 4.9, f"ch{k} · addr 0x5A", ha="center", va="center", fontsize=6.6, color=MUTE)
        wire(ax, [(122, 51), (130, 51), (130, y - 2.7), (140, y - 2.7)], color=BLUE, lw=0.9)
        mx = 178
        ax.add_patch(Circle((mx + 4, y - 2.7), 3.4, fc="white", ec=RED if k == 0 else INK, lw=1.1))
        ax.text(mx + 4, y - 2.7, f"M{k}", ha="center", va="center", fontsize=6.5, weight="bold", color=INK)
        wire(ax, [(164, y - 1.9), (mx + 0.6, y - 1.9)], color=INK, lw=0.8)
        wire(ax, [(164, y - 3.5), (mx + 0.6, y - 3.5)], color=INK, lw=0.8, ls=(0, (3, 1.5)))
        ax.text(188.5, y - 2.7, "motor " + str(k) + (" (in pod)" if k == 4 else ""), fontsize=6.6, va="center", color=MUTE)
    ax.text(171, 99, "OUT+ ─   OUT− - -", fontsize=6.6, color=INK, ha="center")
    ax.text(131, 99, "ch0…ch7 (one I2C pair each)", fontsize=6.6, color=BLUE, ha="center")
    # 3.3 V rail note
    ax.text(61, 36, "3.3 V + GND from U1 to every board through the STEMMA QT cables\n(driver supply range: TI datasheet; current budget TBD)",
            fontsize=6.8, color="#9a6a00", ha="center", linespacing=1.4)
    ax.text(61, 22, "Inside the main pod: U1, U10, U11, U2–U9, B1, M4 (back motor).\nThrough the strap channel: 7 motor pairs to M0–M3 and M5–M7.",
            fontsize=7.2, color=INK, ha="center", linespacing=1.4)
    # netlist table
    ax5 = fig.add_axes([0.03, 0.08, 0.94, 0.27]); ax5.axis("off")
    fig.text(0.03, 0.355, "2  NETS AND OPEN QUESTIONS", fontsize=9.5, weight="bold", color=INK)
    nets = [
        ("I2C main", "U1 SDA/SCL → U10, U11", "STEMMA QT chain", "Pull-ups: each Adafruit breakout adds its own; total value on the shared bus to check"),
        ("I2C ch0–ch7", "U11 SDx/SCx → U2–U9", "1 short cable each", "Needed because every DRV2605L answers at the fixed address 0x5A"),
        ("Motor k", "U(2+k) OUT+/OUT− → Mk", "2 wires", "Runs on sheet 03 (87.5–600 mm before slack); wire gauge TBD"),
        ("Battery", "B1 → U1 JST-PH BAT", "2 wires", "Protected cell; no charging while worn (SPEC §9, TBD)"),
        ("Charging", "USB-C → U1", "end-wall opening", "Charge current set by the Feather; LED status via light pipe"),
        ("Button", "plunger → U1 onboard button", "mechanical", "Which onboard button is BOOT: to verify on Adafruit's pinout diagram"),
        ("Power budget", "all boards + 8 motors", "—", "TBD: measure on a breadboard (SPEC M4). No battery-life claim until then"),
    ]
    xs = [0.0, 0.12, 0.33, 0.47]
    y = 0.93
    for x, c in zip(xs, ["Net", "From → to", "Carrier", "Note / open question"]):
        ax5.text(x, y, c, fontsize=8, weight="bold", color=INK, transform=ax5.transAxes)
    ax5.plot([0, 1], [y - 0.04, y - 0.04], color=INK, lw=0.8, transform=ax5.transAxes)
    for row in nets:
        y -= 0.115
        for x, v in zip(xs, row):
            ax5.text(x, y, v, fontsize=7.6, color=INK, transform=ax5.transAxes)
        ax5.plot([0, 1], [y - 0.04, y - 0.04], color="#c9cfd6", lw=0.5, transform=ax5.transAxes)
    fig.savefig(f"{out}/halo_sheet04_wiring.png", facecolor="white")
    fig.savefig(f"{out}/halo_sheet04_wiring.pdf", facecolor="white")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    lo, hi = write_bom(out)
    print(f"BOM written: known electronics ${lo:.2f}-${hi:.2f}")
    sheet03(out); print("sheet 03 saved")
    sheet04(out); print("sheet 04 saved")
