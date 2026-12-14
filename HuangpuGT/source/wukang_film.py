"""Native 1440p60 segmented capture. Run with bash cloud/record.sh wukang.
Every segment is rendered from this exact game revision and encoded once.
The final MP4 remuxes those same packets with a continuous stereo recording.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

import master
from master import COUNT, CUTS, FPS, ROOT, MOVIE, need
import soundtrack
import tour_film

SECTIONS = list(zip(CUTS, [*CUTS[1:], COUNT]))
FFMPEG = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y']
POST = ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_trc', 'bt709',
        '-color_primaries', 'bt709', '-video_track_timescale', '60000']
ORDER = [0, 6, 7, 16, 17, 8, 24]  # Review new takes early.
ORDER += [i for i in range(len(SECTIONS)) if i not in ORDER]


def grade(a, b):
    graph = []
    for op in tour_film.video_filters(FPS).split(','):
        if op.startswith('fade=t=in') and a:
            continue
        if op.startswith('fade=t=out'):
            if b != COUNT:
                continue
            op = op.replace('118.75', str((b-a)/FPS-1.25))
        graph.append(op)
    return ','.join(graph)


def encode(folder, clip, a, b):
    vf = grade(a,b)
    source = FFMPEG + ['-framerate', str(FPS), '-start_number', str(a),
                      '-i', str(folder/'gt%05d.jpg')]
    rate = 51_900_000
    for _ in range(3):
        args = source + ['-vf', vf, '-frames:v', str(b-a), '-fps_mode', 'passthrough',
                         '-c:v', 'libx264', '-preset', 'medium', '-threads', '4',
                         '-b:v', str(rate), '-passlogfile', str(folder/'pass'), '-an']
        subprocess.run(args + ['-pass','1','-f','null',os.devnull],check=True)
        subprocess.run(args + ['-pass','2',*POST,str(clip)],check=True)
        if clip.stat().st_size*FPS <= (b-a)*6_570_000:
            break
        rate = int(rate*.974)
    else:
        raise ValueError('shot exceeds budget')
    stats = subprocess.check_output(source + ['-i',str(clip),'-filter_complex',
            f'[0:v]{vf}[ref];[1:v][ref]ssim=stats_file=-:shortest=1:repeatlast=0[out]',
            '-map','[out]','-f','null',os.devnull],text=True)
    scores = [float(line.split('All:')[1].split()[0]) for line in stats.splitlines()]
    need(len(scores)==b-a and all(0<=s<=1 for s in scores),'SSIM timeline')
    return {'mean_ssim': round(sum(scores)/len(scores),7), 'min_ssim': min(scores),
            'min_frame': a+scores.index(min(scores)), 'bytes': clip.stat().st_size,
            'sha256': master.digest(clip), 'bitrate_target': rate}


def paths(work,i):
    base = work/f'shot-{i:02}'
    return base.with_suffix('.mp4'), base.with_suffix('.json')


def capture(work, stamp, trace, i):
    a,b = SECTIONS[i]
    path, record = paths(work,i)
    print(time.strftime('%H:%M:%S'), 'Rendering', i, a, b, 'disk', shutil.disk_usage(work).free)
    # This temporary directory holds only images created by this invocation.
    with tempfile.TemporaryDirectory(dir=work, prefix=f'take-{i:02}-') as name:
        tmp = Path(name)
        try:
            master.capture(tmp, stamp, range(a,b), False)
        finally:
            for log in tmp.glob('range-*.log'):
                log.replace(work/log.name)
        frames = tmp/'frames'
        rows = master.check_set(frames,range(a,b),stamp)
        need(rows==trace[a:b], f'motion differs from F8 shot {i}')
        hashes = [json.loads((frames/f'gt{f:05}.json').read_text())['sha256'] for f in range(a,b)]
        summary = encode(frames, tmp/path.name, a, b)
        meta = dict(source=stamp, first=a, count=b-a, trace=rows, originals=hashes, **summary)
        (tmp/record.name).write_text(json.dumps(meta)+'\n')
        (tmp/path.name).replace(path)
        (tmp/record.name).replace(record)
        print(time.strftime('%H:%M:%S'), 'Accepted shot',i,summary)


# Camera-only correction. The first cut of this same Wukang edition can
# supply exactly the 23 unaffected shots. Both scene hashes are pinned.
FIRST_PASS = 'ab150ca70115c9f2434d21dec1e2d7ce6f0f4629dbcc63c937600cfd2a12420a'
REFLECTION_FIX = '41d8ac163080574ab0bc17f45ef4167ce1d28789e1927149fa8b8e57572abaaf'


def verify(work, stamp, trace, i, seen):
    path, record = paths(work,i)
    a,b = SECTIONS[i]
    meta = json.loads(record.read_text())
    allowed = {stamp}
    if stamp==REFLECTION_FIX and i not in (4,12):
        allowed.add(FIRST_PASS)
    need(meta['source'] in allowed and meta['first']==a and meta['count']==b-a and
         meta['sha256']==master.digest(path),f'stale or damaged segment {i}')
    need(meta.pop('trace')==trace[a:b],f'wrong trace {i}')
    hashes = meta.pop('originals')
    need(len(hashes)==len(set(hashes))==b-a and not seen.intersection(hashes),f'duplicate {i}')
    seen.update(hashes)
    return meta


def assemble(work, stamp, trace):
    seen = set()
    shots = [verify(work,stamp,trace,i,seen) for i in range(len(SECTIONS))]
    need(len(seen)==COUNT and stamp==master.fingerprint(),'sequence incomplete')
    wav = work/'drive.wav'
    soundtrack.render(ROOT/'review/tour60.csv',wav)
    MOVIE.parent.mkdir(exist_ok=True)
    partial = work/'mux.mp4'
    # Each two-pass encode may choose a different PPS initial QP. Move the
    # difference into the slice headers before joining, without requantizing.
    # Require one common avcC, including for players that seek across cuts.
    with tempfile.TemporaryDirectory(dir=work, prefix='avc-') as folder:
        normal = Path(folder)
        configs = set()
        for i in range(len(SECTIONS)):
            src = paths(work,i)[0]
            dest = normal/src.name
            subprocess.run(FFMPEG + ['-i',str(src),'-map','0:v:0','-c:v','copy',
                '-bsf:v','h264_redundant_pps','-video_track_timescale','60000',str(dest)],check=True)
            config = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
                '-show_entries','stream=extradata_hash','-show_data_hash','sha256',
                '-of','default=nw=1:nk=1',str(dest)]).strip()
            need(config.startswith(b'SHA256:'),'missing H.264 configuration')
            configs.add(config)
        need(len(configs)==1,'incompatible H.264 parameter sets')
        playlist = normal/'shots.txt'
        playlist.write_text(''.join(f"file '{paths(work,i)[0].name}'\n" for i in range(len(SECTIONS))))
        subprocess.run(FFMPEG + ['-f','concat','-auto_convert','0','-safe','1','-i',str(playlist),'-i',str(wav),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000',
            '-ac','2','-movflags','+faststart','-metadata','title=浦江昼行 · 武康晨光 · 外滩星夜',
            '-metadata','comment=Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright',
            str(partial)],check=True)
        def packets(p):
            return subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
                '-show_packets','-show_entries','packet=data_hash','-show_data_hash','sha256',
                '-of','csv=p=0',str(p)]).splitlines()
        joined = packets(partial)
        need(len(joined)==COUNT and all(v.startswith(b'SHA256:') for v in joined),'packet count')
        for i,(a,b) in enumerate(SECTIONS):
            need(joined[a:b]==packets(normal/paths(work,i)[0].name),f'packet mismatch in {i}')
    print('Matched all normalized H.264 packets. Checking decoded images.')
    info = tour_film.inspect(partial,FPS)
    def pixels(p):
        data = subprocess.check_output(FFMPEG + ['-err_detect','explode','-i',str(p),
            '-map','0:v:0','-fps_mode','passthrough','-threads','1','-f','framemd5','-'])
        return [line.split(b',')[-1].strip() for line in data.splitlines() if not line.startswith(b'#')]
    decoded = pixels(partial)
    need(len(decoded)==COUNT,'final decoded frame count')
    for i,(a,b) in enumerate(SECTIONS):
        need(decoded[a:b]==pixels(paths(work,i)[0]),f'decoded pixel mismatch in {i}')
        print('Identical decoded frames',a,b)
    info.update(source=stamp, shots=shots, original_frames=len(seen), matched_packets=len(joined),
                identical_decoded_frames=len(decoded), avc_config=config.decode(),
                mean_ssim=round(sum(s['mean_ssim']*s['count'] for s in shots)/COUNT,6),
                trace_sha256=master.digest(ROOT/'review/tour60.csv'))
    partial.replace(MOVIE)
    (work/'verified.json').write_text(json.dumps(info,indent=2)+'\n')
    print('Verified',MOVIE,info['bytes'],info['sha256'],info['mean_ssim'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',type=int,nargs='+',choices=range(len(SECTIONS)))
    opts=parser.parse_args()
    stamp = master.fingerprint()
    work = ROOT/'review/wukang'/stamp[:16]
    work.mkdir(parents=True,exist_ok=True)
    print('Edition',stamp)
    with (ROOT/'review/tour60.csv').open() as f:
        trace = list(csv.reader(f))
    need(len(trace)==COUNT and all(float(row[1])>0 for row in trace),'run bash cloud/check.sh')
    need(sorted(ORDER)==list(range(25)) and CUTS[0]==0,'review order')
    seen = set()
    for i in opts.only or ORDER:
        if not paths(work,i)[1].exists():
            for attempt in range(2):
                try:
                    capture(work,stamp,trace,i)
                    break
                except (ValueError,subprocess.CalledProcessError) as exc:
                    print('Take failed',exc)
                    if attempt or master.fingerprint()!=stamp:
                        raise
        verify(work,stamp,trace,i,seen)
        print('Progress',len(seen),COUNT)
    if not opts.only:
        assemble(work,stamp,trace)


if __name__=='__main__':
    main()
