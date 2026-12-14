"""Alternate 60 Hz take for shot 2, independent of the original scene cache."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import master
from master import ROOT, FPS, need

CAMERA = ROOT / "cloud/rolling.gd"
SPAN = range(5 * FPS, 9 * FPS)


def signature():
    need(master.CUTS[1:3] == [SPAN.start, SPAN.stop], "shot 2 moved, review the insert")
    return hashlib.sha256((master.fingerprint() + master.digest(CAMERA)).encode()).hexdigest()


def take_path(work, stamp):
    return work / "rolling" / stamp[:16]


def capture(work, retake=False):
    stamp = signature()
    dest = take_path(work, stamp)
    if dest.is_dir() and not retake:
        master.check_set(dest, SPAN, stamp)
        print("Verified existing front wheel take", dest, flush=True)
        return
    binary = os.getenv("GODOT_BIN") or shutil.which("godot") or str(ROOT/".cache/godot")
    need(subprocess.check_output([binary, "--version"], text=True).startswith("4.7.2.stable."),
         "Expected Godot 4.7.2")
    dest.parent.mkdir(parents=True, exist_ok=True)
    log = dest.with_suffix(".log")
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp)
        cmd = [binary, "--path", "game", "--rendering-method", "forward_plus",
               "--audio-driver", "Dummy", "--disable-vsync", "--max-fps", "0",
               "--resolution", "2560x1440", "--script", "../cloud/rolling.gd",
               "--", "check", temp, "range", f"{SPAN.start},{SPAN.stop}"]
        print("Capturing front wheel take", log, flush=True)
        status = master.run_engine(cmd, log)
        report = log.read_text()
        need(status == 0 and "ERROR:" not in report and
             f"MASTER OK forward_plus 2560x1440 60 MSAA4 FXAA {len(SPAN)}" in report.splitlines(),
             f"failed rolling insert, see {log}")
        need(stamp == signature(), "camera or scene changed during capture")
        with (stage / "trace.csv").open(newline="") as handle:
            rows = list(csv.reader(handle))
        need(len(rows) == len(SPAN), "incomplete rolling take")
        for f, trace in zip(SPAN, rows):
            frame = stage / f"gt{f:05}.jpg"
            frame.with_suffix(".json").write_text(json.dumps(dict(
                trace=trace, source=stamp, fps=FPS, sha256=master.digest(frame)))+"\n")
        master.check_set(stage, SPAN, stamp)
        dest.mkdir(exist_ok=True)
        for path in stage.iterdir():
            path.replace(dest/path.name)
    print("Accepted", len(SPAN), "new 1440p60 frames", dest, flush=True)


def verify(work, original):
    """Check every incoming frame against the original motion and camera interval."""
    stamp = signature()
    take = take_path(work, stamp)
    need(take.is_dir(), "Missing wheel take. Run bash cloud/record.sh rolling before encode")
    master.check_set(take, SPAN, stamp)
    old_keys = set()
    new_keys = []
    for f in SPAN:
        name = f"gt{f:05}.json"
        old = json.loads((original/name).read_text())
        new = json.loads((take/name).read_text())
        need(old["trace"] == new["trace"], f"motion changed in shot 2 at {f}")
        old_keys.add(old["sha256"])
        new_keys.append(new["sha256"])
    need(old_keys.isdisjoint(new_keys), "portrait frame found in rolling take")
    return take, dict(camera="cloud/rolling.gd", source=stamp, first=SPAN.start,
                      end_exclusive=SPAN.stop, fps=FPS, count=len(new_keys),
                      sha256_list=hashlib.sha256("".join(new_keys).encode()).hexdigest())


def assemble(work, original, dest, start=0, stop=master.COUNT):
    """Hard link an edit without modifying any camera originals or recoding JPEGs."""
    need(0 <= start <= SPAN.start and SPAN.stop <= stop <= master.COUNT,
         "the edit must include all of shot 2")
    take, edit = verify(work, original)
    for f in range(start, stop):
        frame = (take if f in SPAN else original) / f"gt{f:05}.jpg"
        os.link(frame, dest / f"gt{f-start:05}.jpg")
    return edit
