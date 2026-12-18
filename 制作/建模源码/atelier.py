"""红果园 • 室内陈设与节点细部
加载 _archive/indoor.blend 并执行 build()，仅修改内景网格和材质。
水平面以米计，每套室内布景的局部原点沿用 interiors.py。
室内布局与物件根据用途和校方公开资料推演，非实测复原。
参考资料索引见 _archive/atelier/sources.txt。
"""
from __future__ import annotations
import bpy, bmesh, random, sys
from pathlib import Path
import numpy as np
from math import pi,tau,cos,sin,sqrt,copysign,exp,radians
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import group,obj,mat,linear
from surface import Parts

O=bpy.data.objects
M=bpy.data.materials
S=bpy.context.scene
V=Vector
I=0
rng=random.Random(20261214)
rr=rng.uniform

def palette():
    global oak,walnut,pale,wall,brass,paper,coal,lamp,teal,velvet,silver,ink,slate,shade,ruby,cream
    global copper,alum,gold,grommet,felts,rubber,card,umber,stem,leaves,glass,caramel,oak_edge,pearl,gunmetal
    oak,walnut,pale,wall,brass,paper,coal,lamp,teal,velvet,silver,ink,slate,shade=[
        M['内景 | '+k] for k in '蜂蜜橡木 胡桃木 象牙白 石灰墙 拉丝黄铜 米纸 铁灰 灯带 孔雀绿 枣红绒面 磨砂铝 漆黑 黑板 青瓷'.split()]
    def factory(k,c,a=.5,b=0.,n=.045,f=90,r=.014,e=0.):return mat('内景 · '+k,c,a,b,n,f,r,e)
    ruby=factory('暗朱','#92271e',.58,.06,.083,67)
    cream=factory('素笺','#eee7ce',.83,.01,.055,148)
    copper=factory('氧化棕铜','#8b5535',.38,.72,.18,54,.051)
    alum=factory('喷砂雾铝','#a6a39c',.33,.67,.1,91,.027)
    gold=factory('抛光金线','#dca74a',.259,.795,.11,47,.018)
    grommet=factory('阴极漆','#313234',.4,.322,.051,85)
    felts=factory('毛毡纤维','#702127',.874,.01,.227,268,.12)
    rubber=factory('橡胶','#292826',.614,.027,.09,83,.019)
    card=factory('标签米黄','#d2bd8c',.51,.031,.054,88)
    umber=factory('棕色牛皮','#684032',.512,.03,.123,182,.022)
    stem=factory('细枝','#544c2d',.59,.027,.131,43,.023)
    leaves=[factory('绿萝叶片 '+str(j),v,.452,.019,.219,75,.034) for j,v in enumerate(['#34502d','#587038','#788a43','#325c32','#425d38'])]
    glass=factory('蓝灰反射玻璃','#203543',.12,.54,.02,14)
    caramel=factory('赭黄细麻','#996338',.757,.014,.205,178,.044)
    oak_edge=factory('浅榉木封边','#b8936d',.46,.016,.056,52)
    pearl=factory('乳白罩','#f7e7bc',.41,.026,.04,76,.019,.264)
    gunmetal=factory('铁艺发蓝','#45474b',.369,.641,.115,53,.028)
    for m,e,a in [(velvet,.48,.611),(felts,.33,.713),(umber,.233,.62)]:
        sh=bsdf(m)
        if 'Sheen Weight' in sh.inputs:
            sh.inputs['Sheen Weight'].default_value=e;sh.inputs['Sheen Roughness'].default_value=a
            if 'Sheen Tint' in sh.inputs:sh.inputs['Sheen Tint'].default_value=linear('#88272f' if m!=umber else '#976551')
    for m in [ruby,shade,ink,glass]:
        sh=bsdf(m);sh.inputs['Coat Weight'].default_value=.247;sh.inputs['Coat Roughness'].default_value=.113
    # Long-grain pigment and anisotropy on brass and stainless surfaces.
    for m in [silver,gold,alum,copper,brass]:
        sh=bsdf(m)
        if 'Anisotropic IOR Level' in sh.inputs:sh.inputs['Anisotropic IOR Level'].default_value=.343
        for n in m.node_tree.nodes:
            if n.type=='BUMP':n.inputs['Distance'].default_value=.0016
        rough(m,(.5,1.92,1.5),159,.177 if m!=alum else .225,.465,.00015)

def bsdf(m):return next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')

def rough(m,scale,density,lo,hi,depth,offset=-630):
    """Object-scale grain drives both roughness variation and micro-relief."""
    if m.get('微观磨痕'):return
    m['微观磨痕']=True
    T=m.node_tree;L=T.links.new;B=bsdf(m)
    def N(kind,x,y=0):
        q=T.nodes.new('ShaderNode'+kind);q.location=(x,offset+y);return q
    co=N('TexCoord',-1200);v=N('VectorMath',-994);v.operation='MULTIPLY';v.inputs[1].default_value=scale
    L(co.outputs['Object'],v.inputs[0])
    t=N('TexNoise',-754);t.noise_dimensions='3D';L(v.outputs[0],t.inputs[0])
    t.inputs['Scale'].default_value=density;t.inputs['Detail'].default_value=2.78;t.inputs['Roughness'].default_value=.624
    r=N('MapRange',-513);r.inputs[1].default_value=.229;r.inputs[2].default_value=.779;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi
    L(t.outputs[0],r.inputs[0]);L(r.outputs[0],B.inputs['Roughness'])
    if depth:
        n=N('Bump',-306,-94);n.inputs['Strength'].default_value=.241;n.inputs['Distance'].default_value=depth
        previous=B.inputs['Normal'].links
        if previous:L(previous[0].from_socket,n.inputs['Normal'])
        L(t.outputs[0],n.inputs['Height']);L(n.outputs[0],B.inputs['Normal'])

def use(i):
    global I,shift
    I=i;shift=V((i*80,-3200,0))
    group(next(k.name for k in bpy.data.collections if k.name.startswith('INT %02d | '%i)))

def world(pos):return shift+V(pos)

def finish(p,name,bevel=0):
    o=p.end(name);o.location=shift
    if bevel>0:
        b=o.modifiers.new('磨亮倒角','BEVEL');b.width=bevel;b.segments=2;b.use_clamp_overlap=True;b.harden_normals=True
    o['陈设层']='室内精修'
    return o

def caption(title,txt,pos,size,m,rot=(pi/2,0,0),depth=.0008,font=None):
    f=bpy.data.curves.new(title,'FONT')
    f.body=txt;f.font=font or O['馆训'].data.font
    f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.extrude=depth;f.resolution_u=5
    f.materials.append(m)
    o=obj(title,f,world(pos),rot);o['陈设层']='室内精修'
    return o

def omit(o,ranges,check=None):
    """Remove complete, independent solids from a batched mesh before replacing them."""
    if check is not None:assert len(o.data.vertices)==check,(o.name,len(o.data.vertices),check)
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
    cut=[bm.verts[j] for a,b in ranges for j in range(a,b)]
    bmesh.ops.delete(bm,geom=cut,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()

def verts(o):
    a=np.empty(3*len(o.data.vertices),dtype='f')
    o.data.vertices.foreach_get('co',a)
    return a.reshape((-1,3))

def update(o,a):
    o.data.vertices.foreach_set('co',np.ascontiguousarray(a).ravel());o.data.update()

def tube(p,points,r,m,n=7,seal=True):
    """Single manifold tube swept on a parallel-transport frame."""
    rows=[];faces=[];pts=[V(j) for j in points]
    u=None
    for k,c in enumerate(pts):
        w=(pts[min(k+1,len(pts)-1)]-pts[max(0,k-1)]).normalized()
        if u is None:u=w.orthogonal().normalized()
        else:u=(u-w*w.dot(u)).normalized()
        v=w.cross(u).normalized()
        rows.extend([c+r*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n)])
        if k:
            b=(k-1)*n
            faces.extend([(b+j,b+(j+1)%n,b+n+(j+1)%n,b+n+j) for j in range(n)])
    if seal:
        top=(len(pts)-1)*n;faces.extend([tuple(reversed(range(n))),tuple(range(top,top+n))])
    p.add(rows,faces,m)

def arc(p,a,b,c,d,r,m,n=7,steps=14):
    a,b,c,d=map(V,(a,b,c,d))
    def pos(t):return a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3
    tube(p,[pos(k/steps) for k in range(steps+1)],r,m,n)

def lathe(p,base,profile,m,n=20,axis='Z'):
    """Solid of revolution. The profile runs in local positive axial direction."""
    U={'X':V((0,1,0)),'Y':V((0,0,1)),'Z':V((1,0,0))}[axis]
    W={'X':V((1,0,0)),'Y':V((0,1,0)),'Z':V((0,0,1))}[axis];Vv=W.cross(U)
    a=V(base);pts=[];faces=[]
    for i,(z,r) in enumerate(profile):
        pts.extend([a+W*z+r*(U*cos(tau*j/n)+Vv*sin(tau*j/n)) for j in range(n)])
        if i:faces.extend([((i-1)*n+j,(i-1)*n+(j+1)%n,i*n+(j+1)%n,i*n+j) for j in range(n)])
    end=n*(len(profile)-1)
    faces.extend([tuple(reversed(range(n))),tuple(range(end,end+n))])
    p.add(pts,faces,m)

def tip(p,x,y,z,size=1):
    """Trailing pothos on a stone or timber sill."""
    origin=V((x,y,z))
    lathe(p,origin,[(0,.083*size),(.012*size,.084*size),(.18*size,.121*size),(.188*size,.12*size)],shade)
    lathe(p,origin,[(.183*size,.115*size),(.192*size,.124*size),(.212*size,.122*size),(.213*size,.102*size)],card)
    lathe(p,origin,[(.21*size,.103*size),(.218*size,.107*size)],stem)
    for j in range(31):
        q=j*tau*.382;u=V((cos(q),sin(q),0));v=V((-sin(q),cos(q),0));base=origin+V((0,0,size*.206))
        wid=rr(.026,.056)*size
        l=rr(.056,.163)*size
        a=base+u*l+V((0,0,size*rr(.042,.192)))
        end=a+u*rr(.074,.13)*size+V((0,0,size*rr(-.14,.019)))
        belly=a.lerp(end,.444)+V((0,0,wid*.455))
        p.r(base,a,.0023*size,stem,5)
        n=V((0,0,-wid*.285))
        p.add([a,belly,end,a+v*.654*wid+n,belly+v*wid+n,a-v*.654*wid+n,belly-v*wid+n],[(0,1,4,3),(1,2,4),(0,5,6,1),(1,6,2)],rng.choice(leaves))

def notebook(p,x,y,z,ang,m,size=1):
    u=V((cos(ang),sin(ang),0));v=V((-sin(ang),cos(ang),0));base=V((x,y,z))
    def b(dx,dy,h,s,t,d,Mm):
        p.b(*(base+(dx*u+dy*v+V((0,0,h)))*size),s*size,t*size,d*size,Mm,ang)
    b(0,0,.0015,.19,.258,.003,m);b(0,.001,.013,.184,.25,.021,cream)
    b(0,0,.024,.19,.258,.0027,m);b(-.091,0,.013,.01,.257,.022,m)
    b(.069,0,.026,.008,.262,.0015,ruby)
    for j in range(2):b(-.018,.039-.016*j,.0257,.067-.018*j,.006,.001,brass)
    b(-.035,-.136,.004,.006,.024,.001,teal)

def beaker(p,x,y,z,m):
    a=(x,y,z)
    lathe(p,a,[(0,.033),(.005,.036),(.158,.036),(.166,.032),(.181,.027)],m,26)
    lathe(p,a,[(.004,.036),(.012,.0362)],silver,26)
    lathe(p,a,[(.172,.029),(.19,.028)],alum,26)
    lathe(p,a,[(.186,.03),(.198,.032),(.227,.032),(.23,.029)],m,26)
    p.b(x-.018,y-.026,z+.197,.014,.005,.018,alum,-.523)

def library():
    use(0)
    # Keep the inscription inside the visible bay throughout the dolly.
    cam=O['09  阅览室']
    cam.delta_location.x=.247
    cam.delta_rotation_euler.z=radians(5.15)
    O['馆训'].location.x=.59
    O['馆训'].data.size=.526
    p=Parts()
    p.b(.59,10.95,3.91,5.76,.094,.91,walnut)
    for h in [3.50,4.32]:p.b(.59,10.899,h,5.66,.009,.013,brass)
    for x in [-2.23,3.41]:p.b(x,10.899,3.91,.012,.009,.82,brass)
    for x in [-7.3,-2.55,2.55,7.3]:
        for y in [-8,-1,6]:
            p.b(x,y,1.209,.54,.54,.026,brass)
            p.b(x,y,.058,.55,.55,.114,walnut)
    for x in [-5.1,0,5.1]:
        for y in [-7.5,-3.5,.5,4.5,8.5]:
            for dx in [-1.56,1.56]:
                lathe(p,(x+dx,y,.915),[(0,.043),(.009,.045),(.018,.025),(.037,.021)],brass)
                p.b(x+dx,y,1.255,.034,.196,.087,brass)
            p.b(x,y-.095,1.231,3.22,.006,.017,brass)
            p.b(x,y+.095,1.231,3.22,.006,.017,brass)
            for j in range(3):
                xx=x+(j-1)*.847
                if rng.random()<.39:beaker(p,xx+.041,y-.32,.795,rng.choice([teal,alum,pearl,ruby]))
                if rng.random()<.65:notebook(p,xx-.157,y+.36,.795,rr(-.18,.18),rng.choice([umber,teal,caramel]))
    notebook(p,-1.284,-3.819,.795,.12,teal)
    beaker(p,-1.04,-3.762,.795,ruby)
    for y in (-6.3,-2.02,1.5,4.6,9.4):tip(p,-7.87,y,.74,1.3)
    for x in [-6.59,-3.2,4.2,6.7]:tip(p,x,10.68,3.15,1.34)
    for j in range(8):
        y=-8.75+j*2.5
        p.b(7.962,y,.63,.07,2.49,1.26,oak)
        p.b(7.933,y,1.26,.126,2.496,.066,walnut)
        if j%2:
            p.b(7.96,y,2.823,.084,1.44,2.014,walnut)
            p.b(7.905,y,2.823,.032,1.36,1.93,card)
            p.b(7.878,y,2.823,.027,1.22,1.79,cream)
            for k in range(5):
                pts=[(7.86,y-.609+i*.0609,2.38+.16*k+.12*sin(i*.31+k*.25)) for i in range(21)]
                tube(p,pts,.0085,teal if k%2 else copper,6)
    finish(p,'阅览室 · 书具与窗台',.001)
    # Matte uncoated page with reduced white reflectance, preserving the printed artwork.
    m=M['线路设计 · 插图'];T=m.node_tree;B=bsdf(m)
    mult=T.nodes.new('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.location=(-250,240)
    mult.inputs[1].default_value=(.53,.55,.57)
    T.links.new(B.inputs['Base Color'].links[0].from_socket,mult.inputs[0])
    T.links.new(mult.outputs[0],B.inputs['Base Color'])
    B.inputs['Specular IOR Level'].default_value=.21
    rough(m,(1.,1.,1.),440,.66,.91,.000045)
    for o in O:
        if o.type=='LIGHT' and o.name.startswith('案头光') and abs(o.location.x)<1 and abs(o.location.y+3199.5)<.1:o.data.energy=13
    p=Parts()
    for j in range(3):
        p.b(-.2,.123+.048*j,.811+.002*j,.033,.023,.00068,(ruby,card,teal)[j])
    ribbon=[]
    for j in range(13):
        t=j/12;z=.806-.0105*(.5-.5*cos(pi*t))
        x=-.407+.003*sin(t*pi)
        ribbon.extend([(x-.004,.024-.047*t,z),(x+.004,.024-.047*t,z)])
    p.add(ribbon,[(k,k+2,k+3,k+1) for k in range(0,24,2)],ruby)
    p.r((-.166,.082,.809),(-.158,.122,.809),.0016,brass)
    for h in [.068,.072,.161,.217]:
        x=-.17+.028*(h-.06)/.161
        p.r((x,h,.803),(x+.00041,h+.0024,.803),.00748,gold,22)
    finish(p,'流苏 · 印签与金笔')
    use(1)
    p=Parts()
    for x in (-1.1,1.6):
        facing=1 if x<0 else -1
        for j in range(7):
            y=-4.21+j*1.42
            p.b(x,y-.008,.103,.7,.032,.176,walnut)
            if j in (2,4,6):
                xx=x+.481*facing
                p.b(x+.369*facing,y,1.976,.053,.061,.226,walnut)
                p.b(xx,y,1.981,.244,.028,.147,brass)
                p.b(xx,y-.019,1.981,.226,.012,.129,teal)
                caption('书库 · 架标',f'U2  {j-(x<0):02}',(xx,y-.028,1.981),.071,cream)
                for dz in [-.092,.092]:
                    p.r((x+.372*facing,y,1.981+dz),(x+.402*facing,y,1.981+dz),.012,brass,10)
            # Slim brass rails running along the front edges of the timber shelves.
            for k in range(1,8):
                p.b(x+.372*facing,y+.71,.07+k*2.5/7,.007,1.413,.009,brass)
    p.b(.25,7.958,2.14,1.853,.076,.567,pale)
    for z in [1.892,2.388]:p.b(.25,7.912,z,1.791,.018,.011,brass)
    finish(p,'开架书库 · 索书牌',.003)

def classroom():
    use(2)
    for j,name in enumerate(['板书','板书.001','板书.002']):
        o=O[name];o.location.x=shift.x-3.40;o.data.size=(.33,.289,.291)[j]
    ob=O['阶梯 · 桌椅 · 讲台']
    omit(ob,[(17032,18792)],18792)
    p=Parts()
    p.b(0,8.235,.815,10.22,.19,.047,alum)
    for x in (-3.4,0,3.4):
        p.b(x,8.267,3.465,3.393,.07,.045,gunmetal)
    for x in [-1.7,1.7]:p.b(x,8.286,2.122,.05,.075,2.679,alum)
    for j in range(2):
        x=3.4*j
        p.r((x-1.445,8.281,2.),(x+1.44,8.281,2.),.0063,cream)
        p.r((x-1.335,8.281,1.185),(x-1.335,8.281,2.861),.0063,cream)
        curve=[]
        for k in range(105):
            t=k/104
            curve.append((x-1.335+2.68*t,8.275,2+.60*sin(3.7*pi*t)*(exp(-1.24*t) if j else 1)))
        tube(p,curve,.0116,cream,7)
        caption('粉笔字',('自由振动','阻尼振动')[j],(x,8.27,3.022),.238,cream)
    for j in range(4):p.r((j*.174-3.79,8.204,.849),(j*.174-3.715,8.204,.849),.009,cream,8)
    p.b(-2.66,8.19,.873,.187,.084,.07,walnut)
    for x in [-2.33,-1.71]:
        p.r((x,5.998,1.515),(x,5.998,1.539),.059,coal,18)
        arc(p,(x,5.998,1.539),(x,5.998,1.78),(x,5.989,1.847),(x,5.77,1.847),.008,gunmetal)
        p.r((x,5.776,1.847),(x,5.727,1.847),.017,coal,16)
    for j in range(9):
        for x in [-4.56,0,4.56]:
            if rng.random()<.71:
                notebook(p,x+rr(-1.37,1.37),3.1-j*1.06,.7975+.156*j,rr(-.12,.12),rng.choice([teal,umber,caramel]),.895)
    finish(p,'阶梯教室 · 讲台与振动曲线',.0011)

def rail():
    use(4)
    ob=O['轮缘 · 悬挂 · 轴箱'];a=verts(ob);assert len(a)==20224
    cut=[];p=Parts()
    polished=mat('内景 · 车轮踏面','#999a98',.237,.79,.049,46,.005)
    rough(polished,(2.,.066,.066),144,.15,.331,.000081)
    # One continuous wheel tread. Keep the radius at rail centre at 463 mm.
    profile=[(.661,.482),(.666,.49),(.674,.494),(.681,.494),(.688,.49),
             (.697,.475),(.702,.469),(.708,.465),(.718,.4636),(.75,.463),
             (.788,.4623),(.804,.4614),(.812,.459),(.818,.453),(.82,.442),
             (.82,.418),(.818,.415),(.818,.411),(.82,.408),(.82,.38)]
    for j,y in enumerate([-2,1.4,5]):
        start=j*6288
        a[start:start+64,0]*=.855
        for side in [-1,1]:
            k=start+864+(3112 if side==1 else 0)
            cut.append((k-800,k-544))
            lathe(p,(0,y,.831),profile if side>0 else [(-u,r) for u,r in reversed(profile)],polished,96,'X')
            p.r((side*.652,y,.831),(side*.661,y,.831),.382,gunmetal,64)
            p.r((side*.61,y,.831),(side*.652,y,.831),.177,polished,48,.224)
            p.r((side*.588,y,.831),(side*.61,y,.831),.151,coal,36)
            for t,h in enumerate([-1,1]):
                n=k+t*1160
                cut.append((n,n+1152))
                x=side*1.09;Y=y+h*.403
                lathe(p,(x,Y,0),[(.882,.132),(.895,.14),(.903,.139)],gunmetal,32)
                lathe(p,(x,Y,0),[(1.317,.13),(1.33,.144),(1.337,.144)],gunmetal,32)
                path=[]
                for q in range(177):
                    v=q/176;ang=5.5*tau*v
                    path.append((x+.102*cos(ang),Y+.102*sin(ang),.9215+v*.377))
                tube(p,path,.0185,coal,14)
            # Retain the housing and hub, replace the old bolts as complete solids.
            old=18880+224*(2*j+(side==1))
            cut.append((old+128,old+224))
            x=side*1.27
            for k in range(8):
                u=tau*k/8;Y=y+.103*cos(u);z=.831+.103*sin(u)
                p.r((x,Y,z),(x+side*.005,Y,z),.0185,gunmetal,18)
                p.r((x+side*.005,Y,z),(x+side*.022,Y,z),.0145,silver,6)
            p.r((x+.01*side,y,.831),(x+.017*side,y,.831),.052,gunmetal,36)
            p.r((x+.017*side,y,.831),(x+.021*side,y,.831),.031,alum,36)
    update(ob,a);omit(ob,cut,20224)
    o=finish(p,'轮对 · 踏面与连续螺旋弹簧')
    o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=np.bool_))
    o.data.set_sharp_from_angle(angle=radians(32))
    # Replace the metre-long rail fragments. Clear distance between running faces is 1.435 m.
    old=O['轨枕 · 龙门 · 液压装置']
    omit(old,[(2072+j*72+n,2072+j*72+n+24) for j in range(21) for n in [8,40]],9456)
    for x in (-.75,.75):
        p.b(x,1,.192,.169,21,.024,gunmetal)
        p.b(x,1,.259,.023,21,.119,gunmetal)
        p.b(x,1,.3395,.065,21,.057,polished)
        for y in range(-9,12):
            for sign in (-1,1):
                pos=x+sign*.109
                p.b(pos,y,.193,.106,.155,.026,gunmetal)
                p.b(pos-sign*.019,y,.217,.083,.076,.022,gunmetal)
                p.r((pos,y,.226),(pos,y,.24),.027,silver,6)
                p.r((pos,y,.24),(pos,y,.247),.014,coal,12)
    rails=finish(p,'轨道 · 连续钢轨与压板',.0027)
    rails['轨距 / m']=1.435
    for y in [-2,1.4,5]:
        for side in [-1,1]:
            x=.92*side
            p.r((x,y,1.643),(x,y,1.681),.147,gunmetal,28)
            for dx in [-.343,.343]:
                for dy in (-.348,.348):
                    X=2.9*side+dx
                    p.r((X,y+dy,.247),(X,y+dy,.262),.065,alum,16)
                    p.r((X,y+dy,.261),(X,y+dy,.312),.044,gunmetal,6)
            p.r((x,y-.119,4.11),(x+.11*side,y-.167,4.078),.054,alum,10)
    for y in [8,4,0,-4,-8]:
        p.b(6.93,y,1.44,.028,1.559,.737,glass)
        for k in range(6):
            p.b(6.911,y+.567-.205*k,1.405,.009,.018,.524,grommet)
            p.b(6.902,y+.567-.205*k,1.321+.036*k,.015,.076,.04,pearl)
    finish(p,'试验台 · 压头与控制柜',.0024)

def exhibit():
    use(5)
    p=Parts()
    # The display uses a 1:5 miniature. Retrofit a pair of bogies instead of isolated wheel stubs.
    omit(O['基座 · 列车模型'],[(n,n+72) for n in (1264,1368,1472,1576)]+[(1672,1680)],1680)
    h=1.2815
    for truck in [-1.76,2.34]:
        for x in [truck-.237,truck+.237]:
            p.r((x,.905,h),(x,1.335,h),.027,gunmetal,22)
            for sign in (-1,1):
                y=1.12+sign*.146
                p.r((x,y-.033,h),(x,y+.033,h),.083,coal,32)
                p.r((x,y-.025,h),(x,y+.025,h),.0835,silver,32)
                y=1.12+sign*.22
                p.r((x,y,h),(x,y+sign*.023,h),.047,gunmetal,24)
                p.r((x,y+sign*.023,h),(x,y+sign*.028,h),.023,alum,24)
        for sign in (-1,1):
            y=1.12+sign*.205
            p.b(truck,y,1.289,.604,.044,.055,gunmetal)
            p.b(truck,y,1.331,.301,.092,.045,coal)
    p.b(.389,1.12,1.307,5.69,.356,.045,coal)
    for x in [-.761,.103,.967,1.619,2.966]:
        w=.818 if x<1.1 else .438
        p.b(x,1.12,1.268,w,.429,.096,gunmetal)
        for i in range(7):p.b(x+(i-3)*.079*w,.904,1.263,.028,.007,.036,coal)
    for side in [-1,1]:
        for i in range(16):
            x=-1.73+i*.314
            p.b(x,1.12+side*.294,1.612,.233,.01,.143,gunmetal)
            p.b(x,1.12+side*.306,1.612,.212,.006,.122,glass)
    finish(p,'展柜 · 动车转向架与设备舱',.0021)
    def body(x,angle,side):
        t=min(1,(x+3.44068)/1.632)
        f=sqrt(t*(2-t))
        return (x,1.12+side*(.284*f+.003)*cos(angle)**.59,1.39+.172*t+.274*f*copysign(abs(sin(angle))**.63,sin(angle)))
    def band(side,lower,upper,mat,count):
        pts=[];faces=[]
        for i in range(count+1):
            t=i/count
            l,a=lower(t);r,b=upper(t)
            for j in range(9):
                s=j/8
                pts.append(body(l+(r-l)*s,a+(b-a)*s,side))
                if i and j:
                    h=len(pts)-1
                    f=(h-10,h-1,h,h-9)
                    faces.append(f if side<0 else tuple(reversed(f)))
        p.add(pts,faces,mat)
    for side in [-1,1]:
        band(side,lambda t:(-2.84+.671*t,.106),lambda t:(-2.778+.572*t,.682),glass,16)
        band(side,lambda t:(-2.946+.199*t,.015),lambda t:(-2.895+.172*t,.092),pearl,12)
        band(side,lambda t:(-2.62+5.91*t,-.431),lambda t:(-2.70+5.99*t,-.227),ruby,84)
    finish(p,'动车 · 驾驶室侧窗与腰线')

def auditorium():
    use(3)
    p=Parts()
    omit(O['声学反射板 · 侧台'],[(11432,12648)],15440)
    # Continuous velvet folds, with slight drift in the pleats down the drop.
    verts=[];faces=[]
    n=768
    for j in range(17):
        v=j/16
        for k in range(n+1):
            x=(k/n-.5)*22.12
            phase=x*14.9+.59*sin(x*1.7)*v+.38*cos(3*v+x)
            y=16.01+.12*sin(phase)+.035*cos(2*phase-.8)+.014*cos(phase*3)
            verts.append((x,y,1.138+v*9.132))
            a=len(verts)-1
            if k and j:faces.append((a-n-2,a-n-1,a,a-1))
    p.add(verts,faces,velvet)
    fabric=finish(p,'天佑会堂 · 丝绒大幕')
    fabric.data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=np.bool_))
    p.b(0,16.38,6.48,22.6,.24,10.89,velvet)
    p.b(0,15.95,10.612,22.34,.264,1.11,velvet)
    for y in [10.12,12.55,14.79]:
        p.b(0,y,10.236,21.32,.23,1.24,felts)
        p.b(0,y-.12,9.663,21.32,.025,.028,brass)
    for a in [-1,1]:
        p.b(a*10.87,8.265,8.28,.201,3.432,.133,gunmetal)
        for y in [6.74,9.48]:
            p.r((a*10.87,y,8.28),(a*10.87,y,11.29),.026,gunmetal)
        p.b(a*5.29,8.293,1.292,.66,.407,.292,coal)
        p.b(a*5.29,8.085,1.289,.592,.023,.212,grommet)
        for j in range(4):
            p.b(a*9.973,8.998,8.869-.337*j,.857,.542,.318,gunmetal)
            p.b(a*9.973,8.704,8.869-.337*j,.805,.057,.261,coal)
        p.b(a*9.973,9.012,9.112,.693,.396,.23,coal)
        p.b(a*6.07,7.908,1.062,5.861,.126,.095,brass)
        for j in range(21):
            p.b(a*4.54,4.337-1.04*j,.146*j+.005,.732,.068,.01,pearl)
    for j in range(5):p.b(0,7.657-.36*j,.22*(5-j)-.025,5.81,.064,.046,brass)
    p.b(0,10.943,1.566,1.017,.428,.116,ink)
    for x in [-.433,.433]:
        for y in [10.80,11.08]:
            p.r((x,y,1.145),(x,y,1.521),.031,ink,12,.044)
    finish(p,'天佑会堂 · 檐幕与脚灯',.005)
    # A thin felt strip at the key stops and a turned ivory lip on each white key.
    p.b(0,11.598,1.937,1.218,.015,.031,felts)
    for j in range(52):
        x=(j-25.5)*.02345
        p.b(x,11.414,1.922,.0227,.0054,.0047,pale)
    for a in [-1,1]:
        p.b(a*.638,11.588,1.966,.021,.048,.003,brass)
    finish(p,'钢琴 · 红毡与键唇',.00054)

def court_net(p,x,y):
    # Heights from the mat surface. The top tape drops 26 mm at mid-span.
    def high(u):return .04+1.524+.026*(u/3.05)**2
    def horizontal(h,w,m,d):
        vs=[];fs=[]
        for i in range(25):
            u=(i/24-.5)*6.10
            z=high(u)-h
            vs.extend([(x+u,y+d,z-w),(x+u,y+d,z)])
            if i:
                j=2*i;fs.append((j-2,j,j+1,j-1))
        p.add(vs,fs,m)
    horizontal(0,.0375,pale,-.0019)
    for i in range(38):horizontal(.038+.01945*i,.002,coal,.0005)
    for i in range(313):
        u=(i/312-.5)*6.10;z=high(u)
        p.add([(x+u+a,y-.0005,z-b) for b in [.76,.036] for a in [-.001,.001]],[(0,1,3,2)],coal)

def sports():
    use(6)
    p=Parts()
    pad=mat('内景 · 羽馆蓝色软包','#235c9a',.49,.03,.08,94,.018)
    deck=mat('内景 · 灰绿钢梁','#3e5554',.545,.212,.067,51,.013)
    transom=mat('内景 · 漫射高窗','#dfedf5',.378,.022,.068,13,.015,1.53)
    # Lower the existing broad light with the suspended ceiling.
    fill=next(o for o in O if o.type=='LIGHT' and o.name.startswith('漫反射') and abs(o.location.x-shift.x)<1)
    fill.location.z=9.644
    fill.data.energy*=.91
    fill.data.color=(1,.913,.8)
    # Keep the existing six green mats, replacing oversized line boundaries,
    # square-grid placeholders and the generic exposed trusses above the courts.
    ob=O['球场 · 网架']
    omit(ob,[(j*1472+8,j*1472+1472) for j in range(6)]+[(8832,14552)],14560)
    O['馆名'].data.materials[0]=teal
    p.b(0,17.522,6.366,33.16,.037,6.556,pale)
    p.b(0,0,11.353,33.68,35.935,.181,deck)
    for j in range(11):
        y=-16.5+j*3.3
        p.b(0,y,10.791,33.81,.115,.938,deck)
        p.b(0,y,10.308,33.877,.476,.099,deck)
    p.b(0,0,10.026,1.22,35.74,.424,deck)
    for j in range(22):
        y=-17.01+1.62*j
        p.b(0,y,10.026,1.264,.042,.456,gunmetal)
        if j%4==2:
            p.b(0,y+.682,9.791,.873,.777,.046,gunmetal)
            for k in range(8):p.b(0,y+.424+.076*k,9.756,.757,.032,.032,alum)
    for side in [-1,1]:
        for j in range(30):
            y=-17.4+1.20*j
            p.b(side*16.48,y,1.612,.183,1.189,3.224,pad)
        for z in [3.51,3.85,4.07]:
            p.r((side*16.309,-17.88,z),(side*16.309,17.88,z),.061,gunmetal,14)
        for x in [12.5,13.18,15.22]:
            p.r((side*x,-17.88,10.147),(side*x,17.88,10.147),.093,deck,12)
        for j in range(11):
            y=-16.5+j*3.3
            p.b(side*16.68,y,6.697,.555,.502,6.977,pale)
            p.b(side*15.667,y,10.115,1.919,.262,.31,coal)
            p.b(side*15.1,y,9.913,.38,.72,.127,lamp)
        for y in [-11.7,-4.2,4.2,11.7]:
            for k in range(3):p.b(side*(15.618+.173*k),y,.47,.153,2.377,.052,oak)
            for dy in [-.87,.87]:p.b(side*15.8,y+dy,.236,.447,.073,.473,gunmetal)
    for i in range(27):p.b((i-13)*1.22,17.43,1.61,1.21,.194,3.22,pad)
    for i in range(32):
        x=i-15.5
        p.b(x,17.46,8.24,.936,.114,1.274,transom)
        p.b(x,17.384,8.24,.954,.04,.042,gunmetal)
    for i,x in enumerate([-10,0,10]):
        for j,y in enumerate([-8,8]):
            for sign in [-1,1]:
                k=x+3.05*sign
                p.b(k+.167*sign,y,.126,.53,.348,.167,pad)
                p.r((k,y,.18),(k,y,1.581),.041,pad,14)
                p.b(k,y,1.582,.087,.089,.016,pearl)
            p.b(x+3.218,y,1.379,.298,.025,.27,pale)
            caption('北馆 · 场地号',str(1+i+j*3),(x+3.218,y-.017,1.376),.276,pad)
    finish(p,'北馆 · 蓝色护垫、通风管道与高窗',.007)
    for x in [-10,0,10]:
        for y in [-8,8]:
            for side in (-1,1):
                for dx in [2.57,3.03]:p.b(x+side*dx,y,.04052,.04,13.4,.001,pale)
                for dy in [2.,5.92,6.68]:p.b(x,y+side*dy,.0406,6.10,.04,.001,pale)
                p.b(x,y+side*4.34,.0405,.04,4.68,.001,pale)
            court_net(p,x,y)
    net=finish(p,'北馆 · 六片羽毛球场标线与球网')
    net['场地 / m']='13.40 × 6.10'
    net['网高 / m']='1.550 / 1.524'

def studio():
    use(7)
    p=Parts()
    # Seat the rails on the ties and support every tie with longitudinal stringers.
    truss=O['桁架 · 木构模型'];a=verts(truss);assert len(a)==2008
    a[-16:,2]-=.001
    update(truss,a)
    for side in [-1,1]:
        p.b(0,-1.2+side*.067,1.239,2.97,.022,.024,walnut)
        for j in range(90):
            x=(j-45)*.032
            p.b(x,-1.2+side*.063,1.269,.011,.022,.002,gunmetal)
            p.r((x,-1.2+side*.071,1.269),(x,-1.2+side*.071,1.272),.002,gold,6)
    for j in range(15):
        x=.2*(j-7)
        if j%2:
            p.b(x,-1.2,1.39,.016,.304,.013,oak_edge)
            if j<13:
                for side in [-1,1]:
                    p.r((x,-1.2+.145*side,1.395),(x+.4,-1.2-.145*side,1.395),.0033,copper,9)
        for side in [-1,1]:
            y=-1.2+side*.145
            z=1.24+.15*(j%2)
            p.b(x,y+side*.009,z,.027,.006,.021,copper)
            p.r((x,y+side*.01,z),(x,y+side*.016,z),.0049,gold,8)
            p.b(x,-1.2+.137*side,.933,.064,.063,.026,walnut)
            if not j%2:
                p.r((x-.091,y,1.229),(x,y,1.171),.0065,oak_edge)
                p.r((x+.091,y,1.229),(x,y,1.171),.0065,oak_edge)
    finish(p,'沙盘 · 上横联与节点板',.00064)
    for side in [-1,1]:
        y=-1.2+side*.246
        p.b(0,y,.92032,2.895,.00152,.00053,teal)
        for i in range(15):
            x=.2*(i-7)
            p.b(x,y,.92036,.0016,.058,.00056,teal)
            p.b(x,y,.92043,.0024,.025,.00061,ruby,-.713)
            if i<14:
                for k in range(1,5):p.b(x+k*.04,y,.92032,.00112,.013,.00051,teal)
    for line in range(6):
        pts=[(i*.019-1.54,-.752+.033*line+.045*sin(.09*i+.23*line),.92052) for i in range(163)]
        tube(p,pts,.00052,umber,5)
    finish(p,'沙盘 · 定位标线与等高线')

def build():
    """Apply to an open indoor.blend. The caller owns file saving and rendering."""
    if S.get('室内陈设版本'):return
    rng.seed(20261214)
    palette()
    for section in [library,classroom,rail,exhibit,auditorium,sports,studio]:section()
    bpy.context.view_layer.update()
    S['室内陈设版本']='2026.12.15'
