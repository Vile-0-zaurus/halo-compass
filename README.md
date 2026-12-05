# Halo Compass

**A waist band that guides you by touch.** Eight small motors circle your waist; the one that buzzes points the way, so your phone stays in your pocket.

### [▶ Open the live 3D demo](https://vile-0-zaurus.github.io/halo-compass/)
Runs in any modern browser. Nothing to install.

![Halo Compass worn on a display torso](images/hero.png)

> Concept design, not prototype-validated. Everything here is a design study: CAD, blueprints, parts list and an interactive demo. No hardware has been built.

## In the demo
| | |
|---|---|
| ![Teardown step 3](images/teardown.png) | ![Hover card on the Feather board](images/hover.png) |
| **Take it apart:** 12 steps, outside to inside, numbered like blueprint sheet 02. Back reassembles it. | **Point at any part:** what it is, what it does, part number, size and source. |

Also: an exploded view, the band on a body or on its own, and a simulator where you set a direction and watch the right motor buzz.

## What this project shows
- **Product thinking.** A researched spec with cited studies on waist-belt haptics, prior art, scope and non-goals ([docs/SPEC.md](docs/SPEC.md)).
- **Engineering with no invented numbers.** A parametric CAD model in Python ([build123d](https://github.com/gumyr/build123d)). Every component size comes from an official datasheet, product page or the maker's board files.
- **Automated checks.** [`model/check.py`](model/check.py) rebuilds the model at 70, 90 and 120 cm waists with both batteries and fails on any overlap, any part cutting the strap, or a missing source.
- **Documentation.** Four dimensioned blueprint sheets and a parts list, all generated from the same model, so they always agree.
- **Web 3D.** The demo page uses three.js with the real CAD geometry and Adafruit's own board models.
- **Directing AI agents.** Built by one person directing several AI agents (design and code, research, local build and checks) through gates, checks and reviews. See [docs/PROCESS.md](docs/PROCESS.md).

## Blueprints
| Sheet | Shows |
|---|---|
| [01 · Main pod](drawings/halo_sheet01_main_pod.pdf) | Top view, view from behind, end view, motor pod detail, contents with sources |
| [02 · Teardown](drawings/halo_sheet02_teardown.pdf) | Exploded assembly with step balloons, step table |
| [03 · Motor ring](drawings/halo_sheet03_motor_ring.pdf) | Motor positions and wire runs at 70 / 90 / 120 cm |
| [04 · Wiring](drawings/halo_sheet04_wiring.pdf) | Block wiring, I2C addresses, nets and open questions |
| [Parts list](bom/bom.md) | 16 lines, prices with dates and sources, unknowns marked TBD |

CAD: [`cad/halo_w90_b1200.step`](cad/halo_w90_b1200.step) opens in FreeCAD or any CAD program.

## How it works (the product idea)
1. **Ask:** say what you want in the phone app ("a quiet café with a view").
2. **Choose:** the app shows 2–3 real places from a maps database. The AI ranks and explains; it never invents places or routes.
3. **Walk and feel:** the band's own compass knows which way you face and buzzes the motor that points along the route.

Main parts: ESP32-S3 Feather (Bluetooth to the phone, USB-C charging), BNO085 heading sensor, 8 × DRV2605L drivers behind a TCA9548A I2C mux, 8 × Vybronics coin LRA motors, 1200 mAh LiPo.

## Rebuild everything (CPU only, Python 3.11+)
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
mkdir -p out
python model/check.py          # fit checks, ends with CHECK_EXIT: 0
python model/blueprint.py out  # sheet 01
python model/sheet02.py out    # sheet 02
python model/step3.py out      # parts list, sheets 03 and 04
python model/render.py out     # still renders
```
To rebuild the demo model with the real board geometry, fetch only the three Adafruit models (about 19 MB):
```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/adafruit/Adafruit_CAD_Parts ~/Projects/adafruit_cad_parts
cd ~/Projects/adafruit_cad_parts && git sparse-checkout set "5323 Feather ESP32-S3" "4754 BNO085 STEMMA QT" "2305 DRV2605L" && cd -
python model/looks.py          # checks each board sits in its pocket, writes the demo model
python demo/build_demo.py      # writes index.html
```

## Repository layout
```
index.html      the demo page (also served by GitHub Pages)
model/          halo.py (CAD model), check.py, looks.py, blueprint.py, sheet02.py, step3.py, render.py
cad/            STEP files, the demo model (GLB) and parts data
drawings/       blueprint sheets 01–04 (PDF + PNG)
bom/            parts list (Markdown + CSV)
demo/           page template and builder
docs/           SPEC.md (product research), PROCESS.md (how it was built)
```

## Honest status
- Not built or tested on a body. Fits, gaps and clearances are checked in CAD only.
- Main pod is 23.9 mm thick, over the 20 mm target. The cost of putting the USB-C port, status light and button on the outside.
- Which of the Feather's two onboard buttons is BOOT is still to verify.
- The motor-driver 3D model is Adafruit's older, smaller board revision; the mux and battery are drawn simplified.
- Battery life, weight and price: not measured. App screens in the demo are a concept mockup with sample content.

## Credits and license
Code and content: MIT ([LICENSE](LICENSE)). Board 3D models: Adafruit Industries, MIT ([Adafruit_CAD_Parts](https://github.com/adafruit/Adafruit_CAD_Parts)). Studio lighting: CC0 via [pmndrs/assets](https://github.com/pmndrs/assets) (Poly Haven). 3D rendering: [three.js](https://threejs.org).
