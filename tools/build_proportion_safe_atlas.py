#!/usr/bin/env python3
"""Build the v2 atlas while preserving the approved fixed-scale jumping row."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


CELL_WIDTH = 192
CELL_HEIGHT = 208
JUMP_ROW = 4
JUMP_FRAMES = 5
TARGET_LIFTS = [0, 2, 3, 2, 0]


def visible_pixels(image: Image.Image) -> int:
    return sum(image.getchannel("A").histogram()[1:])


def translate_without_resampling(cell: Image.Image, dy: int) -> Image.Image:
    output = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    output.alpha_composite(cell, (0, dy))
    return output


def clear_transparent_rgb(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    data = bytearray(rgba.tobytes())
    for index in range(0, len(data), 4):
        if data[index + 3] == 0:
            data[index : index + 4] = b"\x00\x00\x00\x00"
    return Image.frombytes("RGBA", rgba.size, bytes(data))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v2-candidate", required=True)
    parser.add_argument("--stable-v1", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()

    candidate_path = Path(args.v2_candidate).expanduser().resolve()
    stable_path = Path(args.stable_v1).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()
    report_path = Path(args.report).expanduser().resolve()

    with Image.open(candidate_path) as opened:
        candidate = opened.convert("RGBA")
    with Image.open(stable_path) as opened:
        stable = opened.convert("RGBA")
    if candidate.size != (1536, 2288):
        raise SystemExit(f"v2 candidate must be 1536x2288, got {candidate.size}")
    if stable.size != (1536, 1872):
        raise SystemExit(f"stable v1 atlas must be 1536x1872, got {stable.size}")

    result = candidate.copy()
    frame_reports: list[dict[str, object]] = []
    for column, target_lift in enumerate(TARGET_LIFTS):
        left = column * CELL_WIDTH
        top = JUMP_ROW * CELL_HEIGHT
        source = stable.crop((left, top, left + CELL_WIDTH, top + CELL_HEIGHT))
        source_bbox = source.getchannel("A").getbbox()
        if source_bbox is None:
            raise SystemExit(f"stable jumping frame {column} is empty")
        current_lift = 203 - source_bbox[3]
        dy = current_lift - target_lift
        repaired = translate_without_resampling(source, dy)
        repaired_bbox = repaired.getchannel("A").getbbox()
        if repaired_bbox is None:
            raise SystemExit(f"repaired jumping frame {column} is empty")
        if visible_pixels(repaired) != visible_pixels(source):
            raise SystemExit(f"jumping frame {column} clipped during translation")
        if (
            repaired_bbox[2] - repaired_bbox[0] != source_bbox[2] - source_bbox[0]
            or repaired_bbox[3] - repaired_bbox[1] != source_bbox[3] - source_bbox[1]
        ):
            raise SystemExit(f"jumping frame {column} changed dimensions")
        result.paste(repaired, (left, top))
        frame_reports.append(
            {
                "frame": column,
                "transform": "integer-translation-only",
                "scale_x": 1.0,
                "scale_y": 1.0,
                "translate_y": dy,
                "target_lift_pixels": target_lift,
                "source_bbox": list(source_bbox),
                "output_bbox": list(repaired_bbox),
                "visible_pixels_preserved": True,
            }
        )

    empty = Image.new("RGBA", (CELL_WIDTH, CELL_HEIGHT), (0, 0, 0, 0))
    for column in range(JUMP_FRAMES, 8):
        result.paste(empty, (column * CELL_WIDTH, JUMP_ROW * CELL_HEIGHT))
    result = clear_transparent_rgb(result)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(
        output_path,
        "WEBP",
        lossless=True,
        quality=100,
        method=6,
        exact=True,
    )
    with Image.open(output_path) as reopened:
        if reopened.convert("RGBA").tobytes() != result.tobytes():
            raise SystemExit("lossless WebP round-trip changed atlas pixels")

    report = {
        "ok": True,
        "v2_candidate": str(candidate_path),
        "stable_v1": str(stable_path),
        "output": str(output_path),
        "policy": "fixed 192x208 slots; no per-frame fit; no resize, stretch, skew, or affine transform",
        "jumping": {
            "row": JUMP_ROW,
            "target_lifts_pixels": TARGET_LIFTS,
            "frames": frame_reports,
        },
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
