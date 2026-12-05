# Halo Compass

**A waist band that guides you by touch.** Eight small motors circle your waist; the one that buzzes points the way, so your phone stays in your pocket.

### [▶ Open the live 3D demo](https://vile-0-zaurus.github.io/halo-compass/)
Runs in any modern browser. Nothing to install.

![Halo Compass worn on a display torso](images/hero.png)

> Concept design, not prototype-validated. Everything here is a design study: CAD, blueprints, parts list and an interactive demo. No hardware has been built.

## In the demo
| | |
|---|---|
| ![Teardown step 11: strap pins out, tray off](images/teardown.png) | ![Hover card on the Feather board](images/hover.png) |
| **Take it apart:** 13 steps, from the cover to the strap pins, numbered like blueprint sheet 02. Back reassembles it. | **Point at any part:** what it is, what it does, part number, size and source. |

Also: an exploded view, the band on a body or on its own, a simulator where you set a direction and watch the right motor buzz, and a clickable 7-screen app concept (pair, fit check, ask, choose, walk, arrived, settings).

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
| [Parts list](bom/bom.md) | 20 lines, prices with dates and sources, unknowns marked TBD |

CAD: [`cad/halo_w90_b1200.step`](cad/halo_w90_b1200.step) opens in FreeCAD or any CAD program.

## How it works (the product idea)
1. **Ask:** say what you want in the phone app ("a quiet café with a view").
2. **Choose:** the app shows 2–3 real places from a maps database. The AI ranks and explains; it never invents places or routes.
3. **Walk and feel:** the band's own compass knows which way you face and buzzes the motor that points along the route.

Main parts: ESP32-S3 Feather (Bluetooth to the phone, USB-C charging), BNO085 heading sensor, 8 × DRV2605L drivers behind a TCA9548A I2C mux, 8 × Vybronics coin LRA motors, 1200 mAh LiPo.

## How it stays on
- **Main pod:** a lug at each end of the tray takes a strap pin (a watch-style spring bar); the strap ends are sewn into loops round the pins. The pod can't hang loose or slide.
- **Boards:** a 1.0 mm mid-deck between the two board layers. The Feather and the BNO085 are heat-staked through their own mounting holes (positions from Adafruit's board files).
- **Motor pods:** a clip with a thin silicone grip pad. A firm push slides the pod to fit any waist; after that friction holds it.

## Why a belt, and not a smartwatch?
A watch signals "turn left" or "turn right" before a junction ([Apple Watch User Guide](https://support.apple.com/guide/watch/apdea7480950)). A ring of 8 motors can point in any of 8 directions all the time.
Halo is not the first device to do this. [feelSpace's naviBelt](https://feelspace.de/en) already sells a 16-motor navigation belt for blind and low-vision users, and [Ashirase](https://sj.jst.go.jp/news/202410/n1015-02n.html) sells an in-shoe vibration guide in Japan. What Halo adds, as a concept, is the "ask, choose, walk" app flow for everyday walkers and a fully open design. Price, battery life and comfort against these products are unknown.

## From concept to product
1. **One custom circuit board** instead of stacked breakout boards. The stack is why the pod is about 25 mm thick. The thinner size is not estimated here.
2. **User tests while walking:** pulse timing, strength, 8 vs 16 motors. Battery life and weight need a working prototype.
3. **Safe to sell:** housing material, strap fabric, skin contact and washing, radio and battery certifications. None of that is done.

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
python model/export.py out     # STEP files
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
model/          halo.py (CAD model), check.py, looks.py, blueprint.py, sheet02.py, step3.py, render.py, export.py
cad/            STEP files, the demo model (GLB) and parts data
drawings/       blueprint sheets 01–04 (PDF + PNG)
bom/            parts list (Markdown + CSV)
demo/           page template and builder
docs/           SPEC.md (product research), PROCESS.md (how it was built)
```

## Honest status
- Not built or tested on a body. Fits, gaps and clearances are checked in CAD only.
- Main pod is 24.9 mm thick, over the 20 mm target: the Feather sits on the outer layer for the USB-C port, light and button, and the mid-deck adds 1 mm. A custom board is the fix (see above).
- Strap pins, heat stakes and grip pads are design choices; pin part number and pad material are TBD.
- Which of the Feather's two onboard buttons is BOOT is still to verify.
- The motor-driver 3D model is Adafruit's older, smaller board revision; the mux and battery are drawn simplified.
- Battery life, weight and price: not measured. App screens in the demo are a concept mockup with sample content.

## Credits and license
Code and content: MIT ([LICENSE](LICENSE)). Board 3D models: Adafruit Industries, MIT ([Adafruit_CAD_Parts](https://github.com/adafruit/Adafruit_CAD_Parts)). Studio lighting: CC0 via [pmndrs/assets](https://github.com/pmndrs/assets) (Poly Haven). 3D rendering: [three.js](https://threejs.org).
