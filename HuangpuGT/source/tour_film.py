"""Record, validate and encode the two-minute drive. Run from HuangpuGT/."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "review"
FRAMES = WORK / "production"
MOVIE = ROOT / "build" / "HuangpuGT_AfterHours.mp4"
FPS = 24
COUNT = FPS * 120
CUTS = (0, 120, 216, 960, 2256, COUNT)


def need(value, message):
    if not value:
        raise RuntimeError(message)


def record(start, stop, forward):
    preferred = ROOT / ".cache/godot"
    binary = os.getenv("GODOT_BIN") or (str(preferred) if preferred.is_file() else shutil.which("godot"))
    need(binary and 0 <= start < stop <= COUNT, "Godot or recording interval missing")
    args = [binary, "--path", "game", "--audio-driver", "Dummy", "--disable-vsync",
            "--max-fps", "0", "--resolution", "1280x720"]
    if not forward:
        args.extend(["--rendering-method", "gl_compatibility", "--rendering-driver", "opengl3"])
    args.append("--")
    if not forward:
        args.append("software")
        if 120 <= start < stop <= 216:
            args.append("still")
    args += ["tour", str(start), str(stop), str(FPS)]
    FRAMES.mkdir(parents=True, exist_ok=True)
    log = WORK / f"tour_{start:05}.log"
    # Preserve the rest of the original sound trace when retaking a shorter clip.
    trace = FRAMES / f"sound_{start:06}.csv"
    if trace.exists():
        previous = trace.read_text().splitlines(keepends=True)
        if len(previous) > stop-start:
            suffix = FRAMES / f"sound_{stop:06}.csv"
            if not suffix.exists():
                suffix.write_text("".join(previous[stop-start:]))
    with log.open("w") as f:
        subprocess.run(args, cwd=ROOT, check=True, stdout=f, stderr=subprocess.STDOUT)
    need("ERROR:" not in log.read_text(), f"Check {log}")
    need(len(trace.read_text().splitlines()) == stop-start, "incomplete Godot export")


def verify():
    rows = []
    for file in sorted(FRAMES.glob("sound_*.csv")):
        with file.open(newline="") as handle:
            block = [list(map(float, row)) for row in csv.reader(handle)]
        # A resumed export can replace the end of a previously interrupted block.
        start = int(file.stem.split("_")[1])
        need(start <= len(rows), f"missing motion before {file}")
        need(block and not (len(block) > COUNT - start), f"invalid block {file}")
        rows[start:start + len(block)] = block
    need(len(rows) == COUNT, f"expected {COUNT} records, found {len(rows)}")
    hashes = set()
    for i, values in enumerate(rows):
        need(len(values) == 4 and all(map(math.isfinite, values)), f"motion {i}")
        t, speed, cabin, rain = values
        need(abs(t - i/FPS) < .000001 and 0 <= speed < 60 and cabin in (0,1) and 0 <= rain <= 1, f"row {i}")
        path = FRAMES / f"gt{i:05}.jpg"
        data = path.read_bytes()
        need(data.endswith(b'\xff\xd9'), f"truncated {path}")
        with Image.open(path) as image:
            need(image.size == (1280,720), f"resolution {i}")
        hashes.add(hashlib.sha256(data).digest())
    need(len(hashes) == COUNT, "duplicate frames")
    with (WORK / "trip.csv").open("w", newline="") as f:
        csv.writer(f).writerows(rows)
    print("Validated", len(hashes), "unique images and samples", flush=True)


def encode():
    verify()
    subprocess.run([sys.executable, "source/soundtrack.py"], cwd=ROOT, check=True)
    MOVIE.parent.mkdir(exist_ok=True)
    partial = MOVIE.with_suffix(".partial.mp4")
    # Credit the map on-screen in the elevated sequence, as well as in metadata.
    filters = [
        "scale=in_range=full:out_range=tv:out_color_matrix=bt709",
        "format=yuv420p",
        "drawtext=text='© OpenStreetMap contributors   ·   www.openstreetmap.org/copyright':"
        "font='DejaVu Sans':fontsize=14:fontcolor=white@0.88:shadowx=1:shadowy=1:"
        "x=24:y=h-29:enable='between(t,40,93.999)'",
        "fade=t=in:st=0:d=0.5",
        "fade=t=out:st=118.75:d=1.25",
    ]
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "warning", "-xerror", "-y", "-framerate", str(FPS),
        "-i", str(FRAMES/"gt%05d.jpg"), "-i", str(WORK/"drive120.wav"), "-t", "120",
        "-vf", ",".join(filters), "-c:v", "libx264", "-crf", "16", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-metadata", "title=浦江昼行 · Huangpu GT | After Hours",
        "-metadata", "comment=Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
        "-c:a", "aac", "-b:a", "224k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(partial)
    ], check=True)
    info = inspect(partial)
    partial.replace(MOVIE)
    print(json.dumps(info, indent=2))


def inspect(path):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_entries",
        "stream=codec_name,codec_type,width,height,avg_frame_rate,nb_read_frames,duration,sample_rate,channels,pix_fmt",
        "-of", "json", str(path)]))
    video, audio = data["streams"]
    need(video["codec_name"] == "h264" and video["avg_frame_rate"] == "24/1" and
         int(video["nb_read_frames"]) == COUNT and (video["width"],video["height"]) == (1280,720), "video")
    need(audio["codec_name"] == "aac" and audio["channels"] == 2 and audio["sample_rate"] == "48000", "audio")
    need(all(abs(float(s["duration"])-120)<.001 for s in (video,audio)), "timeline")
    data["bytes"] = path.stat().st_size
    data["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    (WORK / "after-hours.json").write_text(json.dumps(data, indent=2)+"\n")
    return data


def gallery():
    """Extract review frames from the decoded MP4, preserving map attribution."""
    folder = ROOT / "docs/images/AfterHours"
    folder.mkdir(parents=True, exist_ok=True)
    # Keep the dawn portrait and the two architecture studies as high-quality stills.
    views = {"Dawn": 36, "Bund": 365, "Wheel": 502, "Elevated": 1028,
             "Rain": 1181, "BlueHour": 1799, "Pudong": 2410, "Nocturne": 2568}
    for name,frame in views.items():
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(frame / FPS),
            "-i", str(MOVIE), "-frames:v", "1", "-q:v", "1", str(folder / (name + ".jpg"))
        ], check=True)
    subprocess.run(["magick", "montage", *[str(folder/(name+".jpg")) for name in
                    ("Driver","Dawn","Bund","Elevated","BlueHour","Pudong")],
                    "-tile", "2x", "-geometry", "812x457+2+2", "-background", "#10151b",
                    "-quality", "94", str(folder / "Preview.jpg")], check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=["record", "encode", "verify", "gallery", "all"])
    cli.add_argument("--forward", action="store_true", help="use the game's Forward+ renderer")
    cli.add_argument("--range", type=int, nargs=2, metavar=("START","STOP"))
    options = cli.parse_args()
    if options.task in ("record","all"):
        spans = [options.range] if options.range else zip(CUTS, CUTS[1:])
        for a,b in spans:
            record(a,b,options.forward)
    if options.task in ("encode","all"):
        encode()
    if options.task == "verify":
        verify()
    if options.task == "gallery":
        gallery()
