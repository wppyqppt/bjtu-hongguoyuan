from pathlib import Path
import sys,json,csv
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from soundstage import *
from edit import shots
import orchestra,song,foley,mix
dest=Path('_archive/finelight/audio');dest.mkdir(parents=True,exist_ok=True)
rows=list(csv.reader(open(D/'剪辑点.csv',encoding='utf-8-sig')))[1:]
markers={int(n[:2]):dict(start=int(a)+int(o)//2) for n,a,b,o in rows}
cue={int(n[:2]):(int(a)-1)/24 for n,a,b,o in rows}
events=[]
for a,b,to in [(0,29,0),(38,51,29),(55,62,42),(68,76,49),(114,128,57),(130,149,71)]:
 for e in song.events:
  t=e['on']
  if a-.18<=t<b-.18:
   z=dict(e,on=round(t-a+to,5))
   if b!=149:z['len']=min(z['len'],b-t+.23)
   if 47.9<z['on']<49.2:z['power']*=.88
   events.append(z)
orchestra.mixdown(events,markers,dest,90,dest/'tracks')
(D/'风从上园来_精剪.mid').write_bytes((dest/'风从上园来.mid').read_bytes())
def route(t,name,gain,x):
 if name=="明湖 · 驳岸与水纹":
  if t<100:return cue[28]-1.02,gain+1.8,x
  return cue[44]+2.6,gain-2,x
 k=next((j for j in cue if shots[j]['start']-1<=t*24<shots[j]['end']),None)
 if k is None:return
 u=cue[k]+t-(shots[k]['start']-1)/24
 if name=='世纪钟 · 主音':u=cue[41]-.34;gain-=.8
 if name=='世纪钟 · 远处泛音':u=cue[44]+.37
 if name=='笔尖与粉笔':u-=.52
 if name=='步伐 · 跑道':u-=.16
 if name=='自行车铃' and k==41:gain-=1.2
 if name=='花鼓与轮胎' and k==41:u-=.34
 if name=='蒸汽想象' and 58<t<59:u=cue[20]-.42
 if name=='旧日汽笛 · 远景':u=cue[20]-.22
 if name=='明湖 · 驳岸与水纹' and k==28:u=cue[28]-.47;gain+=2
 if name=='琴键 · 木槌':gain-=4
 return u,gain,x
foley.program_edit=route
y=foley.detail(90*SR)
(dest/'cues.json').write_text(json.dumps(sorted(foley.events),indent=1,ensure_ascii=False))
air=foley.bed()
bed=np.zeros_like(y)
# Use the same source timing as the native 3D sequence.
for n,a,b,_ in rows:
 i=(int(a)-1)*2000; e=int(b)*2000
 offset=(shots[int(n[:2])]['start']-1)*2000
 bed[i:e]=ramp(air[offset:offset+e-i].copy(),.034,.046)
bed=ramp(bed,.25,1.55)
music=sf.read(dest/'score.wav',dtype='float32')[0]
music=mix.automate(music,[(0,-1),(5,0),(8.4,-1.3),(11,0),(31,0),(33,-1.3),(36,0),(41,-.2),(42,-1.3),(45,-1),(47,0),(48.4,-2.6),(50,-1.9),(53,0),(57,-.6),(60,.2),(63,0),(64,-1.4),(67,-.85),(68,-1.2),(72,-.2),(73,-1.5),(78,-1.1),(81,-.2),(84,0),(89,-.5)])
y=mix.limit(mix.automate(y,[(0,-.5),(27,-1),(37,.2),(46,-.38),(52,0),(61,0),(64,1.7),(67,.3),(74,1),(81,-.75),(90,-.3)]),-13)
bed=mix.limit(bed*1.08,-19.4)
master=music+y+bed
g=min(db(-16.4-loudness(master)),.815/np.max(np.abs(master)))
for n,x in [('配乐',music),('环境',bed),('拟音',y),('混音',master)]:save(n+'.wav',x*g,D)
print('mix',g,loudness(master*g),len(events),len(foley.events))
