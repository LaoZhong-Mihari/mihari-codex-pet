#!/usr/bin/env python3
"""Create fixed-cell geometry and Codex-timing QA artifacts for a pet atlas."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


CELL_WIDTH = 192
CELL_HEIGHT = 208
COLUMNS = 8
ROWS = [
    ("idle", 6, [1680, 660, 660, 840, 840, 1920]),
    ("running-right", 8, [120, 120, 120, 120, 120, 120, 120, 220]),
    ("running-left", 8, [120, 120, 120, 120, 120, 120, 120, 220]),
    ("waving", 4, [140, 140, 140, 280]),
    ("jumping", 5, [140, 140, 140, 140, 280]),
    ("failed", 8, [140, 140, 140, 140, 140, 140, 140, 240]),
    ("waiting", 6, [150, 150, 150, 150, 150, 260]),
    ("running", 6, [120, 120, 120, 120, 120, 220]),
    ("review", 6, [150, 150, 150, 150, 150, 280]),
]


def checker(size: tuple[int, int], square: int = 8) -> Image.Image:
    image = Image.new("RGB", size, "#ffffff")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], square):
        for x in range(0, size[0], square):
            if (x // square + y // square) % 2:
                draw.rectangle((x, y, x + square - 1, y + square - 1), fill="#e8e8e8")
    return image


def used_cell(atlas: Image.Image, row: int, column: int) -> Image.Image:
    left = column * CELL_WIDTH
    top = row * CELL_HEIGHT
    return atlas.crop((left, top, left + CELL_WIDTH, top + CELL_HEIGHT)).convert("RGBA")


def alpha_metrics(cell: Image.Image) -> dict[str, object]:
    alpha = cell.getchannel("A")
    bbox = alpha.getbbox()
    if bbox is None:
        return {"bbox": None, "visible_pixels": 0}
    left, top, right, bottom = bbox
    visible = sum(alpha.histogram()[1:])
    points = [
        (x, y)
        for y in range(CELL_HEIGHT)
        for x in range(CELL_WIDTH)
        if alpha.getpixel((x, y)) > 16
    ]
    centroid_x = sum(x for x, _ in points) / len(points)
    centroid_y = sum(y for _, y in points) / len(points)
    head_cut = top + round((bottom - top) * 0.46)
    upper = alpha.crop((0, top, CELL_WIDTH, head_cut)).getbbox()
    upper_width = 0 if upper is None else upper[2] - upper[0]
    return {
        "bbox": [left, top, right, bottom],
        "width": right - left,
        "height": bottom - top,
        "bottom": bottom,
        "visible_pixels": visible,
        "centroid": [round(centroid_x, 2), round(centroid_y, 2)],
        "upper_body_width_proxy": upper_width,
    }


def annotated_cell(cell: Image.Image, label: str, *, scale: int = 2) -> Image.Image:
    bg = checker((CELL_WIDTH, CELL_HEIGHT))
    bg.paste(cell, (0, 0), cell)
    draw = ImageDraw.Draw(bg)
    bbox = cell.getchannel("A").getbbox()
    if bbox is not None:
        draw.rectangle((bbox[0], bbox[1], bbox[2] - 1, bbox[3] - 1), outline="#00a8ff", width=1)
    draw.line((0, 202, CELL_WIDTH - 1, 202), fill="#ff2d55", width=1)
    draw.line((96, 0, 96, CELL_HEIGHT - 1), fill="#ffcc00", width=1)
    scaled = bg.resize((CELL_WIDTH * scale, CELL_HEIGHT * scale), Image.Resampling.NEAREST)
    label_height = 24
    output = Image.new("RGB", (scaled.width, scaled.height + label_height), "#111111")
    output.paste(scaled, (0, label_height))
    ImageDraw.Draw(output).text((6, 6), label, fill="#ffffff", font=ImageFont.load_default())
    return output


def write_geometry_sheet(atlas: Image.Image, output: Path) -> None:
    selections = [("idle reference", 0, 0)] + [
        (f"jumping {index}", 4, index) for index in range(5)
    ] + [
        (f"running {index}", 7, index) for index in range(6)
    ] + [
        (f"review {index}", 8, index) for index in range(6)
    ]
    tiles = [annotated_cell(used_cell(atlas, row, col), label) for label, row, col in selections]
    columns = 6
    tile_w = CELL_WIDTH * 2
    tile_h = CELL_HEIGHT * 2 + 24
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * tile_w, rows * tile_h), "#222222")
    for index, tile in enumerate(tiles):
        sheet.paste(tile, ((index % columns) * tile_w, (index // columns) * tile_h))
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


def display_frame(cell: Image.Image, state: str, index: int, scale: float) -> Image.Image:
    width = round(CELL_WIDTH * scale)
    height = round(CELL_HEIGHT * scale)
    bg = checker((CELL_WIDTH, CELL_HEIGHT))
    bg.paste(cell, (0, 0), cell)
    bg = bg.resize((width, height), Image.Resampling.NEAREST)
    output = Image.new("RGB", (width, height + 18), "#111111")
    output.paste(bg, (0, 18))
    ImageDraw.Draw(output).text((4, 4), f"{state} {index + 1}", fill="#ffffff", font=ImageFont.load_default())
    return output


def write_runtime_preview(
    atlas: Image.Image,
    state: str,
    row: int,
    frame_count: int,
    durations: list[int],
    output: Path,
    *,
    scale: float,
    cycles: int,
) -> None:
    action_cells = [used_cell(atlas, row, index) for index in range(frame_count)]
    idle_cells = [used_cell(atlas, 0, index) for index in range(6)]
    frames: list[Image.Image] = []
    frame_durations: list[int] = []
    for _ in range(cycles):
        for index, (cell, duration) in enumerate(zip(action_cells, durations)):
            frames.append(display_frame(cell, state, index, scale))
            frame_durations.append(duration)
    for index, (cell, duration) in enumerate(zip(idle_cells, ROWS[0][2])):
        frames.append(display_frame(cell, "idle fallback", index, scale))
        frame_durations.append(duration)
    output.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=frame_durations,
        loop=0,
        disposal=2,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas")
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    atlas_path = Path(args.atlas).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    with Image.open(atlas_path) as opened:
        atlas = opened.convert("RGBA")
    if atlas.width != 1536 or atlas.height not in {1872, 2288}:
        raise SystemExit(f"expected 1536x1872 or 1536x2288, got {atlas.width}x{atlas.height}")

    report: dict[str, object] = {
        "atlas": str(atlas_path),
        "cell": [CELL_WIDTH, CELL_HEIGHT],
        "timing_source": "Codex pet runtime contract mirrored by docs/action-tester.html",
        "states": {},
    }
    for row, (state, count, durations) in enumerate(ROWS):
        report["states"][state] = {
            "row": row,
            "durations_ms": durations,
            "cycle_ms": sum(durations),
            "frames": [alpha_metrics(used_cell(atlas, row, index)) for index in range(count)],
        }

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "geometry-metrics.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    write_geometry_sheet(atlas, output_dir / "proportion-sheet.png")
    for state in ("jumping", "running", "review"):
        row = next(index for index, item in enumerate(ROWS) if item[0] == state)
        _, count, durations = ROWS[row]
        write_runtime_preview(
            atlas,
            state,
            row,
            count,
            durations,
            output_dir / f"codex-{state}-runtime-1x.gif",
            scale=1.0,
            cycles=3,
        )
        write_runtime_preview(
            atlas,
            state,
            row,
            count,
            durations,
            output_dir / f"codex-{state}-runtime-display.gif",
            scale=0.5,
            cycles=3,
        )
    print(json.dumps({"ok": True, "output_dir": str(output_dir)}, indent=2))


if __name__ == "__main__":
    main()
