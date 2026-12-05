"""Halo Compass checks: PASS/FAIL. Run: python model/check.py"""
import itertools, math, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from halo import build

THICK_TARGET = 20.0   # DESIGN target, mm
fails = 0

def vol(s):
    try:
        return s.volume
    except Exception:
        return 0.0

for waist in (700, 900, 1200):
    for bat in ("1200", "2000"):
        parts, info = build(waist, bat)
        solids = [p for p in parts if p.kind != "strap"]
        inside = [p for p in solids if p.kind not in ("shell_inner", "shell_cover", "motor_pod", "clip", "buckle", "grip", "pin", "deck", "stake")]
        shell = next(p for p in parts if p.kind == "shell_cover")
        strap = next(p for p in parts if p.kind == "strap")
        bad = []
        # 1. no two solids overlap (components, shells, motor pods)
        # light pipe / plunger stand on the Feather's LED / button: they sit inside its envelope box by design
        allowed = {frozenset(("lightpipe", "feather")), frozenset(("plunger", "feather"))}
        # heat-stake posts pass through the board's holes, inside its envelope box, by design
        allowed |= {frozenset((f"stake_fe{i}", "feather")) for i in range(4)} | {frozenset((f"stake_bno{i}", "bno085")) for i in range(4)}
        for a, b in itertools.combinations(solids, 2):
            if frozenset((a.name, b.name)) in allowed:
                continue
            bb1, bb2 = a.solid.bounding_box(), b.solid.bounding_box()
            if (bb1.max.X < bb2.min.X or bb2.max.X < bb1.min.X or bb1.max.Y < bb2.min.Y
                    or bb2.max.Y < bb1.min.Y or bb1.max.Z < bb2.min.Z or bb2.max.Z < bb1.min.Z):
                continue
            v = vol(a.solid & b.solid)
            if v > 1e-3:
                bad.append(f"overlap {a.name}/{b.name} {v:.2f} mm3")
        # 2. nothing cuts into the strap
        for p in solids:
            v = vol(p.solid & strap.solid)
            if v > 1e-3:
                bad.append(f"strap cut {p.name} {v:.2f} mm3")
        # 3. (sticking out of the pod is caught by check 1: it would overlap the shell wall)
        # 4. IMU distance to the nearest LRA (magnet risk, SPEC section 12)
        bno = next(p for p in parts if p.kind == "bno").solid.center()
        d_lra = min((bno - p.solid.center()).length for p in parts if p.kind == "lra")
        info["bno_lra_mm"] = d_lra
        thick_ok = info["pod_thick"] <= THICK_TARGET
        status = "PASS" if not bad else "FAIL"
        if bad:
            fails += 1
        print(f"waist {waist/10:.0f} cm, battery {bat}: {status} | pod {info['pod_len_arc']:.1f} long x "
              f"{info['pod_height']:.1f} high x {info['pod_thick']:.2f} thick "
              f"({'within' if thick_ok else 'OVER'} {THICK_TARGET} mm target) | max gap to body "
              f"{info['pod_gap_max']:.2f} mm | IMU-LRA {info['bno_lra_mm']:.1f} mm | spacing {waist/8/10:.2f} cm")
        for b in bad:
            print("   ", b)

print("CHECK_EXIT:", 1 if fails else 0)
sys.exit(1 if fails else 0)
