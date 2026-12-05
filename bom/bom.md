# Halo Compass parts list (BOM)

Concept design, not prototype-validated. Generated 2026-12-05 by model/step3.py.
Prices are as seen on the date given, not re-checked today. Verify before any purchase.

| Ref | Part | Part no. | Qty | Unit price (USD) | Seen / source | Note |
|---|---|---|---|---|---|---|
| U1 | Adafruit ESP32-S3 Feather 4MB Flash 2MB PSRAM | 5477 | 1 | 17.50 | 2026-11-29, adafruit.com/product/5477 | USB-C charging + battery gauge built in |
| U2-U9 | Adafruit DRV2605L haptic motor driver | 2305 | 8 | 7.95 | 2026-11-01, adafruit.com/product/2305 (SPEC research) | one per motor |
| U10 | Adafruit BNO085 9-DoF IMU (STEMMA QT) | 4754 | 1 | 29.50 | 2026-11-01, adafruit.com/product/4754 (SPEC research) | compass / heading |
| U11 | Adafruit TCA9548A 1-to-8 I2C multiplexer | 2717 | 1 | 6.95 | 2026-11-01, adafruit.com/product/2717 (store page, to verify) | DRV2605L address is fixed |
| M0-M7 | Vybronics LRA coin motor | VG1040003D | 8 | 4.18–6.50 | 2026-11-29, DigiKey: $4.18 in a search result, $6.50 via an agent's page reader | conflicting readings: range shown |
| B1 | LiPo 3.7 V 1200 mAh, protected, JST-PH | Adafruit 258 | 1 | 9.95 | 2026-11-29, adafruit.com/product/258 | or 2000 mAh: Adafruit 2011, $12.50 (2026-11-29) |
| W1 | STEMMA QT / Qwiic JST-SH cables (Feather-mux, mux-drivers, IMU) | TBD | TBD | TBD | TBD | count and lengths depend on final board placement |
| W2 | Motor wire, 2-core, to the 7 motor pods | TBD | TBD | TBD | TBD | lengths on sheet 04; gauge TBD |
| H1 | Main pod tray | design | 1 | TBD | DESIGN | printed or moulded; material TBD |
| H2 | Main pod cover (with engraved logo) | design | 1 | TBD | DESIGN | printed or moulded; material TBD |
| H3 | Light pipe, Ø2.4 mm | design | 1 | TBD | DESIGN | clear; over the Feather RGB LED |
| H4 | Button plunger, Ø3.0 mm | design | 1 | TBD | DESIGN | over the Feather onboard button (BOOT, to verify) |
| H5 | Motor pod | design | 7 | TBD | DESIGN | 18.9 x 15 x 9.45 mm |
| H6 | Strap clip | design | 7 | TBD | DESIGN | 5 mm wide |
| H9 | Mid-deck, 1.0 mm, with 4 heat-stake posts | design | 1 | TBD | DESIGN | carries the Feather + outer drivers; posts through the Feather's mounting holes |
| H10 | Heat-stake posts in the tray floor | design | 4 | TBD | DESIGN | through the BNO085 mounting holes; moulded into the tray |
| H11 | Strap pin (spring bar), Ø1.8 x 42 mm | TBD | 2 | TBD | TBD | watch-style; strap ends sewn into loops round them |
| H12 | Silicone grip pad, 0.45 mm | design | 7 | TBD | DESIGN | inside each strap clip; holds the motor pod in place |
| H7 | Strap, 38 x 2 mm | design | 1 | TBD | DESIGN, unsourced | two sewn end loops for the pins; sewn wire channel |
| H8 | Buckle | design | 1 | TBD | DESIGN | between motor 0 and motor 1 |

**Electronics with known prices: $160.94–$179.50** (LRA price conflict gives the range). Not included: cables, motor wire, housings, strap, buckle, shipping, tax. Total cost: TBD.
