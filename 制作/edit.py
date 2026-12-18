import json,os
names=['红果园','南校门','通衢','饮水思源','思源楼','思源东楼','银杏大道','图书馆','阅览室','书页','书库','思源西楼','逸夫教学楼','阶梯教室','第九教学楼','机械楼','轨道实验室','轮轨','机车','连杆','詹天佑','铁路展厅','世纪钟','天佑会堂','礼堂','楼座','科学会堂','明湖','水禽','湖心亭','芳华园','知行','红果园宾馆','体育馆','羽毛球馆','主运动场','跑道','东校区','院系馆','设计室','林荫路','落叶','思源夕照','湖光','知行合一']
indoor=[9,10,11,14,17,18,22,25,26,35,40]
short=[3,6,7,12,15,20,29,37,42]
shots={};f=1
for i,n in enumerate(names,1):
    l=24*(2 if i in indoor else 3 if i in short else 4)
    shots[i]=dict(name=n,start=f,end=f+l-1,indoor=i in indoor)
    f+=l
assert f==3577
if __name__=='__main__':json.dump(shots,open('edit.json','w'),ensure_ascii=False,indent=2)

# The camera scene and its action curves keep the historic frame numbers.
# The screening edit closes all unused slots. Keys remain the original shot IDs.
OMITTED={22:'铁路展厅',40:'设计室'}
cuts={};takes={};cursor=1
for k,d in shots.items():
    if k in OMITTED:continue
    size=d['end']+1-d['start']
    takes[k]=d
    cuts[k]={**d,'source_start':d['start'],'source_end':d['end'],'start':cursor,'end':cursor+size-1,'ordinal':len(cuts)+1}
    cursor+=size
TOTAL=cursor-1
assert TOTAL==3480 and len(cuts)==43
def source_at(i,frame):return shots[i]['start']+frame-cuts[i]['start']
def cut_at(i,source):return cuts[i]['start']+source-shots[i]['start']
# For the NLE, index 1 refers to the first presentation frame. Ignore frame 0.
source_frame=(None,)+tuple(src for i,d in takes.items() for src in range(d['start'],d['end']+1))
which_cut=(None,)+tuple(i for i,d in takes.items() for src in range(d['start'],d['end']+1))
assert len(source_frame)==len(which_cut)==TOTAL+1
assert all(source_at(which_cut[f],f)==source_frame[f] for f in range(1,TOTAL+1))
def uses(first=1,last=45):
    if first not in cuts or last not in cuts or first>last:
        raise ValueError(f'Choose valid retained shots, got {first}–{last}')
    return [i for i in cuts if first<=i<=last]
