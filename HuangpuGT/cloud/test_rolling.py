"""Offline checks for the wheel cut, including both hard edit boundaries."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"source"))

import master
import rolling
import tour_film


class WheelCut(unittest.TestCase):
    def setUp(self):
        root = ROOT/"review"
        root.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=root)
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.original = self.work/"frames"
        self.original.mkdir()
        self.take = rolling.take_path(self.work, "cut-source")
        self.take.mkdir(parents=True)
        self.dest = self.work/"scratch"
        self.dest.mkdir()
        # Keep real frame numbers and sidecar checks. Image decoding has its own
        # tests in test_master, so use unique short byte strings in this fixture.
        for f in range(299, 541):
            for directory in (self.original, self.take):
                image = directory/f"gt{f:05}.jpg"
                image.write_bytes(f"{directory.name}-{f}".encode())
                image.with_suffix(".json").write_text(json.dumps(dict(
                    sha256=master.digest(image), source="cut-source", fps=60,
                    trace=[f, f/60, 7.4, 0, 0, 1])))
        for p in (patch.object(rolling, "signature", return_value="cut-source"),
                  patch.object(master, "validate_frame", side_effect=master.digest)):
            p.start()
            self.addCleanup(p.stop)

    def cut(self):
        return rolling.assemble(self.work, self.original, self.dest, 299, 541)

    def test_boundaries_and_originals(self):
        self.assertEqual(master.CUTS[1:3], [300,540])
        report = self.cut()
        self.assertEqual(report["count"], 240)
        self.assertEqual(len(list(self.dest.iterdir())), 242)
        for i, f in enumerate(range(299,541)):
            src = self.original if f in (299,540) else self.take
            name = f"gt{f:05}.jpg"
            self.assertTrue((self.dest/f"gt{i:05}.jpg").samefile(src/name))
            self.assertEqual((self.original/name).read_bytes(), f"frames-{f}".encode())

    def test_missing_frame_never_falls_back(self):
        (self.take/"gt00539.jpg").unlink()
        with patch.object(tour_film, "_encode_sequence") as encoder:
            with self.assertRaisesRegex(ValueError, "missing recorded frame 539"):
                tour_film.encode_legacy(self.work, self.original, self.work/"movie.mp4", 60)
            encoder.assert_not_called()
        self.assertFalse(list(self.work.glob("cut-*")))

    def test_trace_mismatch(self):
        path = self.take/"gt00420.json"
        data = json.loads(path.read_text())
        data["trace"][2] = 8.1
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "motion changed"):
            self.cut()

    def test_portrait_from_different_time_rejected(self):
        path = self.take/"gt00300.jpg"
        path.write_bytes((self.original/"gt00460.jpg").read_bytes())
        note = path.with_suffix(".json")
        data = json.loads(note.read_text())
        data["sha256"] = master.digest(path)
        note.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "portrait frame"):
            self.cut()


if __name__ == "__main__":
    unittest.main()
