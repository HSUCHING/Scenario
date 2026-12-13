"""Make a portable, source-based Godot package. No engine, renders or caches."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/HuangpuGT_DriveSound.zip'

def package():
    OUT.parent.mkdir(exist_ok=True)
    include=[p for p in (ROOT/'game').rglob('*') if p.is_file()
             and not any(part.startswith('.') for part in p.relative_to(ROOT).parts)]
    include.extend(ROOT/p for p in ('使用说明.md','启动游戏.command','docs/ROUTE.md',
        'docs/DRIVER.md','docs/MUSIC.md','cloud/assets.py','cloud/check.sh','cloud/setup.sh',
        'cloud/master.gd','cloud/reference.gd','cloud/tour_check.gd','film/frames/motion.csv','film/frames/views.csv'))
    with ZipFile(OUT, 'w', compression=ZIP_DEFLATED,compresslevel=3) as f:
        for p in sorted(include):
            f.write(p,Path('HuangpuGT')/p.relative_to(ROOT))
        f.writestr('HuangpuGT/README.md', '''# 浦江昼行 · After Hours
用 Godot 4.7.2 打开 game/project.godot，导入完成后按 F5。按 V 换路线，F8 看两分钟演示，T / Y 切换时段及自动昼夜，G 调天气，M 切换原声静音。详细按键见使用说明.md。

本包只含游戏所需的模型、脚本、许可说明和离线测试。文档引用的 Blender 工程、素材与重建脚本在 https://github.com/HSUCHING/Scenario/tree/main/HuangpuGT 。

地图数据 © OpenStreetMap contributors，详见 docs/ROUTE.md 及 https://www.openstreetmap.org/copyright 。
''')
    with ZipFile(OUT) as f:
        assert f.testzip() is None
        assert all(n.startswith('HuangpuGT/') and '/.godot/' not in n for n in f.namelist())
        print(len(f.namelist()),'files',OUT.stat().st_size,'bytes',hashlib.sha256(OUT.read_bytes()).hexdigest())

if __name__=='__main__':
    package()
