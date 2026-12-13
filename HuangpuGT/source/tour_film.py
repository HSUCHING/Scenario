"""Record the 1440p60 Forward+ tour. --preview explicitly selects 720p24 OpenGL."""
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
WORK = ROOT / "review/preview"
FRAMES = WORK / "production"
MOVIE = ROOT / "build" / "HuangpuGT_Preview720p24.mp4"
FPS = 24
COUNT = FPS * 120
CUTS = (0, 120, 216, 960, 2256, COUNT)


def need(value, message):
    if not value:
        raise RuntimeError(message)


def record_preview(start, stop):
    preferred = ROOT / ".cache/godot"
    binary = os.getenv("GODOT_BIN") or (str(preferred) if preferred.is_file() else shutil.which("godot"))
    need(binary and 0 <= start < stop <= COUNT, "Godot or recording interval missing")
    args = [binary, "--path", "game", "--audio-driver", "Dummy", "--disable-vsync",
            "--max-fps", "0", "--resolution", "1280x720"]
    args.extend(["--rendering-method", "gl_compatibility", "--rendering-driver", "opengl3",
                 "--", "software", "preview"])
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


def verify_preview():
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


def encode(work, frames, movie, fps):
    subprocess.run([sys.executable, "source/soundtrack.py", "--csv", work/"trip.csv",
                    "--out", work/"drive120.wav"], cwd=ROOT, check=True)
    movie.parent.mkdir(exist_ok=True)
    partial = movie.with_suffix(".partial.mp4")
    mux(frames, work/"drive120.wav", partial, fps)
    info = inspect(partial, fps)
    partial.replace(movie)
    (work / "verified.json").write_text(json.dumps(info, indent=2)+"\n")
    print(json.dumps(info, indent=2))


def mux(frames, wav, partial, fps, seconds=120):
    master = fps==60
    size = 26 if master else 14
    # Credit the map on-screen in the elevated sequence, as well as in metadata.
    filters = [
        "scale=in_range=full:out_range=tv:out_color_matrix=bt709",
        "format=yuv420p",
        "drawtext=text='© OpenStreetMap contributors   ·   www.openstreetmap.org/copyright':"
        f"font='DejaVu Sans':fontsize={size}:fontcolor=white@0.88:shadowx=1:shadowy=1:"
        f"x={size*2}:y=h-{size*2}:enable='between(t,40,93.999)'",
        "fade=t=in:st=0:d=0.5",
        "fade=t=out:st=118.75:d=1.25",
        "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
    ]
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "warning", "-xerror", "-y", "-framerate", str(fps),
        "-i", str(frames/"gt%05d.jpg"), "-i", str(wav), "-t", str(seconds), "-fps_mode", "passthrough",
        "-vf", ",".join(filters), "-c:v", "libx264", "-crf", "14" if master else "16",
        "-preset", "medium" if master else "fast",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-metadata", "title=浦江昼行 · Huangpu GT | After Hours",
        "-metadata", "comment=Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
        "-c:a", "aac", "-b:a", "256k" if master else "224k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(partial)
    ], check=True)


def inspect(path, fps, seconds=120):
    import master
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_entries",
        "stream=codec_name,codec_type,width,height,avg_frame_rate,nb_read_frames,duration,sample_rate,channels,pix_fmt,color_space,color_primaries,color_transfer",
        "-of", "json", str(path)]))
    video, audio = data["streams"]
    need(video["codec_name"] == "h264" and video["avg_frame_rate"] == f"{fps}/1" and
         int(video["nb_read_frames"]) == seconds*fps and
         (video["width"],video["height"]) == (master.SIZE if fps==60 else (1280,720)), "video")
    need(video["pix_fmt"]=="yuv420p" and all(video.get(k)=="bt709" for k in
         ("color_space","color_primaries","color_transfer")), "color profile")
    need(audio["codec_name"] == "aac" and audio["channels"] == 2 and audio["sample_rate"] == "48000", "audio")
    need(all(abs(float(s["duration"])-seconds)<.001 for s in (video,audio)), "timeline")
    data["bytes"] = path.stat().st_size
    data["sha256"] = master.digest(path)
    return data


def gallery(work, movie, fps):
    """Extract review frames from the decoded MP4, preserving map attribution."""
    inspect(movie, fps)
    folder = work / "gallery"
    folder.mkdir(parents=True, exist_ok=True)
    # Seconds measured against the original edit.
    views = {"Driver": 180, "Dawn": 36, "Bund": 365, "Wheel": 502, "Elevated": 1028,
             "Rain": 1181, "BlueHour": 1799, "Pudong": 2410, "Nocturne": 2568}
    for name,frame in views.items():
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(frame / 24.0),
            "-i", str(movie), "-frames:v", "1", "-q:v", "1", str(folder / (name + ".jpg"))
        ], check=True)
    subprocess.run(["magick", "montage", *[str(folder/(name+".jpg")) for name in
                    ("Driver","Dawn","Bund","Elevated","BlueHour","Pudong")],
                    "-tile", "2x", "-geometry", "812x457+2+2", "-background", "#10151b",
                    "-quality", "94", str(folder / "Preview.jpg")], check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=["record", "stills", "encode", "verify", "gallery", "all"])
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--preview", action="store_true", help="isolated 720p24 OpenGL preview")
    modes.add_argument("--forward", action="store_true", help="Forward+ master (default)")
    cli.add_argument("--range", type=int, nargs=2, metavar=("START","STOP"), help="end excluded")
    cli.add_argument("--frames", type=int, nargs="+", help="60 Hz sample numbers for stills")
    cli.add_argument("--retake", action="store_true", help="re-render already verified master frames")
    options = cli.parse_args()
    if options.range and options.task not in ("record","verify"):
        cli.error("--range applies to record and verify only")
    if options.frames and options.task!="stills":
        cli.error("--frames requires stills")
    if options.preview and (options.task=="stills" or options.retake or
                            options.range and options.task=="verify"):
        cli.error("stills, retakes and partial verification require the master profile")
    if not options.preview:
        import master
        try:
            master.run(options, encode, gallery)
        except ValueError as error:
            cli.exit(1, f"Master rejected: {error}\n")
    else:
        if options.task in ("record","all"):
            spans = [options.range] if options.range else zip(CUTS, CUTS[1:])
            for a,b in spans:
                record_preview(a,b)
        if options.task in ("encode","all","verify"):
            verify_preview()
        if options.task in ("encode","all"):
            encode(WORK,FRAMES,MOVIE,FPS)
        if options.task=="gallery":
            gallery(WORK,MOVIE,FPS)
