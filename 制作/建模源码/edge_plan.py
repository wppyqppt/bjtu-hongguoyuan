"""Eastward view from the playing fields. All path vertices come from the local OSM extract.
Deck elevation, landscape planting, retaining walls and train choreography are visual estimates.
"""
import math,json,random
from pathlib import Path
from shapely import Polygon,Point,LineString,union_all,box,prepare,constrained_delaunay_triangles
import east_plan as ep
base=Path(__file__).resolve().parent
geo=base/'sources'/'geo'
def parts(g):
    if g.is_empty:return
    if hasattr(g,'geoms'):
        for q in g.geoms:yield from parts(q)
    else:yield g
def triangles(g):
    return [[[round(v,3) for v in pt]for pt in list(q.exterior.coords)[:3]]for q in constrained_delaunay_triangles(g.buffer(0)).geoms if q.area>.004]
def xy(a):return [round(k,4)for k in a.coords[0]]
def sample(g,step=8):
    n=max(1,math.ceil(g.length/step))
    return [xy(g.interpolate(j/n,normalized=True))for j in range(n+1)]
def margin():
    ways=ep.load();soil=json.loads((geo/'terrain.json').read_text())
    rng=random.Random(15468)
    area=box(558,-707,947,16)
    def line(i):
        return LineString(ways[i]['pts']).intersection(area)
    houses=union_all([Polygon(g).buffer(0) for g,h,i in soil['town']if len(g)>2]).intersection(area.buffer(28))
    streets=union_all([Polygon(g).buffer(0)for g in soil['street']+soil['side']+soil['roads']if len(g)>2]).intersection(area.buffer(20))
    viaduct=[line(i)for i in (122019975,122090416)]
    high=union_all(viaduct)
    yard=Polygon(ep.footprint(265943738)).buffer(0).intersection(area)
    river=line(941729553)
    riverbed=river.buffer(7.15,quad_segs=4)
    ground=[];ways_used=[]
    for i,d in ways.items():
        if d['tags'].get('railway')!='rail' or d['tags'].get('tunnel')or len(d['pts'])<2:continue
        for g in parts(line(i)):
            if g.geom_type!='LineString' or g.length<2:continue
            if g.distance(houses)<1.42:
                g=g.difference(houses.buffer(1.63))
            for seg in parts(g):
                if seg.geom_type!='LineString' or seg.length<3:continue
                ways_used.append(i);ground.append(seg)
    assert len(ground)>13
    road=line(200877422)
    trails=[line(i)for i in (1557758715,1557758716,1557758696)]
    greenway=union_all(trails)
    railbed=union_all(ground).buffer(1.97,quad_segs=3)
    buffer=union_all([houses.buffer(3.4),streets.buffer(2.26),railbed.buffer(3.68),yard.buffer(1.35),
                      riverbed.buffer(1.72),high.buffer(6.15),greenway.buffer(2.26)])
    park=area.difference(buffer).intersection(box(600,-660,898,-74));prepare(park)
    old={(round(x/5.6),round(y/5.6)) for k,x,y,z,s in json.loads((base/'sources/trees.json').read_text())}
    pts={}
    def tree(p,factor):
        if not park.contains(p):return
        cell=round(p.x/5.6),round(p.y/5.6)
        if cell in old:return
        if any((x-p.x)**2+(y-p.y)**2<21 for x,y,k,s in pts.values()):return
        kind=rng.choice(['槐']*6+['银杏','槭','松','槭'])
        pts[cell]=[round(p.x,3),round(p.y,3),kind,round(factor*rng.uniform(.704,1.138),4)]
        old.add(cell)
    for g,dist,step in [(road,8.9,8.4),(river,9.75,7.25),(river,14.42,8.31)]:
        for side in (-1,1):
            row=g.offset_curve(dist*side)
            for j in range(int(row.length/step)):
                tree(row.interpolate((j+.586+rng.uniform(-.15,.15))*step),.95)
    for _ in range(880):
        tree(Point(rng.uniform(606,758),rng.uniform(-628,-85)),.852)
    piers=[];north,south=viaduct
    for j in range(1,int(north.length/22.47)):
        p=north.interpolate(j*22.47);q=south.interpolate(south.project(p))
        mix=Point((p.x+q.x)/2,(p.y+q.y)/2)
        if streets.distance(mix)<2 or houses.distance(mix)<2 or river.distance(mix)<7.3:continue
        a=math.atan2(q.y-p.y,q.x-p.x)
        piers.append([*xy(mix),round(a,5)])
    # A six-car set on the elevated line covers a short section of the far background.
    origin=north.project(Point(705,-392))
    carriers=[]
    for j in range(6):
        car=[]
        for f in range(2880,2978):
            t=origin+(f-2928.5)*(10.8/24)+(2.5-j)*19.18
            a,b,c=[north.interpolate(t+s)for s in (-6.6,6.6,0)]
            mid=Point((a.x+b.x)*.5,(a.y+b.y)*.5)
            assert mid.distance(c)<.273,(f,j,mid.distance(c))
            car.append([*xy(mid),round(math.atan2(b.y-a.y,b.x-a.x),7)])
        carriers.append(car)
    skirt=river.buffer(7.64,quad_segs=4).difference(riverbed)
    return dict(credit='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright',
        origin_lon_lat=ep.ORIGIN,source='sources/city.json, east_extra.json, osm.json',
        way_ids=dict(viaduct=[122019975,122090416],rail=sorted(set(ways_used)),yard=265943738,
                     water=941729553,road=200877422,paths=[1557758715,1557758716,1557758696]),
        type='Background geometry only. Deck height, river width, foliage and car paths are art direction.',
        lines=[sample(g,9) for g in ground],water=triangles(riverbed.difference(streets.buffer(.2))),
        bank=triangles(skirt.difference(streets.buffer(.2))),railbed=triangles(railbed),
        yard=triangles(yard.difference(houses.buffer(.23))),walk=triangles(greenway.buffer(1.01).difference(streets)),
        overhead=[sample(g,5.54)for g in viaduct],piers=piers,cars=carriers,trees=list(pts.values()))
if __name__=='__main__':
    d=margin()
    print({k:len(v)for k,v in d.items() if isinstance(v,list)})
    (geo/'east_corridor.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
