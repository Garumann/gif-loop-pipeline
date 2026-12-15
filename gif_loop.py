"""Generate and inspect small, original geometric looping GIFs."""

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

WIDTH = HEIGHT = 128
FRAME_COUNT = 24
FRAME_MS = 50
SCENES = ("orbit", "pulse")
PALETTE = [
    15, 23, 42,   # midnight
    30, 41, 59,   # slate
    94, 234, 212, # mint
    253, 186, 116,# peach
    167, 139, 250,# violet
    241, 245, 249,# mist
]


def frame_for(scene, index):
    image = Image.new("P", (WIDTH, HEIGHT), 0)
    image.putpalette(PALETTE + [0] * (768 - len(PALETTE)))
    draw = ImageDraw.Draw(image)
    phase = math.tau * index / FRAME_COUNT
    if scene == "orbit":
        draw.ellipse((29, 29, 99, 99), outline=1, width=2)
        draw.ellipse((58, 58, 70, 70), fill=3)
        for offset in range(5, -1, -1):
            angle = phase - offset * math.tau / FRAME_COUNT / 2
            x = round(64 + 35 * math.cos(angle))
            y = round(64 + 35 * math.sin(angle))
            size = 6 - offset
            draw.ellipse((x-size, y-size, x+size, y+size), fill=2 if offset < 3 else 4)
    elif scene == "pulse":
        for x in (30, 64, 98):
            for y in (30, 64, 98):
                draw.line((x-3, y, x+3, y), fill=1)
                draw.line((x, y-3, x, y+3), fill=1)
        for j, color in enumerate((2, 4, 3)):
            radius = round(29 + 11 * math.sin(phase + j * math.tau / 3))
            offset = 5 * j
            coords = ((64, 64-radius-offset), (64+radius+offset, 64),
                      (64, 64+radius+offset), (64-radius-offset, 64))
            draw.line((*coords, coords[0]), fill=color, width=1)
        x = round(64 + 19 * math.cos(phase))
        y = round(64 + 19 * math.sin(phase))
        draw.rectangle((x-2, y-2, x+2, y+2), fill=5)
    else:
        raise ValueError(f"Unknown scene: {scene}")
    return image


def write_scene(scene, path):
    # "xb" refuses to overwrite an existing file. The parent must exist.
    frames = [frame_for(scene, i) for i in range(FRAME_COUNT)]
    with path.open("xb") as handle:
        frames[0].save(handle, format="GIF", save_all=True, append_images=frames[1:],
                       duration=FRAME_MS, loop=0, disposal=2, optimize=False)
    return inspect_gif(path)


def inspect_gif(path):
    with Image.open(path) as image:
        if image.format != "GIF":
            raise ValueError("Not a GIF file.")
        looping = image.info.get("loop") == 0
        width, height = image.size
        durations = []
        count = image.n_frames
        for index in range(count):
            image.seek(index)
            image.load()
            durations.append(image.info.get("duration", 0))
        if count < 2 or not looping or any(value <= 0 for value in durations):
            raise ValueError("Expected multiple timed GIF frames and infinite looping.")
        return {
            "filename": path.name, "width": width, "height": height,
            "frames": count, "duration_ms": sum(durations),
            "frame_durations_ms": sorted(set(durations)), "loop": "infinite",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("generate", help="Render an original geometric sample.")
    generate.add_argument("scene", choices=SCENES)
    generate.add_argument("output", type=Path)
    verify = commands.add_parser("verify", help="Verify a local GIF and print JSON metadata.")
    verify.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        report = (write_scene(args.scene, args.output) if args.command == "generate"
                  else inspect_gif(args.input))
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        parser.exit(1, f"error: {error}\n")
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
