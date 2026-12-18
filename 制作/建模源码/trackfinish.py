"""Editable additions to the two sports grounds, applied once to the hero scene.
Coordinates are expressed in the local metre systems of the two field meshes.
The location of the courts and stadium comes from the base scene. The graphic
design, apparel, training groups and furnishings are artistic reconstructions.
"""
from surface import Parts, group, mat, label, obj, linear
from assets import Batch
import bpy, math, random
from math import pi, tau, cos, sin, sqrt
from mathutils import Vector

WEST = '西操场 · 400 m / 8 × 1.22 m'
EAST = '东区田径场 | 八道与足球场'
LEGACY = '体育场 · 田径场与球场'
PLAN = 'https://worldathletics.org/download/download?filename=90af96aa-3d93-4e8f-a295-40c0c971c20f.pdf&urlslug=IAAF%2BTrack%2Band%2BField%2BFacilities%2BManual%2B2008%2BEdition%2B-%2BMarking%2BPlan%2B400m%2BStandard%2BTrack'
FIELD = 'https://www.theifab.com/laws/latest/the-field-of-play/'
S = (-1,1)

def finish(name, colour, rough=.65, metal=0, noise=.1, grain=16, bump=.02):
    return mat('场馆 | '+name, colour, rough, metal, noise, grain, bump)

def mount(p, name, ground, bevel=0):
    ob = p.end(name, bevel)
    ob.parent = ground
    return ob

def palette():
    global white,straw,orange,red,graphite,cord,frame,aluminium,deep,mist,green,slate
    white=finish('聚氨酯白线','#e4e6db',.81,noise=.18,grain=72)
    straw=finish('栏位黄线','#f3bd4e',.79,noise=.22,grain=63)
    orange=finish('标志碟橘','#e44e17',.67)
    red=finish('角旗绫','#bb2c1b',.79)
    graphite=finish('铸铁暗部','#222b2d',.71,.52,.25)
    cord=finish('尼龙绳网','#c6c6b6',.86,noise=.04)
    frame=finish('白搪瓷钢管','#e5e4dd',.36,.12)
    aluminium=finish('铝型材','#aaaead',.38,.68,.19,32)
    deep=finish('藏青护垫','#183852',.73,noise=.11)
    mist=finish('哑银反光条','#c4d6cd',.43,.31,0)
    green=finish('浸塑网','#23483a',.61,.12)
    slate=finish('氧化钢','#556367',.49,.63)

def curves(dat):
    ad=dat.animation_data
    if not ad or not ad.action:return []
    return [f for layer in ad.action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot_handle==ad.action_slot_handle
            for f in bag.fcurves]

def fit_runner(o,k):
    """Vary the fabrics and shoes without changing the 13-pose rig's topology."""
    colors = {1:('#354c63','#9ea9a9','#2e3340','#cad1cb'),
              4:('#d69942','#6b4932','#222b36','#3b525f'),
              7:('#b54732','#732d29','#282c37','#e3ded0'),
              9:('#2c6195','#192f4c','#202638','#b4c5c1')}[k]
    me=o.data
    def knit(t,c):
        m=finish(t+str(k),c,.79,0,.14,68,.017)
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Sheen Weight'].default_value=.17
        return m
    me.materials[0]=knit('速干衣',colors[0])
    me.materials[5]=knit('跑步裤',colors[2])
    me.materials[6]=knit('网眼跑鞋',colors[3])
    accent=len(me.materials)
    for m in [knit('拼色袖',colors[1]),mist,finish('跑鞋底','#d7d6c9',.71),graphite]:
        me.materials.append(m)
    # Shoulder and side panels, waist ribbing and finely contrasting shoe soles.
    for f in me.polygons:
        if f.index<120:
            j,i=divmod(f.index,12)
            if j==0 or j>=8 or (i in (2,3,8,9) and j<7):
                f.material_index=accent
            if k in (4,9) and j==6:f.material_index=accent
    # The jacket, trousers and shoe parts are closed rings in the original rig.
    # The jacket cap and ponytail have their own topology on different costumes.
    legs=[i for i,f in enumerate(me.polygons) if f.material_index==5 and me.polygons[i-1].material_index!=5]
    for base in legs:
        for i in range(116):
            f=me.polygons[base+i]
            if 106<=i<114:f.material_index=accent+2
            if k in (4,7) and 98<=i<106:f.material_index=accent
        for i in range(156,196):
            f=me.polygons[base+i]
            f.material_index=accent+3 if i<166 else accent+2
        for i in range(196,336):
            if i<236 or 326<=i<334 or (k in (1,4) and 236<=i<244):
                me.polygons[base+i].material_index=accent
    # A dark cap on one runner and a pale one on the outside lane.
    if k in (1,4,7):
        for f in me.polygons[legs[0]-100:legs[0]]:
            f.material_index=accent+2 if k==4 else accent if k==7 else 5
    # Offset the free ends of the ponytail by the stride phase, lagging each
    # downward acceleration. Keep the hair at the nape bound to the head.
    if k==7:
        for j,key in enumerate(me.shape_keys.key_blocks):
            phase=j*tau/12+.511*k
            anchor=key.data[428].co.z+.14
            for i in range(428,532):
                v=key.data[i].co
                d=max(0,min(1,(anchor-v.z)/.23))
                v.y+=d*.055*sin(phase-.71)
                v.x-=d*(.046+.027*cos(phase*2+.6))
                v.z+=d*.035*cos(phase*2-.52)
                if not j:me.vertices[i].co=v
    # Slight asymmetry and fabric folds on the torso. These use the same
    # material coordinates on every shape key and follow the animated spine.
    for j,key in enumerate(me.shape_keys.key_blocks):
        phase=j*tau/12+.511*k
        for i in range(12,108):
            v=key.data[i].co
            ring,col=divmod(i,12)
            d=.004*sin(i*2.03+k)+.0025*cos(col*1.38+phase*2)
            v.x+=d*cos(col*pi/6)
            v.y+=d*sin(col*pi/6)
            v.z+=.007*sin(.5*col+ring*1.9+phase)
            if not j:me.vertices[i].co=v
    # Smooth the coarse silhouettes at render time only.
    sub=o.modifiers.new('运动服 · 柔化轮廓','SUBSURF')
    sub.levels=1
    sub.render_levels=1
    sub.show_only_control_edges=True
    me.update()

def athletes(wt):
    # Projection was checked at both ends of shot 37. Keep each runner inside
    # a lane while the dolly gains about 1.8 m over the group in three seconds.
    lineup={1:(1,-19.35),4:(6,-12.32),7:(2,-7.68),9:(4,-13.52)}
    for o in bpy.context.scene.objects:
        if o.get('shot_id')!=37 or not o.name.startswith('37 | 短跑训练'):continue
        k=int(o.data.name.split()[-1].split('.')[0])
        lane,y=lineup[k]
        anchor=wt.matrix_world@Vector((36.5+(lane-.5)*1.22,y,.239))
        cadence={1:17.6,4:18.64,7:18.0,9:17.09}[k]
        offset={1:1.2,4:2.7,7:0.,9:-.71}[k]
        velocity=wt.matrix_world.to_3x3()@Vector((0,-2.19*o.scale.x/cadence,0))
        fs=[f for f in curves(o) if f.data_path=='location']
        assert len(fs)==3, 'Missing runner location curves'
        for f in fs:
            i=f.array_index
            # Continue the run during the preceding aerial instead of freezing
            # every runner in the same stance until the cut to the dolly.
            for p in f.keyframe_points:
                p.co.y=anchor[i]+(p.co.x-2809)*velocity[i]
                p.interpolation='LINEAR'
            for t in (2711,2883):
                p=f.keyframe_points.insert(t,anchor[i]+(t-2809)*velocity[i])
                p.interpolation='LINEAR'
            f.update()
        o.rotation_euler.z=wt.rotation_euler.z-pi/2
        o['跑道']=lane
        # A single repeating time ramp avoids a spurious backwards gait during
        # shutter integration across the end of each 18-frame absolute-key loop.
        for f in curves(o.data.shape_keys):
            if f.data_path!='eval_time':continue
            f.keyframe_points.clear()
            for t,val in [(2807+offset,0),(2807+offset+cadence,120)]:
                p=f.keyframe_points.insert(t,val)
                p.interpolation='LINEAR'
            f.modifiers.new('CYCLES')
            f.update()
        fit_runner(o,k)

def grounds(wt):
    # Wholly inside the old lane envelope. Replant at the perimeter keeping
    # the original individual foliage meshes, scales, materials and animation.
    moves={'槐远.297':(-22.15,86.0),'槐远.298':(-10.6,90.24),
           '槭远.147':(15.8,88.86),'槐远.531':(-48.84,56.77),
           '榆远.239':(19.8,-87.1),'槭远.281':(31.64,-89.16),
           '银杏远.363':(-48.9,-49.2),'路灯.428':(-14.9,89.0),
           '路灯.429':(19.8,86.25)}
    for name,(x,y) in moves.items():
        o=bpy.data.objects.get(name)
        if o is None or o.parent or o.hide_render:continue
        old=wt.matrix_world.inverted()@o.location
        if old.x**2+max(0,abs(old.y)-42.195)**2>46.62**2 and not (36.5<old.x<46.5 and -86<old.y<0):continue
        o.location=wt.matrix_world@Vector((x,y,old.z))
    # The original mast in the sightline of the hall name comes from the
    # joined campus mesh. Move the footing, mast, lamp box and glazing together.
    legacy=bpy.data.objects[LEGACY]
    trans=wt.matrix_world.inverted()@legacy.matrix_world
    delta=trans.to_3x3().inverted()@Vector((-1.2,10.4,0))
    tower=set()
    for f in legacy.data.polygons:
        c=trans@f.center
        if f.material_index in (0,6,7,8) and 46.75<c.x<50.12 and 54.35<c.y<59.7:
            tower.update(f.vertices)
    for i in tower:legacy.data.vertices[i].co+=delta
    legacy.data.update()

def boards(wt):
    # Four printed sports signs fixed to the existing rails. The front faces
    # look towards the track at local -X. Positive text X maps to local -Y.
    p=Parts()
    ink=finish('体育板 · 朱砂底','#932a24',.79,noise=.16)
    gold=finish('体育板 · 粉金','#edd49d',.66)
    legacy=bpy.data.objects[LEGACY]
    legacy.data.materials[14]=ink
    words=['运动正青春','强健体魄','知行合一','阳光体育']
    for i,y in enumerate((-20.978,-4.978,11.022,27.022)):
        x=50.279-.0012*i
        for q in S:
            p.b(x+.23,y+q*1.37,2.425,.347,.064,1.64,slate)
            p.b(x-.115,y+q*2.065,2.425,.037,.042,1.731,aluminium)
            p.b(x-.115,y,2.425+q*.851,.037,4.165,.038,aluminium)
        p.b(x-.116,y-.494,1.952,.013,2.49,.024,gold)
        p.b(x-.116,y-.494,2.882,.013,2.49,.024,gold)
        l=label('围网 · '+words[i],words[i],(x-.132,y-.482,2.445),.614 if i else .51,white,rot=(pi/2,0,-pi/2),depth=.002)
        l.parent=wt
        # Vector pictogram and three flat arcing speed lines.
        def pt(u,z):return (x-.135,y+1.293-u,2.435+z)
        def pen(path,w,m):
            for a,b in zip(path,path[1:]):p.r(pt(*a),pt(*b),w,m,6)
        a=pt(.21,.447)
        p.r(a,(a[0]-.006,a[1],a[2]),.11,white,14)
        pen([(.139,.307),(-.074,.025),(-.283,-.178),(-.543,-.125)],.062,white)
        pen([(-.054,.047),(.25,-.105),(.059,-.48)],.061,white)
        pen([(-.349,.093),(-.133,.319),(.094,.279),(.273,.104),(.49,.314)],.043,white)
        for j in range(3):
            pen([(-.50,-.28-.061*j),(-.259,-.383-.061*j),(-.029,-.51-.061*j)],.013,gold)
    mount(p,'围网 · 喷绘压条 / 短跑剪影',wt)

def build():
    wt=bpy.data.objects[WEST]
    et=bpy.data.objects[EAST]
    if wt.get('trackfinish'):return
    coll=group('田径 | 塑胶直道 · 篮球场 · 暮色训练')
    palette()
    athletes(wt)
    grounds(wt)
    boards(wt)
    track(wt,et)
    soccer(wt,True)
    soccer(et,False)
    courts(wt)
    masts(wt)
    wt['trackfinish']=1
    bpy.context.view_layer.update()
    return coll

def stripe(p,a,b,width,m):
    axis=Vector(b)-Vector(a)
    n=Vector((-axis.y,axis.x,0)).normalized()*(width*.5)
    a=Vector(a)
    b=Vector(b)
    p.add([a-n,b-n,b+n,a+n],[(0,1,2,3)],m)

def arc(p,x,y,z,r,a,b,w,m,n=48):
    vv=[]
    for j in range(n+1):
        t=a+(b-a)*j/n
        vv.extend((x+rad*cos(t),y+rad*sin(t),z) for rad in (r-w/2,r+w/2))
    p.add(vv,[(i,i+1,i+3,i+2) for i in range(0,2*n,2)],m)

def track(wt,et):
    # Reuse the existing individual line meshes. The previous equal spacing
    # along the straight didn't compensate for the length of the outer bends.
    # The WA plan locates the line of running 30 cm outside the kerb in lane 1
    # and 20 cm outside the inner line of the remaining lanes.
    vv=wt.data.vertices
    assert abs(vv[4364].co.y-42.172)<.001
    half=42.195
    for i in range(8):
        r=37.11+1.22*i
        a=tau*(1.22*i-(.1 if i else 0))/(r-.41)
        for v in vv[4364+8*i:4372+8*i]:
            dx=v.co.x
            dy=(v.co.y-(42.21-i*1.07))*.72
            v.co.x=dx*cos(a)-dy*sin(a)
            v.co.y=half+dx*sin(a)+dy*cos(a)
    for i in range(2):
        old=(-42.21,15.37)[i]
        length=(110,100)[i]
        for v in vv[4348+i*8:4356+i*8]:
            v.co.y=half-length+(v.co.y-old)*.76
            v.co.z-=.004
    # Suppress the detached-looking contact shadow below the raised paint.
    for j in range(9):
        first=784+j*396
        for v in vv[first:first+388]:v.co.z=.2407
        for v in vv[first+388:first+396]:
            v.co.z=.2415 if v.co.z>.242 else .237
    wt.data.update()
    font=bpy.data.fonts.get('Bfont Regular')
    if not font:
        d=bpy.data.curves.new('田径 · 字体探针','FONT')
        font=d.font
        bpy.data.curves.remove(d)
    for n in wt.children:
        if n.type=='FONT' and n.name.startswith('分道'):
            n.location.y=half-101.26
            n.location.z=.2417
            n.scale=(.96,1.44,.62)
            n.data.font=font
    p=Parts()
    for j in range(8):
        x=37.11+j*1.22
        # White finish and short contrasting hurdles reference ticks.
        p.b(x,half-.012,.243,1.218,.051,.002,white)
        for i in range(10):
            y=half-87+8.5*i
            p.b(x-.52,y,.2415,.122,.054,.0015,straw)
            y=half-96.28+9.14*i
            p.b(x+.52,y,.2417,.122,.054,.0015,white)
        for y in (half-50,half-60,half-80):
            p.b(x-.414,y,.2416,.242,.052,.0015,white)
            p.b(x+.414,y,.2416,.242,.052,.0015,white)
        for s in S:
            yy=s*(half-20)
            p.add([(x-.256,yy,.2415),(x+.256,yy,.2415),(x,yy+s*.32,.2415)],[(0,1,2)],straw)
    for t in S:
        # A low removable curb over the inside drain, recessed slots, joints,
        # and marker caps along the straight. No obstructions on the lanes.
        p.b(t*36.437,0,.265,.072,84.39,.043,frame)
        for j in range(70):
            y=(j-34.5)*1.2
            p.b(t*36.333,y,.245,.144,.009,.001,slate)
            for k in range(3):
                p.b(t*36.336,y+.18+.401*k,.2455,.062,.137,.0017,graphite)
        arc(p,0,t*half,.286,36.437,0 if t==1 else pi,pi if t==1 else tau,.07,frame,128)
        for r in (36.402,36.472):
            verts=[]
            for j in range(129):
                a=pi*(j/128+(0 if t==1 else 1))
                verts.extend((r*cos(a),half*t+r*sin(a),z) for z in (.241,.286))
            p.add(verts,[(j,j+2,j+3,j+1) for j in range(0,256,2)],frame)
    o=mount(p,'西操场 · 终点 / 栏位 / 排水沟缝',wt)
    o['标线参考']=PLAN
    for j in range(8):
        x=37.11+j*1.22
        n=label('东区 · 跑道编号',str(j+1),(x,half-2.99,.083),1.18,white,rot=(0,0,0),depth=.001)
        n.parent=et
        n.data.font=font
        n.scale=(.98,1.42,.66)
        for y in (-26.4,-17.9,-9.4,-.9,7.6,16.1,24.6,33.1):
            p.b(x-.52,y,.083,.141,.054,.002,straw)
        for y in (-half+5,-half+25):
            p.b(x,y,.083,1.182,.052,.002,white)
    for t in S:
        p.b(t*36.42,0,.098,.064,84.36,.038,frame)
    o=mount(p,'东操场 · 栏位 / 训练标线',et)
    o['标线参考']=PLAN

def soccer(t,west):
    p=Parts()
    w,l=(33,51) if west else (34,52.5)
    z=.2485 if west else .0905
    if west:p.r((0,0,z),(0,0,z+.005),.144,white,20)
    for s in S:
        y=s*l
        if west:
            a=math.asin(5.5/9.15)
            arc(p,0,s*(l-11),z+.005,9.15,-pi+a if s>0 else a,-a if s>0 else pi-a,.115,white,54)
            p.r((0,s*(l-11),z),(0,s*(l-11),z+.005),.136,white,20)
        for q in S:
            a=math.atan2(-s,-q)-pi/4
            arc(p,w*q,y,z+.005,1,a,a+pi/2,.116,white,16)
            if west:
                x=q*w
                p.r((x,y,z),(x,y,z+1.536),.019,frame,8)
                p.r((x,y,z+.007),(x,y,z+.174),.028,red,8)
                p.r((x,y,z+1.533),(x,y,z+1.563),.024,red,8)
                cloth=[]
                for j in range(7):
                    u=j/6
                    xx=x+u*.376
                    yy=y+.056*sin(u*6.81+s)*u
                    zz=z+1.515-.086*u*u
                    cloth.extend([(xx,yy,zz),(xx,yy,zz-.282*(1-.72*u))])
                p.add(cloth,[(i,i+1,i+3,i+2) for i in range(0,12,2)],red)
        # The original western frame had only the back net, the eastern one
        # lacked side cords. Match the existing frame profiles and end rails.
        depth,back,height,drop=(1.8,1.14,2.44,.012) if west else (1.9,.91,2.44,.06)
        def pt(x,u,v):
            return (x,y+s*u*(depth+(back-depth)*v),z+.007+v*(height-.007-u*drop))
        for side in S:
            x=side*3.66
            if west:p.r(pt(x,1,0),pt(x,1,1),.031,frame,8)
            p.r(pt(x,0,0),pt(x,1,0),.032,frame,7)
            for j in range(1,16):
                p.r(pt(x,0,j/16),pt(x,1,j/16),.004,cord,4)
            for j in range(1,11):
                p.r(pt(x,j/11,0),pt(x,j/11,1),.004,cord,4)
        if west:
            for v in (0,1):
                p.r(pt(-3.66,1,v),pt(3.66,1,v),.031,frame,7)
            for j in range(47):
                x=-3.6+j*.153
                p.r(pt(x,0,1),pt(x,1,1),.004,cord,4)
        for j in range(1,9):
            p.r(pt(-3.66,j/9,1),pt(3.66,j/9,1),.004,cord,4)
    o=mount(p,('西' if west else '东')+'操场 · 角球弧与立体球网',t)
    o['足球场参考']=FIELD

def courts(wt):
    legacy=bpy.data.objects[LEGACY]
    trans=wt.matrix_world.inverted()@legacy.matrix_world
    inverse=trans.inverted()
    ground=finish('篮球场 · 硅丙围带','#346563',.77,.008,.24,32)
    key=finish('篮球场 · 半场限区','#3f7d91',.81,0,.23,30)
    enamel=finish('篮筐 · 炉漆','#d74718',.48,.26)
    # The perimeter of each court and the underlying slab in the original
    # mesh were exactly coplanar. Offset just the slab, keeping all markings.
    m=len(legacy.data.materials)
    legacy.data.materials.append(ground)
    lifted=set()
    hoops=set()
    for f in legacy.data.polygons:
        c=trans@f.center
        if f.material_index==9 and 56<c.x<74 and -42<c.y<72 and .119<c.z<.121 and f.area>420:
            lifted.update(f.vertices)
            f.material_index=m
        if f.material_index==10 and 63<c.x<70 and -80<c.y<71:hoops.update(f.vertices)
    for i in lifted:
        legacy.data.vertices[i].co.z+=.009
    courts=[(65.116+.163*i,58.802-21.979*i,8.374,9.824,4.211) for i in range(5)]
    courts.append((67.718,-64.87,12.79,14.22,8.53))
    yaw=.007075
    # The old rims were solid blocks. Reuse them as the narrow steel brackets
    # between the new open rings and the existing boards.
    for i in hoops:
        v=legacy.data.vertices[i]
        p=trans@v.co
        cx,cy,basket,_,_=min(courts,key=lambda c:abs(abs(p.y-c[1])-c[2]))
        s=1 if p.y>cy else -1
        tx=cx-s*basket*sin(yaw)
        ty=cy+s*basket*cos(yaw)
        p.x=tx+.21*(p.x-tx)
        p.y=ty+s*.235+.21*(p.y-ty)
        p.z=3.154+(p.z-3.09)*.56
        v.co=inverse@p
    legacy.data.update()
    # Work in one basketball court's own local axes. Repeat only the equipment.
    for i,(cx,cy,d,post,free) in enumerate(courts):
        p=Batch()
        arc(p,0,0,.149,1.58,0,tau,.085,white,64)
        for s in S:
            b=post-1.15
            p.b(0,s*post,1.011,.324,.312,1.736,deep)
            p.b(0,s*(post-.158),1.708,.328,.018,.044,mist)
            for q in S:
                p.r((q*.074,s*post,3.36),(q*.59,s*(b+.032),3.603),.037,frame,7)
                p.r((q*.078,s*post,2.754),(q*.37,s*(b+.032),3.153),.041,frame,7)
                p.b(.89*q,s*b,3.426,.031,.106,1.048,aluminium)
                p.b(.294*q,s*(b-.047),3.407,.040,.011,.45,red)
            for z in (3.188,3.632):p.b(0,s*(b-.047),z,.626,.013,.041,red)
            for z in (2.897,3.95):p.b(0,s*b,z,1.807,.108,.03,aluminium)
            # Parallel hoops of decreasing radii with crossed nylon knots.
            p.ring((0,s*d,3.173),.226,.011,enamel,24,6)
            def knot(j,level):
                t=tau*(j+.5*(level%2))/12
                r=(.224,.175,.143,.122,.119)[level]
                return (r*cos(t),s*d+r*sin(t),3.165-.101*level)
            for j in range(12):
                for h in range(4):
                    for q in (0,1 if h%2 else -1):
                        p.r(knot(j,h),knot(j+q,h+1),.0035,cord,3)
            # Adapt the geometry to the shorter recreational courts, preserving
            # their original paint and end lines.
            p.b(0,s*(free+2.4),.144,4.53,4.76,.005,key)
            arc(p,0,s*free,.15,1.67,pi if s>0 else 0,tau if s>0 else pi,.081,white,32)
            arc(p,0,s*d,.15,5.51,pi if s>0 else 0,tau if s>0 else pi,.079,white,52)
            for q in S:
                p.b(q*5.51,s*(d+.334),.147,.078,.67,.004,white)
        p.p('球场 %02d · 篮框与护垫'%(i+1),cx,cy,0,yaw,parent=wt)
    # Diamond wire fitted between the existing poles. A pair of narrow
    # intersecting plane strips per strand avoids transparent shadow stacks.
    h=Parts()
    def chain(x,y0,y1,z0,z1,pitch,slope):
        def edge(y,z):return (x+slope*y,y,z)
        for q in S:
            first=y0-z1
            for k in range(int((y1-y0+2*z1)/pitch)+2):
                c=first+k*pitch
                low=max(z0,(y0-c) if q>0 else (c-y1))
                high=min(z1,(y1-c) if q>0 else (c-y0))
                if high-low<.001:continue
                a,b=c+low*q,c+high*q
                h.add([edge(a-.0028,low),edge(a+.0028,low),edge(b+.0028,high),edge(b-.0028,high)],[(0,1,2,3)],green)
        h.b(x+slope*(y0+y1)/2,(y1+y0)/2,z0,.048,y1-y0,.044,green,-slope)
    chain(50.679,-78.98,85.02,.159,4.244,.184,-.000077)
    chain(57.382,-40.12,69.68,.17,3.826,.181,-.008)
    mount(h,'体育场 · 围网菱格',wt)

def masts(wt):
    p=Batch()
    glass=finish('投光灯 · 散射罩','#adb8ba',.31,.36)
    # The original scene has one broad luminous rectangle per tower. Split it
    # visually into small weatherproof lamps, preserving the existing housing.
    legacy=bpy.data.objects[LEGACY]
    trans=wt.matrix_world.inverted()@legacy.matrix_world
    idx=len(legacy.data.materials)
    legacy.data.materials.append(slate)
    for f in legacy.data.polygons:
        c=trans@f.center
        if f.material_index==8 and c.z>24 and abs(c.x)<54 and abs(c.y)<75:
            f.material_index=idx
    for x,y,angle in [(47.375,67.422,-.314), (48.583,-50.978,.214),
                      (-50.726,61.014,.214),(-50.717,-54.986,-.314)]:
        p.cylinder((x,y,.789),.411,.118,slate,14)
        p.cylinder((x,y,.975),.237,.307,aluminium,12)
        for j in range(8):
            a=j*tau/8
            p.cylinder((x+.314*cos(a),y+.314*sin(a),.879),.034,.08,graphite,6)
        for h in (1.51,2.15,8.31,15.41,23.51):
            p.cylinder((x,y,h),.187,.082,aluminium,14)
        p.b(x+.118,y,1.977,.219,.331,.758,slate)
        p.b(x+.23,y,1.977,.013,.307,.68,aluminium)
        def point(dx,dy,z):return (x+dx*cos(angle)-dy*sin(angle),y+dx*sin(angle)+dy*cos(angle),z)
        side=-1 if x>0 else 1
        for q in S:
            p.r(point(0,q*.1,23.24),point(0,q*1.81,24.63),.069,slate,7)
            for j in range(6):
                w=(j-2.5)*.746
                z=25.616+q*.438
                p.b(*point(.316*side,w,z),.117,.682,.792,graphite,angle)
                p.b(*point(.381*side,w,z),.037,.612,.703,glass,angle)
                p.b(*point(.402*side,w,z),.011,.013,.701,aluminium,angle)
                p.b(*point(.402*side,w,z),.011,.61,.013,aluminium,angle)
    p.p('主场四塔 · 组合灯具 / 封板 / 接地螺栓',parent=wt)
