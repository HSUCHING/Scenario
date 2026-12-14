"""Native 60 Hz recording. Proof images and previews cannot seed the movie."""
from bisect import bisect_right
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FPS = 60
SIZE = (2560, 1440)
COUNT = 120 * FPS
CUTS = [int(t)*FPS for t in re.findall(r"^\s*\[(\d+),", (ROOT/"game/Tour.gd").read_text(), re.M)]
DEFAULT_PROOFS = (150, 450, 690, 1050, 1950, 2250, 2550, 2910, 5550, 6450)
MOVIE = ROOT/"build/HuangpuGT_Wukang_1440p60.mp4"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def fingerprint():
    """Any change to scene, assets or recorder starts a separate frame set."""
    h = hashlib.sha256()
    files = [ROOT/"cloud/master.gd", Path(__file__).resolve()]
    files.extend(sorted(f for f in (ROOT/"game").glob("*") if f.is_file() and not f.name.startswith(".")))
    for file in files:
        h.update((file.relative_to(ROOT).as_posix()+"\0"+digest(file)).encode())
    return h.hexdigest()


def validate_row(f, row):
    need(len(row)==6 and all(math.isfinite(float(v)) for v in row), f"bad row {f}")
    number, t, speed, cabin, rain, shot = map(float, row)
    need(number==f and abs(t-f/FPS)<1e-7 and 0<=speed<60 and cabin in (0,1)
         and 0<=rain<=1 and shot==bisect_right(CUTS, f)-1, f"invalid sample {f}")


def validate_frame(path, png=False):
    with Image.open(path) as image:
        need(image.size==SIZE and image.format==("PNG" if png else "JPEG"), f"wrong profile {path}")
        image.load()  # Fail closed on a truncated image, even with a valid header.
        luma = image.resize((64,36)).convert("L")
        low, high = luma.getextrema()
        need(high-low>10 and high>=30, f"blank or unlit frame {path}")
    return digest(path)


def check_set(folder, frames, stamp):
    seen = set()
    rows = []
    for f in frames:
        path = folder/f"gt{f:05}.jpg"
        note = path.with_suffix(".json")
        need(note.exists() and path.exists(), f"missing recorded frame {f} under {folder}")
        entry = json.loads(note.read_text())
        need(entry["source"]==stamp and entry["fps"]==FPS, f"stale record {f}")
        validate_row(f, entry["trace"])
        key = validate_frame(path)
        need(entry["sha256"]==key and key not in seen, f"changed or duplicate frame {f}")
        seen.add(key)
        rows.append(entry["trace"][1:5])
    return rows


def run_engine(cmd, log, grace=90):
    """Bound only teardown after the recorder has closed its trace."""
    with log.open("w") as out, subprocess.Popen(cmd, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT) as process:
        while True:
            try:
                return process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                if "MASTER OK " not in log.read_text():
                    continue
                try:
                    return process.wait(timeout=grace)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    raise ValueError(f"renderer hung on exit, batch rejected. See {log}") from None


def capture(work, stamp, frames, stills):
    preferred = ROOT/".cache/godot"
    binary = os.getenv("GODOT_BIN") or (str(preferred) if preferred.is_file() else shutil.which("godot"))
    need(binary and subprocess.check_output([binary, "--version"], text=True).startswith("4.7.2.stable."),
         "Run bash cloud/setup.sh first")
    kind = "stills" if stills else "range"
    serial = ",".join(map(str, frames)) if stills else f"{frames[0]},{frames[-1]+1}"
    dest = work/("proofs" if stills else "frames")
    dest.mkdir(parents=True, exist_ok=True)
    log = work/f"{kind}-{frames[0]:05}.log"
    print(f"Forward+ {SIZE} at {FPS} Hz, {kind} {serial} -> {log}", flush=True)
    with tempfile.TemporaryDirectory(dir=work) as temp:
        stage = Path(temp)
        cmd = [binary, "--path", "game", "--rendering-method", "forward_plus",
               "--audio-driver", "Dummy", "--disable-vsync", "--max-fps", "0",
               "--resolution", "2560x1440", "--script", "../cloud/master.gd",
               "--", "check", temp, kind, serial]
        status = run_engine(cmd,log)
        report = log.read_text()
        need(status==0 and "ERROR:" not in report and
             f"MASTER OK forward_plus 2560x1440 60 MSAA4 FXAA {len(frames)}" in report.splitlines(),
             f"capture failed, see {log}")
        need(stamp==fingerprint(), "scene changed during capture")
        with (stage/"trace.csv").open(newline="") as handle:
            rows = list(csv.reader(handle))
        need(len(rows)==len(frames), "incomplete capture")
        seen = set()
        for f, row in zip(frames, rows):
            validate_row(f, row)
            path = stage/(f"gt{f:05}"+(".png" if stills else ".jpg"))
            key = validate_frame(path, stills)
            need(key not in seen, f"duplicate image {f}")
            seen.add(key)
            path.with_suffix(".json").write_text(json.dumps(
                dict(source=stamp, fps=FPS, trace=row, sha256=key))+"\n")
        for path in stage.glob("gt*"):
            path.replace(dest/path.name)
    print("Accepted", len(frames), "unique native frames in", dest, flush=True)


def run(options, encode, gallery):
    need(len(CUTS)==25 and CUTS[0]==0 and CUTS==sorted(set(CUTS)), "tour edit changed")
    a,b = options.range or (0,COUNT)
    need(0<=a<b<=COUNT, "expected frame interval within [0,7200)")
    stamp = fingerprint()
    work = ROOT/"review/master60"/stamp[:16]
    folder = work/"frames"
    if options.task=="stills":
        frames = options.frames or DEFAULT_PROOFS
        need(len(set(frames))==len(frames) and all(0<=i<COUNT for i in frames), "invalid stills")
        capture(work, stamp, frames, True)
    if options.task in ("record","all"):
        bounds = [a]+[x for x in CUTS if a<x<b]+[b]
        for start,stop in zip(bounds,bounds[1:]):
            samples = range(start,stop)
            if not options.retake:
                try:
                    check_set(folder,samples,stamp)
                except (ValueError, OSError, KeyError, TypeError):
                    pass
                else:
                    print("Already validated",start,stop,flush=True)
                    continue
            capture(work,stamp,samples,False)
    if options.task in ("verify","encode","all"):
        rows = check_set(folder,range(a,b),stamp)
        print(f"Verified {len(rows)} unique frames [{a},{b}) at 60 Hz",flush=True)
        if options.task in ("encode","all"):
            need(len(rows)==COUNT, "full master required")
            with (work/"trip.csv").open("w",newline="") as handle:
                csv.writer(handle).writerows(rows)
            encode(work,folder,MOVIE,FPS)
    if options.task=="gallery":
        gallery(work,MOVIE,FPS)
