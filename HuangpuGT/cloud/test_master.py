"""Offline failure tests and a one-second encoder fixture. Never touches game frames."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"source"))
import master
import tour_film


class CaptureTest(unittest.TestCase):
    def test_teardown(self):
        with tempfile.TemporaryDirectory(dir=ROOT/"review") as name:
            log=Path(name)/"test.log"
            cmd=[sys.executable,"-c","import time;print('MASTER OK ',flush=True);time.sleep(20)"]
            with self.assertRaisesRegex(ValueError,"batch rejected"):
                master.run_engine(cmd,log,grace=.05)

    def test_motion(self):
        self.assertEqual(len(master.CUTS),23)
        for row in ([1,1/24,10,0,0,0], [1,1/60,10,0,0,2], [1,1/60,10,0,1.1,0],
                    [1,1/60,float("nan"),0,0,0]):
            with self.assertRaises(ValueError):
                master.validate_row(1,row)
        master.validate_row(300,[300,5,7.4,0,0,1])

    def test_wrong_renderer(self):
        cmd = ["godot","--headless","--path","game","--script","../cloud/master.gd",
               "--","check",".","range","0,1"]
        import os
        cmd[0] = os.getenv("GODOT_BIN") or (str(ROOT/".cache/godot") if (ROOT/".cache/godot").exists() else "godot")
        result = subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("Master requires a real Forward+ viewport", result.stderr+result.stdout)

    def test_movie(self):
        with tempfile.TemporaryDirectory(dir=ROOT/"review") as name:
            work = Path(name)
            def generate(dims, count):
                subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",
                    f"testsrc2=size={dims}:rate=60","-frames:v",str(count),
                    "-threads","2","-start_number","0",str(work/"gt%05d.jpg")],check=True)
            generate("1280x720",1)
            with self.assertRaises(ValueError):
                master.validate_frame(work/"gt00000.jpg")
            generate("2560x1440",60)
            with self.assertRaises(ValueError):
                master.check_set(work,range(1),"test")
            first = work/"gt00000.jpg"
            key = master.validate_frame(first)
            for i in (0,1):
                (work/f"gt{i:05}.json").write_text(json.dumps(dict(
                    trace=[i,i/60,7.2,0,0,0],source="test",fps=60,sha256=key)))
            master.check_set(work,range(1),"test")
            with self.assertRaises(ValueError):
                master.check_set(work,range(1),"different-scene")
            with self.assertRaises(ValueError):
                master.check_set(work,range(2),"test")
            wav = work/"silent.wav"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=stereo",
                            "-t","1",str(wav)],check=True)
            video = work/"encoder-test.mp4"
            tour_film.mux(work,wav,video,60,1)
            tour_film.inspect(video,60,1)
            with self.assertRaises(RuntimeError):
                tour_film.inspect(video,60)
            (work/"gt00001.jpg").write_bytes(first.read_bytes())
            with self.assertRaisesRegex(ValueError,"duplicate"):
                master.check_set(work,range(2),"test")
            first.write_bytes(first.read_bytes()[:4000])
            with self.assertRaises(OSError):
                master.validate_frame(first)


if __name__=="__main__":
    (ROOT/"review").mkdir(exist_ok=True)
    unittest.main()
