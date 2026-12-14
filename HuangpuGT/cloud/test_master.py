"""Offline failure tests and a one-second encoder fixture. Never touches game frames."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"source"))
import master
import tour_film
import winter


class CaptureTest(unittest.TestCase):
    def test_winter_edit(self):
        for fps in [24, 60]:
            filters = tour_film.video_filters(fps).lower()
            self.assertNotIn("drawtext", filters)
            self.assertNotIn("openstreet", filters)
        full = winter.plan("new", False)
        shots = winter.plan("new", True)
        self.assertEqual(sum(b-a for a,b,_,s in full if s=="new"),7200)
        self.assertEqual(sum(b-a for a,b,_,s in shots if s=="new"),2760)
        self.assertEqual(shots[1][-1],winter.WHEEL)
        self.assertTrue(all(s=="new" for a,b,_,s in shots if a>=94*60))
        self.assertEqual(list(range(7200)),[f for a,b,_,_ in shots for f in range(a,b)])

    def test_teardown(self):
        with tempfile.TemporaryDirectory(dir=ROOT/"review") as name:
            log=Path(name)/"test.log"
            cmd=[sys.executable,"-c","import time;print('MASTER OK ',flush=True);time.sleep(20)"]
            with self.assertRaisesRegex(ValueError,"batch rejected"):
                master.run_engine(cmd,log,grace=.05)

    def test_motion(self):
        self.assertEqual(len(master.CUTS),25)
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

    def test_master_budget(self):
        self.assertEqual(tour_film.MAX_BYTES,800_000_000)
        rate=tour_film.video_budget(tour_film.MAX_BYTES)
        self.assertEqual(rate,52_500_000)
        self.assertLess((rate+tour_film.AUDIO_BPS)*120//8,tour_film.MAX_BYTES)

    def test_oversize_retry(self):
        # Simulate rate-control overshoot on a tiny filesystem fixture.
        with tempfile.TemporaryDirectory(dir=ROOT/"review") as name:
            work=Path(name)
            movie=work/"trial.mp4"
            sizes=iter([101,98])
            def run(cmd,check):
                self.assertTrue(check)
                self.assertEqual(cmd[cmd.index("-i")+1],str(work/"gt%05d.jpg"))
                self.assertNotIn("-fs",cmd)
                if cmd[cmd.index("-pass")+1]=="2":
                    self.assertIn(str(work/"drive120.wav"),cmd)
                    movie.write_bytes(bytes(next(sizes)))
                else:
                    self.assertIn("-an",cmd)
            with patch.object(tour_film,"MAX_BYTES",100), \
                 patch.object(tour_film,"video_budget",return_value=52_500_000), \
                 patch.object(subprocess,"run",side_effect=run) as encode:
                attempts=tour_film.mux(work,work/"drive120.wav",movie,60)
                self.assertEqual(encode.call_count,4)
                self.assertEqual([a["mp4_bytes"] for a in attempts],[101,98])
                self.assertLess(attempts[1]["video_bps"],attempts[0]["video_bps"])
                movie.write_bytes(bytes(101))
                with self.assertRaisesRegex(RuntimeError,"exceeds"):
                    tour_film.inspect(movie,60)
                self.assertEqual(encode.call_count,4)
            self.assertFalse(list(work.glob(".x264-*")))

    def test_oversize_keeps_previous_master(self):
        with tempfile.TemporaryDirectory(dir=ROOT/"review") as name:
            work=Path(name)
            movie=work/"delivered.mp4"
            movie.write_bytes(b"existing")
            def run(cmd,check,cwd=None):
                if "-pass" in cmd and cmd[cmd.index("-pass")+1]=="2":
                    Path(cmd[-1]).write_bytes(bytes(101))
            with patch.object(tour_film,"MAX_BYTES",100), \
                 patch.object(tour_film,"video_budget",return_value=52_500_000), \
                 patch.object(subprocess,"run",side_effect=run):
                with self.assertRaisesRegex(RuntimeError,"too large"):
                    tour_film._encode_sequence(work,work,movie,60)
            self.assertEqual(movie.read_bytes(),b"existing")
            self.assertFalse((work/"verified.json").exists())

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
            attempts=tour_film.mux(work,wav,video,60,1)
            self.assertEqual(attempts[-1]["mp4_bytes"],video.stat().st_size)
            self.assertFalse(list(work.glob(".x264-*")))
            tour_film.inspect(video,60,1)
            report=tour_film.compare_frames(work,video,60,[0,24])
            self.assertEqual([s["count"] for s in report["shots"]],[24,36])
            self.assertTrue(24<=report["shots"][1]["min_frame"]<60)
            self.assertGreater(report["mean_ssim"],.90)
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
