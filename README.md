# Mihari Oyama Codex Pet

Mihari-inspired pixel-art desktop pet for Codex Pets. The released package contains a Codex-compatible custom pet atlas, with refreshed action art for `idle`, `running-right`, `running-left`, `waving`, `jumping`, `failed`, `waiting`, `running`, and `review`.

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

Codex currently fixes animation timing from the app side; the custom `pet.json` manifest does not expose a duration field. The runtime plays the non-idle `running` row a few times and then falls back to row 0 `idle` while the session is still running.

To keep the work state from snapping back to plain standing, row 7 and row 0 now share the same clipboard work loop. Row 7 uses held poses to slow down the active work motion, and row 0 continues that work-standby pose when Codex falls back to idle frames:

![Working row](docs/running-work-row.png)

Preview GIF:

![Running work preview](docs/previews/running.gif)

The effect is that Mihari keeps holding the clipboard, checking notes, and writing a little instead of immediately becoming a fully idle standing pose.

Codex-style fallback preview:

![Work fallback preview](docs/previews/work-fallback.gif)

![Standby and clean waving rows](docs/standby-waving-rows.png)

## Waving And Speech

Codex currently hard-codes row 3 `waving` to 4 source frames in custom pet atlases. The app repeats that short non-idle sequence before returning to idle, so adding extra source frames to the atlas would not be played by the current Codex pet runtime.

Task success / completion surfaces are represented by the app-side `review` state rather than row 3 `waving`, so row 8 now carries the completion wave. That makes the post-work animation visible when Codex enters its review/success state while keeping row 3 as the regular greeting wave.

The pet art does not bake dialogue text into the sprite. The adjacent Codex pet text box is an app overlay layer, and the current custom pet package format does not expose a per-pet completion phrase or task-completion callback. If Codex exposes that hook later, the intended Japanese line is:

```text
お兄ちゃん、できたよ！
```

For the explicit Mahiro / oniichan wording: `まひろ／お兄ちゃん、できたよ！`.

## Action Updates

The hover / jump row now uses the same full-size clipboard pose as idle with a tiny vertical bounce, so the mouse-hover transition no longer cuts to a different small jumping pose. Directional movement uses an audited 8-frame gait order for right running and a framewise mirrored left-running row that preserves the same timing, avoiding the old play-then-reverse cadence.

Several other states now use cohesive micro-loops: one readable state pose with tiny motion, instead of cutting between unrelated poses too quickly.

![Updated action rows](docs/action-rows.png)

## QA

Validation artifacts:

- [Atlas validation](docs/validation.json)
- [Frame review](docs/frame-review.json)
- [All state previews](docs/previews/)

The final atlas validates with no errors or warnings. Frame review has expected `stable-slots` reminders for rebuilt rows; those rows were visually checked to preserve motion and avoid clipping.

## Art Notes

The pet was generated as original pixel-art fan art inspired by Mihari Oyama's recognizable design language: white lab coat, red blouse and ribbon, dark skirt, twin tails with purple tips, red hair bows, and gold hair clip. No official artwork is included in the release package.
