from surface import *
import json
import east_plan as ep
data=ep.load()
rng=random.Random(1986)
# name, x, y, width, depth, azimuth, floors, OSM source. OSM way outlines
# take priority over competing labels on the international student guide.
# The dining hall and technology centre use their original concave footprints.
buildings=[
('东区食堂',263.90,-377.8,57.36,45.52,-40.76,2,265006297),
('东区体育馆',219.95,-423.25,37.70,20.20,3.07,1,265006298),
('东五公寓',259.07,-442.43,66.68,15.95,4.45,6,421408341),
('东四公寓',268.97,-474.60,51.86,17.30,4.98,6,421408343),
('东三公寓',271.13,-510.83,54.49,13.53,3.82,3,421408345),
('东二公寓',273.79,-545.50,53.67,14.18,3.16,3,421408347),
('东一公寓',275.95,-577.58,53.69,13.51,3.38,3,421408349),
('东教三楼',277.96,-611.79,50.57,18.21,3.71,3,421408354),
('东区图书馆',446.2,-437,29,11.2,5.9,4,1678269088),
('东区机房',478.1,-454.6,10.6,23.6,7.3,3,1678269081),
('东教一楼',372.51,-617.09,99.01,24.28,3.95,6,421408356),
('东教二楼',367.25,-574.3,98.65,17.71,4.79,3,421408351),
('科教大楼',283.46,-660.44,55.91,35.15,-2.42,6,950001394),
('继续教育',376.33,-652.41,52.79,12.14,4.3,4,950001395),
('培训中心',423.4,-438.9,13.4,10.4,5.9,3,None),
('西侧配套北',223.6,-485,10,33,5.5,2,None),
('西侧配套中',229.2,-531.5,10,33,5.5,3,None),
('西侧配套南',233.6,-575,10,39,5.5,3,None),
('西侧服务楼',238.2,-617,10,30,5.5,2,None)]

def ground_poly(name,points,z,m):
    if sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
    return mesh(name,[(x,y,z) for x,y in points],[tuple(range(len(points)))],m)

def palette():
    global stucco,light,brick,base,glass,pave,silver,red,rail,bronze,roof,clay,ash,asphalt,grass,paint,track,blue,green,coating,white,wall,shale
    stucco=scan('东区 | 米灰抹面','white_plaster_02',5.2,(1.56,1.44,1.32))
    light=mat('东区 | 象牙色窗套','#ded8ce',noise=.13,scale=5.6)
    brick=mat('东区 | 赭红面砖','#ae6c54',noise=.3,scale=11)
    base=scan('东区 | 花岗岩','concrete_floor_02',2.4,(.73,.79,.88),.65)
    glass=[]
    for i,c in enumerate(['#293947','#405162','#59727c','#303947','#677777','#776f58']):
        m=mat('东区 | 窗玻璃'+str(i),c,.17+i*.008,.48,noise=.038,scale=.51,bump=.008)
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Coat Weight'].default_value=.65
        p.inputs['Coat Roughness'].default_value=.083
        glass.append(m)
    pave=scan('东区 | 铺地','concrete_pavement_02',3.7,(1.12,1.13,1.19))
    silver=mat('东区 | 铝材','#99a0a5',.31,.77,.093)
    red=mat('东区 | 朱漆','#931c12',.35,.21,.11)
    bronze=mat('东区 | 拉丝铜','#e5c07d',.34,.7,.09)
    rail=mat('东区 | 深色铁艺','#324342',.39,.53,.19)
    roof=mat('东区 | 平屋面防水层','#828282',.79,noise=.32,scale=.8)
    shale=mat('东区 | 冷灰金属板','#677179',.53,.36,noise=.12,scale=6)
    clay=mat('东区 | 深红陶瓦','#99442d',.69,noise=.34,scale=7)
    ash=mat('东区 | 砂岩','#d1b491',.72,noise=.19,scale=12)
    wall=mat('东区 | 旧白砖','#b8ad9a',.75,noise=.22,scale=15)
    asphalt=scan('东区 | 沥青','asphalt_02',5.7,(.83,.86,.92),.75,projection='FLAT')
    grass=scan('东区 | 草','grass_ground',4.15,(.65,1.26,.62),.8,projection='FLAT')
    paint=mat('东区 | 场地白线','#f3f0df',.61,noise=.15,scale=8)
    track=mat('东区 | 塑胶跑道','#ac4939',.75,noise=.28,scale=22)
    blue=mat('东区 | 球场蓝','#427a92',.65,noise=.25,scale=16)
    coating=mat('东区 | 球场墨绿','#3b6757',.69,noise=.23,scale=12)
    green=[mat('东区 | 草皮'+str(i),c,.82,noise=.23,scale=17) for i,c in enumerate(('#4e7e41','#5a8845','#518343','#618b4a'))]
    white=mat('东区 | 搪瓷白','#dedede',.37,.13,noise=.065)

def slab(p,pts,z,h,m):
    n=len(pts)
    fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    fs.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    p.add([(x,y,k) for k in (z,z+h) for x,y in pts],fs,m)

def at(o,pos):
    x,y,deg=pos;o.location=(x,y,0);o.rotation_euler.z=math.radians(deg)
    return o

def pitched_roof(p,w,d,height,metal=False):
    # A pair of roof planes with ridge capping. Avoid old campus flat-roof silhouettes.
    rise=d*(.109 if metal else .131);m=shale if metal else clay
    for side in (-1,1):
        a=Vector((-w/2-.46,0,height+rise))
        b=Vector((-w/2-.46,side*(d/2+.33),height-.006))
        h=Vector((w+.92,0,0))
        pts=[a,b,b+h,a+h]
        if side>0:pts.reverse()
        n=Vector((0,0,-.18))
        p.add(pts+[e+n for e in pts],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],m)
        p.b(0,side*(d/2+.345),height-.08,w+.94,.165,.197,shale if metal else light)
        for j in range(int(w*1.2)+1):
            dx=Vector(((w+.92)*j/int(w*1.2),0,.031))
            p.r(a+dx,b+dx,.035,silver if metal else clay,5)
        x=side*w*.5
        v=[(x,-d*.5,height-.06),(x,d*.5,height-.06),(x,0,height+rise-.035)]
        p.add(v,[(0,1,2)] if side>0 else [(0,2,1)],wall)
    p.b(0,0,height+rise,w+1.01,.28,.17,m)

def machinery(p,x,y,height,count=3):
    p.b(x,y,height+.415,1.8*count+.36,1.76,.33,base)
    for j in range(count):
        a=x+1.8*(j-(count-1)/2)
        p.b(a,y,height+1.04,1.6,1.4,1.09,light)
        p.b(a,y-.705,height+1.089,1.526,.04,.689,shale)
        p.r((a,y,height+1.586),(a,y,height+1.73),.553,rail,16)
        p.r((a,y,height+1.73),(a,y,height+1.772),.14,silver,10)
        for k in range(7):
            p.b(a,y,height+1.741,.985,.034,.018,silver,k*pi/7)
    p.r((x-count*.92,y+.94,height+.577),(x+count*.92,y+.94,height+.577),.096,silver)
    for a in [-1,1]:p.r((x+a*count*.92,y+.94,height+.577),(x+a*count*.92,y+.94,height+.245),.096,silver)

def building(spec,idx):
    name,x,y,w,d,deg,levels,way=spec
    p=Parts();b=p.b
    short=idx>=15
    tall='东教' in name
    dorm='公寓' in name
    gym=idx==1
    slope=(dorm and levels==3) or gym
    fh=7.94 if gym else 4.36 if idx==0 else 3.23 if dorm or short else 3.79
    h=fh*levels+.13
    # Earth/sand colours, and cooler north-facing service wings.
    facade=(stucco,wall,ash,stucco,brick,brick,brick,stucco,stucco,wall,stucco,stucco,ash,wall,ash,wall,brick,stucco,wall)[idx]
    a=math.radians(deg)
    if way in (265006297,950001394):
        pts=[((q-x)*cos(a)+(r-y)*sin(a),-(q-x)*sin(a)+(r-y)*cos(a)) for q,r in ep.footprint(way)]
        if sum(u*d1-v*c for (u,v),(c,d1) in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
    else:
        pts=[(-w*.5,-d*.5),(w*.5,-d*.5),(w*.5,d*.5),(-w*.5,d*.5)]
    slab(p,pts,.016,h-.016,facade)
    if not slope:slab(p,pts,h,.25,roof)
    else:pitched_roof(p,w,d,h,gym)
    entry=3 if idx==0 else 2 if gym or idx in [8,12,14] else 1 if short else 0
    if idx==12:entry=0
    if idx==8 or idx==14:entry=0
    title=None
    for edge,((x1,y1),(x2,y2)) in enumerate(zip(pts,pts[1:]+pts[:1])):
        length=math.hypot(x2-x1,y2-y1)
        if length<.5:continue
        nx=(x2-x1)/length;ny=(y2-y1)/length
        X=(x1+x2)*.5;Y=(y1+y2)*.5;angle=math.atan2(ny,nx)
        def loc(u,r,z):return X+nx*u+ny*r,Y+ny*u-nx*r,z
        def face(u,r,z,l,t,H,M):b(*loc(u,r,z),l,t,H,M,angle)
        isFront=edge==entry
        face(0,.023,.395,length,.076,.76,base)
        gutter=.9 if length>24 else .56
        face(0,gutter*.5,.032,length+.21,gutter,.025,pave)
        if not slope:
            face(0,.034,h+.18,length+.1,.47,.224,light)
            face(0,-.111,h+.454,length+.05,.227,.417,facade)
            face(0,-.111,h+.677,length+.121,.321,.054,light)
        if not short:
            for pos in [-1,1]:
                dx=pos*(length/2-.32)
                p.r(loc(dx,.124,.22),loc(dx,.124,h-.02),.058,silver,7)
        pitch=3.27 if dorm else 3.51 if not gym else 4.09
        bays=max(1,int((length-1.83)/pitch))
        if not short and (tall or isFront) and length>22:
            # masonry piers and stairwell strip galleries
            for k in (-1,1):
                face(k*(length*.5-.64),.064,h*.495,.83,.146,h*.989,light)
        for i in range(levels):
            z=fh*(i+.544)+.14
            if not slope or i<levels-1:
                face(0,.028,(i+1)*fh-.1,length,.129,.15 if dorm else .23,light if i%3 else ash)
            for j in range(bays):
                dx=(length-1.25)*((j+.5)/bays-.5)
                if isFront and abs(dx)<4.21 and i==0:continue
                wide=(length-1.36)/bays
                W=min(2.08 if dorm else 2.74 if tall or gym else 2.2,wide*.764)
                H=fh*(.44 if gym else .50 if dorm else .54)
                if short:W*=.83
                if W<.54:continue
                framecolor=light if not gym else rail
                face(dx,.035,z,W+.126,.103,H+.127,framecolor)
                win=rng.choices(glass,weights=[17,32,14,18,9,3])[0]
                face(dx,.098,z,W,.039,H,win)
                if length<14 or short:continue
                face(dx,.125,z,.053,.033,H,framecolor)
                face(dx,.125,z+.261*H,W,.039,.058,framecolor)
                face(dx,.139,z-H*.5-.037,W+.206,.276,.088,light)
                if gym or tall:
                    face(dx,.24,z+H*.5+.052,W+.248,.47,.099,light)
                if rng.random()<.264:
                    hh=H*rng.uniform(.09,.54)
                    face(dx-.243*W,.12,z+.5*(H-hh),.485*W,.005,hh,ash if rng.random()<.24 else glass[4])
                if dorm and levels>4 and abs(dx)>6 and j%4==1 and i>0:
                    face(dx,.474,z-H*.5-.24,W+.12,.98,.16,wall)
                    face(dx,.92,z-H*.5+.28,W+.09,.086,.91,brick)
                    face(dx,.92,z-H*.5+.779,W+.09,.089,.087,silver)
                elif rng.random()<(.32 if dorm else .16):
                    xx=dx+.58
                    zz=z-H*.5-.418
                    face(xx,.233,zz,.87,.442,.493,light)
                    face(xx,.466,zz,.684,.027,.339,shale)
                    if isFront:
                        for k in [-1,0,1]:face(xx,.483,zz+k*.091,.638,.012,.025,silver)
        if isFront:
            large=idx in [0,7,10,11,12,13]
            span=min(length-1.37,7.95 if large else 5.7)
            reach=1.16 if idx in [0,1,8,14] else 2.42 if large else 1.87
            if span<2:continue
            face(0,.097,1.646,span,.22,3.112,glass[0])
            for j in range(7):face((j/6-.5)*span,.238,1.629,.079,.086,3.173,silver)
            face(0,.231,2.562,span,.08,.076,silver)
            face(0,.5*reach,3.267,span+.87,reach+.183,.224,light)
            face(0,reach+.084,3.304,span+.89,.076,.32,brick if tall else shale)
            for u in [-1,1]:
                face(u*(span*.5-.07),reach-.197,1.627,.252,.28,3.215,base)
            for j in range(3):face(0,(reach+.44-j*.305)/2,.1+.113*j,span+.23,reach+.44-j*.305,.121,base)
            if not short and idx!=9:
                face(0,reach+.082,3.496,span+.92,.154,.767,shale)
                title=(loc(0,reach+.182,3.506),angle)
    if not slope:
        if idx==12:
            machinery(p,13,1,h,3)
            machinery(p,-11,4,h,2)
            b(15,-4,h+1.48,4.1,4.1,2.59,wall)
            b(15,-4,h+2.847,4.47,4.44,.17,light)
        elif idx==0:
            for u in (-1,1):machinery(p,6.8*u,1,h,4)
            b(0,0,h+1.07,6.3,8.4,1.65,stucco)
            b(0,0,h+1.997,6.53,8.65,.189,shale)
        elif w>=24:
            for u in ([-.31,.31] if w>45 else [.255]):
                b(u*w,0,h+1.527,5.05,4.26,2.56,stucco)
                b(u*w,0,h+2.89,5.33,4.53,.18,light)
                b(u*w,-2.144,h+1.47,2.18,.125,1.119,glass[1])
                machinery(p,u*w,-3.538,h,3)
            p.r((-w*.37,-4.762,h+.58),(w*.37,-4.762,h+.58),.087,silver,9)
            for k in range(int(w/4)):
                b(-w*.37+3.01*k,-4.762,h+.382,.209,.425,.26,base)
            for j in range(1,int(d//2)):
                b(0,-d/2+j*2,h+.254,w-.5,.016,.011,shale)
        elif not short:machinery(p,0,0,h,2)
    o=at(p.end('东 | '+name),(x,y,deg))
    o['source']='OSM way '+str(way) if way and way in data and len(data[way]['pts'])>1 else 'OSM node '+str(way)+' · 外形推定' if way else '据校园指南估建'
    o['levels']=levels
    if title:
        (xyz,angle)=title
        note=label('铭牌 · '+name,name,xyz,.53,bronze,(pi/2,0,angle),.009);note.parent=o

def line(p,x1,y1,x2,y2,z,width,m):
    p.b((x1+x2)*.5,(y1+y2)*.5,z,math.hypot(x2-x1,y2-y1),width,.004,m,math.atan2(y2-y1,x2-x1))
def arc(p,x,y,r,a,b,z,width,m,n=64):
    # A ribbon, with no overlapping coplanar faces at the arc joints.
    verts=[]
    for j in range(n+1):
        t=a+(b-a)*j/n
        for r1 in (r-width*.5,r+width*.5):verts.append((x+cos(t)*r1,y+sin(t)*r1,z))
    p.add(verts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],m)
def ellipse_court(p,R,half,z,m):
    p.b(0,0,z-.012,R*2,half*2,.024,m)
    for sign in (-1,1):
        pts=[(0,sign*half,z)]
        for i in range(129):
            t=i*pi/128;pts.append((sign*R*cos(t),sign*(half+R*sin(t)),z))
        p.add(pts,[(0,i,i+1) for i in range(1,129)],m)
def fence(p,x1,y1,x2,y2,H,spacing=3.1):
    n=max(1,round(math.hypot(x1-x2,y1-y2)/spacing))
    for i in range(n+1):
        x=x1+(x2-x1)*i/n;y=y1+(y2-y1)*i/n
        p.r((x,y,.021),(x,y,H),.049,rail,7)
    for h in [H-.035,.21,H*.51]:p.r((x1,y1,h),(x2,y2,h),.035,rail,7)
    for i in range(1,n*5):
        x=x1+(x2-x1)*i/(n*5);y=y1+(y2-y1)*i/(n*5)
        p.r((x,y,.24),(x,y,H-.045),.013,rail,4)
def football():
    g=Parts();b=g.b
    half=42.195
    # WA 400 m track. Inside curb r=36.50 m, lane-one measurement line 30 cm out.
    ellipse_court(g,46.59,half,.076,track)
    ellipse_court(g,36.49,half,.0786,coating)
    for j in range(9):
        r=36.5+j*1.22
        for sign in [-1,1]:
            b(sign*r,0,.082,.055,half*2,.006,paint)
            arc(g,0,sign*half,r,0 if sign>0 else pi,pi if sign>0 else 2*pi,.084,.057,paint,128)
    for i in range(8):
        # Running line stagger based on line 2 onward measured 20 cm from the lane inner edge.
        r=36.5+(i+.5)*1.22
        stagger=2*pi*(i*1.22-(.1 if i else 0))
        t=stagger/(r-.41)
        b(cos(t)*r,half+sin(t)*r,.086,1.22,.11,.008,paint,t)
    b(41.38,half-1.72,.086,9.77,.118,.006,paint)
    # Turf cut into alternating bands.
    for j in range(18):
        b(0,(j-8.5)*106.2/18,.086,68.25,106.2/18,.009,green[j%4])
    for sign in (-1,1):
        b(sign*34,0,.095,.123,105,.006,paint)
        b(0,sign*52.5,.095,68.11,.123,.006,paint)
        for halfwidth,length in [(20.16,16.5),(9.16,5.5)]:
            b(0,sign*(52.5-length),.095,halfwidth*2,.121,.006,paint)
            for q in [-1,1]:b(q*halfwidth,sign*(52.5-length*.5),.095,.121,length,.006,paint)
        arc(g,0,sign*41.5,9.15,(-2.496 if sign>0 else .645),(-.645 if sign>0 else 2.496),.099,.12,paint,48)
        g.r((0,sign*41.5,.091),(0,sign*41.5,.098),.17,paint,12)
        # Goal frames with narrow mesh cords.
        for q in [-1,1]:
            X=q*3.66
            g.r((X,sign*52.5,.09),(X,sign*52.5,2.53),.056,white)
            g.r((X,sign*52.5,2.53),(X,sign*53.41,2.47),.033,white)
            g.r((X,sign*53.41,2.47),(X,sign*54.4,.095),.032,white)
        for y,z in [(52.5,2.53),(53.41,2.47),(54.4,.124)]:
            g.r((-3.66,sign*y,z),(3.66,sign*y,z),.055 if y==52.5 else .029,white)
        for j in range(33):
            X=-3.66+j*7.32/32
            g.r((X,sign*52.5,2.527),(X,sign*53.41,2.47),.006,paint,4)
            g.r((X,sign*53.41,2.47),(X,sign*54.4,.12),.006,paint,4)
        for j in range(11):
            Y=sign*(54.4-j*.09);z=.14+j*.211
            g.r((-3.66,Y,z),(3.66,Y,z),.0055,paint,4)
        for side in (-1,1):
            g.r((side*34,sign*52.5,.096),(side*34,sign*52.5,1.65),.021,white,6)
            g.add([(side*34,sign*52.5,1.38),(side*34,sign*52.5,1.64),(side*34+.31,sign*52.5+.12,1.55)],[(0,1,2)],red)
    arc(g,0,0,9.15,0,pi*2,.099,.12,paint,96)
    b(0,0,.095,68,.124,.006,paint)
    g.r((0,0,.095),(0,0,.103),.138,paint,14)
    for sx in [-1,1]:
        # Goal-end spectator mesh guards and floodlights.
        for sy in [-1,1]:
            x=sx*42;y=sy*63
            g.r((x,y,.025),(x,y,1.47),.314,base,12)
            g.r((x,y,1.46),(x,y,17.5),.178,shale,12,.097)
            b(x,y,17.3,3.47,.199,1.61,rail)
            for j in range(6):
                for k in range(3):b(x+(j-2.5)*.55,y-sy*.155,17.3+(k-1)*.51,.454,.23,.39,white)
        for a,b_y in [(-49,-6),(6,49)]:fence(g,sx*47.14,a,sx*47.14,b_y,2.9)
    o=at(g.end('东区田径场 | 八道与足球场'),ep.TRACK)
    o['source']='OSM ways 265006296 / 966348133 · 400 m · 8 条跑道为推定'
def basketball():
    g=Parts();b=g.b
    b(0,0,.048,82.57,28.37,.044,coating)
    for x in [-30.83,-10.28,10.28,30.83]:
        b(x,0,.076,15.2,25.47,.011,blue)
        arc(g,x,0,1.8,0,pi*2,.092,.065,paint,40)
        b(x,0,.091,15.03,.066,.004,paint)
        for s in (-1,1):
            b(x+s*7.50,0,.091,.061,25.3,.004,paint)
            b(x,12.65*s,.091,15,.061,.004,paint)
            b(x,s*9.75,.085,4.83,5.72,.006,track)
            b(x,s*6.85,.091,4.90,.062,.004,paint)
            arc(g,x,s*6.85,1.8,0,2*pi,.095,.06,paint,36)
            for q in (-1,1):b(x+q*2.43,s*9.75,.091,.061,5.77,.004,paint)
            arc(g,x,s*11.02,6.59,-pi if s>0 else 0,0 if s>0 else pi,.092,.062,paint,54)
            for q in (-1,1):b(x+q*6.59,s*11.83,.091,.067,1.624,.004,paint)
            b(x,s*13.42,.32,.73,.91,.498,blue)
            g.r((x,s*13.47,.54),(x,s*13.47,2.73),.096,rail)
            g.r((x,s*13.47,2.7),(x,s*11.44,3.26),.086,rail)
            g.r((x,s*13.47,1.37),(x,s*11.61,3.154),.058,rail)
            b(x,s*11.42,3.523,1.81,.066,1.05,white)
            b(x,s*11.37,3.35,.674,.04,.403,rail);b(x,s*11.34,3.35,.576,.02,.309,light)
            arc(g,x,s*11.05,.234,0,2*pi,3.135,.036,red,24)
            for j in range(8):
                t=j*pi*.25
                g.r((x+.23*cos(t),s*11.05+.23*sin(t),3.133),(x+.14*cos(t),s*11.05+.14*sin(t),2.703),.009,white,4)
            fence(g,x-9.13,s*14,x+9.13,s*14,3.42)
    for x in [-41,41]:fence(g,x,-14,x,14,3.42)
    for x in [-20.5,0,20.5]:
        for s in [-1,1]:
            b(x,s*5,.474,.52,3.43,.078,ash)
            for y in [-1,1]:b(x,s*5+y*1.27,.257,.35,.185,.407,base)
    o=at(g.end('篮球场 | 篮架 · 场线 · 围网'),ep.HOOPS)
    o['source']='OSM way 421587949 · 4 片练习场为推定'

def garden():
    p=Parts();b=p.b
    b(0,0,.044,45.91,20.09,.036,pave)
    for q in (-1,1):
        b(q*11,0,.113,18.2,15.9,.143,base)
        b(q*11,0,.20,17.71,15.48,.051,green[1])
        for x in [-6,6]:
            for y in [-6,6]:
                p.r((q*11+x,y,.223),(q*11+x,y,1.33),.067,rail)
                p.r((q*11+x,y,1.33),(q*11+x,y,1.53),.131,white)
        for j in [-5,0,5]:
            b(q*11+j,8.7,.461,2.2,.52,.123,ash)
            for a in [-1,1]:b(q*11+j+.84*a,8.7,.231,.183,.457,.36,base)
    p.r((0,0,.066),(0,0,.36),1.14,base,24)
    p.r((0,0,.36),(0,0,.519),.935,bronze,24)
    for j in range(17):
        t=j*.32;x=.47*cos(t);y=.47*sin(t)
        p.r((x,y,.498),(x+.44*sin(t),y+.44*cos(t),1.29+j*.108),.045,bronze,8)
    at(p.end('东 | 图书馆前庭 · 景观小品'),(437.79,-461.78,6.53))
    # The pool is tagged as decommissioned, so it has an exposed tiled apron.
    b(0,0,.048,35.84,56.8,.044,pave)
    b(0,0,.078,24.53,48.86,.021,shale)
    for i in range(8):
        b((i-3.5)*3,.0,.095,2.98,48.36,.015,coating if i%2 else shale)
    for s in [-1,1]:
        b(0,s*24.62,.19,25.5,.49,.24,light)
        b(s*12.49,0,.19,.49,49.59,.24,light)
        for x in (-15,15):b(x,s*16,.264,2.5,15,.4,base)
        fence(p,s*17.2,-26.83,s*17.2,26.83,2.46)
        fence(p,-17.2,s*26.83,17.2,s*26.83,2.46)
    at(p.end('东 | 原游泳场 · 停用状态推定'),(215.19,-375.01,3.54))
def gate(pos,main=True):
    p=Parts();b=p.b
    if main:
        b(0,1,.041,29,8,.022,pave)
        b(-10.37,1.9,.26,12.1,2.33,.443,base)
        b(-10.37,1.89,1.336,11.46,1.5,1.854,brick)
        b(-10.37,1.89,2.317,11.64,1.68,.12,ash)
        b(-10.37,1.054,1.32,11.12,.225,1.48,base)
        for j in range(11):b(-15.37+j,1.034,1.32,.016,.233,1.47,shale)
        b(8.33,1.8,.233,7.15,1.95,.34,base)
        b(8.33,1.84,1.09,6.77,1.63,1.49,brick)
        b(8.33,1.84,1.87,7.07,1.82,.16,ash)
        for k in [-1,1]:
            b(k*4.19,1.73,2.69,1.14,1.91,5.37,brick)
            b(k*4.19,1.73,.5,1.27,2,.91,base)
            b(k*4.19,1.73,5.47,1.29,2.03,.24,light)
            b(k*4.19,.72,3.553,.62,.14,2.96,ash)
            for a in (-.18,0,.18):b(k*4.19+a,.628,3.553,.051,.051,2.97,bronze)
        b(0,1.75,5.61,10.55,2.43,.30,base)
        b(0,1.77,5.87,10.77,2.55,.21,light)
        for j in range(-8,9):b(j*.56,1.76,6.01,.147,2.76,.17,rail)
        for x in [-3.23,3.24]:
            p.r((x,1.8,.042),(x,1.8,1.15),.096,rail,10)
            p.r((x,1.8,.82),(x,1.8,.96),.099,bronze,10)
        # Keep the path through the west gate visually clear.
        b(-6,7.31,.593,3.75,3.15,1.16,base)
        b(-6,7.31,1.864,3.63,3.05,1.69,glass[2])
        b(-6,7.31,2.831,4.23,3.78,.345,shale)
        for u in [-1,0,1]:
            for v in [-1,1]:b(-6+1.801*u,7.31+1.519*v,1.81,.092,.092,1.705,silver)
        lbl=label('东校区 · 门名','北京交通大学  东校区',(-10.37,.918,1.375),.892,bronze,depth=.019)
        o=at(p.end('东 | 高梁桥斜街正门 · 推定立面'),pos)
        lbl.parent=o
    else:
        b(-4.13,1.33,1.46,.78,1.06,2.87,brick)
        b(3.16,1.33,1.46,.78,1.06,2.87,brick)
        b(-.48,1.33,3.156,8.62,1.48,.73,shale)
        b(-.48,1.33,3.583,8.96,1.77,.158,light)
        lbl=label('东校区 · 西门','北京交通大学  东校区',(-.48,.568,3.153),.499,bronze,depth=.012)
        o=at(p.end('东 | 上园村路西门 · 推定立面'),pos)
        lbl.parent=o
    o['source']='OSM node '+('5229699419' if main else '5229699412')+' · 入口位置，样式推定'
def grounds():
    poly=ep.footprint(266297360)
    ground_poly('东校区 | OSM 266297360',poly,.025,grass)
    p=Parts();b=p.b
    def path(u,v,w,z,m):
        x,y=u;X,Y=v;a=math.atan2(Y-y,X-x);length=math.hypot(x-X,y-Y)
        b((x+X)/2,(y+Y)/2,z-.015,length+.095,w,.03,m,a)
    for i,rd in enumerate(ep.road_records()):
        pts=rd['pts'];W=rd['width'];z=.047+i*.00068
        for j,(u,v) in enumerate(zip(pts,pts[1:])):
            path(u,v,W+1.94,.036+i*.00029+j*.00003,pave)
            path(u,v,W,z+j*.000021,asphalt)
            X,Y=u;x,y=v;L=math.hypot(X-x,Y-y)
            if L>8 and (W>4 or i in [1,2,4,10]):
                a=math.atan2(y-Y,x-X);n=math.floor(L/13)
                for k in range(n):
                    s=(k+.5)/n
                    b(X+(x-X)*s-.47*W*sin(a),Y+(y-Y)*s+.47*W*cos(a),.058,.542,.22,.008,rail,a)
                if i==0:
                    for k in range(int(L/6)):
                        s=(k+.5)/int(L/6)
                        b(X+(x-X)*s,Y+(y-Y)*s,.053,2.93,.097,.006,paint,a)
        for x,y in pts[1:-1]:p.r((x,y,.029),(x,y,z+.00083),W*.5,asphalt,20)
    for j,(a,d) in enumerate([((327,-645),(420,-637)),((328,-668),(412,-661)),((375,-691),(378,-664)),((383,-690),(418,-677))]):
        path(a,d,3.21,.044+j*.00049,pave)
    for j in range(7):b(338+j*.75,-351.4+j*.085,.058,.32,3.51,.009,paint,.117)
    p.end('东区 | 上园村路与校内路网')
    garden()
    gate(ep.GATE);gate(ep.WEST,False)
def build():
    rng.seed(1986);palette()
    group('E | 东区 · 教学与生活')
    for i,spec in enumerate(buildings):building(spec,i)
    group('E | 东区 · 田径与篮球场')
    football();basketball()
    group('E | 东区 · 校门与道路')
    grounds()
