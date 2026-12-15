import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

CLI = Path(__file__).resolve().parents[1] / "gif_loop.py"


def run_cli(*args):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)],
                          capture_output=True, text=True, check=False)


class GifCliTests(unittest.TestCase):
    def test_generate_and_inspect_both(self):
        with tempfile.TemporaryDirectory() as tmp:
            for scene in ("orbit", "pulse"):
                with self.subTest(scene=scene):
                    output = Path(tmp) / f"{scene}.gif"
                    result = run_cli("generate", scene, output)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    report = json.loads(result.stdout)
                    self.assertEqual(report["frames"], 24)
                    self.assertEqual(report["duration_ms"], 1200)
                    self.assertEqual(report["frame_durations_ms"], [50])
                    self.assertEqual((report["width"], report["height"]), (128, 128))
                    self.assertEqual(report["loop"], "infinite")
                    verify = run_cli("verify", output)
                    self.assertEqual(verify.returncode, 0, verify.stderr)
                    self.assertEqual(json.loads(verify.stdout), report)
                    with Image.open(output) as image:
                        first = image.convert("RGB").tobytes()
                        image.seek(12)
                        self.assertNotEqual(image.convert("RGB").tobytes(), first)

    def test_refuse_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "existing.gif"
            path.write_bytes(b"keep me")
            result = run_cli("generate", "orbit", path)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(path.read_bytes(), b"keep me")

    def test_reject_finite_loop_and_non_gif(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "finite.gif"
            frames = [Image.new("RGB", (8, 8), color) for color in ("red", "blue")]
            frames[0].save(path, save_all=True, append_images=frames[1:],
                           duration=50, loop=1)
            result = run_cli("verify", path)
            self.assertEqual(result.returncode, 1)
            self.assertIn("infinite", result.stderr)
            png = Path(tmp) / "not-a-gif.png"
            frames[0].save(png)
            result = run_cli("verify", png)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Not a GIF", result.stderr)
