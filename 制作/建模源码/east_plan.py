"""East campus. Local metric XY from OSM way geometry, aligned with the main site.
No external geometry library is needed for use inside Blender. Running this file
directly under the project Python audits the resulting plan with Shapely.
The raw 2026 OSM extracts and earlier east.json remain unchanged.
"""
from pathlib import Path
from math import sin,cos,radians,pi
from functools import lru_cache
import ast,json
BASE=Path(__file__).resolve().parent
ORIGIN=(116.33689695,39.95047325)
SX=111319.49*cos(radians(ORIGIN[1]));SY=111132.92
TRACK=(353.45,-439.75,6.94)
HOOPS=(362.84,-542.91,4.19)
GATE=(378.91,-712.91,-24.42)
WEST=(198.22,-408.06,-82.85)
def xy(e):
    return (round((e['lon']-ORIGIN[0])*SX,3),round((e['lat']-ORIGIN[1])*SY,3))
@lru_cache(maxsize=1)
def load():
    items={}
    for file in ('osm','city','east_extra'):
        for e in json.load(open(BASE/'sources'/(file+'.json')))['elements']:
            t=(e['type'],e['id'])
            if t not in items or e.get('version',0)>=items[t].get('version',0):items[t]=e
    result={}
    for (kind,i),e in items.items():
        if kind=='node' and e.get('tags'):pts=[xy(e)]
        elif kind=='way':pts=[xy(items['node',n]) for n in e['nodes'] if ('node',n) in items]
        else:continue
        if pts:result[i]=dict(id=i,pts=pts,tags=e.get('tags',{}))
    return result
def footprint(i):return load()[i]['pts'][:-1]
def frame(pos,x,y):
    X,Y,deg=pos;a=radians(deg)
    return X+cos(a)*x-sin(a)*y,Y+sin(a)*x+cos(a)*y
def rectangle(pos,w,h):
    return [frame(pos,i*w*.5,j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
def road_records():
    specs=[(266297145,6.6),(421587941,4.28),(421587942,2.8),(421587943,3.5),
           (421588667,3.8),(540606515,3.8),(1017195514,2.15),(421587944,3.6),
           (421587945,3.6),(421587946,3.6),(421587947,4.3),(540606517,6.4)]
    result=[]
    for i,w in specs:
        pts=load()[i]['pts']
        if i==1017195514:
            # Narrow link between the court wall and dorm 5. OSM's centre line
            # touches the gym's south wall. Keep the two road junctions fixed.
            pts=[pts[0],(219.1,-463.47),(217.28,-435.61),(241.,-433.69),pts[-1]]
        result.append(dict(osmId=i,name='东区',pts=pts,width=w,sidewalk=1.1))
    return result
def keep_clear():
    a=42.195;r=46.73
    yield [frame(TRACK,r*cos(t*pi/64),s*a+r*sin(t*pi/64))
           for s,start in ((1,0),(-1,64)) for t in range(start,start+65)]
    for p,w,h in ((HOOPS,84.4,30.1),(GATE,35,14),(WEST,18,9),
                  ((215.19,-375.01,3.54),36,56),((438,-462,6.4),44,17)):
        yield rectangle(p,w,h)
    for x,y in [(-42,-63),(42,-63),(-42,63),(42,63)]:yield rectangle((*frame(TRACK,x,y),6.94),3,3)
    for p,q in [((327,-645),(420,-637)),((328,-668),(412,-661)),
                ((375,-691),(378,-664)),((383,-690),(418,-677))]:
        a,b=p;c,d=q
        yield [(a,b-1.9),(c,d-1.9),(c,d+1.9),(a,b+1.9)]
def audit():
    from shapely.geometry import Polygon,LineString,Point
    from shapely import union_all
    import itertools
    specs=ast.literal_eval(next(q for q in ast.parse((BASE/'east.py').read_text()).body if isinstance(q,ast.Assign) and q.targets[0].id=='buildings').value)
    buildings={n:Polygon(footprint(i) if i in (265006297,950001394) else rectangle((x,y,t),w,d)) for n,x,y,w,d,t,l,i in specs}
    roads={r['osmId']:LineString(r['pts']).buffer(.5*r['width']) for r in road_records()}
    border=Polygon(footprint(266297360));both=union_all(list(buildings.values())+list(roads.values()))
    print(len(specs),'buildings,',len(roads),'roads,',round(border.area,1),'m2 campus')
    for n,b in buildings.items():
        if not border.contains(b):print('out of bounds',n,b.difference(border).area)
        for i,p in roads.items():
            if p.intersection(b).area>.01:print('road overlap',n,i,round(p.intersection(b).area,2))
    for (n,b),(m,a) in itertools.combinations(buildings.items(),2):
        if a.intersection(b).area>.01:print('overlap',n,m,a.intersection(b).area)
    for i,p in enumerate(keep_clear()):
        if i in (0,1):
            print(['track','basketball'][i],'safety margin to next paved surface',round(Polygon(p).distance(both),2))
    trees=json.load(open(BASE/'sources/trees.json'))
    print('stem collisions',[(k,x,y) for k,x,y,z,s in trees if both.contains(Point(x,y)) and y<-342])
if __name__=='__main__':audit()
