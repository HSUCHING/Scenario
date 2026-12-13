"""Decode both tour recordings. Confirm timing, frame variation and an audible soundtrack."""
from pathlib import Path
import sys, subprocess, json, hashlib
import numpy as np

root=Path(__file__).resolve().parents[1]
rev=int(sys.argv[1])
assert rev in (13,14,15)
report={}
for suffix in ('.mp4','-mobile.mp4','-sample.gif'):
    path=root/f'yunque-r{rev}{suffix}'
    gif=path.suffix=='.gif'
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    stream=data['streams'][0]
    size=(stream['width'],stream['height'])
    n=72 if gif else 720
    assert size=={'.mp4':(896,504),'-mobile.mp4':(640,360),'-sample.gif':(384,216)}[suffix]
    assert int(stream['nb_frames'])==n
    assert abs(float(stream['duration'])-(6. if gif else 30.))<.05
    b=path.read_bytes()
    row=dict(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),dimensions=size,frames=n,seconds=float(stream['duration']))
    report[path.name]=row
    if not gif:
        assert stream['codec_name']=='h264' and stream['avg_frame_rate']=='24/1'
        assert stream['pix_fmt']=='yuv420p' and data['streams'][1]['codec_name']=='aac'
        assert b.index(b'moov')<b.index(b'mdat')
        audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),
            '-map','0:a:0','-ac','1','-ar','48000','-f','f32le','pipe:1']),dtype='<f4')
        assert abs(len(audio)-48000*30)<2048 and audio.std()>.001
        row['mono_audio_rms']=float(np.sqrt(np.mean(audio**2)))
    frames=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2',
        '-i',str(path),'-an','-vf','scale=160:90:flags=area,format=gray','-fps_mode','passthrough',
        '-f','rawvideo','pipe:1']),dtype='u1').reshape(-1,90,160)
    assert len(frames)==n
    assert frames.std((1,2)).min()>4 and frames.mean((1,2)).min()>10
    row['distinct_luma_frames_160x90']=len(set(hashlib.sha256(m).digest()for m in frames))
    assert row['distinct_luma_frames_160x90']==n
    cuts=[0,24,48,72] if gif else [0,120,264,360,528,720]
    row['within_shot_mean_luma_change']=[round(float(np.abs(np.diff(frames[i:j].astype('f'),axis=0)).mean()),4)
                                      for i,j in zip(cuts,cuts[1:])]
    print(path.name,row['distinct_luma_frames_160x90'],size,row['bytes'])
(root/'log'/f'playback-R{rev}.json').write_text(json.dumps(report,indent=2)+'\n')
