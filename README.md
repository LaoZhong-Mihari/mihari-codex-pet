# Mihari Oyama Codex Pet

Mihari-inspired pixel-art desktop pet for Codex Pets. The released package contains a Codex-compatible custom pet atlas, with a refreshed `running` / work state that uses a continuous 6-frame clipboard-writing loop instead of repeated poses.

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

## QA

Validation artifacts:

- [Atlas validation](docs/validation.json)
- [Frame review](docs/frame-review.json)
- [All state previews](docs/previews/)

The final atlas validates with no errors or warnings.

## Art Notes

The pet was generated as original pixel-art fan art inspired by Mihari Oyama's recognizable design language: white lab coat, red blouse and ribbon, dark skirt, twin tails with purple tips, red hair bows, and gold hair clip. No official artwork is included in the release package.
