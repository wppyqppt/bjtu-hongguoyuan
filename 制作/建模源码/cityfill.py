"""城市背景补绘 | 服务于航拍 01、07、36、38、43、45。

© OpenStreetMap contributors (ODbL), https://www.openstreetmap.org/copyright
输入为 sources/{city,osm,east_extra}.json 的西直门附近截取和本工程 terrain.json。
保留校园边界、道路和已有楼栋，补回校界缓冲区漏采的校外建筑。北侧铁科院用地
917379041 和试验专用线中心线按 OSM 布局。线路现状、材质、院落车位、树阵、
低层试验棚的位置与外观是艺术推演。未标高楼层以周围住宅尺度推估。
两栋轮廓 293130111、468464064 与既有路面相交，切去相交边并留出退界。
不联网，不修改任何输入数据。只重建时需要项目 Python 和 Shapely。
"""
import json,math,os,random,subprocess,sys
from pathlib import Path
from math import cos,sin,pi,hypot,atan2
BASE=Path(__file__).resolve().parent
def plan():
    from shapely import (Point,Polygon,LineString,box,union_all,prepare,constrained_delaunay_triangles,
                         orient_polygons,set_precision)
    import east_plan as ep
    O=ep.load()
    d=json.load(open(BASE/'sources/geo/terrain.json'))
    w=Polygon(json.load(open(BASE/'sources/layout.json'))['campus_polygon']).buffer(0)
    e=Polygon(ep.footprint(266297360)).buffer(0)
    study=box(-875,-784,890,741)
    active=union_all([box(-660,132,-145,506),box(99,-690,591,-164),box(-203,137,358,381)])
    avoid=union_all([w.buffer(1.45),e.buffer(1.44),Point(-139,-279).buffer(35),Point(378,-712).buffer(28),
                     Polygon(ep.rectangle((-448,74,12.3),103,191)),
                     Polygon(ep.rectangle((-373,116,12.3),91,122)),
                     *[Polygon(p).buffer(.8) for p in ep.keep_clear()]])
    campus=study.difference(avoid)
    town={i:Polygon(p).buffer(0) for p,h,i in d['town'] if len(p)>2}
    existing=union_all(list(town.values()))
    street=union_all([Polygon(p) for p in d['street']+d['roads']+d['side']])
    seed=random.Random(20261018)
    def line(id):return LineString(O[id]['pts'])
    def pts(l):return [[round(x,3),round(y,3)] for x,y in l.coords]
    def pieces(g,kind):
        if g.geom_type==kind and not g.is_empty:yield g
        elif hasattr(g,'geoms'):
            for m in g.geoms:yield from pieces(m,kind)
    def tri(g):
        g=set_precision(g.buffer(0),.02)
        return [pts(t.exterior)[:3] for t in constrained_delaunay_triangles(g).geoms if t.area>.005]
    rails=[109369285,109369287,266107058,266107062,266107063,741483404,1055214513]
    route=union_all([line(i) for i in rails])
    bare=union_all([existing.buffer(.85),street.buffer(.5),route.buffer(3.6),avoid])
    prepare(bare)
    blocks=[];foot=[]
    def store(i,a,n,kind=0):
        if not a.is_valid or a.geom_type!='Polygon' or a.area<60:return
        if bare.intersects(a) or not study.contains(a):return
        if any(a.distance(g)<1.7 for g in foot):return
        blocks.append([i,pts(orient_polygons(a).exterior)[:-1],n,kind])
        foot.append(a)
    for i,record in O.items():
        if i in town or 'building' not in record['tags'] or len(record['pts'])<4:continue
        g=Polygon(record['pts']).buffer(0)
        if not g.intersects(active) or g.area>6500:continue
        l=record['tags'].get('building:levels')
        if i in (468464064,293130111):g=g.difference(street.buffer(.8)).simplify(.22)
        n=int(l) if l and l.isdigit() else (13 if i in (468435304,468435305,468435306)
                                             else seed.choice([5,6,6,7]) if g.area>315 else 3)
        store(i,g,n)
    land=Polygon(ep.footprint(917379041)).buffer(0)
    for j,(x,y,q,u,v,h) in enumerate([
        (-454,217,7,64,19,8.4),(-381,239,6,48,16,10.1),(-455,264,5.4,47,17,8.8),
        (-538,254,5.3,62,23,11.6),(-556,284,5.3,59,9,5.1),(-375,295,6,61,12,6.6),
        (-488,194,7,27,9,4.65),(-332,369,4,14,51,9.8),(-554,382,5.3,50,12,6.3),
        (-352,414,4.6,38,12,8.1),(-227,375,5,46,13,11.4),(-488,395,5.1,29,11,5.1)]):
        g=Polygon(ep.rectangle((x,y,q),u,v))
        if land.contains(g):store(-1-j,g,h,1)
    allbuild=union_all([existing,*foot])
    free=campus.difference(union_all([street.buffer(.14),allbuild.buffer(.05)]))
    # Yard paving is kept away from the current road and campus meshes.
    route=route.intersection(free.buffer(-1.89))
    ballast=route.buffer(1.88,quad_segs=2)
    mask=free.difference(ballast)
    sub=land.intersection(box(-612,137,-300,396))
    pad=union_all([Polygon(ep.rectangle((x,y,deg),a,b)) for x,y,a,b,deg in
                   [(-451,235,83,100,6),(-537,260,77,52,5),(-379,255,66,84,6),
                    (-429,187,155,15,8.4),(-517,281,166,9,5.2),(-359,302,73,15,5)]])
    paved=pad.intersection(sub).intersection(mask)
    # Service access aprons and local drives, inferred from building and street orientation.
    alleys=[[(406,-338),(328,-346),(310,-343),(295,-320),(214,-327),(196,-328),(182,-338)],
            [(406,-338),(396,-271),(482,-276)],[(407,-332),(483,-325),(491,-294),(507,-283)],
            [(426,-366),(493,-355),(499,-336),(505,-305)],[(411,-412),(492,-399),(503,-396)],
            [(480,-427),(483,-408),(484,-387),(483,-325)],[(427,-496),(517,-489)],
            [(503,-487),(511,-603),(502,-627),(505,-695)],[(497,-531),(435,-539)],
            [(438,-572),(495,-564)],[(328,-346),(342,-305)],
            [(-581,142),(-592,224),(-490,235),(-405,240),(-336,249)],
            [(-534,162),(-520,168),(-500,173),(-451,180),(-404,186),(-376,196),(-350,209)],
            [(-569,227),(-567,185),(-548,148)], [(-483,230),(-479,204),(-417,211)],
            [(-414,252),(-408,218),(-365,225)], [(-500,292),(-577,283),(-581,240)],
            [(-495,234),(-490,202)], [(-346,238),(-357,271),(-373,308)],
            [(-318,328),(-215,332),(-197,343),(-90,367),(24,401),(90,411)]]
    courtyards=[]
    for p in list(town.values())+foot:
        if not active.intersects(p) or p.area>6000:continue
        courtyards.append(p.buffer(3.2,join_style='mitre',mitre_limit=1.18))
    apron=union_all([*courtyards,*[LineString(path).buffer(2.55,quad_segs=2) for path in alleys]])
    apron=apron.intersection(mask).difference(paved)
    # Preserve side paths as well as the site boundaries. Spatial cells avoid double planting.
    treemask=campus.difference(union_all([allbuild.buffer(3.68,quad_segs=3),
                            street.buffer(1.25,quad_segs=3),apron.buffer(.35,quad_segs=2),
                            paved,ballast.buffer(1.7,quad_segs=2)]))
    prepare(treemask)
    occupied=set();trees=[]
    def used(x,y):return (math.floor(x/5.8),math.floor(y/5.8))
    for k,x,y,z,s in json.load(open(BASE/'sources/trees.json')):occupied.add(used(x,y))
    def tree(x,y,g,s):
        cell=used(x,y)
        if cell in occupied or not treemask.contains(Point(x,y)):return
        trees.append([round(x,2),round(y,2),g,round(s,3)])
        occupied.add(cell)
    def avenue(a,b,k,step=6.8):
        n=int(math.dist(a,b)/step)
        for j in range(n):
            t=(j+.35)/n
            tree(a[0]*(1-t)+b[0]*t+seed.uniform(-.47,.47),a[1]*(1-t)+b[1]*t+seed.uniform(-.47,.47),
                 k if seed.random()<.81 else seed.choice('槭槐榆'),seed.uniform(.79,1.18))
    for a,b,k in [
          ((-578,133),(-521,145),'松'),((-514,155),(-294,202),'榆'),
          ((-516,160),(-292,207),'槭'),((-566,200),(-324,221),'槐'),
          ((-515,199),(-529,323),'榆'),((-602,289),(-321,314),'松'),
          ((-519,311),(-572,306),'榆'),((396,-335),(211,-340),'榆'),
          ((402,-330),(420,-485),'松'),((412,-340),(435,-501),'槐'),
          ((441,-488),(451,-706),'榆'),((437,-488),(445,-691),'槭'),
          ((413,-380),(489,-371),'榆'),((411,-403),(485,-394),'槐'),
          ((95,-323),(454,-167),'榆'),((123,-348),(464,-207),'槐'),
          ((477,-280),(520,-489),'榆'),((479,-274),(524,-482),'槭'),
          ((169,-325),(199,-518),'槐'),((93,-399),(141,-643),'松')]:
        avenue(a,b,k)
    for i in range(170):
        if len(trees)>=655:break
        if i%2:x,y=seed.uniform(-645,-229),seed.uniform(155,443)
        else:x,y=seed.uniform(145,525),seed.uniform(-610,-153)
        k=seed.choice('槐松榆榆槭槐松银')
        if k=='银':k='银杏'
        for j in range(seed.randint(5,13)):
            tree(x+seed.gauss(0,11),y+seed.gauss(0,12),k,seed.uniform(.72,1.23))
    for i in range(540):
        if len(trees)>=850:break
        x,y=seed.uniform(-810,694),seed.uniform(205,648)
        tree(x,y,seed.choice(['槐','槐','榆','槭','松','银杏']),seed.uniform(.81,1.28))
    # A few dark and silver parked cars complete the scale of the courtyards.
    bays=[]
    park=paved.union(apron).buffer(-.13);prepare(park)
    for x,y,r,s,n in [(-486,231,7,1,22),(-486,245,7,1,20),(-580,274,5,1,27),
                      (-400,275,5,1,24),(-397,282,5,1,23),(-451,278,6,1,14),
                      (227,-335,4,-1,18),(266,-310,6,1,30),(405,-335,6,-1,9),
                      (424,-325,7,-1,14),(-492,200,8,1,19),(-483,286,5,1,14)]:
        a=math.radians(r)
        for j in range(n):
            tx=x+2.74*j*cos(a);ty=y+2.74*j*sin(a)
            g=Polygon(ep.rectangle((tx,ty,r),2.49,4.93))
            if park.contains(g) and all(g.distance(other[0])>.15 for other in bays):
                bays.append([g,[tx,ty,a,s,seed.random()<.77]])
    return dict(blocks=blocks,route=[pts(l) for l in pieces(route,'LineString')],
                ballast=tri(ballast),apron=tri(apron),paved=tri(paved),trees=trees,
                bays=[q[1] for q in bays])
if __name__=='__main__':
    result=plan()
    if '--emit' in sys.argv:print(json.dumps(result,separators=(',',':')))
    else:
        print({k:len(v) for k,v in result.items()})
        print([s[0] for s in result['blocks']])
        print('Length of rail centre lines',round(sum(math.dist(p,q) for l in result['route'] for p,q in zip(l,l[1:]))))

def build():
    """Bake local OSM context into a small number of meshes and linked LOD trees."""
    from surface import Parts,mat,group,obj
    import bpy,grove
    exe=os.environ.get('BJTU_PYTHON',str(BASE/'.venv/bin/python'))
    env=os.environ.copy()
    for k in ('PYTHONHOME','PYTHONPATH','__PYVENV_LAUNCHER__'):env.pop(k,None)
    d=json.loads(subprocess.check_output([exe,__file__,'--emit'],cwd=BASE,env=env))
    rand=random.Random(19491001)
    r=rand.uniform
    prefix='街坊 | '
    def m(name,c,rough=.77,metal=0,noise=.15,scale=1.4):
        return mat(prefix+name,c,rough,metal,noise,scale,bump=.01)
    def colors(key,row,*pars):return [m(key+str(i),'#'+v,*pars) for i,v in enumerate(row.split())]
    ctx=group('BG | 北下关 · 铁科院 · 交大嘉园')
    ctx['Source']='© OpenStreetMap contributors (ODbL) · https://www.openstreetmap.org/copyright'
    ctx['校外补建轮廓']=' '.join(str(k) for k,p,h,t in d['blocks'] if k>0)
    ctx['退界修正']='293130111 468464064'
    ctx['北侧线路']='109369285 109369287 266107058 266107062 266107063 741483404 1055214513'
    ctx['注']='校外道路、校界及铁路主线依据 OSM。院落、厂棚、停车位、树木与层数为航拍推演。'
    drive=m('灰砖车道','#8f897e',.81,0,.24,.63)
    ground=m('场坪','#787873',.85,0,.3,.91)
    gravel=m('道床','#705f4c',.85,0,.34,7)
    rail=m('旧钢轨','#7d6556',.54,.52,.08)
    sleeper=m('旧枕木','#443e34',.82,0,.18)
    shells=colors('住宅','bba28b b4a490 b7ad9f bcaa97 cbb8a5 c9bca7 a9907a')
    gl=colors('窗玻璃','3e5261 475861 617584 667476 3f464d 757d7a',.29,.47,0)
    decks=colors('屋面','776f67 8a8378 8a837a 73685d',.81,.05,.26)
    metal=colors('试验棚','75828d 6e808a 65767a 8c9394 877b71 986355',.52,.28,.14,2.5)
    gray=m('混凝土','#a49e91',.74,.07,.24)
    off=m('压顶','#c4bbab',.62,.16,.1)
    dark=m('背光','#424643',.77,0,.12)
    plaster=m('赭红砖裙房','#985e48',.73,.04,.17)
    p=Parts();b=p.b
    for key,z,sub in [('apron',.027,drive),('paved',.028,ground),('ballast',.049,gravel)]:
        for tri in d[key]:
            (u,v),(x,y),(a,c)=tri
            f=(0,1,2) if (x-u)*(c-v)>(a-u)*(y-v) else (0,2,1)
            p.add([(a,c,z) for a,c in tri],[f],sub)
    p.end('校外 · 院落铺地与支路')
    for poly in d['route']:
        for (x,y),(u,v) in zip(poly,poly[1:]):
            L=hypot(u-x,v-y)
            if L<.04:continue
            a=atan2(v-y,u-x);X=cos(a);Y=sin(a)
            for side in (-.753,.753):
                b((x+u)*.5-Y*side,(y+v)*.5+X*side,.221,L+.036,.087,.136,rail,a)
            n=max(1,round(L/.715))
            for k in range(n):
                t=(k+.5)/n
                b(x+(u-x)*t,y+(v-y)*t,.102,.205,2.53,.112,sleeper,a)
    p.end('铁科院 · 试验专用线及岔线')
    for i,poly,n,kind in d['blocks']:
        skin=rand.choice(shells);shade=rand.choice(decks)
        if i in (468435304,468435305,468435306):skin=shells[4]
        h=n if kind else n*3.11+.34
        count=len(poly)
        q=[(x,y,z) for z in (-.11,h) for x,y in poly]
        p.add(q,[(j,(j+1)%count,(j+1)%count+count,j+count) for j in range(count)],skin)
        if not kind:
            p.add(q[count:],[tuple(range(count))],shade)
        else:
            # Gable roof with standing seams and translucent strips on the long test sheds.
            c=rand.choice(metal)
            (x,y),(u,v),(a,d1),(g,t)=poly
            near=((x+g)*.5,(y+t)*.5,h+1.54);far=((u+a)*.5,(v+d1)*.5,h+1.54)
            p.add(q[count:]+[near,far],[(0,1,5,4),(4,5,2,3)],c)
            p.add(q[count:]+[near,far],[(0,4,3),(1,2,5)],gray)
            angle=atan2(v-y,u-x)
            length=hypot(u-x,v-y)
            b((near[0]+far[0])*.5,(near[1]+far[1])*.5,h+1.55,length,.33,.16,gray,angle)
            for k in range(int(length/4.3)):
                f=(k+.5)*4.3/length
                pt=tuple(A*(1-f)+B*f for A,B in zip(near,far))
                for left,right in [((x,y,h),(u,v,h)),((g,t,h),(a,d1,h))]:
                    end=tuple(A*(1-f)+B*f for A,B in zip(left,right))
                    p.r(pt,end,.052,gray,4)
                    vv=[]
                    for ff,g1 in [(.31,.18),(.31,1.03),(.71,1.03),(.71,.18)]:
                        xx,yy,zz=[A*(1-ff)+B*ff for A,B in zip(pt,end)]
                        vv.append((xx+g1*cos(angle),yy+g1*sin(angle),zz+.021))
                    if left[0]==x:vv.reverse()
                    p.add(vv,[(0,1,2,3)],gl[2])
        for j,((x,y),(u,v)) in enumerate(zip(poly,poly[1:]+poly[:1])):
            a=atan2(v-y,u-x);X=cos(a);Y=sin(a);L=hypot(u-x,v-y)
            if L<.2:continue
            def front(s,z,depth=.062):return (x+s*X+Y*depth,y+s*Y-X*depth,z)
            def rect(s,z,w,h,mat,d=.058):
                p.add([front(s+ds,z+dz,d) for ds,dz in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]],[(0,1,2,3)],mat)
            if kind:
                b(*front(L/2,h-.12),L,.29,.32,gray,a)
                nn=max(1,round(L/5.9))
                for bay in range(nn):
                    s=(bay+.5)*L/nn
                    if j%2==1:
                        rect(s,min(h*.37,2.12),L/nn*.75,min(h*.74,4.24),dark)
                        rect(s,min(h*.37,2.1),L/nn*.68,min(h*.71,4.12),metal[1],.079)
                    else:
                        rect(s,h*.658,L/nn*.83,h*.332,gl[1])
                        b(*front(s,h*.658,.085),.093,.111,h*.347,gray,a)
                        b(*front(s-L/(nn*2),h*.49,.055),.22,.34,h*.98,gray,a)
            else:
                b(*front(L/2,h+.21,0),L+.074,.245,.522,off,a)
                rect(L/2,1.58,L,3.14,plaster,.03)
                if L<2.7:continue
                nx=max(1,round(L/3.5))
                for k in range(nx):
                    s=L*(k+.5)/nx
                    for floor in range(n):
                        z=1.81+3.11*floor
                        if not floor and k==nx//2:
                            rect(s,1.31,2.13,2.62,gl[0])
                            b(*front(s,2.72,.612),2.7,1.25,.201,off,a)
                        elif k%4==1 and j%2==0 and nx>6 and floor>0:
                            b(*front(s,z,.22),L/nx*.86,.53,2.15,off,a)
                            rect(s,z+.055,L/nx*.81,1.65,rand.choice(gl),.497)
                        else:rect(s,z,L/nx*.561,1.66,rand.choice(gl))
                if L>20 and len(poly)<=5:
                    for k in range(int(L/24)):
                        s=L*(k+.5)/int(L/24)
                        b(*front(s,h+1.02,-2.31),3.81,2.56,2.04,skin,a)
                        b(*front(s,h+2.079,-2.31),4.06,2.81,.149,gray,a)
                        rect(s,h-1.81,1.87,.48,gl[4],.078)
        o=p.end(('铁科院 · 试验棚 %02d'%(-i)) if kind else ('校外住宅 · OSM %d'%i))
        if kind:o['地块 OSM']=917379041;o['位置']='根据空地与试验线布置的艺术推演'
        else:o['OSM way']=i;o['楼层推估']=n
    finish=colors('车身','d1d0c9 262c35 484d4e 84776a 8e473c 3f4b59 e6e0d3 aeafb0',.31,.54,0)
    yellow=m('车位线','#d1c6a8',.79,.05,0)
    for x,y,a,s,on in d['bays']:
        b(x+cos(a)*1.21,y+sin(a)*1.21,.036,.086,4.67,.013,yellow,a)
        if not on:continue
        u=r(-.122,.122);v=r(-.17,.17)
        x+=cos(a)*u-sin(a)*v;y+=sin(a)*u+cos(a)*v
        a+=r(-.029,.029);paint=rand.choice(finish)
        b(x,y,.294,1.69,3.41,.536,dark,a)
        b(x,y,.735,1.83,4.379,.859,paint,a)
        b(x,y,1.295,1.62,2.73,.363,gl[0],a)
        b(x,y,1.491,1.54,2.03,.126,paint,a)
    p.end('路侧停车与车位线')
    # Reference existing linked background tree meshes so the trees add no mesh datablocks.
    for x,y,k,scale in d['trees']:
        pool=getattr(grove,'lib',{}).get(k+'远')
        if not pool:pool=[bpy.data.meshes.get(k+' | %02d'%j) for j in (8,9)]
        if not all(pool):continue
        o=obj('校外行道树 · '+k,rand.choice(pool),(x,y,0),(r(-.024,.024),r(-.024,.024),r(-pi,pi)))
        o.scale=(scale*r(.91,1.12),scale*r(.91,1.12),scale*r(.88,1.12))
    print('CITYFILL',len(ctx.objects),'objects,',len(d['blocks']),'buildings,',len(d['bays']),'parking spaces',flush=True)
