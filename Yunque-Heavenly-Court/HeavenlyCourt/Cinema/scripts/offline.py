"""Embed the lossless stills so the comparison can travel as one HTML file."""
import base64
import json
from pathlib import Path
import sys

base = Path(__file__).resolve().parents[1]
template = (base/'审片对照.html').read_text()
root = 'https://github.com/HSUCHING/Scenario/blob/yunque/cinema-pass/Yunque-Heavenly-Court/HeavenlyCourt/'
out = Path(sys.argv[1])
if out.exists():
    raise FileExistsError(out)

rounds = json.loads(template.split('const rounds=',1)[1].split(';',1)[0])
paths = [f'{directory}/F{frame}.png' for _, directory in rounds for frame in ('0432','0621')]
paths.extend(['../reference/c03.jpg','../reference/c05.jpg'])
data = {}
for name in paths:
    mime = 'image/png' if name.endswith('.png') else 'image/jpeg'
    content = base64.b64encode((base/name).read_bytes()).decode('ascii')
    data[name] = f'data:{mime};base64,'+content
template = template.replace('const rounds=', 'const data='+json.dumps(data)+';\nconst rounds=')
template = template.replace('$(im).src=$(url).href=src;',"""$(im).src=$(url).href=data[src];
    $(url).download=s.selectedOptions[0].text+'-F'+shot+'.png';""")
template = template.replace("$('ref').href='../reference/'+ref+'.jpg';",
                            "$('ref').href=data['../reference/'+ref+'.jpg'];$('ref').download=ref+'.jpg';")
template = template.replace('查看对应原片画面','保存对应原片画面').replace("+' ↗'","+' ↓'")
template = template.replace('href="../天宫对照.html"',f'href="{root}天宫对照.html"')
for name in ('README.md','盲审与改进.md','接手与镜头分析.md'):
    template=template.replace(f'href="{name}"',f'href="{root}Cinema/{name}"')
template = template.replace('第 4、5 镜　/　逐轮静帧对照','离线对照　/　文档链接需联网')
out.write_text(template)
print(out,out.stat().st_size,len(data),'embedded images')
