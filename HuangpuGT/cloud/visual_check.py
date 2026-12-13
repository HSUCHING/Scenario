"""Regression alarms for the fixed 2560 x 1440 Fuzhou Road shot only."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[1]
# Coordinates at 1/2 scale. Only sample the interior to avoid testing silhouettes.
REGIONS = {
    "opening": (719,184,723,200),
    "tower": (705,231,733,291),
    "door": (529,559,669,602),
    "wheel_front": (378,548,453,627),
    "wheel_rear": (740,549,824,630),
}


def samples(path):
    with Image.open(path) as image:
        if image.size != (2560,1440):
            raise ValueError("Use the native frame 385, with no crop")
        y = image.convert("L")
        result = {}
        for name,box in REGIONS.items():
            area = ImageStat.Stat(y.crop(tuple(i*2 for i in box)))
            result[name] = dict(mean=round(area.mean[0],2), spread=round(area.stddev[0],2))
        return result


def alarms(first, now):
    # Relative limits catch a see-through tower, a crushed door and blank wheels.
    # They cannot make an aesthetic judgement about colour or reflection quality.
    def gap(s):
        return s["opening"]["mean"] - s["tower"]["mean"]
    if gap(first)<12 or gap(now)<gap(first)*.52:
        yield "Check SWFC silhouette, opening and two-sided facade"
    if now["door"]["mean"]<first["door"]["mean"]*.8:
        yield "Door is too dark compared with the first take"
    for wheel in ("wheel_front","wheel_rear"):
        if now[wheel]["spread"]<first[wheel]["spread"]*.75:
            yield f"Inspect {wheel} contrast and visibility"


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    stored=ROOT/"docs/images/Cinema"
    parser.add_argument("--before",type=Path,default=stored/"First0385.jpg")
    parser.add_argument("--after",type=Path,default=stored/"Now0385.jpg")
    args=parser.parse_args()
    ref,now=map(samples,(args.before,args.after))
    issues=list(alarms(ref,now))
    print(json.dumps(dict(frame=385, before=ref, after=now, warnings=issues),indent=2))
    raise SystemExit(1 if issues else 0)
