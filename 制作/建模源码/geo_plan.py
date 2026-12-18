"""Preprocess native metric OSM coordinates into non-overlapping ground layers.
Run once under Python 3 with Shapely 2.2, then Blender only needs geo.py and JSON."""
import json,math,os,random
from pathlib import Path
from math import sin,cos,pi
from shapely import *
from shapely.geometry import Polygon,Point,LineString
root=Path(__file__).resolve().parent/'sources'
d=json.load(open(root/'layout.json'))
a=d['areas']
items=json.load(open(root/'placement.json'))['items']
roads=d['roads']
seed=random.Random(189609)
for rd in roads:
    h=rd.get('highway','')
    main=rd['name'] in ('梧桐大道','银杏大道','知行大道','天佑大道','京院路','传习路','积秀路','红果园路','明湖路')
    rd['width']=rd.get('width',12 if rd['name']=='思源路' else 13 if rd['name']=='交大东路' else 8.4 if main else 2.3 if h in ('footway','cycleway') else 5)
    rd['sidewalk']=1.65 if rd['width']>3 else 0
def path(pts,w,name):roads.append(dict(name=name,pts=pts,width=w,sidewalk=0,highway='footway'))
path([[-19,-61],[-5,-58],[8,-55],[17,-48],[25,-43],[34,-42],[44,-45],[58,-52],[69,-54],[79,-52],[90,-46],[103,-35],[110,-30]],2.65,'芳华园·林下长径')
path([[7,-28],[13,-38],[19,-47],[21,-59],[19,-74],[24,-89],[33,-98]],2.25,'芳华园·西径')
path([[70,-17],[65,-30],[60,-42],[58,-52],[54,-68],[57,-77],[64,-84],[71,-90]],2.4,'芳华园·东径')
path([[-13,-83],[5,-82],[19,-74],[33,-70],[43,-71],[54,-68],[67,-66],[80,-68],[91,-72],[117,-78]],2.25,'芳华园·南径')
path([[-154,1.8],[-201,12.5],[-243,3]],2.7,'思源后院')
path([[-199,-185],[-187.28,-188.46],[-166,-186],[-155,-186]],3.2,'天佑小径')
path([[-187.28,-188.46],[-179.5,-208],[-178,-217],[-179,-240],[-185,-259],[-182,-277]],1.95,'小树林')
path([[-209,-147],[-234,-150],[-251,-159],[-285,-170]],2.0,'积秀园')
path([[-128,-136],[-100,-127],[-85,-137],[-63,-134],[-43,-124],[-14,-112]],3.15,'七教南园')
path([[-103,-81],[-107,-101],[-97,-120],[-85,-137],[-86,-151]],2.2,'七教小径')
path([[-61,-51],[-65,-71],[-66,-100],[-63,-134],[-65,-153]],2.65,'七教梧桐')
path([[-478,-24],[-486,10],[-501,63],[-518,137]],2.2,'西看台边廊')
path([[-397,-24],[-411,23],[-441,162]],3,'球场西径')
path([[-14,-21],[-16,-9],[-19,4],[-24,26],[-25,44],[-37,52],[-48,50],[-65,48],[-73,43],[-72,26],[-70,8],[-65,-8],[-58,-23],[-51,-25],[-37,-22],[-14,-21]],2.6,'环湖步道')
path([[-69,1],[-63,0],[-57,1]],2.7,'爱知亭')
path([[-74,29],[-71,29],[-64,32]],2.8,'明湖桥西')
path([[-25,27],[-13,26],[0,25],[10,21]],3.15,'明湖桥东')
path([[-17,-20],[-4,-23],[6,-24],[13,-27]],3.15,'明湖亲水台')
path([[-43,-41],[-46,-32],[-47,-24]],2.7,'明湖南')
path([[-41,49],[-42,58],[-44,68]],2.9,'明湖北')
path([[-153,-89],[-182,-97],[-215,-104]],1.75,'思源横径')
path([[-184,-81],[-183,-95]],4,'国旗台')
def coords(g):return [[round(x,4),round(y,4)] for x,y in g.coords]
def smooth(p,n=1):
    for i in range(n):
        p=[p[0]]+[[x*t+u*(1-t),y*t+v*(1-t)] for (x,y),(u,v) in zip(p,p[1:]) for t in [.75,.25]]+[p[-1]]
    return p
for r in roads[66:]:r['pts']=smooth(r['pts'],2)
json.dump(roads,open(root/'geo'/'roads.json','w'),ensure_ascii=False,indent=1)
from shapely.affinity import translate,rotate
from shapely import constrained_delaunay_triangles as cdt
def pack(g):
    g=set_precision(g.buffer(0),.008)
    return [coords(t.exterior)[:3] for t in cdt(g).geoms if t.area>1e-6]
def rect(x,y,w,h,ang):return translate(rotate(box(-w*.5,-h*.5,w*.5,h*.5),ang),x,y)
def combine(gs):return union_all([p.buffer(0) for p in gs]).buffer(0)
def cut(p,t):return p.difference(t).buffer(0)
def bits(g):
    if g.geom_type=='Polygon':return [g]
    return [i for i in g.geoms if i.geom_type=='Polygon']
surface=box(-4200,-2800,4200,3100)
lake=Polygon(a[0]['pts']).buffer(.63).buffer(-.63)
campus=Polygon(d['campus_polygon']).buffer(0)
allmap=json.load(open(root/'city.json'))['elements']
nodes={e['id']:((e['lon']-116.33689695)*85445,(e['lat']-39.95047325)*111132) for e in allmap if e['type']=='node'}
ways={e['id']:e for e in allmap if e['type']=='way'}
def pts(e):return [nodes[i] for i in e['nodes'] if i in nodes]
east=Polygon(pts(ways[266297360])).buffer(0)
extra=[];town=[];street=[]
buffered=combine([campus.buffer(7),east.buffer(12),Point(-139,-279).buffer(26)])
for e in ways.values():
    p=pts(e);t=e.get('tags',{})
    if 'building' in t and len(p)>=4:
        g=Polygon(p).buffer(0)
        if buffered.intersects(g) or g.area<32 or g.area>41000:continue
        try:h=float(t['height'])
        except:
            try:h=float(t['building:levels'])*3.16
            except:h=seed.choice([3,4,5,6,6,6,7,8,9,11,14])*3.15 if g.area>300 else 8.45
        for piece in bits(g):
            if piece.area>30:town.append([coords(piece.simplify(.2).exterior)[:-1],round(min(h,107),3),e['id']])
    if t.get('highway') in ['tertiary','secondary','primary','residential','trunk','service','unclassified'] and len(p)>1:
        road=LineString(p).difference(buffered)
        if road.length>5:street.append(road.buffer(dict(secondary=7,tertiary=5,trunk=10,primary=8).get(t['highway'],2.9)))
print(len(town),'buildings')
asph=combine([LineString(r['pts']).buffer(r['width']/2) for r in roads if r['width']>3.2]).difference(east).difference(lake)
side=combine([LineString(r['pts']).buffer(r['width']/2+r['sidewalk']) for r in roads if r['width']>3.2])
side=side.difference(asph).difference(lake)
pathnet=combine([LineString(r['pts']).buffer(r['width']/2) for r in roads if r['width']<=3.2]).difference(lake)
courtyards=[rect(b['cx'],b['cy'],(b['w'] or 5)+5,(b['d'] or 5)+5,b['angle']) for b in items if not b['slug'].startswith('landmark')]
courtyards+=[rect(-139,-280,36,25,13),rect(-173,-171,32,14,12),rect(-74,-163,22,21,11),rect(19,-4,36,33,-29),rect(-184,-74,32,28,13),rect(-218,-200,43,33,13),rect(-333,35,54,69,12),rect(230,-99,31,18,13)]
courtyards+=[Polygon(g['pts']) for g in a if g['kind']=='parking']
for r in [(-155,-178,-142,-251,21),(-44,-51,-44,-34,5),(-23,-16,29,15,10),(-154,-196,-203,-198,6),(-71,-163,-65,-190,6),(-13,-152,13,-142,8)]:
    x,y,X,Y,w=r;courtyards.append(LineString([(x,y),(X,Y)]).buffer(w/2))
plaza=combine(courtyards).difference(lake).difference(side).difference(asph)
paths=pathnet.difference(plaza).difference(asph).difference(side)
street=combine(street).difference(asph).difference(side).intersection(surface)
hard=combine([plaza,asph,side,lake,paths,street])
lawn=surface.difference(hard)
golf=Polygon(a[6]['pts']).buffer(0).intersection(lawn)
out=dict(lawn=pack(lawn.difference(golf)),green=pack(golf),roads=pack(asph),plaza=pack(plaza),side=pack(side),paths=pack(paths),lake=pack(lake),shore=coords(lake.exterior),town=town,street=pack(street))
out['curbs']=[coords(g) for b in bits(asph) for g in [b.exterior]+list(b.interiors)]
# planted ground and leaf patches
plants=[];bushes=[];flowers=[];leaves=[]
trim=combine([Polygon(i['pts']) for i in a if i['kind'] in ['track','pitch']])
field=lawn.intersection(campus).difference(trim)
prepare(field);prepare(asph);prepare(side);prepare(paths)
for i in range(8000):
    x=seed.uniform(-285,231);y=seed.uniform(-281,147);p=Point(x,y)
    if field.contains(p):
        if seed.random()<.48:plants.append([round(x,2),round(y,2),seed.uniform(.52,1.44)])
        if seed.random()<.055 and not golf.contains(p):bushes.append([x,y,seed.uniform(.57,1.36)])
for r in roads:
    line=LineString(r['pts'])
    if line.distance(Point(-40,-80))>342:continue
    for i in range(int(line.length*.42)):
        s=seed.uniform(0,line.length-.15);u=line.interpolate(s);v=line.interpolate(s+.12)
        delta=math.atan2(v.y-u.y,v.x-u.x)+seed.choice([pi*.5,-pi*.5])
        dist=r['width']*.5+seed.uniform(-.44,.56)
        x=u.x+cos(delta)*dist;y=u.y+sin(delta)*dist;p=Point(x,y)
        if p.distance(lake)<1:continue
        z=.027 if side.contains(p) else .004
        if side.contains(p) or paths.contains(p) or asph.contains(p):
            leaves.append([round(x,3),round(y,3),z,round(delta,3)])
        dist=r['width']*.5+r['sidewalk']+.69
        x=u.x+cos(delta)*dist;y=u.y+sin(delta)*dist;p=Point(x,y)
        if field.contains(p):
            if (r['width']<3.3 and seed.random()<.53) or seed.random()<.04:flowers.append([x,y,.82])
            plants.append([x,y,seed.uniform(.32,.88)])
for x0,y0 in [(-178,-121),(-190,-98),(40,-56),(-59,-17),(-153,-230)]:
    for _ in range(150):
        x=x0+seed.uniform(-12,12);y=y0+seed.uniform(-18,18)
        if field.contains(Point(x,y)):plants.append([x,y,seed.uniform(.47,1.32)])
out.update(plants=plants,bushes=bushes,flowers=flowers,leaves=leaves)
print({k:len(v) for k,v in out.items()})
json.dump(out,open(root/'geo'/'terrain.json','w'),ensure_ascii=False,separators=(',',':'))
