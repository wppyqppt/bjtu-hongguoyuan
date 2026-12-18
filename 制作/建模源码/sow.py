from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate,translate
from shapely import union_all,prepare
import random,json,math,ast
from collections import defaultdict,Counter
random.seed(1909);R=random.uniform
def load(path):return json.load(open('sources/'+path+'.json'))
A=load('layout');B=load('placement')['items'];roads=load('geo/roads');assets=load('assets/shots');east=load('east')
def rect(x,y,w,d,ang):return translate(rotate(box(-w/2,-d/2,w/2,d/2),ang),x,y)
def block(geos):
    geom=union_all([g.buffer(0) for g in geos]);prepare(geom);return geom
campus=Polygon(A['campus_polygon']).buffer(0)
lake=Polygon(A['areas'][0]['pts'])
barriers=[lake.buffer(2),box(-61,-27,-28,-14),LineString([(-69,32),(-26,27)]).buffer(3),LineString([(-78,5),(-54,4.5)]).buffer(2)]
for e in B:
    x,y=e['cx'],e['cy']
    barriers.append(rect(x,y,e['w'] or 8,e['d'] or 8,e['angle']).buffer(2.55))
for e in A['areas']:
    if e['kind'] in ['pitch','parking','track','grass','commercial']:barriers.append(Polygon(e['pts']).buffer(.9))
for e in assets:
    barriers.append(Point(e['origin']).buffer(5))
    for a in ('start','end'):barriers.append(LineString([e[a][:2],e['target'][:2]]).buffer(2.5))
for a,b,w in [((-140,-315),(-139,-268),9),((-217,-117),(-177,-68),5),((-168,-133),(-187,-45),6),((-8,-23),(29,18),6),((-193,-114),(-190,-35),7),((-242,-86),(-262,-60),5),((-152,-248),(-144,-275),5),((-116,-65),(-97,-29),5),((-16,-159),(31,-146),6),((226,-131),(245,-88),8),((-73,-160),(-73,-190),6),((-170,-204),(-213,-201),6)]:
    barriers.append(LineString([a,b]).buffer(w))
E=ast.literal_eval(next(q for q in ast.parse(open('east.py').read()).body if isinstance(q,ast.Assign) and q.targets[0].id=='buildings').value)
for name,x,y,w,d,a,n,i in E:barriers.append(rect(x,y,w,d,a).buffer(2.2))
import east_plan as ep
roads.extend(ep.road_records());barriers.extend(Polygon(p) for p in ep.keep_clear())
hard=block(barriers+[LineString(b['pts']).buffer(b['width']*.5+.26) for b in roads])
grid=defaultdict(list);trees=[]
def add(x,y,size,k,z=0,sep=4.6):
    cell=(math.floor(x/8),math.floor(y/8))
    if hard.intersects(Point(x,y)):return
    for i in (-1,0,1):
        for j in (-1,0,1):
            if any(math.hypot(x-X,y-Y)<sep for X,Y in grid[cell[0]+i,cell[1]+j]):return
    grid[cell].append((x,y));trees.append([k,round(x,3),round(y,3),z,round(size,3)])
for b in sorted(roads,key=lambda b:0 if b['name']=='银杏大道' else 1):
    line=LineString(b['pts']);g=b['name']=='银杏大道';e=b['name']=='东区'
    if b['width']<3.2:continue
    for a in [-1,1]:
        l=R(2,5);dist=b['width']*.5+b.get('sidewalk',1.6)+.4
        while l<line.length-1:
            u=line.interpolate(l);v=line.interpolate(l+.48);dx=v.x-u.x;dy=v.y-u.y;h=math.hypot(dx,dy)
            if h>.1:
                x=u.x-a*dist*dy/h;y=u.y+a*dist*dx/h
                k='银杏' if g else random.choice(['槐','槐','榆','银杏','松','槭'])
                if abs(x+90)>240 or abs(y)>225:k+='远'
                if not e and lake.distance(Point(x,y))<9 and random.random()<.7:k='柳'
                add(x,y,R(.86,1.15) if g else R(.64,.98),k,.025 if e else 0)
            l+=R(6.4,8.2) if g else R(7.5,11)
for i in range(32):
    c=lake.buffer(3.25).exterior.interpolate(i/32,normalized=True);add(c.x,c.y,R(.84,1.12),'柳',0,5.6)
for e in A['areas']:
    if e['kind'] not in ['park','meadow']:continue
    p=Polygon(e['pts'])
    for i in range(130):
        x=R(p.bounds[0],p.bounds[2]);y=R(p.bounds[1],p.bounds[3])
        if p.contains(Point(x,y)):add(x,y,R(.38,.9),random.choice(['榆','松','槭','槐']),0,6.8)
for i in range(4700):
    x=R(-564,540);y=R(-315,375)
    if not campus.contains(Point(x,y)):continue
    if not (-320<x<300 and -265<y<161) and R(0,1)<.48:continue
    if (-275<x<-138 and -265<y<-181) or (-150<x<90 and -230<y<150):continue
    if -486<x<-290 and 0<y<165:continue
    k=random.choice(['槐','榆','松','槭','槐','银杏'])
    add(x,y,R(.52,.99),k+'远',0,7.6)
print(len(trees),Counter(e[0] for e in trees));json.dump(trees,open('sources/trees.json','w'),ensure_ascii=False)
