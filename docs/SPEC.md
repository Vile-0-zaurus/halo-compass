# Halo Compass: Project Spec (v0.1, 2026-11-01)

> Product research and vision: concept, architecture, hardware, firmware behaviour, privacy, safety, milestones and acceptance tests.
> Sources: the papers and pages linked below (researched 2026-11-01). **Rule:** no invented numbers. Anything not sourced is marked **TBD** or *to verify*. Prices are list prices from 2026-11-01, so check them again before buying.
> Status (2026-12-05): this spec is the long-term product vision. The concept build in this repo covers the CAD model, blueprints, parts list and interactive demo; firmware, app and hardware prototypes are not built. Lanes: Recommend (LLM picks from real places) and Guide (maps routing → bearings → motors).

---

## 1. Problem
Looking down at a phone while navigating is distracting and unsafe. It is also unusable for people with low vision and awkward when cycling or travelling. Halo Compass is a waist band (arm band optional) with a ring of 8 LRA vibration motors. The band shows the direction to go by which motor vibrates, so the user never needs to look at a screen.

Evidence that this works:
- On an 8-tactor waist belt, encoding direction as the location of the vibration worked **without training**. Encoding distance as rhythm did **not** help. van Erp et al. 2005: https://doi.org/10.1145/1060581.1060585
- In the field, tactile navigation matched a visual map for accuracy and was faster. In the lab, a waist belt beat a back array: https://doi.org/10.1109/whc.2013.6548459
- In a study with 15 users, rotational patterns were recognised almost perfectly, with a reaction time of 1–2 s. The belt was "slightly noisy": https://doi.org/10.1109/haptics.2014.6775483
- Cyclists were guided successfully, but they misunderstood the distance encoding: https://doi.org/10.1145/2449396.2449450
- Blind users (n=10) followed the path more closely with the belt than with audio, but more slowly: https://doi.org/10.1109/toh.2015.2409980. With n=12, the belt did worse than audio in silence, and the gap shrank in street noise: https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2019.00443/full

**Design consequence:** encode direction by location only, use intermittent pulses, and keep distance and complex cues to a minimum.

### Prior art (acknowledged)
| Product | Notes | Source |
|---|---|---|
| feelSpace naviBelt | Waist belt with 16 vibration units, compass and app navigation, for blind users. €3,644.86 net (AT); €3,900 incl. training (DE) | https://feelspace.de/ , https://feelspace.de/wp-content/uploads/2022/01/2022_Infosheet_feelSpace_naviBelt.pdf , https://accesshub.at/en/produkte/feelspace-naviguertel-orientation-belt/ |
| N-Vibe | 2 vibrating wristbands plus a GPS app. €349 or €14.99/mo × 36 | https://en.n-vibe.com/ |
| ASHIRASE | Shoe-mounted haptic navigation. Its app suggests spots using AI. Price not found | https://www.ashirase.com/global |
| Others | WearWorks Wayband (https://haptic.works/wayband), Strap Tech Ara (https://www.strap.tech/the-device), open-source ESP32 belts (https://github.com/Sam-T-G/citrus-squad-x-berkeley-hackathon , https://github.com/SiddharthMundra/sd-dreamliners) | the research notes |

**Differentiation (and why it is narrow):** I found nothing that pairs an LLM destination choice with a ring-of-motors belt. However, ASHIRASE already has AI spot suggestions, and the naviBelt already does compass belt navigation. Our novelty is the conversational destination layer plus a mainstream, tourist and cycling form factor.

## 2. Users and use cases
1. **Tourists and pedestrians (primary):** "quiet café with a view" → choose from 2–3 options → walk there with the phone in a pocket. No market-size data was found.
2. **Cyclists (primary):** turn cues without looking at a screen. The research interest is real (Vibrobelt, Tacticycle: https://pielot.org/pubs/Pielot2012-MobileHCI-Tacticycle.pdf). I found no current commercial cycling haptic belt.
3. **Blind and low-vision users (future market):** this market is proven at assistive-tech prices, but it is sold through O&M specialists, training and insurance. That market is out of scope for v1 and would need a different regulatory and validation path.
4. **Makers and portfolio viewers:** an open, renderable build.

## 3. Scope and non-goals
**In scope:** concept, renders, CAD and exploded view, wiring diagram, BOM, breadboard prototype, wearable prototype, firmware for haptics, heading and BLE, a phone companion (GPS, routing, LLM calls), and a field test.

**Non-goals:**
- Not a medical or assistive device. No claims for blind users in v1.
- No obstacle detection.
- No routing by the LLM.
- No on-device LLM, and no GPU anywhere. Dev tooling runs on CPU-only Linux.
- No rich distance encoding.
- No 16-motor ring unless testing justifies it.
- No own GNSS module in v1 (a u-blox module is an optional later item, per the concept scouting notes).

## 4. System architecture
Two lanes (BRIEF §8 item 4, 2026-11-29):
- **Recommend:** a spoken or typed wish goes to a cloud LLM, which returns 2–3 destination options, each with a justification and a "choose if…" line. The user picks one.
- **Guide:** a maps routing API supplies the route. The route becomes a series of waypoint bearings, and those bearings drive the motor pulses.

The lanes matter only during planning. Once the user is walking, the loop is just compass plus bearing.

```mermaid
flowchart LR
  subgraph Cloud
    LLM["LLM API<br/>xAI Grok or Anthropic Claude<br/>(Recommend: pick + justify)"]
    ROUTE["Maps routing API<br/>(Guide: route geometry)"]
    PLACES["Places/POI search API (TBD)"]
  end
  subgraph Phone["Phone companion app"]
    UI["Voice/text wish + option picker"]
    GPS["Phone GPS"]
    NAV["Route → waypoints → bearing to next waypoint"]
    BLEC["BLE central"]
  end
  subgraph Band["Halo Compass band"]
    MCU["ESP32-S3<br/>BLE peripheral, haptic scheduler, fusion"]
    IMU["BNO085 IMU/compass"]
    MUX["TCA9548A I2C mux"]
    DRV["8× DRV2605L"]
    LRA["8× LRA motors (ring)"]
    PWR["LiPo + Feather onboard USB-C charger"]
    BTN["Button(s) (TBD)"]
  end
  UI --> LLM
  LLM --> UI
  PLACES --> LLM
  UI --> ROUTE
  ROUTE --> NAV
  GPS --> NAV
  NAV --> BLEC
  BLEC <-->|"BLE: target bearing, state, battery"| MCU
  IMU -->|I2C| MCU
  MCU -->|I2C| MUX
  MUX -->|"ch0..7"| DRV
  DRV --> LRA
  PWR --> MCU
  PWR --> DRV
  BTN --> MCU
```

The phone computes the absolute bearing to the next waypoint. The band subtracts its own fused heading and picks the motor. **Open decision:** use the BNO085 heading, or use the phone heading as the reference (§7).

## 5. Hardware
### 5.1 BOM (8 channels)
| # | Part | Qty | Unit price | Source / note |
|---|---|---|---|---|
| 1 | Adafruit ESP32-S3 Feather, 4MB Flash, 2MB PSRAM (#5477) | 1 | $17.50 | https://www.adafruit.com/product/5477 · seen 2026-11-29. Replaces ESP32-S3-DevKitC-1. Built-in USB-C LiPo charging. |
| 2 | Adafruit DRV2605L breakout (ERM+LRA) | 8 | $7.95 | https://www.adafruit.com/product/2305 · TI datasheet: https://www.ti.com/product/DRV2605L |
| 3 | Adafruit BNO085 9-DoF | 1 | $29.50 | https://www.adafruit.com/product/4754 |
| 4 | Vybronics VG1040003D coin LRA | 8 | $6.50 qty 1 | https://www.digikey.com/en/products/detail/vybronics-inc/VG1040003D/10285886 · seen 2026-11-29, session clock 16:44 EET. Rectangular LRA dropped. |
| 5 | TCA9548A I2C mux breakout (Adafruit #2717) | 1 | TBD (the research notes: not fetched). The store page showed $6.95 on 2026-11-01, *to verify* | https://www.adafruit.com/product/2717 |
| 6 | LiPo cell, parameter battery = "1200" (default, Adafruit #258) or "2000" (#2011) | 1 | TBD | https://www.adafruit.com/product/258 · https://www.adafruit.com/product/2011 · prices not opened |
| 7 | Separate USB-C LiPo charger (#4410) | 0 | removed | Replaced 2026-11-29. Feather #5477 charges the LiPo over USB-C. Old row kept so the removal is visible. |
| 8 | ERM coin motor (fallback for the LRA) | 0–8 | $1.95 | https://www.adafruit.com/category/229 |
| 9 | Mic (I2S, for spoken wishes on the band) | 0–1 | TBD (optional; v1 can use the phone mic) | the concept scouting notes mention the ESP32-S3 I2S mic |
| 10 | Textile band, buckle, wiring/flex, connectors | — | TBD | TBD |
| 11 | 3D-printed housings (main pod + 8 motor pods) | — | TBD (filament cost) | — |

**Subtotal:** the research notes estimate **~$160** for the 8-channel core (MCU, 8 drivers, IMU, 8 LRAs) before the mux, LiPo and textile, and about $270 for 16 channels. Total cost is **TBD**.

Note: the DRV2605L has a fixed I2C address, which is why the mux is needed.

### 5.2 Power budget: **TBD**
| Load | Current | Duty | Source |
|---|---|---|---|
| ESP32-S3 (BLE active / idle) | TBD | TBD | datasheet, to verify |
| BNO085 | TBD | continuous | datasheet, to verify |
| DRV2605L ×8 (standby / active) | TBD | TBD | TI datasheet, to verify |
| LRA per pulse | TBD | TBD (pulse pattern §6) | motor datasheet, to verify |
| **Target runtime** | TBD (e.g. a full day of touring, to define) | | |
Then measure the real draw on the breadboard prototype (M4) and size the LiPo from that measurement.

### 5.3 Mechanical and enclosure
- Waist band (primary), with an arm band as an option. The band could be a textile or flex strap with a fabric shell.
- One main pod holds the MCU, IMU, mux, all 8 DRV2605L drivers, and the LiPo. The separate charger is removed. There are 8 small motor pods. Each motor pod holds only an LRA, so 2 wires per motor. Decision: BRIEF.md §8 item 2, plus the 2026-11-29 board swap.
- The IMU should be rigidly mounted in a known orientation, away from the LiPo, the motors and any metal (the LRA magnets are a magnetometer risk, *to verify* by test).
- Comfort and noise: the belt in the 2014 study was described as "slightly noisy". Plan for damping and skin contact through fabric (TBD).
- 3D-printed housings: material TBD (PLA/PETG/TPU), with sweat and splash resistance TBD.
- Waist sizes need adjustable spacing.

### 5.4 Motor spacing
- 8 motors, evenly spaced at 45° around the body: front, front-right, right, back-right, back, back-left, left, front-left. This follows the 8-tactor belt in van Erp 2005.
- Parameter `waist_cm`: min 70 / default 90 / max 120. Arc spacing = waist_cm / 8. At those three settings the spacing is 8.75 cm, 11.25 cm, and 15.0 cm (computed 2026-11-29). Decision: BRIEF.md §8 item 3 (2026-11-29).
- Basis, checked 2026-11-29:
  - US adult men, 20 years and older, all race and ethnicity groups: 5th percentile 75.9 cm, 95th percentile 118.6 cm. Table 48, "Waist circumference in centimeters for males aged 20 years and older", NHANES 1988–1994, NCHS Series 11 No. 249, page 53. PDF: https://stacks.cdc.gov/view/cdc/5301/cdc_5301_DS1.pdf
  - Women, 25th percentile 74.00 cm, 75th percentile 91.00 cm. Table 1, waist circumference, BMC Public Health 2018, article s12889-018-5350-8. PDF: https://link.springer.com/content/pdf/10.1186/s12889-018-5350-8.pdf
  - Caveat: that women's table is the KORA Augsburg cohort, ages 25 to 74. It is not all adult women.
- Known gap: waists below 70 cm are not covered. It is a parameter, so it can be changed later.
- The check script must PASS at 70, 90, and 120. Motor 0 sits at the navel (front centre). Moving to 16 motors needs a separate justification.

## 6. Firmware behaviour
- **Platform:** ESP32-S3. Framework TBD (Arduino vs ESP-IDF).
- **Direction cue:** relative bearing = target bearing − heading. This maps to the nearest of 8 sectors, and that motor pulses.
- **Pulses:** intermittent, not continuous. Pulse length, interval and strength are TBD and need tuning in user tests. Use DRV2605L waveform library effects or real-time playback (TBD).
- **Minimal extra cues** (a small, fixed vocabulary):
  - "on course": front motor, sparse pulses (TBD);
  - "turn coming": optionally faster pulses on the turn side (TBD; keep it simple, since distance encoding did not help);
  - "arrived": all motors pulse once in a rotation (rotational patterns were recognised almost perfectly);
  - "lost signal / recalculating": a distinct pattern (TBD).
- **Quiet mode / pause** from a button or the app.
- **Calibration:** run the BNO085's own calibration routine. Store the motor-0 offset (wearing angle). Show calibration status in the app. Prompt the user to recalibrate when accuracy drops. The procedure is TBD and must follow the BNO085 docs.
- **Heading fusion:** use the BNO085 fused rotation vector for heading. Options to evaluate: (a) the band's heading only; (b) a cross-check against the phone's compass or GPS course over ground when moving (useful for cyclists). Filtering and hysteresis at sector boundaries to avoid flicker are TBD.
- **BLE:** a GATT service (UUIDs TBD) with characteristics for target bearing, nav state, pattern test, calibration and battery.
- **Failsafe:** if BLE is lost, stop the direction cues and give a distinct pattern.
- **Power:** sleep the drivers between pulses. Low-battery behaviour is TBD.

## 7. Data and privacy
- **Band:** stores only its settings (motor offset, intensity, calibration). No location history.
- **Phone:** current GPS, the active route and recent destinations (opt-in, local).
- **Cloud:**
  - The LLM receives the wish text plus a coarse location or candidate places. Precision is TBD; minimise it.
  - The routing API receives the start and end points.
  - Audio is transcribed by TBD (phone OS speech-to-text vs cloud).
  - Provider retention policies are *to verify*.
- No accounts in v1. API keys stay in the companion app or a user-run proxy, never in the firmware. Logging during field tests needs consent.

## 8. API and model choice
### Routing (Guide lane, never the LLM)
| Option | Notes | Link |
|---|---|---|
| Google Maps Routes API | Commercial, walking and bicycling modes (to verify) | https://developers.google.com/maps/documentation/routes |
| Mapbox Directions API | Walking and cycling profiles (to verify) | https://docs.mapbox.com/api/navigation/directions/ |
| GraphHopper Directions API | OSM-based; can be self-hosted on CPU | https://docs.graphhopper.com/ |
| openrouteservice | OSM-based, cycling profiles | https://openrouteservice.org/ |
| OSRM | Open source, self-hostable on CPU | https://project-osrm.org/docs/v5.24.0/api/ |
Places/POI search for Recommend candidates is TBD (Google Places, Mapbox Search, OSM/Overpass; to verify).

### LLM (Recommend lane)
- The candidates are the xAI Grok API (https://docs.x.ai/docs/models) or the Anthropic Claude API (https://docs.anthropic.com/en/docs/about-claude/models). The specific model is TBD.
- **Rationale:** the Recommend lane is not latency-critical or safety-critical. The LLM ranks and justifies **real candidates from a places API**, so it should not invent venues. It outputs a structured list of 2–3 options, each with a "choose if…" line.
- Put the provider behind one interface so the two can be A/B compared.
- **Cost per query:** TBD. **Routing cost:** TBD (check each provider's pricing page).

## 9. Safety and compliance notes
- **Not a medical device.** Make no claims for blind or low-vision use. That future market would need a regulatory review (TBD).
- Users must still watch traffic; the haptics are advisory only. For cyclists, check local rules (TBD).
- **LiPo:** use a protected cell and a proper charger IC, with no charging while worn (TBD). The enclosure needs venting and strain relief.
- **Skin:** check vibration intensity limits, skin contact and heat (TBD).
- **Radio:** BLE uses the ESP32-S3 module's certifications. Product-level CE/FCC marking is TBD and needed only if the band is sold.
- **Errors:** a wrong destination or a GPS error in cities is possible (https://doi.org/10.1109/toh.2015.2409980). Always show the route on the phone as well.

## 10. Milestones
1. **M1 Concept render.** Form factor, the motor ring on the body, pod design and a moodboard.
2. **M2 CAD + exploded view.** Main pod, motor pods and band attachment. Parametric for waist size.
3. **M3 Wiring diagram + BOM.** ESP32-S3 → I2C → TCA9548A → 8 × DRV2605L → LRAs, with the BNO085 on the main bus and the power tree. Fill in the BOM TBDs with verified prices.
4. **M4 Breadboard proto.** All 8 motors addressable and the heading readout working; measure the power draw.
5. **M5 Wearable proto.** Printed pods on the band, BLE link to the companion app, live bearings.
6. **M6 Field test.** Walking and cycling routes; run the acceptance tests.

## 11. Acceptance tests
Target values marked TBD are to be set before M4. Where there is no source, the proposed numbers are only suggestions.

| ID | Test | Target | Method |
|---|---|---|---|
| AT1 | Direction identification (8 sectors) | TBD (suggestion: ≥ 90% correct, *to justify*; van Erp 2005 reports untrained success) | Seated and walking. 10+ participants, random motors, 5 trials per motor; record the answer and confusion with neighbours |
| AT2 | Reaction time | ≤ 2 s (the 1–2 s range from https://doi.org/10.1109/haptics.2014.6775483) | Timestamp each pulse and the participant's button press |
| AT3 | Heading error | TBD (suggestion: within half a sector, i.e. < 22.5°, so the right motor fires) | Rotate a turntable or the wearer to known compass bearings (reference compass or surveyed landmarks); compare against the BNO085, worn and unworn, and near the phone and keys |
| AT4 | Sector stability | No flicker at sector boundaries (hysteresis TBD) | Rotate slowly through each boundary and log the motor switches |
| AT5 | Route completion | TBD (e.g. complete N routes with no wrong turns) | Field routes on foot and by bike; compare against phone-map navigation |
| AT6 | BLE latency | TBD | Log the time from a phone bearing update to the motor pulse |
| AT7 | Battery life | TBD (target from §5.2) | Continuous nav pattern, full to cutoff |
| AT8 | Recommend quality | 2–3 options, each with a "choose if…", all real places | Run 20 test wishes; check them by hand against the places API |
| AT9 | Comfort and noise | TBD | Questionnaire after 30 min of wear; noise measurement TBD |

## 12. Open questions and risks
1. Magnetometer error from the body, metal, phones and the LRA magnets. The BNO085 needs calibration, and I found no specific study.
2. Users mixing up adjacent motors. Is 8 enough for cycling turns?
3. Phone GPS accuracy in cities.
4. Belt noise and comfort.
5. Cloud LLM latency, offline gaps and wrong destinations. A fallback is needed when offline (TBD).
6. Differentiation versus the naviBelt and ASHIRASE.
7. Open choices: whether to use a flex PCB, Arduino vs ESP-IDF, whether the phone app is native or cross-platform, and which routing and places provider to use. The LRA is VG1040003D. The battery is a parameter, default 1200 mAh. Driver placement is decided: all 8 DRV2605L in the main pod (BRIEF §8 item 2). The MCU is Adafruit Feather #5477, not the DevKit.
8. Whether the mic belongs on the band or the phone.
9. Arm-band variant: does an 8-motor ring fit an arm? (TBD)

## 13. How to use this spec with Claude
Paste this file first, then:
- **M1:** "Using SPEC.md, propose 3 form-factor concepts for the Halo Compass waist band (pods, strap, motor ring). For each, give the trade-offs and an image-generation prompt for a concept render. Don't invent part dimensions; list what you need from me."
- **M2:** "Draft a parametric build123d model (CPU-only) for the main pod and the motor pods. List the dimensions to pull from the datasheets as TBD, and define the exploded-view layout."
- **M3:** "Produce a wiring diagram (netlist + KiCad or Mermaid/ASCII) for the ESP32-S3, TCA9548A, 8× DRV2605L, BNO085 and LiPo power path. Flag pin choices, pull-ups and power-rail questions. Update the BOM with only verified links and prices."
- **M4:** "Write a breadboard test plan and then minimal firmware to pulse each motor through the mux and print the BNO085 heading. Include a power-measurement procedure."
- **M5:** "Design the BLE GATT service and the companion-app flow (Recommend: wish → 2–3 options with 'choose if…'; Guide: routing API → bearings). Specify the LLM prompt and output schema; routing must come from the maps API."
- **M6:** "Turn §11 into a field-test protocol with consent text, data sheets and an analysis plan."

General instruction for Claude: keep to the spec's rule. Cite sources, mark unknowns TBD, and don't invent numbers.
