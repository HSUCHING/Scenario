"""Tests for winter conform, independent of the render queue and archive."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"source"))
import winter


class WinterEdit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT / "review")
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.folder = self.work / "frames"
        self.folder.mkdir()
        self.edit = self.work / "edit"
        self.edit.mkdir()
        self.shots = [(0,1,self.folder,"native"),(1,2,self.folder,"native")]
        self.trace = [[0.,10.,0,0.], [1/60,11.,1,.3]]
        for f in range(2):
            name = self.folder / f"gt{f:05}.jpg"
            name.write_bytes(bytes([f]))
            name.with_suffix(".json").write_text(json.dumps(
                {"sha256":hashlib.sha256(name.read_bytes()).hexdigest()}))
        for p in (patch.object(winter,"COUNT",2),
                  patch.object(winter.master,"check_set",
                               side_effect=lambda folder,frames,sig:[self.trace[f] for f in frames])):
            p.start()
            self.addCleanup(p.stop)

    def test_trace_and_order(self):
        takes = winter.splice(self.work,self.shots,self.edit,self.trace)
        self.assertEqual([take["first"] for take in takes],[0,1])
        with (self.work/"trip.csv").open() as src:
            self.assertEqual([list(map(float,r)) for r in csv.reader(src)],self.trace)
        self.assertTrue((self.edit/"gt00001.jpg").samefile(self.folder/"gt00001.jpg"))

    def test_repeated_images_across_two_shots(self):
        (self.folder/"gt00001.json").write_bytes((self.folder/"gt00000.json").read_bytes())
        with self.assertRaisesRegex(ValueError,"reused picture"):
            winter.splice(self.work,self.shots,None,self.trace)

    def test_incorrect_road_sound(self):
        with self.assertRaisesRegex(ValueError,"motion mismatch"):
            winter.splice(self.work,self.shots,None,[self.trace[0],[1/60,11,0,.3]])

    def test_one_speed_decimal_unit_is_a_mismatch(self):
        with self.assertRaisesRegex(ValueError,"motion mismatch"):
            winter.splice(self.work,self.shots,None,[self.trace[0],[1/60,11.0001,1,.3]])

    def test_car_never_stops(self):
        self.trace[1][1]=0.
        with self.assertRaisesRegex(ValueError,"stopped"):
            winter.splice(self.work,self.shots,None,self.trace)

    def test_staging_is_not_accepted(self):
        temp=self.work/"tmp-capture"
        temp.mkdir()
        (self.folder/"gt00001.jpg").rename(temp/"gt00001.jpg")
        (temp/"gt00000.jpg").write_bytes(b"not accepted twice")
        (temp/"gt00999.jpg").write_bytes(b"unrelated")
        p=winter.progress(self.work,self.shots)
        self.assertEqual((p["new_recorded"],p["staged_unchecked"]),(1,1))


if __name__ == "__main__":
    unittest.main()
