from pathlib import Path
import re,subprocess,json,concurrent.futures,urllib.parse
root=Path('sources/samples')
files=(root/'index.txt').read_text().splitlines()
dirs=dict(piano=r'^Keys/Upright Nr1/.*_(?:mf|pp)_RR1.wav',strings=r'^Strings/Violin Section/susVib/.*v1.wav',cello=r'^Strings/Cello Section/susvib/.*_v1_1.wav',flute=r'^Woodwinds/Flute/susvib/.*_v1_1.wav',horn=r'^Brass/F Horn/sus/.*_v1_1.wav',harp=r'^Strings/Harp/.*[2-5]_mf.wav',glock=r'^Percussion/Glock/.*medium.*[45].wav',spicc=r'^Strings/Violin Section/Spic/.*_v1_rr1.wav',pizz=r'^Strings/Cello Section/pizzT/.*_v1_RR1.wav',perc=r'^(Percussion/BDrumNewhit_v(2|5)_rr1|Percussion/BellTree_Stroke1|VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_woodmall_roll_cresc|Percussion/Timpani/Timpani1_Hit_v3_rr1).*wav')
requests=[]
for k,regex in dirs.items():
 for f in files:
  if re.search(regex,f,re.I):requests.append((k,f))
 print(k,len([p for p in requests if p[0]==k]))
commit=subprocess.check_output(['git','-C','_archive/instrument-tree','rev-parse','HEAD']).decode().strip()
def get(item):
 k,f=item
 out=root/k/Path(f).name
 out.parent.mkdir(exist_ok=True)
 url='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/'+commit+'/'+urllib.parse.quote(f)
 if not out.exists():
  run=subprocess.run(['curl','-fLsS','--retry','2','--max-time','90',url,'-o',str(out)+'.part'])
  if run.returncode==0:Path(str(out)+'.part').rename(out)
  else:print('FAIL',f,flush=True)
 return [str(out),url]
with concurrent.futures.ThreadPoolExecutor(5) as pool:items=list(pool.map(get,requests))
(root/'files.json').write_text(json.dumps(items,indent=2))
