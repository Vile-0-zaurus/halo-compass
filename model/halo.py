"""Halo Compass: parametric concept model (build123d).

Concept design, not prototype-validated.
Frame: body centre at origin, Z up, front = +Y, back = -Y.
All component sizes are pocket sizes = max(product page, datasheet max) + 2 * clearance.
Design choices (unsourced, adjustable) are marked DESIGN.
"""
import math
from dataclasses import dataclass
from build123d import (Box, Cylinder, Pos, Rot, Solid, Compound, Location,
                       BuildSketch, BuildPart, Circle, Rectangle, extrude, Mode,
                       Axis, Plane, fillet, export_step, export_gltf, Color)

CLEARANCE = 0.5          # DESIGN, per side
WALL = 2.0               # DESIGN
STRAP_W, STRAP_T = 38.0, 2.0   # DESIGN, unsourced
POD_CURVE_WAIST = 900.0  # DESIGN: main pod shell curved for a 90 cm waist
POD_HEIGHT_INNER = 43.0  # DESIGN: fits Feather + mux stacked, or 2 driver rows
STYLE = True             # DESIGN: rounded housings (looks pass)
SHELL_FILLET = 3.0       # DESIGN, mm (wall 2.0 -> fillet stays clear of the cavity)
POD_FILLET = 2.5         # DESIGN, mm
POD_CORNER = 4.5         # DESIGN: pebble outline corner radius (keeps ~1 mm wall at the motor pocket corners)
BUCKLE = (30.0, 44.0, 4.0)   # DESIGN, unsourced: frame L x H x T
BUCKLE_BEARING = 22.5        # DESIGN: between motor 0 (front) and motor 1
# Positions on the Feather model (Adafruit_CAD_Parts 5323), relative to its bbox centre (25.03, 11.43, 3.185):
FE_USB_Z = 2.69 - 3.185          # USB-C receptacle centre height above the board origin, model
FE_LED = (29.40 - 25.03, 8.13 - 11.43, 2.05 - 3.185)    # SK6805-1515 NeoPixel: centre x, y, top z
FE_BTN = (20.955 - 25.03, 5.21 - 11.43, 4.08 - 3.185)   # KMR2 button (assumed BOOT, to verify): centre x, y, top z
USB_OPEN = (11.0, 5.5)           # DESIGN: opening in the end wall, height x depth (receptacle + margin)
LIGHTPIPE_D = 2.4                # DESIGN
PLUNGER_D, PLUNGER_PROUD = 3.0, 0.8   # DESIGN: plunger diameter, how far it stands out of the cover
CLIP_W, CLIP_T = 5.0, 1.2        # DESIGN: motor-pod strap clip width and thickness (v4: slimmer)
LOGO_SIZE, LOGO_DEPTH = 8.0, 0.6  # DESIGN: engraved "HALO" on the cover
DECK_T = 1.0                     # DESIGN: mid-deck between the two board layers
STAKE_HEAD, STAKE_HEAD_H = 3.6, 0.9   # DESIGN: heat-stake head after melting
LUG_L, LUG_H, LUG_Z, PIN_D = 4.0, 6.0, STRAP_W + 4.0, 1.8   # DESIGN: strap lug and pin
GRIP_T = 0.45                    # DESIGN: silicone grip pad in each motor-pod clip
# Mounting holes, relative to each model's bbox centre. Feather: Adafruit board file (5323 = 5477 board),
# BNO085: Adafruit 4754 board file (via dims.yaml). (x, y, hole diameter)
FE_PCB_BOTTOM, BNO_PCB_BOTTOM = -3.185, -4.53 / 2
FE_HOLES = [(2.54 - 25.03, 2.54 - 11.43, 2.5), (2.54 - 25.03, 20.32 - 11.43, 2.5),
            (48.26 - 25.03, 1.8415 - 11.43, 2.2), (48.26 - 25.03, 20.955 - 11.43, 2.2)]
BNO_HOLES = [(x - 12.7, y - 11.43, 2.5) for x in (2.54, 22.86) for y in (2.54, 20.32)]

def pocket(*dims):
    return tuple(d + 2 * CLEARANCE for d in dims)

# Component envelopes (L along band, H vertical, T toward/away from body), mm.
# Sources: docs/grok-dims-2026-11-29.yaml and dims.yaml in the repo.
FEATHER = pocket(52.3, 22.86, 7.2)          # adafruit.com/product/5477 + board file width
DRV = pocket(25.8, 17.8, 4.6)               # adafruit 2305
BNO = pocket(25.6, 22.86, 4.6)              # adafruit 4754 (max of page 22.7 / PCB 22.86)
MUX = pocket(30.6, 17.78, 2.7)              # adafruit 2717 (max of page / PCB)
LRA_D, LRA_H, LRA_TAB = 10.0, 4.45, 13.9    # Vybronics VG1040003D incl. 0.35 cushion
LRA = pocket(LRA_TAB, LRA_D, LRA_H)
BATTERY = {
    "1200": pocket(62.3, 35.3, 5.3),        # adafruit 258: datasheet max 62.3 x 35.3 x 5.3
    "2000": pocket(62.0, 38.5, 8.5),        # adafruit 2011: datasheet max 62 x 38.5 x 8.5
}
MOTOR_POD = (LRA[0] + 2 * WALL, LRA[1] + 2 * WALL, LRA[2] + 2 * WALL)

COLORS = {
    "strap": (0.62, 0.64, 0.67), "shell": (0.92, 0.93, 0.94), "motor_pod": (0.93, 0.94, 0.95),
    "lra": (0.85, 0.20, 0.22), "drv": (0.18, 0.62, 0.36), "feather": (0.20, 0.42, 0.85),
    "bno": (0.56, 0.30, 0.78), "mux": (0.10, 0.60, 0.62), "battery": (0.95, 0.55, 0.15), "buckle": (0.15, 0.16, 0.18),
    "shell_inner": (0.90, 0.90, 0.91), "shell_cover": (0.94, 0.94, 0.95), "lightpipe": (0.85, 0.95, 1.0),
    "plunger": (0.25, 0.27, 0.30), "clip": (0.20, 0.21, 0.23),
    "deck": (0.55, 0.58, 0.62), "stake": (0.82, 0.83, 0.85), "pin": (0.70, 0.72, 0.75), "grip": (0.12, 0.12, 0.13),
}

@dataclass
class Part:
    name: str
    kind: str
    solid: Solid
    radial: float = 0.0   # radial direction angle (rad) for exploded view, from +X

def sagitta_out(r_in, length, t):
    """Outer reach of a flat box tangent at radius r_in (its corners bow outward)."""
    return math.hypot(r_in + t, length / 2)

def chord_box(L, H, T, r_in, u, z=0.0, frame_r=None):
    """Flat box tangent to radius r_in in the pod frame (curvature centre at origin,
    back = -Y). u = arc position (mm) along r_in."""
    phi = u / r_in
    b = Box(L, T, H)
    b = Pos(0, -(r_in + T / 2), z) * b
    return Rot(0, 0, math.degrees(phi)) * b, phi

def build(waist_mm=900.0, battery="1200"):
    R = waist_mm / (2 * math.pi)
    parts: list[Part] = []

    # strap: built after the main pod is placed, because its two halves end at the pod's strap pins

    # ---------- main pod, built in its own frame ----------
    rho = POD_CURVE_WAIST / (2 * math.pi) + STRAP_T     # inner shell radius
    bat = BATTERY[battery]
    hz = POD_HEIGHT_INNER / 2
    # v3 layout. Layer A (against the body): back LRA | battery on +u; on -u two columns:
    #   next to the LRA drv0 (top) + drv1 (bottom); at the far end BNO085 (top) + drv2 (bottom).
    # Layer B (outside): Feather (top) + mux (bottom) at the -u end, USB-C facing the end wall,
    #   then drv3..drv7 in 2 rows. The Feather is on the outside so its LED and BOOT button
    #   reach the cover directly.
    W = max(BNO[0], DRV[0])
    inner_a = [
        ("lra_back", "lra", *LRA, 0.0, 0.0),
        ("battery", "battery", *bat, LRA[0] / 2 + bat[0] / 2, 0.0),
        ("drv0", "drv", *DRV, -(LRA[0] / 2 + W / 2), hz - DRV[1] / 2),
        ("drv1", "drv", *DRV, -(LRA[0] / 2 + W / 2), -hz + DRV[1] / 2),
        ("bno085", "bno", *BNO, -(LRA[0] / 2 + 1.5 * W), hz - BNO[1] / 2),
        ("drv2", "drv", *DRV, -(LRA[0] / 2 + 1.5 * W), -hz + DRV[1] / 2),
    ]
    r_a = rho + WALL
    t_a = max(sagitta_out(r_a, L, T) - r_a for _, _, L, H, T, _, _ in inner_a)
    r_b = r_a + t_a + DECK_T          # v4: mid-deck between the layers carries the outer boards
    uB0 = -(LRA[0] / 2 + 2 * W)
    fe_u = uB0 + FEATHER[0] / 2
    inner_b = [
        ("feather", "feather", *FEATHER, fe_u, hz - FEATHER[1] / 2),
        ("mux", "mux", *MUX, fe_u, -hz + MUX[1] / 2),
    ]
    x0 = uB0 + FEATHER[0]
    for i, (col, row) in enumerate([(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)]):
        inner_b.append((f"drv{3 + i}", "drv", *DRV, x0 + DRV[0] / 2 + col * DRV[0],
                        hz - DRV[1] / 2 - row * DRV[1]))
    t_b = max(sagitta_out(r_b, L, T) - r_b for _, _, L, H, T, _, _ in inner_b)

    comps = []
    for name, kind, L, H, T, u, z in inner_a:
        s, phi = chord_box(L, H, T, r_a, u, z)
        comps.append((name, kind, s, phi))
    for name, kind, L, H, T, u, z in inner_b:
        s, phi = chord_box(L, H, T, r_b, u, z)
        comps.append((name, kind, s, phi))

    # Shell = annular sector covering all contents + wall
    u_min = min(min(u - L / 2 for _, _, L, _, _, u, _ in inner_a) / r_a,
                min(u - L / 2 for _, _, L, _, _, u, _ in inner_b) / r_b)
    u_max = max(max(u + L / 2 for _, _, L, _, _, u, _ in inner_a) / r_a,
                max(u + L / 2 for _, _, L, _, _, u, _ in inner_b) / r_b)
    pad = WALL / rho
    a0, a1 = u_min - pad, u_max + pad
    r_out = r_b + t_b + WALL
    h_out = POD_HEIGHT_INNER + 2 * WALL

    def sector(r1, r2, a_start, a_end, h):
        ring = Cylinder(r2, h) - Cylinder(r1, h)
        # keep angles a_start..a_end measured from -Y toward +X
        big = 3 * r2
        keep = None
        n = 24
        pts_solids = []
        span = a_end - a_start
        # build wedge as union of thin boxes would be heavy; use two half-plane cuts
        w = Box(big, big, h * 2)
        cut1 = Rot(0, 0, math.degrees(a_start)) * Pos(-big / 2, 0, 0) * w   # removes left of start ray
        cut2 = Rot(0, 0, math.degrees(a_end)) * Pos(big / 2, 0, 0) * w      # removes right of end ray
        front = Pos(0, big / 2, 0) * w                                       # remove front half
        return ring - cut1 - cut2 - front

    shell_outer = sector(rho, r_out, a0, a1, h_out)
    if STYLE:
        try:
            shell_outer = fillet(shell_outer.edges(), SHELL_FILLET)
        except Exception as e:
            print("shell fillet skipped:", e)
    cavity = sector(rho + WALL, r_out - WALL, a0 + pad, a1 - pad, POD_HEIGHT_INNER)
    shell = shell_outer - cavity
    deck = sector(r_b - DECK_T, r_b, a0 + pad, a1 - pad, POD_HEIGHT_INNER)

    # ---- v4 board retention: heat-staked posts through the real mounting holes ----
    def on_board(entry, r_layer, T):       # board frame -> pod frame for any pocket entry
        phi = entry[5] / r_layer
        return lambda local: Rot(0, 0, math.degrees(phi)) * Pos(0, -(r_layer + T / 2), entry[6]) * Rot(90, 0, 0) * local
    def stakes(tf, T, pcb_bottom, holes, prefix):
        out = []
        for i, (hx, hy, d) in enumerate(holes):
            z0, top = -T / 2, pcb_bottom + 1.6
            post = Pos(hx, hy, (z0 + top) / 2) * Cylinder(d / 2 - 0.15, top - z0)
            head = Pos(hx, hy, top + STAKE_HEAD_H / 2) * Cylinder(STAKE_HEAD / 2, STAKE_HEAD_H)
            out.append((f"{prefix}{i}", tf(post + head)))
        return out
    fe_e = next(x for x in inner_b if x[0] == "feather"); bn_e = next(x for x in inner_a if x[0] == "bno085")
    stake_parts = stakes(on_board(fe_e, r_b, FEATHER[2]), FEATHER[2], FE_PCB_BOTTOM, FE_HOLES, "stake_fe") + \
                  stakes(on_board(bn_e, r_a, BNO[2]), BNO[2], BNO_PCB_BOTTOM, BNO_HOLES, "stake_bno")

    # ---- v3 product details, positioned from the real Feather model (Adafruit 5323) ----
    # board frame: X long (USB-C at -X), Y short, Z component side; origin = model bbox centre
    fe = next(x for x in inner_b if x[0] == "feather")
    fphi = fe[5] / r_b
    def board(local):            # board-frame solid -> pod frame (same transform as the board)
        return Rot(0, 0, math.degrees(fphi)) * Pos(0, -(r_b + FEATHER[2] / 2), fe[6]) * Rot(90, 0, 0) * local
    usb_cut = board(Pos(-31.61, 0, FE_USB_Z) * Box(13, USB_OPEN[0], USB_OPEN[1]))
    led_axis = Pos(FE_LED[0], FE_LED[1], FE_LED[2] + 15)
    pipe_hole = board(led_axis * Cylinder(LIGHTPIPE_D / 2 + 0.1, 30))
    pipe = board(led_axis * Cylinder(LIGHTPIPE_D / 2, 30)) & shell_outer
    btn_axis = Pos(FE_BTN[0], FE_BTN[1], FE_BTN[2] + 15)
    btn_hole = board(btn_axis * Cylinder(PLUNGER_D / 2 + 0.2, 30))
    proud = sector(rho, r_out + PLUNGER_PROUD, a0, a1, h_out)
    plunger = board(btn_axis * Cylinder(PLUNGER_D / 2, 30)) & proud
    shell = shell - usb_cut - pipe_hole - btn_hole
    # split into body-side tray and outer cover at the layer boundary (snap-fit, design)
    big = Cylinder(r_b, h_out * 3)
    tray, cover = shell & big, shell - big
    # ---- v4 strap anchors: a lug on each end of the tray; each strap half wraps a pin (like a watch band) ----
    lug_pins = []
    for sign, a_end in ((-1, a0), (1, a1)):
        rl0, rl1 = rho - STRAP_T - 1.4, rho + LUG_H
        cx, cr = sign * LUG_L / 2, rho - STRAP_T / 2
        lug = Pos(cx, -(rl0 + rl1) / 2, 0) * Box(LUG_L, rl1 - rl0, LUG_Z)
        lug = lug - Pos(cx, -(cr - 1.0), 0) * Box(LUG_L * 3, STRAP_T + 3.4, STRAP_W + 0.4)   # slot open to the body side (watch-style lug: two cheeks + pin), 0.7 mm play above the strap
        lug = lug - Pos(cx, -cr, 0) * Cylinder((PIN_D + 0.1) / 2, LUG_Z + 2)               # pin hole
        rot = Rot(0, 0, math.degrees(a_end))
        tray = tray + rot * lug
        lug_pins.append(rot * Pos(cx, -cr, 0) * Cylinder(PIN_D / 2, LUG_Z))
    if STYLE:   # engraved logo on the cover, over the outer driver columns (design)
        try:
            from build123d import Text, extrude
            lu = (x0 + 1.5 * DRV[0]) / r_out
            logo = Rot(0, 0, math.degrees(lu)) * Pos(0, -(r_out - LOGO_DEPTH), 0) * Rot(90, 0, 0) * extrude(Text("HALO", font_size=LOGO_SIZE), 3)
            cover = cover - logo
        except Exception as e:
            print("logo skipped:", e)

    # place pod on body: shift its curvature centre along Y so the shell's inner
    # face touches the strap but never cuts into it (fixed shape, any waist)
    def min_max_dist(yc):
        ds = [math.hypot(rho * math.sin(p), yc - rho * math.cos(p))
              for p in [a0 + (a1 - a0) * k / 400 for k in range(401)]]
        return min(ds), max(ds)
    target = R + STRAP_T
    end_a = max(abs(a0), abs(a1))
    cands = [rho - target]                                   # touch at middle
    if target > rho * math.sin(end_a):
        cands.append(rho * math.cos(end_a) - math.sqrt(target ** 2 - (rho * math.sin(end_a)) ** 2))
    valid = [c for c in cands if min_max_dist(c)[0] >= target - 1e-6]
    yc = min(valid, key=lambda c: min_max_dist(c)[0])
    place = Pos(0, yc, 0)
    gap = min_max_dist(yc)[1] - target

    parts.append(Part("shell_inner", "shell_inner", place * tray, -math.pi / 2))
    parts.append(Part("deck", "deck", place * deck, -math.pi / 2))
    for n, st in stake_parts:
        parts.append(Part(n, "stake", place * st, -math.pi / 2 + (fphi if "fe" in n else bn_e[5] / r_a)))
    pin_angles = []
    for i, pn in enumerate(lug_pins):
        pw = place * pn
        parts.append(Part(f"pin{i}", "pin", pw, -math.pi / 2))
        c = pw.center(); pin_angles.append(math.atan2(c.X, -c.Y))
    # strap: one band from pin to pin round the back (buckle), no strap under the pod; each end is sewn into a loop round its pin
    gap_a = (PIN_D / 2 + 0.2) / R
    strap = (Cylinder(R + STRAP_T, STRAP_W) - Cylinder(R, STRAP_W)) - \
            sector(R - 1, R + STRAP_T + 1, pin_angles[0] - gap_a, pin_angles[1] + gap_a, STRAP_W * 2)
    parts.insert(0, Part("strap", "strap", strap))
    parts.append(Part("shell_cover", "shell_cover", place * cover, -math.pi / 2))
    parts.append(Part("lightpipe", "lightpipe", place * pipe, -math.pi / 2 + fphi))
    parts.append(Part("plunger", "plunger", place * plunger, -math.pi / 2 + fphi))
    for name, kind, s, phi in comps:
        parts.append(Part(name, kind, place * s, -math.pi / 2 + phi))

    # ---------- motor pods (7, back one lives in the main pod) ----------
    for k in range(8):
        theta = k * math.pi / 4         # 0 = front (+Y), clockwise seen from above
        if k == 4:
            continue
        L, H, T = MOTOR_POD
        body = Box(L, T, H)
        if STYLE:   # v4: pebble pod: rounded-rectangle outline, soft outer face
            try:
                from build123d import RectangleRounded, extrude, Axis
                peb = extrude(RectangleRounded(L, H, POD_CORNER), T)          # X=L, Y=H, Z=0..T
                peb = Pos(0, T / 2, 0) * Rot(90, 0, 0) * peb                  # X=L, Y=-T/2..T/2, Z=H
                outer = peb.faces().sort_by(Axis.Y)[-1]                       # face away from the body
                peb = fillet(outer.edges(), POD_FILLET)
                body = peb
            except Exception as e:
                print("pebble pod skipped:", e)
                try:
                    body = fillet(body.edges(), POD_FILLET)
                except Exception:
                    pass
        pod = Pos(0, R + STRAP_T + T / 2, 0) * body
        cav = Pos(0, R + STRAP_T + WALL + LRA[2] / 2, 0) * Box(*[LRA[0], LRA[2], LRA[1]])
        lra = Pos(0, R + STRAP_T + WALL + LRA[2] / 2, 0) * Box(LRA[0], LRA[2], LRA[1])
        rot = Rot(0, 0, -math.degrees(theta))
        ang = math.pi / 2 - theta
        parts.append(Part(f"motor_pod{k}", "motor_pod", rot * (pod - cav), ang))
        if STYLE:   # C-clip: bridge on the body side + posts beside the strap + arms to the pod
            cw, ct = CLIP_W, CLIP_T
            zs = STRAP_W / 2
            g = GRIP_T + 0.15   # room for the grip pad between bridge and strap
            clip = Pos(0, R - ct / 2 - g, 0) * Box(cw, ct, STRAP_W + 2 * ct)
            for sgn in (1, -1):
                clip = clip + Pos(0, R + (STRAP_T - g) / 2, sgn * (zs + ct / 2)) * Box(cw, STRAP_T + g, ct)
                clip = clip + Pos(0, R + STRAP_T + ct / 2, sgn * (H / 2 + (zs + ct - H / 2) / 2)) * Box(cw, ct, zs + ct - H / 2)
            parts.append(Part(f"clip{k}", "clip", rot * clip, ang))
            grip = Pos(0, R - 0.125 - GRIP_T / 2, 0) * Box(cw - 0.6, GRIP_T, STRAP_W - 1)   # silicone pad: holds the pod in place
            parts.append(Part(f"grip{k}", "grip", rot * grip, ang))
        parts.append(Part(f"lra{k}", "lra", rot * lra, ang))

    if STYLE:
        L, H, T = BUCKLE
        frame = Box(L, T, H) - Box(L - 8, T * 3, H - 10)
        try:
            frame = fillet(frame.edges(), 1.2)
        except Exception:
            pass
        bk = Rot(0, 0, -BUCKLE_BEARING) * (Pos(0, R + STRAP_T + T / 2, 0) * frame)
        parts.append(Part("buckle", "buckle", bk, math.pi / 2 - math.radians(BUCKLE_BEARING)))

    info = dict(waist_mm=waist_mm, battery=battery, R=R, rho=rho, a0=a0, a1=a1, r_out=r_out, yc=yc,
                pod_len_arc=(a1 - a0) * rho, pod_thick=r_out - rho, pod_height=h_out,
                pod_gap_max=gap, pod_half_angle_deg=math.degrees(max(abs(a0), abs(a1))),
                layer_a=t_a, layer_b=t_b)
    return parts, info

if __name__ == "__main__":
    for w in (700, 900, 1200):
        for b in ("1200", "2000"):
            _, info = build(w, b)
            print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in info.items()})
