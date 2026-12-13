"""Use the previous gallery layout, with original lossless images embedded."""
import json,base64,sys,re
from pathlib import Path
base=Path(__file__).resolve().parents[1]
cin=base.parent
out=Path(sys.argv[-1])
if out.exists():raise FileExistsError(out)
rounds=[['霁光 R3','../review/R3']]
for r in range(4,7):
    folder=Path(f'review/R{r}')
    if all((base/folder/f'F{f}.png').exists() for f in ['0432','0621']):
        rounds.append([f'钟山 R{r}',str(folder)])
assert len(rounds)>1
text=(cin/'审片对照.html').read_text().replace('云阙 · 霁光','云阙 · 钟山').replace('>霁光<','>钟山<')
text=text.replace('第 4、5 镜　/　逐轮静帧对照','两镜离线对照　/　静帧可保存')
text=text.replace('本镜早期使用 19.2 mm，霁光 R3 改为 18.5 mm 并上移取景。检查左侧的眼眶、鼻翼与龙须。沿下颌向右可看莲台底部、承重环与顶层屋檐的关系。','取景有调整，左右轮廓不能完全重合。沿眼眶与龙须观察下颌、远处莲瓣和楼檐之间的空隙。')
text=text.replace('观察近处灯盏与塔楼之间的反差。沿中轴从桥头看向殿廊、仰莲、袍褶与天光。','从莲台下缘往下看，检查侧墩、悬钟与拱券是否交代清楚。再比较天空亮度与佛面阴影。')
text=text.replace('selectedIndex=1','selectedIndex=0').replace('苍龙照壁　ƒ/6.3','苍龙照壁')
data={}
for label,folder in rounds:
    for f in ('0432','0621'):
        path=folder+'/F'+f+'.png'
        data[path]='data:image/png;base64,'+base64.b64encode((base/path).read_bytes()).decode('ascii')
for ref in ('c03','c05'):
    path='../reference/'+ref+'.jpg'
    data[path]='data:image/jpeg;base64,'+base64.b64encode((cin/path).read_bytes()).decode('ascii')
text=re.sub('const rounds=.*?;', 'const data='+json.dumps(data)+';\nconst rounds='+json.dumps(rounds,ensure_ascii=False)+';',text)
text=text.replace('$(im).src=$(url).href=src;',"""$(im).src=$(url).href=data[src];
    $(url).download=s.selectedOptions[0].text+'-F'+shot+'.png';""")
text=text.replace("$('ref').href='../reference/'+ref+'.jpg';",
                  "$('ref').href=data['../reference/'+ref+'.jpg'];$('ref').download=ref+'.jpg';")
text=text.replace('查看对应原片画面','保存对应参考帧').replace("+' ↗'","+' ↓'")
root='https://github.com/HSUCHING/Scenario/tree/yunque/cinema-pass/Yunque-Heavenly-Court/HeavenlyCourt/Cinema/'
text=re.sub('<footer>.*?</footer>',f'<footer><a href="{root}Crest">工程和复现说明</a><a href="{root}Crest/审片记录.md">盲审记录</a><a href="{root}接手与镜头分析.md">原片分析</a></footer>',text)
out.write_text(text)
print(len(data),'embedded views',out.stat().st_size,'bytes')
