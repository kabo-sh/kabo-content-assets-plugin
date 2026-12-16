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

    def test_film_requires_language(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "clip.mp4").write_bytes(b"video-bytes")
            manifest = {
                "schema_version": 1,
                "client": "claude-plugin",
                "project": "Kabo",
                "outputs": [
                    {
                        "key": "film",
                        "file": "clip.mp4",
                        "workflow": {"workflow_id": "abc", "version": "v1"},
                    }
                ],
            }
            (root / "manifest.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )
            missing = subprocess.run(
                ["python3", str(HUB), "pack", "--manifest", "manifest.json", "--out", "plan"],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("需要用户填写语言", missing.stdout)
            manifest["language"] = "  英语  "
            (root / "manifest.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )
            done = subprocess.run(
                ["python3", str(HUB), "pack", "--manifest", "manifest.json", "--out", "plan"],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            batch = json.loads((root / "plan" / "batch.json").read_text(encoding="utf-8"))
            self.assertEqual(batch["language"], "英语")
            for raw, folded in (("汉语", "中文"), ("English", "英语"), ("法语", "法语"), ("PT-BR", "巴葡")):
                manifest["language"] = raw
                (root / "manifest.json").write_text(
                    json.dumps(manifest), encoding="utf-8"
                )
                folded_run = subprocess.run(
                    ["python3", str(HUB), "pack", "--manifest", "manifest.json", "--out", "plan"],
                    cwd=root,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(folded_run.returncode, 0, folded_run.stdout + folded_run.stderr)
                folded_batch = json.loads((root / "plan" / "batch.json").read_text(encoding="utf-8"))
                self.assertEqual(folded_batch["language"], folded, raw)


if __name__ == "__main__":
    unittest.main()
