"""镜头 01 / 45 西北校外街坊。只增加一个独立集合，可随时关闭。

平面采用已有的 OSM 截取 © OpenStreetMap contributors (ODbL)
https://www.openstreetmap.org/copyright
sources/{city,osm,east_extra,north}.json、sources/geo/{terrain,north_scene}.json。
在摄影视域内为现存远景白模补窗间墙和屋顶设备。校外宅间路、树种、绿量、
天台构件及配色为艺术推演，农科院试验田与中财运动场留空或按图示范围着色。
所有高度和净距单位为米。只在重建时由工程 Python 计算一次平面，成片无需依赖。
"""
import json,math,os,random,sys,subprocess
from pathlib import Path
from math import sin,cos,atan2,hypot,tau,pi
BASE=Path(__file__).resolve().parent
GROUP='BG | 西北 · 院落与林带'
def footprints():
    """Read the actual roof planes, including the procedural fringe after district.retire()."""
    import bpy
    out=[]
    for o in bpy.data.collections['BG | 北京 · 天际线'].all_objects:
        if o.type!='MESH':continue
        q=o.data;v=q.vertices
        slots={i for i,m in enumerate(q.materials) if m.name=='远景 | 沥青'}
        for f in q.polygons:
            if f.material_index not in slots:continue
            pts=[o.matrix_world@v[j].co for j in f.vertices]
            poly=[[round(x,3),round(y,3)] for x,y,h in pts]
            if min(y for x,y in poly)>2270 or max(y for x,y in poly)<-175 or min(x for x,y in poly)>1250:continue
            wall=q.materials[q.polygons[f.index-1].material_index].name
            band=f.index+1<len(q.polygons) and '玻璃' in q.materials[q.polygons[f.index+1].material_index].name
            out.append([o.name,f.index,round(pts[0].z,3),poly,wall,band])
    return out

def plan(saved):
    import shapely as sh
    from shapely import Polygon,Point,LineString,box,union_all
    from shapely.ops import nearest_points
    import cityfill,east_plan as ep
    r=random.Random(19510908);U=r.uniform
    d=json.loads((BASE/'sources/geo/terrain.json').read_text())
    n=json.loads((BASE/'sources/geo/north_scene.json').read_text())
    o=ep.load();c=cityfill.plan()
    # Envelope of the opening jib and reverse crane. Includes extra width for long shadows.
    frame=Polygon([(-2830,568),(-958,-118),(-548,-63),(-401,40),(-146,73),
                   (152,144),(374,406),(685,1100),(-2260,1127),(-2797,951)])
    fringe=frame.buffer(110)
    campus=union_all([Polygon(json.loads((BASE/'sources/layout.json').read_text())['campus_polygon']).buffer(14),
         Polygon(ep.footprint(266297360)).buffer(16),
         Polygon(ep.rectangle((-448,74,12.3),111,201)),Polygon(ep.rectangle((-373,116,12.3),97,130)),
         *[Polygon(p).buffer(8)for p in ep.keep_clear()]])
    select=frame.difference(campus)
    sh.prepare(fringe);sh.prepare(select)
    def parts(a):
        if a.is_empty:return
        if a.geom_type=='Polygon':yield a
        elif hasattr(a,'geoms'):
            for p in a.geoms:yield from parts(p)
    def ring(g):return [(round(x,3),round(y,3))for x,y in g.exterior.coords[:-1]]
    def triangles(g):
        q=sh.set_precision(g.buffer(0),.032)
        return [ring(e) for e in sh.constrained_delaunay_triangles(q).geoms if e.area>.018]
    def crop(seq):
        return [Polygon(p).buffer(0)for p in seq if len(p)>=3 and max(y for x,y in p)>-136
                and min(x for x,y in p)<759 and max(x for x,y in p)>-2891 and min(y for x,y in p)<1230]
    a=[Polygon(p).buffer(0)for _,_,h,p,_,_ in saved]
    b=crop([p for _,h,p in n['buildings']]+[p for _,p,_,_ in c['blocks']])
    roofs=union_all(a+b)
    street=union_all(crop(d['street']+d['side']+d['roads']+d['paths']+d['plaza']))
    # The second district's generated streets start at y=893.
    road_n=union_all([LineString(path).buffer(w*.5,quad_segs=2)for w,path in n['roads'] if len(path)>1]).intersection(box(-3200,888,870,1400))
    drives=union_all([street,road_n])
    older=union_all(crop(c['paved']+c['apron']+c['ballast']))
    fixed=[];sport=[];pitches=[];field=[];avenues=[]
    for i,q in o.items():
        t=q['tags'];p=q['pts']
        if len(p)<2:continue
        line=LineString(p)
        if not fringe.intersects(line):continue
        if 'railway' in t and t.get('tunnel')!='yes':fixed.append(line.buffer(5.2,quad_segs=2))
        if t.get('natural')=='tree_row':avenues.append(line)
        if len(p)<4:continue
        if t.get('leisure') in ['pitch','stadium','track','swimming_pool']:
            sport.append(Polygon(p).buffer(0))
            if t['leisure']=='pitch':pitches.append(sport[-1])
        if t.get('landuse')=='farmland':field.append(Polygon(p).buffer(0))
        if t.get('natural')=='water':fixed.append(Polygon(p).buffer(1.5))
        if 'building'in t:fixed.append(Polygon(p).buffer(.7))
    # Buildings + railways + athletic grounds + mapped experimental fields all remain free of trees.
    keep=union_all([roofs,older,*sport,*fixed,*field])
    free=select.difference(union_all([keep.buffer(.22,quad_segs=2),drives.buffer(.19,quad_segs=2)]))
    # Low-key circulation tracing occupied parcels. No new facades beyond the source masses.
    apron=[];paths=[];promenades=[];roofsets=[]
    others=sh.STRtree(a+b)
    for j,g in enumerate(a):
        if not select.contains(g) or g.geom_type!='Polygon' or g.area<53:continue
        rec=saved[j];name,idx,h,p,wall,band=rec
        x,y=g.centroid.coords[0]
        if h<4:continue
        boundary=g.buffer(U(3.1,5.65),join_style='mitre',mitre_limit=1.19)
        apron.append(boundary)
        if g.area>380:
            near,far=nearest_points(g,drives)
            if 4<near.distance(far)<112:
                lane=LineString([near,far])
                paths.append(lane.buffer(U(1.6,2.7),quad_segs=2));promenades.append(lane)
        # The original builder emits one glass ribbon per floor outside the detailed envelope.
        # Disregard the occasional overlapping mass in the old procedural skyline.
        far=(x<-1430 or y>1010)
        if any(j!=k and [*a,*b][k].intersects(g) for k in others.query(g)):continue
        if not wall.startswith('远景 | 建筑'):continue
        if not band and not far:continue
        poly=ring(sh.orient_polygons(g))
        edges=[];caps=[]
        for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1]):
            L=hypot(X-x,Y-y)
            if L<3.9 or L>170:continue
            A=(X-x)/L;B=(Y-y)/L
            # Faces looking south or east towards the camera. Skip blind party walls.
            if A<-.6 or (B<-.7 and A<-.15):continue
            if not select.contains(LineString([(x,y),(X,Y)]).buffer(.33)):continue
            edges.append((x,y,atan2(B,A),L))
        if not edges:continue
        edges.sort(key=lambda z:-z[-1])
        # Rooftop rooms aligned to their longest supporting wall. Strict containment.
        for x,y,ang,L in edges[:2]:
            if L<15:continue
            A=cos(ang);B=sin(ang)
            for k in range(max(1,round(L/30))):
                delta=(k+U(.34,.66))*L/max(1,round(L/30))
                inset=U(3.85,7.3)
                X=x+A*delta-B*inset;Y=y+B*delta+A*inset
                w=U(4.4,7.6);t=U(3.1,5.2);H=U(2.0,3.7)
                q=Polygon(ep.rectangle((X,Y,math.degrees(ang)),w+.8,t+.8))
                if g.contains(q) and all(not q.intersects(other[0])for other in caps):
                    caps.append((q,[X,Y,ang,w,t,H]))
        roofsets.append([h,poly,wall,band,edges,[q for _,q in caps]])
    # Plausible service drives where the pre-existing local road layer has no detail.
    for pts,w in [
        ([(-1670,-3),(-1648,264),(-1334,279),(-1036,304)],5.6),
        ([(-1510,5),(-1477,320),(-1462,565)],5.6),
        ([(-1277,12),(-1244,266),(-1240,349),(-1254,580)],6.4),
        ([(-1660,422),(-1496,430),(-1324,446),(-1162,443),(-1047,443)],5.2),
        ([(-1653,121),(-1476,133),(-1266,148),(-1062,156)],4.8),
        ([(-2244,403),(-1916,420),(-1670,444)],6.0),
        ([(-2172,132),(-2151,592),(-2129,790),(-2112,981)],7.2),
        ([(-2067,295),(-1854,294),(-1666,313)],5.4),
        ([(-1880,60),(-1863,450),(-1839,806),(-1822,913)],6.6),
        ([(-1994,599),(-1702,612)],5.2),
        ([(-1474,588),(-1446,851)],4.7),
        ([(-1083,620),(-1512,605),(-1674,590)],5.2),
        ([(-921,417),(-921,492),(-892,550),(-761,561),(-669,570)],4.8),
        ([(-834,425),(-829,544),(-836,619)],5.1),
        ([(-535,686),(-534,790),(-568,858),(-574,985)],4.1),
        ([(-489,688),(-471,783),(-454,881)],4.8),
        ([(-699,721),(-541,750),(-443,746)],4.6),
        ([(-604,92),(-570,173),(-543,286)],4.6),
        ([(-756,197),(-903,219),(-963,221)],4.3),
        ([(309,728),(361,887),(414,936),(507,943)],6.4)]:
        l=LineString(pts);paths.append(l.buffer(w/2,quad_segs=2));promenades.append(l)
    paving=union_all(apron).intersection(free)
    lanes=union_all(paths).intersection(free).difference(paving)
    infill=union_all([paving,lanes])
    for i,q in o.items():
        t=q['tags'];p=q['pts']
        if len(p)<2 or t.get('highway') not in ('secondary','tertiary','primary','residential','unclassified'):continue
        l=LineString(p)
        if not l.intersects(frame):continue
        offset=dict(secondary=13,tertiary=9,primary=20,residential=6.6,unclassified=6.8)[t['highway']]
        for s in (-1,1):avenues.extend(sh.get_parts(l.offset_curve(s*offset)))
    k0=union_all([roofs,*fixed,campus]);k1=union_all([infill,older,drives,*sport,*field])
    dry=select.difference(union_all([k0.buffer(3.2,quad_segs=2),k1.buffer(.72,quad_segs=2)]))
    deep=dry.difference(k0.buffer(5.8,quad_segs=2))
    sh.prepare(dry);sh.prepare(deep)
    # Keep irregular root spacing in courtyards. The crown envelope is capped to measured clearance.
    cells={};trees=[]
    def occupy(x,y,r):
        cells.setdefault((math.floor(x/8),math.floor(y/8)),[]).append((x,y,r))
    for _,x,y,z,s in json.loads((BASE/'sources/trees.json').read_text()):occupy(x,y,4.55*s)
    for x,y,k,s in c['trees']:occupy(x,y,4.65*s)
    for x,y in n['trees']:occupy(x,y,7.35)
    def plant(x,y,k,height):
        if not sh.contains_xy(dry,x,y):return
        radius=min(5.44 if sh.contains_xy(deep,x,y) else 2.96,height*U(.29,.455) if k!=2 else height*U(.178,.255))
        a=math.floor(x/8);b=math.floor(y/8)
        for u in range(a-2,a+3):
            for v in range(b-2,b+3):
                for X,Y,D in cells.get((u,v),()):
                    if (X-x)**2+(Y-y)**2<(max(4.5,(radius+D)*.86))**2:return
        occupy(x,y,radius)
        trees.append((round(x,2),round(y,2),round(height,2),round(radius,2),k))
    for l in avenues+[p.offset_curve(s*5.55) for p in promenades for s in (-1,1)]:
        l=l.intersection(frame)
        if l.is_empty:continue
        k=r.choice([0,0,1,2,3,1]);step=U(7.3,10.5);m=U(9.5,13.5)
        for j in range(round(l.length/step)):
            if r.random()<.14:continue
            p=l.interpolate((j+.44)*step)
            plant(p.x+U(-.7,.7),p.y+U(-.7,.7),k if r.random()<.89 else 0,U(.85,1.14)*m)
    for _ in range(2190):
        x=U(-2660,590);y=U(-68,1060)
        if not sh.contains_xy(select,x,y):continue
        k=r.choice([0,0,0,0,1,1,2,3,4]);height=U(8.3,15.1)
        length=U(7,23);width=U(5,13)
        for j in range(r.randint(6,16)):
            plant(r.gauss(x,length),r.gauss(y,width),k if r.random()<.8 else 0,U(.74,1.15)*height)
    # Actual playing fields and research plots as inset colours. No campus ground is replaced.
    site=select.difference(union_all([roofs.buffer(.5),drives,older]))
    turf=union_all(sport).intersection(site)
    greens=union_all(pitches).intersection(turf)
    brown=turf.difference(greens)
    crops=union_all(field).intersection(site)
    # Keep the adopted off-campus additions clear of surveyed campus vegetation,
    # including trees relocated out of buildings. Do this after placement so that
    # the rest of the approved street rhythm stays exactly the same.
    import numpy as np
    planted=json.loads((BASE/'_archive/horizons/arbor_limits.json').read_text())
    entries=np.array(list(planted['records'].values()),dtype=np.float64)
    near=sh.points(entries[:,:2]);q0=sh.STRtree(near)
    new=np.array(trees);cover=sh.points(new[:,:2])
    distances=new[:,3]*1.034+np.max(entries[:,2])+1.0
    i,j=q0.query(cover,predicate='dwithin',distance=distances)
    sep=np.linalg.norm(new[i,:2]-entries[j,:2],axis=1)-new[i,3]*1.034-entries[j,2]
    rejected=set(i[sep<.67])
    trees=[e for i,e in enumerate(trees) if i not in rejected]
    selected=q0.query(infill,predicate='dwithin',distance=1.71)
    if len(selected):
        # Generous tree pits confined to the new hardscape.
        wells=sh.union_all(sh.buffer(near[selected],1.47,quad_segs=3))
        paving=paving.difference(wells)
        lanes=lanes.difference(wells)
        infill=union_all((paving,lanes))
    stats=dict(trees=len(trees),roofs=len(roofsets),rooms=sum(len(v[-1]) for v in roofsets),
        paving_m2=round(infill.area),sports_m2=round(turf.area),west_exclusion_m=14,kept_clear=len(rejected),existing_root_checks=len(entries),updated_root_checks=len(planted['transplanted']))
    return dict(pad=triangles(paving),paths=triangles(lanes),pitches=triangles(greens),
             track=triangles(brown),farmland=triangles(crops),trees=trees,roofsets=roofsets,stats=stats)

if __name__=='__main__' and '--emit' in sys.argv:
    print(json.dumps(plan(json.load(sys.stdin)),separators=(',',':')))

def close_ribbons(facade,windows,accents,masses):
    """Recover the existing rows from Blender. Both distant blocks and the
    northern OSM skyline have ribbon glazing. Break only genuinely long runs
    on visible elevations into bays; detailed and already treated walls stay.
    Each pier sits 36–47 mm in front of its strip. No pre-existing mesh is edited.
    """
    import bpy
    from collections import defaultdict
    from mathutils import Matrix
    r=random.Random(19810910)
    previous=set()
    def signature(x,y,X,Y):return tuple(round(v)for v in (x,y,X,Y))
    for h,poly,wall,band,edges,rooms in masses:
        if not band:continue
        for x,y,q,L in edges:
            A=cos(q);B=sin(q)
            # Trim follows the width of the glazing in geo.city.
            previous.add(signature(x+A+.065*B,y+B-.065*A,x+(L-1)*A+.065*B,y+(L-1)*B-.065*A))
    # Strips originating from separate passes have different inset and wall materials.
    group=bpy.data.collections['BG | 北京 · 天际线']
    hosts=list(group.all_objects)+[bpy.data.objects['北望 · 街坊及天际线']]
    count=0;piers=0;blocks=0
    for obj in hosts:
        if obj.type!='MESH':continue
        assert obj.matrix_world==Matrix.Identity(4)
        me=obj.data;verts=me.vertices
        wall={i:m for i,m in enumerate(me.materials) if m.name.startswith(('远景 | 建筑','北望 · 墙体'))}
        ribbon={i:m for i,m in enumerate(me.materials) if m.name.startswith(('远景 | 玻璃','北望 · 窗影'))}
        if not (wall and ribbon):continue
        runs=defaultdict(list);skin=None;isnorth=obj.name.startswith('北望')
        for f in me.polygons:
            if f.material_index in wall:skin=wall[f.material_index]
            if f.material_index not in ribbon or skin is None or f.loop_total!=4:continue
            u,v,w,t=[verts[k].co for k in f.vertices]
            length=hypot(v.x-u.x,v.y-u.y)
            if length<5.5 or length>168:continue
            A=(v.x-u.x)/length;B=(v.y-u.y)/length
            if A<-.87:continue
            if abs(u.z-v.z)>.002 or abs(t.z-w.z)>.002 or t.z-u.z<.43:continue
            if abs(u.x-t.x)+abs(u.y-t.y)+abs(v.x-w.x)+abs(v.y-w.y)>.003:continue
            x=.5*(u.x+v.x);y=.5*(u.y+v.y)
            if x>916 or x<-2470 or y>1900 or y<120:continue
            if min(u.y,v.y)<689 and max(u.x,v.x)>-811:continue
            if not isnorth and signature(u.x,u.y,v.x,v.y)in previous:continue
            runs[(u.x,u.y,v.x,v.y,skin)].append((u.z,t.z))
        if runs:blocks+=1
        for (x,y,X,Y,skin),levels in runs.items():
            L=hypot(X-x,Y-y);A=(X-x)/L;B=(Y-y)/L
            count+=1
            turns=max(2,round((L+1.84)/(r.uniform(3.87,5.24) if isnorth else r.uniform(3.27,4.02))))
            bay=(L+1.84)/turns
            base=min(z for z,_ in levels)-.072;top=max(z for _,z in levels)+.072
            width=bay*r.uniform(.211,.337);repeat=r.choice([3,4,5,6])
            tone=r.choice(accents);shift=r.uniform(.036,.047)
            def face(a,b,z,t,d,m):
                facade.add([(x+A*j+B*d,y+B*j-A*d,k)for j,k in ((a,z),(b,z),(b,t),(a,t))],[(0,1,2,3)],m)
            for i in range(1,turns):
                m=i*bay-.92
                accent=not i%repeat
                w=width*(1.81 if accent else 1.)
                face(m-w*.5,m+w*.5,base,top,shift,tone if accent else skin)
                piers+=1
            if L>12 and len(levels)>=3:
                for z,t in levels:
                    # Tonal breaks divide long sunlit runs. Cast the same silhouette
                    # as the original window, under the new piers.
                    if r.random()<.8:
                        i=r.randrange(1,turns-1)
                        m=(i+.5)*bay-.92
                        w=bay*.61
                        face(m-w*.5,m+w*.5,z+.04,t-.04,shift*.5,r.choice(windows))
    return dict(extended_street_blocks=blocks,extended_elevations=count,extended_piers=piers)

def build():
    """Non-destructive dressing pass. All new geometry belongs to one removable collection."""
    import bpy
    from surface import Parts,mat,group
    old=bpy.data.collections.get(GROUP)
    if old:
        if old.get('完成') and len(old.objects)==4:return old
        raise RuntimeError('西北街坊集合不完整，请先核对现有工程')
    env=os.environ.copy()
    for k in ('PYTHONHOME','PYTHONPATH','__PYVENV_LAUNCHER__'):env.pop(k,None)
    env.update(PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    exe=os.getenv('BJTU_PYTHON',str(BASE/'.venv/bin/python'))
    d=json.loads(subprocess.check_output([exe,__file__,'--emit'],cwd=BASE,env=env,input=json.dumps(footprints()).encode()))
    rand=random.Random(19960910);U=rand.uniform;pick=rand.choice
    g=group(GROUP)
    def colors(key,row,rough=.82,metal=0,noise=0):
        return [mat('西北 · '+key+str(i),'#'+v,rough,metal,noise,.142,bump=0)for i,v in enumerate(row.split())]
    # Hardscape laid exclusively on existing lawn; no alteration to any campus surface.
    p=Parts()
    for key,col,z in [('pad','89857e',.024),('paths','696762',.025),
                    ('pitches','4e6349',.024),('track','955d4c',.024),('farmland','796d43',.022)]:
        m=colors('铺地 '+key,col,.86,0,.27)[0]
        for tri in d[key]:
            (x,y),(u,v),(a,b)=tri
            p.add([(x,y,z)for x,y in tri],[(0,1,2) if (u-x)*(b-y)>(a-x)*(v-y) else (0,2,1)],m)
    plant=p.end('西北 · 里巷与场院')
    # Each slab is closed by its own perimeter skirt. Detailed neighbouring buildings stay intact.
    decks=colors('防水层','7f7467 68696a 876f62 767269 635e58 69727a 958778 806357',.79,.08,.21)
    caps=colors('砂浆','b7a794 928476 887b71 9e8c80 a9a39a a39888',.85)
    window=colors('背光窗','414e59 596370 657077 4c5153 737678 4b5966',.43,.31)
    bright=colors('泛水','c1b59c a9a093 98978c 998c82',.65,.17)
    dark=colors('风道','484846 655f5a',.64,.18)
    facade=Parts()
    for h,poly,wall,band,edges,rooms in d['roofsets']:
        m=bpy.data.materials[wall];rim=pick(bright);n=len(poly);top=h+.145
        pts=[(x,y,z)for z in (h,top)for x,y in poly]
        p.add(pts,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],rim)
        p.add(pts[n:],[tuple(range(n))],pick(decks))
        for X,Y,ang,w,t,H in rooms:
            p.b(X,Y,top+H*.5,w,t,H,pick(caps),ang)
            p.b(X,Y,top+H+.10,w+.24,t+.25,.20,rim,ang)
            if rand.random()<.66:
                p.b(X,Y,top+H+.54,w*.38,t*.48,.68,pick(dark),ang)
        tint=pick(window);accent=pick(caps)
        for x,y,q,L in edges:
            A=cos(q);B=sin(q)
            if L>12:
                p.b(x+A*L*.5-B*.15,y+B*L*.5+A*.15,top+.22,L-.33,.24,.44,rim,q)
            count=max(1,round(L/U(3.05,3.84)));floors=max(1,round(h/3.32))
            bay=L/count;storey=h/floors
            def pane(lo,hi,b,t,depth,paint):
                facade.add([(x+A*z+B*depth,y+B*z-A*depth,w)for z,w in [(lo,b),(hi,b),(hi,t),(lo,t)]],[(0,1,2,3)],paint)
            if band:
                # Existing full-width glazing sits 65 mm off the wall. Restore masonry piers.
                frequency=pick([3,4,5,6]);divider=U(.29,.48)*bay
                for i in range(1,count):
                    mid=i*bay;feature=i%frequency==0;w=divider*(1.27 if feature else 1)
                    pane(mid-w*.5,mid+w*.5,.14,h-.11,.102,accent if feature else m)
                    if feature and L>18:
                        # Recessed stairwell panes and projecting sills anchor the vertical rhythm.
                        for j in range(floors):
                            z=(j+.47)*storey
                            pane(mid-.28,mid+.28,z-.61,z+.61,.137,tint)
                for j in range(floors):
                    for i in range(count):
                        if rand.random()>.19:continue
                        mid=(i+.5)*bay;w=min(.56*bay,1.68)
                        if mid-w*.5<1.03 or mid+w*.5>L-1.03:continue
                        z=(j+.52)*storey
                        pane(mid-w*.5,mid+w*.5,z-.72,z+.72,.082,pick(window))
            else:
                # Plain farthest proxies: retain their dimensions and add small window reveals.
                for i in range(count):
                    mid=(i+.5)*bay;w=bay*U(.42,.68)
                    for j in range(floors):
                        z=(j+.52)*storey
                        pane(mid-w*.5,mid+w*.5,z-.77,z+.77,.061,tint if rand.random()<.7 else pick(window))
    roof=p.end('西北 · 屋面与小机房')
    d['stats'].update(close_ribbons(facade,window,caps,d['roofsets']))
    wall=facade.end('西北 · 窗间墙与窗影')
    # Five botanical profiles, muted at distance so the campus remains the visual centre.
    trunk=colors('树皮','4d4437',.95)[0]
    low=colors('林下','373e28 46462d 40432c 4b3925 354332',.93)
    high=[colors('秋林'+str(i)+'·',row,.91)for i,row in enumerate([
        '525b32 616035 626339 515333 4e5730 535331',
        '806633 796233 6e6332 716037 666334 8a712e',
        '555e35 5f6032 465232 625c2f 6a6029',
        '794728 865632 85512b 734b2f 8b6535',
        '3b4735 374332 424e37 495133 374436'])]
    profile=random.Random(19780928)
    for x,y,h,r,k in d['trees']:
        # Larger crowns in the nearer street layer, simpler silhouettes at the edge.
        count=6 if x>-1020 and y<875 else 5 if x>-1610 else 4
        q=U(0,tau);width=U(.74,.99);base=U(.24,.34) if k!=4 else .2
        peak=U(.56,.67) if k not in (2,4) else U(.41,.51)
        # Maintain the radius cap from the clearance calculation. The angle of the
        # shoulder varies across street species. Broad crowns finish on an off-centre
        # high ring, while sparse pines retain a taper and poplar crowns stay narrow.
        if k==4:rings=[(.96,base+.096),(.78,.594),(.43,.803)]
        elif k==2:rings=[(.69,base+.015),(1.,peak+.048),(.64,.866)]
        else:
            shoulder=profile.uniform(.861,.933)
            rings=[(.77,base+.05),(1.,peak), (profile.uniform(.63,.87),shoulder)]
        
        col=pick(high[k]);shade=low[k];verts=[];polys=[];a=cos(q);b=sin(q)
        # A low-sided trunk is sufficient in the 0.4–1.9 pixel/m portion of the image.
        tr=[(x+.176*cos(q+tau*j/3),y+.176*sin(q+tau*j/3),z)for z in (-.065,h*(base+.08))for j in range(3)]
        p.add(tr,[(0,1,4,3),(1,2,5,4),(2,0,3,5)],trunk)
        for z,(rad,level) in enumerate(rings):
            for j in range(count):
                theta=tau*j/count+.32*(z%2)+U(-.11,.11)
                R=r*rad*U(.84,1.034)
                u=R*cos(theta);v=R*width*sin(theta)
                verts.append((x+u*a-v*b,y+u*b+v*a,h*(level+U(-.039,.039))))
        cap=len(verts)
        verts.extend([(x+r*U(-.214,.214),y+r*U(-.214,.214),h),(x,y,h*(base-.12))])
        for m in range(len(rings)-1):
            j=m*count
            for i in range(count):
                v=(i+1)%count
                polys.append((j+i,j+v,j+v+count,j+i+count))
        for i in range(count):
            v=(i+1)%count
            polys.append((cap-count+i,cap-count+v,cap))
        p.add(verts,polys+[(i,cap+1,(i+1)%count)for i in range(count)],col)
        p.idx[-count:]=[p.mats.setdefault(shade,len(p.mats))]*count
    trees=p.end('西北 · 槐杨杂木林')
    trees.data.polygons.foreach_set('use_smooth',[True]*len(trees.data.polygons))
    stats=d['stats']
    stats.update(objects=len(g.objects),faces=sum(len(o.data.polygons)for o in g.objects),
                 vertices=sum(len(o.data.vertices)for o in g.objects))
    g['来源']='© OpenStreetMap contributors · ODbL | sources/{city,osm,east_extra,north}.json'
    g['推演']='既有远景体块上补窗间墙、屋面与机房，院路与林木为校外环境推演。'
    g['统计']=json.dumps(stats,sort_keys=True)
    g['完成']=True
    print('HORIZON',stats,flush=True)
    return g
