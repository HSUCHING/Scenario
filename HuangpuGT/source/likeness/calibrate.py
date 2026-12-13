"""Turn frontal detector residuals into symmetric, bounded sculpture controls."""
from pathlib import Path
import json, sys
import numpy as np

def fit(file):
    with np.load(file) as data:
        # Image X points left in Blender when viewed from the front.
        before=-55.8*data['current']
        goal=-55.8*data['ref']
    if goal.shape!=before.shape or goal.shape!=(478,2):
        raise ValueError('478 landmarks required')
    def height(*idx):
        return np.median((goal-before)[list(idx),1])
    def width(*idx):
        return np.median((abs(goal)-abs(before))[list(idx),0])
    def guard(value,limit):
        return round(float(np.clip(value,-limit,limit)),3)
    # MP locates an apparent silhouette, not specific vertices. Limit the
    # response near the temples and the joint with the ears. Keep the
    # portrait's shorter lower third instead of copying the entire sheet.
    return dict(
        brow=guard(height(105,334,66,296,52,282,65,295),3),
        lid=guard(height(159,386,160,387,158,385),1.1),
        brow_tip=guard(width(70,300,46,276),1.4),
        bridge=guard(height(197,195,5,4,1),4.4),
        nose_width=guard(width(98,327,64,294),1.4),
        mouth=guard(height(0,13,14,17),3.6),
        mouth_width=guard(width(61,291,78,308),1.6),
        smile=guard(height(61,291,78,308)-height(13,14),1.7),
        temple=guard(width(127,356,234,454),5.5),
        cheek=guard(width(93,323,132,361,58,288),6.5),
        jaw=guard(width(172,397,136,365,150,379),5),
        chin=guard(height(152,148,377),2),
    )

if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(fit(sys.argv[1]),indent=2)+'\n')
