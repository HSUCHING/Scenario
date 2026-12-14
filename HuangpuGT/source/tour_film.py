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
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "review/preview"
FRAMES = WORK / "production"
MOVIE = ROOT / "build" / "HuangpuGT_Preview720p24.mp4"
FPS = 24
COUNT = FPS * 120
CUTS = (0, 120, 216, 960, 2256, COUNT)

# Decimal MB. The ceiling applies to the complete MP4, including audio
# and the fast-start index. Reserve 1% for muxing and rate-control drift.
MAX_BYTES = 800_000_000
AUDIO_BPS = 256_000
MASTER_SECONDS = 120


def video_budget(limit):
    available = (limit * 99 // 100) * 8 // MASTER_SECONDS - AUDIO_BPS
    return available // 100_000 * 100_000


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


def encode(work, originals, movie, fps):
    """Use the wheel cut for both x264 passes and the decoded comparison."""
    if fps == FPS:
        return _encode_sequence(work, originals, movie, fps)
    import rolling
    need(fps == rolling.FPS, "wrong master cadence")
    with tempfile.TemporaryDirectory(dir=work, prefix="cut-") as name:
        frames = Path(name)
        edit = rolling.assemble(work, originals, frames)
        print("Verified complete wheel insert", edit, flush=True)
        _encode_sequence(work, frames, movie, fps, edit)


def _encode_sequence(work, frames, movie, fps, edit=None):
    subprocess.run([sys.executable, "source/soundtrack.py", "--csv", work/"trip.csv",
                    "--out", work/"drive120.wav"], cwd=ROOT, check=True)
    movie.parent.mkdir(exist_ok=True)
    partial = movie.with_suffix(".partial.mp4")
    attempts = mux(frames, work/"drive120.wav", partial, fps)
    info = inspect(partial, fps)
    if fps == 60:
        import master
        info["quality"] = compare_frames(frames, partial, master.COUNT, master.CUTS)
        info["shot_2"] = edit
        info["delivery"] = {"limit_bytes": MAX_BYTES, "audio_bps": AUDIO_BPS,
                            "encoder": "libx264 slow two-pass", "attempts": attempts}
    partial.replace(movie)
    (work / "verified.json").write_text(json.dumps(info, indent=2)+"\n")
    print(json.dumps(info, indent=2))


def video_filters(fps):
    size = 26 if fps == 60 else 14
    # Credit the map on-screen in the elevated sequence, as well as in metadata.
    return ",".join([
        "scale=in_range=full:out_range=tv:out_color_matrix=bt709",
        "format=yuv420p",
        "drawtext=text='© OpenStreetMap contributors   ·   www.openstreetmap.org/copyright':"
        f"font='DejaVu Sans':fontsize={size}:fontcolor=white@0.88:shadowx=1:shadowy=1:"
        f"x={size*2}:y=h-{size*2}:enable='between(t,40,93.999)'",
        "fade=t=in:st=0:d=0.5",
        "fade=t=out:st=118.75:d=1.25",
        "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
    ])


def mux(frames, wav, partial, fps, seconds=MASTER_SECONDS):
    """Always read original images. No lossy intermediate or size-based cut."""
    source = ["ffmpeg", "-nostdin", "-v", "warning", "-xerror", "-y",
              "-framerate", str(fps), "-i", str(frames/"gt%05d.jpg")]
    shared = ["-t", str(seconds), "-map", "0:v:0", "-fps_mode", "passthrough",
              "-vf", video_filters(fps), "-c:v", "libx264", "-pix_fmt", "yuv420p",
              "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709"]
    audio = ["-i", str(wav)]
    output = [
        "-map", "1:a:0",
        "-metadata", "title=浦江昼行 · Huangpu GT | After Hours",
        "-metadata", "comment=Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
        "-c:a", "aac", "-b:a", str(AUDIO_BPS if fps == 60 else 224_000),
        "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(partial)
    ]
    if fps != 60:
        subprocess.run(source + audio + shared + ["-crf", "16", "-preset", "fast"] + output,
                       check=True)
        return []
    rate = video_budget(MAX_BYTES)
    attempts = []
    for attempt in range(3):
        need(rate > 0, "insufficient video budget")
        print(f"Master two-pass attempt {attempt+1}, video {rate} bps", flush=True)
        with tempfile.TemporaryDirectory(dir=partial.parent, prefix=".x264-") as scratch:
            video = shared + ["-preset", "slow", "-threads:v", "4", "-b:v", str(rate),
                              "-passlogfile", str(Path(scratch)/"pass")]
            subprocess.run(source + video + ["-pass", "1", "-an", "-f", "null", os.devnull],
                           check=True)
            subprocess.run(source + audio + video + ["-pass", "2"] + output, check=True)
        size = partial.stat().st_size
        attempts.append({"video_bps": rate, "mp4_bytes": size})
        if size <= MAX_BYTES:
            return attempts
        # A rerun gets its own statistics. Keep the same 7,200 frames and PCM mix.
        rate = rate * MAX_BYTES * 99 // (100 * size)
    raise RuntimeError(f"Master too large after three attempts: {attempts}")


def compare_frames(frames, movie, count, cuts):
    """Measure final decoding against the same fades, credits and colour conversion."""
    graph = (f"[0:v]{video_filters(60)}[reference];"
             "[1:v][reference]ssim=stats_file=-:shortest=1:repeatlast=0[score]")
    stats = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-framerate", "60",
        "-i", str(frames/"gt%05d.jpg"), "-i", str(movie), "-filter_complex", graph,
        "-map", "[score]", "-map", "1:a:0", "-f", "null", os.devnull
    ], text=True)
    scores = []
    for line in stats.splitlines():
        values = dict(pair.split(":", 1) for pair in line.split() if ":" in pair)
        score = float(values["All"])
        need(int(values["n"]) == len(scores)+1 and math.isfinite(score), "invalid SSIM sample")
        scores.append(score)
    need(len(scores) == count, f"decoded {len(scores)} of {count} image pairs")
    need(cuts and cuts[0] == 0 and cuts[-1] < count, "invalid shot boundaries")
    def summary(start, stop):
        segment = scores[start:stop]
        worst = min(segment)
        return {"first": start, "count": len(segment),
                "mean_ssim": round(sum(segment)/len(segment), 6),
                "min_ssim": worst, "min_frame": start + segment.index(worst)}
    shots = [summary(a, b) for a, b in zip(cuts, [*cuts[1:], count])]
    return {**summary(0, count), "shots": shots}


def inspect(path, fps, seconds=MASTER_SECONDS):
    import master
    if fps == 60:
        need(path.stat().st_size <= MAX_BYTES, f"MP4 exceeds {MAX_BYTES} bytes")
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
    second = "FrontWheel" if fps == 60 else "Driver"
    views = {second: 180, "Dawn": 36, "Bund": 365, "Wheel": 502, "Elevated": 1028,
             "Rain": 1181, "BlueHour": 1799, "Pudong": 2410, "Nocturne": 2568}
    for name,frame in views.items():
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(frame / 24.0),
            "-i", str(movie), "-frames:v", "1", "-q:v", "1", str(folder / (name + ".jpg"))
        ], check=True)
    subprocess.run(["magick", "montage", *[str(folder/(name+".jpg")) for name in
                    ("Dawn",second,"Bund","Elevated","BlueHour","Pudong")],
                    "-tile", "2x", "-geometry", "812x457+2+2", "-background", "#10151b",
                    "-quality", "94", str(folder / "Preview.jpg")], check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=["record", "stills", "rolling", "encode", "verify", "gallery", "all"])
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
    if options.preview and (options.task in ("stills","rolling") or options.retake or
                            options.range and options.task=="verify"):
        cli.error("stills, rolling, retakes and partial verification require the master profile")
    if not options.preview:
        import master
        import rolling
        try:
            work = ROOT/"review/master60"/master.fingerprint()[:16]
            if options.task in ("rolling", "all") or (options.task == "record" and not options.range):
                rolling.capture(work, options.retake)
            if options.task != "rolling":
                master.run(options, encode, gallery)
            if options.task == "verify" and not options.range:
                print("Verified wheel insert", rolling.verify(work, work/"frames")[1])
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
