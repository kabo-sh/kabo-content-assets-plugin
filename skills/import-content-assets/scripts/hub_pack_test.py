import json
import subprocess
import tempfile
import unittest
from pathlib import Path

HUB = Path(__file__).with_name("hub.py")


class PackLocalViral(unittest.TestCase):
    def test_local_video_is_a_viral_file(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "clip.mp4").write_bytes(b"video-bytes")
            manifest = {
                "schema_version": 1,
                "client": "claude-plugin",
                "project": "Kabo",
                "virals": [
                    {"key": "source-video", "name": "合租观察秀", "file": "clip.mp4"}
                ],
            }
            (root / "manifest.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )
            out = root / "plan"
            done = subprocess.run(
                [
                    "python3",
                    str(HUB),
                    "pack",
                    "--manifest",
                    "manifest.json",
                    "--out",
                    str(out),
                ],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            batch = json.loads((out / "batch.json").read_text(encoding="utf-8"))
            viral = batch["virals"][0]
            self.assertEqual(viral["key"], "source-video")
            self.assertEqual(viral["name"], "合租观察秀")
            self.assertTrue(viral["source"].endswith("clip.mp4"))
            report = json.loads(done.stdout)
            self.assertEqual(report["items"][0]["类型"], "爆款视频")

    def test_text_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "notes.txt").write_text("nope", encoding="utf-8")
            manifest = {
                "schema_version": 1,
                "client": "claude-plugin",
                "project": "Kabo",
                "virals": [{"key": "source-video", "file": "notes.txt"}],
            }
            (root / "manifest.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )
            done = subprocess.run(
                [
                    "python3",
                    str(HUB),
                    "pack",
                    "--manifest",
                    "manifest.json",
                    "--out",
                    "plan",
                ],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("类型不支持", done.stdout)


if __name__ == "__main__":
    unittest.main()
