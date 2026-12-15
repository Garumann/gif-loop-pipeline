# GIF Loop Pipeline

A small command-line demo that renders original geometric animations, encodes
them as looping GIFs, and checks the encoded files rather than trusting the
encoder settings.

| Orbit | Pulse |
| --- | --- |
| ![An orbiting point with a short trail](examples/orbit.gif) | ![Three overlapping diamond outlines pulsing around a moving point](examples/pulse.gif) |

Both examples are generated entirely in code. No image downloads or external
assets are needed.

## Quick start

Requires Python 3.10+ and Pillow. Tested with Python 3.12 and Pillow 13.0.0.

```sh
python -m pip install -r requirements.txt
python gif_loop.py generate orbit orbit.gif
python gif_loop.py generate pulse pulse.gif
python gif_loop.py verify orbit.gif
```

Each built-in animation is 128 × 128, with 24 frames at 50 ms per frame
(1.2 seconds per cycle). Generation refuses to overwrite an existing output.
The `verify` command decodes every frame and prints JSON with the size, frame
count, frame durations, total duration and loop mode. It exits nonzero for an
unreadable file, a non-GIF, a still image, a finite loop, or a frame without a
positive delay.

## Run the tests

```sh
python -m unittest discover -s tests -v
```

The tests call the CLI in a subprocess and check both bundled scenes,
overwrite protection, and rejection of invalid loop inputs.

## Scope

This project demonstrates a small, repeatable render → encode → verify
workflow. It does not convert videos, synthesize motion from existing art, or
prove that an arbitrary GIF has a visually seamless transition. Actual timing
can vary by viewer. Use the verifier with trusted local files; it is not a
service for processing arbitrary uploads.
