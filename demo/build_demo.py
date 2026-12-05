"""Build index.html (the demo page) from demo/template.html, the presentation model and the parts data.

Usage, from the repo root:
    python model/looks.py          # optional: rebuild cad/halo_looks_w90_b1200.glb + cad/halo_parts.json (needs Adafruit_CAD_Parts)
    python demo/build_demo.py      # writes index.html
"""
import base64, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
t = (root / "demo/template.html").read_text()
def pick(name):   # prefer a fresh build in out/, else the committed copy in cad/
    o = root / "out" / name
    return o if o.exists() else root / "cad" / name
glb = base64.b64encode(pick("halo_looks_w90_b1200.glb").read_bytes()).decode()
meta = pick("halo_parts.json").read_text()
hdri = (root / "demo/studio.exr.b64").read_text().strip()
files = """<section class="band sec"><h2>Blueprints and files</h2><p class="lead">Everything above comes from these files. Open them in any PDF viewer or CAD program.</p><div class="files">
<a href="drawings/halo_sheet01_main_pod.pdf"><b>Sheet 01 · Main pod</b><span>General arrangement, PDF</span></a>
<a href="drawings/halo_sheet02_teardown.pdf"><b>Sheet 02 · Teardown</b><span>Exploded assembly, PDF</span></a>
<a href="drawings/halo_sheet03_motor_ring.pdf"><b>Sheet 03 · Motor ring</b><span>Layout at 70/90/120 cm, PDF</span></a>
<a href="drawings/halo_sheet04_wiring.pdf"><b>Sheet 04 · Wiring</b><span>Block diagram and nets, PDF</span></a>
<a href="bom/bom.md"><b>Parts list</b><span>BOM with sources and dates</span></a>
<a href="cad/halo_w90_b1200.step"><b>CAD model</b><span>STEP, opens in FreeCAD</span></a>
</div></section>"""
out = t.replace("__GLB__", glb).replace("__META__", meta).replace("__HDRI__", hdri).replace("__FILES__", files)
(root / "index.html").write_text(out)
print(f"index.html written ({len(out) / 1e6:.1f} MB)")
