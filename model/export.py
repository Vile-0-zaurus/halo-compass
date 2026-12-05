"""Export the CAD assembly (waist 90 cm) as STEP for both batteries. Run from the project root."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from build123d import Compound, Color, export_step
from halo import build, COLORS

def main(out="out"):
    os.makedirs(out, exist_ok=True)
    for b in ("1200", "2000"):
        parts, _ = build(900, b)
        kids = []
        for p in parts:
            s = p.solid
            s.label = p.name
            s.color = Color(*COLORS.get(p.kind, (0.7, 0.7, 0.72)))
            kids.append(s)
        asm = Compound(label=f"halo_w90_b{b}", children=kids)
        export_step(asm, f"{out}/halo_w90_b{b}.step")
        print("STEP", b, len(kids), "parts")

if __name__ == "__main__":
    main(*sys.argv[1:])
