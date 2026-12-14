"""Rebuild the 120 s winter edit. With no archived takes, render all shots.

On this cloud machine, the approved originals from the first 1440p60 release
are still available. Only reuse listed takes with the pinned hashes, motion
and native 60 Hz sequence checks. Different generations remain separate.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

import master
import tour_film
from master import ROOT, COUNT, FPS, CUTS, need

BASE = "156dceaa9aa9cff5f0b7b650cc84b7dbba97339818428b345a7f0bf7dcade0a6"
WHEEL = "71ffaa0620710ee1c68e2a361eb89d8ef44c84e33a1f11243c428a7d444540f4"
# Original, ungraded images, before video overlays or encoding.
KEEP = {0, 5, 14, 19, 24, 40, 46, 51, 56, 66, 71, 77, 83, 88}
CACHE = ROOT / "review/master60"
SCHEDULE = list(zip(CUTS, CUTS[1:]+[COUNT]))


def source_for(start, current, archive):
    if archive and start // FPS in KEEP:
        if start == 5*FPS:
            return CACHE / BASE[:16] / "rolling" / WHEEL[:16], WHEEL
        return CACHE / BASE[:16] / "frames", BASE
    return CACHE / current[:16] / "frames", current


def plan(stamp, archive):
    need(CUTS[0] == 0 and len(CUTS)==25 and CUTS==sorted(set(CUTS)), "review winter cuts")
    result = []
    for a,b in SCHEDULE:
        folder, signature = source_for(a,stamp,archive)
        result.append((a,b,folder,signature))
    return result


def progress(work, shots):
    """Separate staged pictures, previously accepted files and archived takes.

    Counting files is not a substitute for decoding and hashing the final edit.
    """
    current = work / "frames"
    expected = {f for a,b,p,_ in shots if p == current for f in range(a,b)}
    def numbers(p, extension):
        return {int(file.stem[2:]) for file in p.glob("gt[0-9][0-9][0-9][0-9][0-9]."+extension)}
    recorded = expected & numbers(current,"jpg") & numbers(current,"json")
    pending = set()
    for stage in work.glob("tmp*"):
        pending.update(numbers(stage,"jpg"))
    return {"new_required":len(expected), "new_recorded":len(recorded),
            "staged_unchecked":len((pending & expected) - recorded),
            "archive_planned":COUNT-len(expected),
            "free_gib":round(shutil.disk_usage(work).free / 2**30, 2)}


def record(stamp, shots):
    started = time.monotonic()
    # Start with the river and light show for early review. Conform in timeline order.
    priority = [18, 24, 22, 7, 21, 23, 20, 19, 2, 6, 12]
    order = priority + [i for i in range(len(shots)) if i not in priority]
    for i in order:
        a,b,folder,sig=shots[i]
        if sig != stamp:
            need((folder/f"gt{a:05}.json").is_file(), "archive absent, run without --archive")
            continue
        need(stamp == master.fingerprint(),"scene changed during production")
        free=shutil.disk_usage(ROOT).free/2**30
        need(free>1.5,"not enough space to retain frames and encode")
        print(f"Shot {i+1}/{len(shots)}, [{a},{b}), {free:.2f} GiB, {(time.monotonic()-started)/60:.1f} min",flush=True)
        cmd=['bash','cloud/record.sh','record','--range',str(a),str(b)]
        attempt=subprocess.run(cmd,cwd=ROOT)
        if attempt.returncode:
            need(stamp==master.fingerprint(),"capture source changed")
            print("One retry on a fresh display",flush=True)
            subprocess.run(cmd,cwd=ROOT,check=True)
        print("Checked through",b-1,flush=True)


def splice(work, shots, dest, reference):
    seen=set()
    rows=[]
    takes=[]
    for a,b,folder,sig in shots:
        need(a==len(rows) and b>a, "gap, overlap or empty shot")
        new=master.check_set(folder,range(a,b),sig)
        hashes=hashlib.sha256()
        for f,row in enumerate(new,a):
            seq=list(map(float,row))
            need(seq[1]>0, f"stopped at {f}")
            if reference:
                # Both recorders now sample f / FPS before any advance.
                target=list(map(float,reference[f]))
                need(seq == target, f"motion mismatch {f}")
            frame=folder/f"gt{f:05}.jpg"
            digest=json.loads(frame.with_suffix('.json').read_text())['sha256']
            need(digest not in seen, f"reused picture at {f}")
            seen.add(digest)
            hashes.update(digest.encode())
            if dest:
                os.link(frame,dest/frame.name)
        rows.extend(new)
        takes.append(dict(first=a,count=b-a,source=sig,sha256_list=hashes.hexdigest()))
        print("Verified",a,b,sig[:12],flush=True)
    need(len(rows)==COUNT and len(seen)==COUNT, "incomplete edit")
    if takes[1]['source']==WHEEL:
        expected=json.loads((ROOT/'docs/verification/cinema-wheel.json').read_text())['replacement']
        need(expected["sha256_list"]==takes[1]["sha256_list"],"wheel insert mismatch")
    with (work/'trip.csv').open('w',newline='') as out:
        csv.writer(out).writerows(rows)
    (work/'edit.json').write_text(json.dumps(takes,indent=2)+'\n')
    return takes


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task",choices=["status","record","verify","encode","all"])
    parser.add_argument("--archive",action="store_true",help="reuse authenticated takes from the 1440p60 release")
    opts=parser.parse_args()
    need("Wukang" not in master.MOVIE.name, "Use source/wukang_film.py or restore the Winter revision")
    stamp=master.fingerprint()
    work=CACHE/stamp[:16]
    work.mkdir(exist_ok=True,parents=True)
    shots=plan(stamp,opts.archive)
    if opts.task=="status":
        print(json.dumps(progress(work, shots),indent=2))
        return
    print("Winter",stamp,"frames to capture",sum(b-a for a,b,p,s in shots if s==stamp),flush=True)
    trace=ROOT/"review/tour60.csv"
    if opts.task != "record":
        need(trace.is_file(), "run bash cloud/check.sh before recording")
    if opts.archive:
        for a,b,folder,sig in shots:
            if sig!=stamp:
                need(all((folder/f"gt{f:05}.json").is_file() and (folder/f"gt{f:05}.jpg").is_file()
                         for f in range(a,b)), "archive absent, run without --archive")
    if opts.task in ("all","record"):
        record(stamp,shots)
    if opts.task=="record":
        return
    need(master.fingerprint()==stamp,"capture generation changed")
    with trace.open() as src:
        reference=list(csv.reader(src))
    need(len(reference)==COUNT, "run bash cloud/check.sh before recording")
    with tempfile.TemporaryDirectory(dir=work,prefix="edit-") as tmp:
        dest=Path(tmp) if opts.task!="verify" else None
        takes=splice(work,shots,dest,reference)
        if dest:
            need(shutil.disk_usage(ROOT).free>1_100_000_000,"insufficient space for final MP4")
            print("Encoding 7200 native frames with road sound",flush=True)
            tour_film._encode_sequence(work,dest,master.MOVIE,FPS,takes[1])
            tour_film.gallery(work,master.MOVIE,FPS)
            print("Verified",master.MOVIE,flush=True)


if __name__=="__main__":
    main()
