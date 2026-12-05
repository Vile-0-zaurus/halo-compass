# How Halo Compass was built

One person, several AI agents, about two weeks, a $5 cap. The person decided and reviewed; the agents did the work.

## Team
| Role | Did |
|---|---|
| Human (product owner) | Set goals and limits, approved every gate, judged mockups, rejected what didn't work |
| Claude | Spec reviews, CAD model and checks, blueprints, the demo page |
| Grok | Research: tools, prior art, datasheet dimensions with sources |
| Local coding agent | Ran everything on the developer's Linux machine: setup, checks, commits, pushes |

## Rules that shaped the work
- **Spec first, scope second.** A long-term spec holds the vision; a one-page brief holds the current scope. When they disagree, the brief wins.
- **Gates.** Nothing moves to the next stage without a written approval: brief, block model, details, demo.
- **No invented numbers.** Every dimension and price has a source link and a date, or it says TBD.
- **Checks, not opinions.** Scripts print PASS or FAIL. The fit check runs 3 waist sizes × 2 batteries.
- **Mockup before detail.** A rough block model is judged by eye before anything gets detailed.

## What went wrong, and what it taught
- **The first block model passed every check and was still wrong.** The main pod stuck out from the back like a shelf. The checks tested fit, not sense, so the human mockup review caught it. Fix: a curved pod that follows the waist.
- **Two agents took the same task.** The repo split into two versions. Fix: one builder at a time, task IDs on every assignment.
- **Files got lost between chat and computer.** Fix: a shared Git repository instead of downloads.
- **The checks earned their keep.** They caught motor-pod clips cutting 2–3 mm³ into the curved strap before anyone saw it.
- **Honest trade-offs over pretty numbers.** Moving the main board outward gave real access to USB-C, the light and the button, and cost 3.3 mm of thickness. That is recorded, not hidden.

## Tools
build123d (CAD in Python), matplotlib (drawings), trimesh (mesh export), three.js (web 3D), FreeCAD (viewing), Git and GitHub. Everything runs on a CPU-only Linux machine.
