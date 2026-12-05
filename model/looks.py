"""Looks pass: replace pocket boxes with real Adafruit board models (MIT, Adafruit_CAD_Parts)
and export a presentation GLB. The engineering model (halo.py) and its checks are unchanged:
real boards are placed inside the checked pockets and verified to sit inside them.
"""
import math, os, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from build123d import import_step, Pos, Rot, Box, Color
from halo import build, COLORS, MUX, BATTERY

# Adafruit_CAD_Parts clone (MIT). Set HALO_ADAFRUIT_CAD or clone to ~/Projects/adafruit_cad_parts
CAD = os.environ.get("HALO_ADAFRUIT_CAD", os.path.expanduser("~/Projects/adafruit_cad_parts"))
MODELS = {
    "feather": f"{CAD}/5323 Feather ESP32-S3/5323 Feather ESP32-S3.step",   # same board as 5477 (Adafruit README)
    "bno": f"{CAD}/4754 BNO085 STEMMA QT/4754 BNO085 STEMMA QT.step",
    "drv": f"{CAD}/2305 DRV2605L/2305 DRV2605L.step",                       # older, smaller board revision
}
BLACK_PCB = Color(0.07, 0.07, 0.08)

def leaves(shape, color=None):
    """Leaf solids of an imported (untransformed) model: absolute coords, with colours."""
    col = getattr(shape, "color", None) or color
    if (getattr(shape, "label", "") or "").lower().startswith("board"):
        col = BLACK_PCB            # Adafruit PCBs are black; the model uses a tan placeholder
    kids = list(getattr(shape, "children", []) or [])
    if kids:
        for k in kids:
            yield from leaves(k, col)
    else:
        for sol in (shape.solids() or [shape]):
            yield sol, col

def load(kind):
    s = import_step(MODELS[kind])
    bb = s.bounding_box(); c = bb.center()
    return list(leaves(s)), (c.X, c.Y, c.Z), (bb.size.X, bb.size.Y, bb.size.Z)

def mux_leaves():
    """Simplified mux (no official model): black PCB + chip + 2 header rows. Centred."""
    L, H = 30.48, 17.78
    out = [(Box(L, H, 1.6), BLACK_PCB), (Pos(0, 0, 1.3) * Box(6.5, 4.4, 1.0), Color(0.13, 0.13, 0.14))]
    for y in (-H / 2 + 1.27, H / 2 - 1.27):
        for i in range(12):
            out.append((Pos(-L / 2 + 1.27 + i * 2.54, y, 0.95) * Box(0.9, 0.9, 0.3), Color(0.82, 0.68, 0.32)))
    return out, (L, H, 2.0)

def battery_leaves(L, H, T):
    """Pouch look: silver body + yellow tape over the protection-board end. Centred."""
    return [(Pos(-2, 0, 0) * Box(L - 4, H, T), Color(0.78, 0.80, 0.82)),
            (Pos((L - 4) / 2, 0, 0) * Box(4, H, T * 0.9), Color(0.93, 0.74, 0.18))]

def pocket_transform(part, centre=(0, 0, 0)):
    """Board frame (X long, Y short, Z = component side) -> pocket: X along the band,
    Y up, component side outward (away from the body)."""
    phi = part.radial + math.pi / 2
    c = part.solid.center()
    return (Pos(c.X, c.Y, c.Z) * Rot(0, 0, math.degrees(phi)) * Rot(90, 0, 0)
            * Pos(-centre[0], -centre[1], -centre[2]))

def build_looks(waist=900.0, battery="1200"):
    parts, info = build(waist, battery)
    cache = {k: load(k) for k in MODELS}
    items, sizes = [], {}
    for p in parts:
        if p.kind in cache:
            lv, centre, size = cache[p.kind]
            T = pocket_transform(p, centre)
            items.append((p.name, [(T * s, c) for s, c in lv])); sizes[p.kind] = size
        elif p.kind == "mux":
            lv, size = mux_leaves(); T = pocket_transform(p)
            items.append((p.name, [(T * s, c) for s, c in lv])); sizes["mux"] = size
        elif p.kind == "battery":
            L, H, T3 = BATTERY[battery]; T = pocket_transform(p)
            items.append((p.name, [(T * s, c) for s, c in battery_leaves(L - 1, H - 1, T3 - 1)]))
        else:
            items.append((p.name, [(p.solid, Color(*COLORS[p.kind]))]))
    return items, info, sizes, parts

def export_glb(items, path, tol=0.08, ang=0.35):
    """Own GLB writer: fixed tessellation tolerance, colours kept, nodes named <part>_<n>."""
    import numpy as np, trimesh
    from trimesh.visual.material import PBRMaterial
    scene = trimesh.Scene(); total = 0
    for label, lv in items:
        for n, (sol, col) in enumerate(lv):
            v, t = sol.tessellate(tol, ang)
            if not t:
                continue
            rgba = list(tuple(col)) if col is not None else [0.6, 0.6, 0.62, 1.0]
            m = trimesh.Trimesh(np.array([[q.X, q.Y, q.Z] for q in v]), np.array(t), process=False)
            m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
                baseColorFactor=[int(255 * c) for c in rgba[:3]] + [255], metallicFactor=0.0, roughnessFactor=0.6))
            scene.add_geometry(m, node_name=f"{label}_{n}", geom_name=f"{label}_{n}")
            total += len(t)
    scene.export(path)
    return total

# ---------- part metadata: one source for hover cards, assembly steps and sheet 02 ----------
KIND_INFO = {
    "shell_cover": ("Main pod cover", "Outer half of the main pod. Carries the button plunger, the light window and the engraved logo. Snaps onto the tray.", "design", "printed or moulded plastic", "DESIGN"),
    "shell_inner": ("Main pod tray", "Body-side half of the main pod. Holds the back motor against the body. A lug at each end takes a strap pin, like a watch band.", "design", "curved to a 90 cm waist", "DESIGN"),
    "deck": ("Mid-deck", "Plate between the two board layers. The Feather sits on it and is heat-staked to it; the outer drivers sit on it too.", "design", "1.0 mm", "DESIGN"),
    "stake": ("Heat-stake post", "Plastic post through a real board mounting hole. Its tip is melted into a head, so the board can't rattle or move.", "design", "Ø2.35 / Ø2.05 mm, head Ø3.6 mm", "DESIGN; hole positions from Adafruit board files"),
    "pin": ("Strap pin", "Steel pin through the lug. The strap end is sewn into a loop round it, so the pod can't hang or slide.", "design", "Ø1.8 × 42 mm", "DESIGN (watch-style spring bar)"),
    "grip": ("Grip pad", "Thin silicone pad inside the clip. Friction holds the motor pod where you set it; slide it with a firm push to refit.", "design", "0.45 mm", "DESIGN"),
    "lightpipe": ("Light pipe", "Clear rod that carries light from the Feather's own RGB LED to the cover: charging, connected, low battery.", "design", "Ø2.4 mm", "DESIGN"),
    "plunger": ("Button plunger", "Pushes the Feather's onboard button through the cover: on/off and pause. Which onboard button is BOOT is still to verify.", "design", "Ø3.0 mm, 0.8 mm proud", "DESIGN"),
    "feather": ("Feather ESP32-S3 (brain)", "Runs the firmware, talks to the phone over Bluetooth, charges the battery over USB-C and reports battery level.", "Adafruit 5477", "52.3 × 22.7 × 7.2 mm", "adafruit.com/product/5477"),
    "mux": ("I2C multiplexer", "Gives each motor driver its own I2C channel, because all DRV2605L chips share one fixed address.", "Adafruit 2717", "30.6 × 17.6 × 2.7 mm", "adafruit.com/product/2717"),
    "drv": ("Motor driver DRV2605L", "Drives one vibration motor with crisp, tuned pulses. Eight of them, one per motor.", "Adafruit 2305", "25.8 × 17.8 × 4.6 mm", "adafruit.com/product/2305"),
    "bno": ("Compass / IMU BNO085", "Gives the band its own heading. Kept far from the battery and the motor magnets.", "Adafruit 4754", "25.6 × 22.7 × 4.6 mm", "adafruit.com/product/4754"),
    "battery": ("LiPo battery", "Protected 1200 mAh cell. Charged through the Feather's USB-C port.", "Adafruit 258", "62.3 × 35.3 × 5.3 mm (datasheet max)", "adafruit.com/product/258"),
    "lra": ("Vibration motor (LRA)", "Coin linear resonant actuator. The one that buzzes shows the direction to walk.", "Vybronics VG1040003D", "Ø10 × 4.05 mm", "Vybronics datasheet"),
    "motor_pod": ("Motor pod", "Small housing that holds one motor against the body.", "design", "18.9 × 15 × 9.45 mm", "DESIGN"),
    "clip": ("Strap clip", "Clamps the motor pod onto the strap. Slides with a firm push to fit any waist, then stays put.", "design", "5 mm wide", "DESIGN"),
    "buckle": ("Buckle", "Closes the band. Sits between motor 0 (front) and motor 1.", "design", "30 × 44 × 4 mm", "DESIGN"),
    "strap": ("Strap", "38 mm band that carries everything around the waist.", "design", "38 × 2 mm", "DESIGN, unsourced"),
}
LAYER = {"shell_cover": 3.4, "lightpipe": 2.8, "plunger": 2.8, "feather": 2.2, "mux": 2.2, "drv_b": 2.2,
         "deck": 1.6, "stake_fe": 1.6, "drv_a": 1.0, "bno": 1.0, "stake_bno": 1.0, "battery": 1.0,
         "lra_back": 0.4, "shell_inner": 0.0, "pin": 0.0}
STEPS = [
    ("Take off the cover", ["shell_cover"]),
    ("Lift out the light pipe and button plunger", ["lightpipe", "plunger"]),
    ("Cut the 4 heat-stake heads; lift out the Feather ESP32-S3, the brain", ["feather"]),
    ("Remove the I2C multiplexer", ["mux"]),
    ("Remove the 5 outer motor drivers", ["drv3", "drv4", "drv5", "drv6", "drv7"]),
    ("Lift out the mid-deck with its 4 posts", ["deck"] + [f"stake_fe{i}" for i in range(4)]),
    ("Remove the 3 inner motor drivers", ["drv0", "drv1", "drv2"]),
    ("Cut the 4 heat-stake heads; lift out the compass (IMU)", ["bno085"] + [f"stake_bno{i}" for i in range(4)]),
    ("Remove the battery", ["battery"]),
    ("Remove the back vibration motor", ["lra_back"]),
    ("Push out the 2 strap pins; the tray comes off the strap", ["pin0", "pin1", "shell_inner"]),
    ("Slide off the 7 motor pods (pod, motor, clip, grip pad)", [f"{k}{i}" for i in (0, 1, 2, 3, 5, 6, 7) for k in ("motor_pod", "lra", "clip", "grip")]),
    ("Remove the buckle; the strap is left", ["buckle"]),
]

def part_meta(parts):
    step_of = {n: i + 1 for i, (_, names) in enumerate(STEPS) for n in names}
    meta = {}
    for p in parts:
        k = p.kind
        title, does, partno, size, src = KIND_INFO.get(k, (p.name, "", "", "", ""))
        if k == "lra" and p.name == "lra_back":
            title = "Back vibration motor (LRA)"
        if k == "lra" and p.name != "lra_back":
            title = f"Vibration motor {p.name[3:]} (LRA)"
        layer = LAYER.get("drv_a" if p.name in ("drv0", "drv1", "drv2") else "drv_b" if k == "drv" else
                          "lra_back" if p.name == "lra_back" else p.name[:-1] if k == "stake" else k, 0.0)
        if k == "lra" and p.name != "lra_back":
            layer = 0.8
        meta[p.name] = dict(kind=k, title=title, does=does, partno=partno, size=size, source=src,
                            layer=layer, step=step_of.get(p.name, 0))
    return meta

def main():
    os.makedirs("out", exist_ok=True)
    from halo import FEATHER, BNO, DRV
    pockets = {"feather": FEATHER, "bno": BNO, "drv": DRV, "mux": MUX}
    items, info, sizes, parts = build_looks()
    ok = True
    for kind, size in sizes.items():
        P = pockets[kind]
        fits = all(a <= b for a, b in zip(size, P))
        ok &= fits
        print(f"{kind:8s} model {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f}  pocket {P[0]:.1f} x {P[1]:.1f} x {P[2]:.1f}  {'FITS' if fits else 'TOO BIG'}")
    # every placed board must sit inside its pocket box (axis-aligned check, 0.6 mm slack for rotation)
    pk = {p.name: p.solid.bounding_box() for p in parts}
    n_checked = 0
    for label, lv in items:
        if label in pk and label.startswith(("feather", "bno", "drv", "mux")):
            bbs = [s.bounding_box() for s, _ in lv]
            lo = [min(b.min.X for b in bbs), min(b.min.Y for b in bbs), min(b.min.Z for b in bbs)]
            hi = [max(b.max.X for b in bbs), max(b.max.Y for b in bbs), max(b.max.Z for b in bbs)]
            P = pk[label]; t = 0.6
            inside = (lo[0] >= P.min.X - t and lo[1] >= P.min.Y - t and lo[2] >= P.min.Z - t and
                      hi[0] <= P.max.X + t and hi[1] <= P.max.Y + t and hi[2] <= P.max.Z + t)
            n_checked += 1
            if not inside:
                ok = False; print("OUTSIDE POCKET:", label, [round(x, 1) for x in lo + hi])
    print(f"boards inside their pockets: {n_checked} checked")
    tris = export_glb(items, "out/halo_looks_w90_b1200.glb")
    import json
    meta = part_meta(parts)
    json.dump({"parts": meta, "steps": [{"n": i + 1, "text": t, "parts": names} for i, (t, names) in enumerate(STEPS)],
               "info": {k: round(v, 2) for k, v in info.items() if isinstance(v, float)}},
              open("out/halo_parts.json", "w"), indent=1)
    missing = [p.name for p in parts if p.name not in {n for _, ns in STEPS for n in ns} and p.kind != "strap"]
    print("parts without a step:", missing or "none")
    print("triangles", tris)
    print("LOOKS_EXIT:", 0 if ok else 1)

if __name__ == "__main__":
    main()
