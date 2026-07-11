# Mihari Oyama Codex Pet

Mihari-inspired pixel-art desktop pet for Codex Pets. The package is now a v2 atlas with the nine standard animation states plus 16 clockwise look directions.

This is fan art and is not affiliated with ONIMAI, Studio Bind, Ichijinsha, or the original rights holders.

![Contact sheet](docs/contact-sheet.png)

## Install

From this repository:

```bash
./install.sh
```

Or manually copy the package:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/pets/mihari-oyama"
cp codex-pets/mihari-oyama/pet.json "${CODEX_HOME:-$HOME/.codex}/pets/mihari-oyama/pet.json"
cp codex-pets/mihari-oyama/spritesheet.webp "${CODEX_HOME:-$HOME/.codex}/pets/mihari-oyama/spritesheet.webp"
```

Then open Codex, go to **Settings > Appearance > Pets**, refresh local custom pets, choose **Mihari Oyama**, and wake her with `/pet`.

## Package

```text
codex-pets/mihari-oyama/
├── pet.json
└── spritesheet.webp
```

The atlas follows the Codex Pets v2 contract:

- `1536x2288` lossless WebP
- `8 x 11` grid
- `192x208` fixed cells
- `spriteVersionNumber: 2`
- transparent background with fully transparent unused cells
- rows 0–8: standard pet states
- rows 9–10: 16 clockwise look directions from `000` through `337.5`

## Proportion-safe motion

Frames are always rendered in fixed `192x208` slots. The release build does not fit or enlarge each frame from its visible bounding box.

The jumping row specifically uses the approved full-size clipboard pose at a fixed scale. Every frame has the same `128x198` visible geometry and `128px` upper-body width. The only transformation is integer y translation, producing a subtle `0 / 2 / 3 / 2 / 0px` lift arc. `scale_x` and `scale_y` remain `1.0`; no resize, stretch, skew, or affine transform is applied.

![Fixed-scale proportion audit](docs/qa-v2-final/proportion-sheet.png)

The deterministic build proof is recorded in [proportion-safe-build.json](docs/qa-v2-final/proportion-safe-build.json), and the final geometry metrics are in [geometry-metrics.json](docs/qa-v2-final/geometry-metrics.json).

## Codex playback timing

Codex controls animation timing from the app side; the custom `pet.json` format does not expose per-frame durations. The QA previews mirror the runtime contract and show three non-idle cycles followed by idle fallback at approximately the in-app display size:

- jumping: `140 / 140 / 140 / 140 / 280ms`, `840ms` per cycle
- running: `120 / 120 / 120 / 120 / 120 / 220ms`, `820ms` per cycle
- review: `150 / 150 / 150 / 150 / 150 / 280ms`, `1030ms` per cycle

Independent visual-model review confirmed that the subtle jump remains visible without scale pumping, active clipboard work remains readable at 120ms steps, and review remains readable through its expression/head-tilt steps and 280ms hold.

- [Jumping at Codex display size](docs/qa-v2-final/codex-jumping-runtime-display.gif)
- [Running at Codex display size](docs/qa-v2-final/codex-running-runtime-display.gif)
- [Review at Codex display size](docs/qa-v2-final/codex-review-runtime-display.gif)

The app repeats non-idle states before falling back to idle. Both row 7 `running` and row 0 `idle` retain Mihari's clipboard, so the fallback preserves prop continuity while the running row still reads as active task work.

## Look directions

Rows 9–10 contain the v2 look loop in fixed clockwise order. `000` is up, `090` is screen-right, `180` is down, and `270` is screen-left. The cardinal pairs passed isolated blind review; `202.5` keeps a reviewed minor warning because its horizontal cue is subtle, while the labeled clockwise loop remains coherent.

![Look-direction QA](docs/look-directions.png)

## Action tester

Open [docs/action-tester.html](docs/action-tester.html) locally to force every standard state and inspect the atlas at the Codex timings. The tester uses the v2 `8x11` background geometry, plays non-idle states three times, and then falls back to idle. It verifies frame art and timing; it cannot add app-side triggers that Codex does not expose.

Known manual triggers are limited. Horizontal dragging triggers `running-right` and `running-left`; states such as `waving`, `waiting`, `running`, `review`, and `failed` are app-controlled.

## QA artifacts

- [Atlas validation](docs/validation.json)
- [Frame review](docs/frame-review.json)
- [All standard-state previews](docs/previews/)
- [Proportion and runtime QA](docs/qa-v2-final/)
- [Look-direction semantics](docs/direction-semantics.json)
- [Blind direction validation](docs/direction-blind-validation.json)
- [Look continuity metrics](docs/look-continuity.json)

The final v2 atlas validates with no errors or warnings. Standard frames were extracted by exact slot slicing with no resampling, and visual QA found no unintended size pop in the repaired jump, running, or review playback.

## Art notes

The pet is original pixel-art fan art inspired by Mihari Oyama's recognizable design language: white lab coat, red blouse and ribbon, dark skirt, twin tails with purple tips, red hair bows, and gold hair clip. No official artwork is included in the release package.
