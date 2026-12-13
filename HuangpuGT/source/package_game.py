"""Make a portable, source-based Godot package. No engine, renders or caches."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import hashlib

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/HuangpuGT_DriveSound.zip'

def package(portrait=False):
    out=OUT.with_name("HuangpuGT_Portrait.zip") if portrait else OUT
    out.parent.mkdir(exist_ok=True)
    include=[p for p in (ROOT/'game').rglob('*') if p.is_file()
             and not any(part.startswith('.') for part in p.relative_to(ROOT).parts)]
    include.extend(ROOT/p for p in ('使用说明.md','启动游戏.command','docs/ROUTE.md',
        'docs/DRIVER.md','docs/MUSIC.md','cloud/assets.py','cloud/check.sh','cloud/setup.sh',
        'cloud/master.gd','cloud/reference.gd','cloud/tour_check.gd','film/frames/motion.csv','film/frames/views.csv'))
    if portrait:
        include.extend(ROOT/p for p in ('docs/PORTRAIT.md','docs/verification/portrait.json',
                                        'docs/verification/portrait-test.txt'))
        include.extend((ROOT/'docs/images/Portrait').glob('*.jpg'))
        # Godot extracts the two PNGs from the new GLB on first import.
        include=[p for p in include if not p.name.startswith(('Driver_driver_iris.', 'Driver_driver_skin.'))]
    driver=ROOT/('art/Portrait/Driver.glb' if portrait else 'game/Driver.glb')
    with ZipFile(out, 'w', compression=ZIP_DEFLATED,compresslevel=3) as f:
        for p in sorted(include):
            src=driver if p==ROOT/'game/Driver.glb' else p
            f.write(src,Path('HuangpuGT')/p.relative_to(ROOT))
        intro='本包使用面部投影版驾驶员，详见 docs/PORTRAIT.md。' if portrait else ''
        f.writestr('HuangpuGT/README.md', f'''# 浦江昼行 · After Hours
{intro}
用 Godot 4.7.2 打开 game/project.godot，导入完成后按 F5。按 V 换路线，F8 看两分钟演示，T / Y 切换时段及自动昼夜，G 调天气，M 切换原声静音。详细按键见使用说明.md。

本包只含游戏所需的模型、脚本、许可说明和离线测试。文档引用的 Blender 工程、素材与重建脚本在 https://github.com/HSUCHING/Scenario/tree/main/HuangpuGT 。

地图数据 © OpenStreetMap contributors，详见 docs/ROUTE.md 及 https://www.openstreetmap.org/copyright 。
''')
    with ZipFile(out) as f:
        assert f.read('HuangpuGT/game/Driver.glb')==driver.read_bytes()
        assert f.testzip() is None
        assert all(n.startswith('HuangpuGT/') and '/.godot/' not in n for n in f.namelist())
        print(len(f.namelist()),'files',out.stat().st_size,'bytes',hashlib.sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--portrait',action='store_true',help='package the fitted driver without altering game/')
    package(parser.parse_args().portrait)
