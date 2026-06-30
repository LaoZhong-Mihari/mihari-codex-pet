# Mihari Oyama Codex Pet

Mihari-inspired pixel-art desktop pet for Codex Pets. The released package contains a Codex-compatible custom pet atlas, with refreshed action art for `waving`, `jumping`, `failed`, `waiting`, `running`, and `review`.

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

Then open Codex, go to **Settings > Appearance > Pets**, refresh local custom pets, choose **Mihari Oyama**, and wake it with `/pet`.

## Package

```text
codex-pets/mihari-oyama/
├── pet.json
└── spritesheet.webp
```

The atlas follows the Codex Pets contract:

- `1536x1872` WebP
- `8 x 9` grid
- `192x208` cells
- transparent background
- unused cells fully transparent

## Work State

Codex currently fixes animation timing from the app side; the custom `pet.json` manifest does not expose a duration field. To make the active work state feel like it lasts longer, row 7 is now a single continuous 6-frame loop:

![Working row](docs/running-work-row.png)

Preview GIF:

![Running work preview](docs/previews/running.gif)

## Action Updates

The hover / jump row now has real vertical displacement inside each slot, so the pet crouches, lifts off, peaks, descends, and lands instead of changing pose at one fixed screen position.

Several other states also have richer pose art:

![Updated action rows](docs/action-rows.png)

## QA

Validation artifacts:

- [Atlas validation](docs/validation.json)
- [Frame review](docs/frame-review.json)
- [All state previews](docs/previews/)

The final atlas validates with no errors or warnings. Frame review has expected `stable-slots` reminders for the newly rebuilt action rows; those rows were visually checked to preserve hover height changes and avoid clipping.

## Art Notes

The pet was generated as original pixel-art fan art inspired by Mihari Oyama's recognizable design language: white lab coat, red blouse and ribbon, dark skirt, twin tails with purple tips, red hair bows, and gold hair clip. No official artwork is included in the release package.
