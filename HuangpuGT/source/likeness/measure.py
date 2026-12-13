"""Compare two frontal renders and an existing reference sheet in pupil coordinates."""
from pathlib import Path
import argparse, json, hashlib
import numpy as np
from PIL import Image
import mediapipe as mp

ROOT=Path(__file__).resolve().parents[2]
WEIGHTS='64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff'
REGIONS={
    'brows':[70,63,105,66,107,46,53,52,65,55,336,296,334,293,300,285,295,282,283,276],
    'eyes':[33,160,159,158,133,153,145,144,362,385,386,387,263,373,374,380],
    'nose':[168,6,197,195,5,4,1,2,98,327,64,294,97,326,94],
    'lips':[61,40,37,0,267,270,291,321,314,17,84,91,13,14,78,308],
    'contour':[127,234,93,132,58,172,136,150,149,176,148,152,377,400,378,379,365,397,288,361,323,454,356],
}
def extract(det,img):
    pixels=np.asarray(img.convert('RGB'))
    result=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=pixels))
    if len(result.face_landmarks)!=1:raise ValueError('Expected one visible face')
    data=np.array([[p.x*img.width,p.y*img.height] for p in result.face_landmarks[0]])
    if data.shape!=(478,2):raise ValueError(data.shape)
    pupil=data[473]-data[468]
    dx,dy=pupil
    aligned=(data-data[[468,473]].mean(axis=0))@np.array([[dx,-dy],[dy,dx]])/(pupil@pupil)
    return aligned
def distances(ref,out):
    return {name:round(float(np.sqrt(((out[idx]-ref[idx])**2).sum(axis=1).mean())*100),3)
            for name,idx in REGIONS.items()}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('renders',type=Path,nargs='+')
    picture=parser.add_mutually_exclusive_group()
    picture.add_argument('--riviera',type=Path,help='optional private studio reference')
    picture.add_argument('--seated',type=Path,help='optional private original of the seated figure')
    args=parser.parse_args()
    if hashlib.sha256(args.model.read_bytes()).hexdigest()!=WEIGHTS:raise ValueError('unexpected landmark model')
    opts=mp.tasks.vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(args.model)),
                    num_faces=1, min_face_detection_confidence=.4)
    with mp.tasks.vision.FaceLandmarker.create_from_options(opts) as det:
        if args.riviera:
            from riviera import SHA
            if hashlib.sha256(args.riviera.read_bytes()).hexdigest()!=SHA:
                raise ValueError('Unexpected studio reference')
            ref=extract(det,Image.open(args.riviera).crop((914,201,1126,413)))
            label='studio portrait [914,201,1126,413]'
        elif args.seated:
            # Only take the central, seated face. Avoid the five faces behind it.
            image=Image.open(args.seated)
            if image.size!=(1122,1402):raise ValueError('reference layout changed')
            ref=extract(det,image.crop((450,376,662,588)))
            label='central seated figure [450,376,662,588] from the supplied sheet'
        else:
            ref=extract(det,Image.open(ROOT/'art/Lian.png').crop((0,0,600,600)))
            label='art/Lian.png [0,0,600,600]'
        doc={'model_sha256':WEIGHTS,'mediapipe':mp.__version__,'reference':label,
             'unit':'RMS 2D distance in percent of pupil span, frontal renders only','indices':REGIONS,'results':{}}
        for file in args.renders:
            pts=extract(det,Image.open(file))
            key=file.parent.name
            if key in doc['results']:raise ValueError('one render per uniquely named directory')
            doc['results'][key]=distances(ref,pts)
            np.savez(args.output.parent/(key+'.npz'),ref=ref,current=pts)
            print(key,doc['results'][key])
        args.output.write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':main()
