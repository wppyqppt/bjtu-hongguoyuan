"""Southern windows, exposed mullions and the library portico in the local metre axes.

Visual guides in sources/arch/reference/ (panoramas, library.jpg).
The existing shell, interior atlas, main bars and portal inscriptions are retained.
No image, project or external file is written by this module.
"""
import math
import random
from math import pi,sin,cos,sqrt
import bpy
from mathutils import Vector
from surface import Parts,mat,group,linear
from assets import age

O=bpy.data.objects
M=bpy.data.materials
MARK='南窗精修'
NAMES=('思源东楼','思源西楼','图书馆')
def done(b,p,title,bevel=0.0):
    o=p.end(b['建筑名称']+' · '+title,bevel)
    o.matrix_world=b.matrix_world.copy()
    o['arch_id']=b['arch_id'];o[MARK]=True
    return o

def layer(original,label,tone,gain,metal=.28,coat=.35):
    """Keep real angular reflection, the patina bump and coherent atlas crop."""
    name='上园 · '+label
    if M.get(name):return M[name]
    m=M['A · '+original].copy();m.name=name
    n=m.node_tree.nodes
    p=next(q for q in n if q.type=='BSDF_PRINCIPLED')
    q=next(t for t in n if '玻璃后方' in t.label)
    q.inputs[1].default_value=gain
    bias=n.new('ShaderNodeVectorMath');bias.operation='ADD'
    bias.location=(-186,355);bias.label='镀膜本色'
    bias.inputs[1].default_value=linear(tone)[:3]
    m.node_tree.links.new(q.outputs[0],bias.inputs[0])
    m.node_tree.links.new(bias.outputs[0],p.inputs['Base Color'])
    p.inputs['Metallic'].default_value=metal;p.inputs['Specular IOR Level'].default_value=.632
    p.inputs['IOR'].default_value=1.527;p.inputs['Coat Weight'].default_value=coat
    p.inputs['Coat Roughness'].default_value=.090
    m.diffuse_color=linear(tone)
    return m

def palette():
    global ash,joint,frame,bright,trim,shade,lace,soft,light,blue,bronze,gilded,stone,curtains,room,atrium
    ash=age('上园 · 花岗岩滴水',['#a29a8d','#bdb9b1','#d2d1c8','#b4b2a7'],.61,.05,22,.0008,160,1.6)
    joint=mat('上园 · 嵌缝灰','#766c59',.62,.05,.18,13,.028)
    frame=age('上园 · 墨色阳极铝',['#39332e','#54504b','#625f56','#373635'],.31,.71,11,.0007,192,3.4)
    bright=mat('上园 · 窗框拉丝高光','#ccc6b6',.258,.73,.076,28,.012)
    trim=mat('上园 · 哑银窗套','#898981',.344,.62,.092,24,.017)
    shade=mat('上园 · 双层玻璃密封胶','#2d2b2a',.64,.034,.085,19,.012)
    lace=mat('上园 · 铝合金格栅','#d3cec5',.43,.187,.121,29,.018)
    soft=mat('上园 · 瓷砖横向勒脚','#cac5b7',.58,.032,.102,16,.03)
    light=mat('上园 · 雨棚筒灯','#ffdda4',.348,.23,.06,20,.025,1.18)
    blue=mat('上园 · 内衬铝板','#537884',.27,.37,.122,7,.014)
    bronze=age('上园 · 氧化铜底',['#4b4137','#735430','#775b39','#433423'],.317,.74,10,.0009,134,1.74)
    gilded=age('上园 · 题字贴金',['#8e5b29','#b77b3c','#cf9549','#ffc574'],.286,.67,14,.00113,239,1.47)
    stone=age('上园 · 芝麻灰勒脚',['#706e68','#968f85','#a59f95','#8b8275'],.612,.043,18,.00085,163,1.73)
    curtains=[layer('阅览室玻璃','日光垂帘 '+str(j),color,g,.205,.31)
              for j,(color,g) in enumerate([('#34383a',(1.91,2.03,2.02)),('#3d3e3c',(2.98,3.07,3.1)),
              ('#383a38',(2.55,2.65,2.74)),('#222629',(1.13,1.265,1.41))])]
    room=[layer('蓝灰玻璃','侧楼采光窗 '+str(i),color,g,.25,.37)
          for i,(color,g) in enumerate([('#26343d',(1.02,1.53,1.78)),('#36454c',(1.47,1.84,2.03)),
          ('#2d3d43',(1.13,1.74,1.82)),('#24323d',(.866,1.12,1.37))])]
    atrium=[layer('钴蓝幕墙','反光中庭 '+str(i),color,g,.4,.395)
            for i,(color,g) in enumerate([('#578699',(.24,.42,.61)),('#49758d',(.3,.35,.51)),('#346282',(.26,.46,.62))])]

def windows(b,material,front_y):
    """Find only the front half of each two-triangle pane, including diagonal bays."""
    m=b.data
    index=m.materials.find('A · '+material)
    if index<0:raise KeyError(material)
    pairs={}
    for f in m.polygons:
        if f.material_index!=index or f.center.y>front_y or f.normal.y>-.65:continue
        n=f.normal.copy();n.z=0;n.normalize()
        u=Vector((-n.y,n.x,0.))
        v=[m.vertices[j].co for j in f.vertices]
        a=[u.dot(pt) for pt in v];h=[pt.z for pt in v]
        y=sum(n.dot(pt) for pt in v)/len(v)
        if max(a)-min(a)<.75 or max(h)-min(h)<.65:continue
        center=u*((max(a)+min(a))/2)+n*y;center.z=(min(h)+max(h))/2
        key=tuple(round(val,3) for val in (*center,*n,max(a)-min(a),max(h)-min(h)))
        pairs.setdefault(key,[]).append(f.index)
    for key,ids in pairs.items():
        if len(ids)==2:yield key,ids
def tint(b,ids,ma):
    m=b.data;idx=m.materials.find(ma.name)
    if idx<0:idx=len(m.materials);m.materials.append(ma)
    for f in ids:m.polygons[f].material_index=idx

def air(b,p):
    idx=b.data.materials.find('A · 烤漆白铝')
    vertices={v for f in b.data.polygons if f.material_index==idx and f.center.y<-7.3 for v in f.vertices}
    assert len(vertices)==18*24
    for i in vertices:b.data.vertices[i].co.z-=.349
    # The casing is already present. Cast brackets land against the upper tiled wall.
    for xx in (-27.6,-23.,-18.4,18.4,23.,27.6):
        for z in (8.59,15.39,18.79):
            z-=.349
            x=xx+.75
            for h in (-.262,.262):
                p.b(x+h,-7.542,z-.281,.055,.623,.053,trim)
                p.b(x+h,-7.272,z-.399,.054,.066,.275,trim)
                p.r((x+h,-7.283,z-.519),(x+h,-7.724,z-.301),.015,trim,6)
            p.r((x-.081,-7.809,z),(x-.081,-7.832,z),.206,shade,20)
            for j in range(-6,7):
                w=2*sqrt(.194**2-(.03*j)**2)
                p.b(x-.081,-7.838,z+j*.03,w,.014,.011,lace)
            for a in range(4):
                a*=pi/4;dx=.204*cos(a);dz=.204*sin(a)
                p.r((x-.081-dx,-7.85,z-dz),(x-.081+dx,-7.85,z+dz),.0062,lace,5)
            p.r((x-.081,-7.824,z),(x-.081,-7.864,z),.044,lace,12)
            p.b(x+.184,-7.821,z,.017,.009,.51,trim)
            p.b(x+.279,-7.824,z+.129,.127,.014,.052,blue)
            pts=[(x+.39,-7.64,z-.101),(x+.507,-7.64,z-.129),(x+.617,-7.505,z-.23),(x+.624,-7.232,z-.23)]
            for a,c in zip(pts,pts[1:]):p.r(a,c,.025,lace,7)

def returns(b,p,row,ma,east):
    x,y,z,nx,ny,_,w,h=row
    assert ny<-.999
    l=z-h*.5;t=z+h*.5
    broad=east and z>8.
    gap=.381 if broad else .0
    trimw=w+2*gap
    # Full-depth jambs bridge the shallow backing gap in the source GLB.
    for side in (-1,1):
        p.b(x+side*(w/2+.008),y+.04,z,.114,.212,h+.107,frame)
        p.b(x+side*(w/2-.039),y-.07,z,.026,.018,h-.037,trim)
        p.b(x+side*(trimw/2+.073),y+.067,z,.136,.423,h+.15,ash)
        if broad:
            for k in range(1,8):
                p.b(x+side*(w/2+.214),y-.025,l+k*h/8,.32,.013,.011,lace)
        p.b(x+side*.069,y-.065,z-.217,.016,.035,.174,bright)
        p.b(x+side*.054,y-.035,z-.16,.041,.061,.025,trim)
    p.b(x,y+.052,l-.048,trimw+.351,.467,.121,ash)
    p.b(x,y-.163,l-.111,trimw+.292,.038,.034,joint)
    p.b(x,y+.089,t+.078,trimw+.32,.422,.166,soft)
    p.b(x,y-.127,t+.032,trimw+.301,.032,.024,bright)
    for q in (l+.036,t-.036):p.b(x,y-.038,q,w-.06,.064,.063,frame)
    if not east and z<4.:p.b(x,y-.034,z+.545,w,.074,.08,trim)
    if z>8:
        # Reveal a 5 mm lip beyond the existing mullion.
        p.b(x,y-.055,z-.02,.038,.017,h-.043,ma)
    if east and 4.<z<8.:
        for s in (-1,1):p.b(x+s*.798,y-.034,z-.139,.052,.091,1.592,frame)

def shades(b,p,east):
    # Existing broad mullions remain. Add narrow secondary lights and setback bands.
    z0=7.92 if east else 7.815
    dz=3.45 if east else 3.4
    width=10.8 if east else 10.6
    y=-8.97 if east else -7.52
    stories=6 if east else 5
    lower=8.34 if east else 8.35;upper=28.15 if east else 24.6
    for x in (-.375,-.125,.125,.375):
        p.b(x*width,y-.057,(lower+upper)/2,.048,.127,upper-lower,frame)
        p.b(x*width-.012,y-.123,(lower+upper)/2,.014,.022,upper-lower,trim)
    for j in range(stories):
        z=z0+dz*j
        if not (east and j==1):
            p.b(0,y-.055,z+dz*.516,width,.126,.048,frame)
        p.b(0,y-.057,z+dz*.785,width,.129,.054,frame)
        if j==0:continue
        p.b(0,y-.009,z+.257,width,.023,.343,blue)
        for s in (-1,1):
            x=s*width*(.3125 if j%2==0 else .1875)
            if east and j==1:continue
            for h in (.5,.789):
                p.b(x,y-.056,z+dz*h,width/8-.093,.139,.046,frame)
            if (east and (j,s) in ((2,1),(4,-1))) or (not east and (j,s)==(2,-1)):
                # Upper hinge, braced lower edge.
                a=x-width/16+.056;c=x+width/16-.056;t=z+dz*.789;v=z+dz*.521
                points=[(a,y-.352,v),(c,y-.352,v),(c,y-.116,t),(a,y-.116,t)]
                p.add(points,[(0,1,2,3)],atrium[1])
                for u,w in zip(points,points[1:]+points[:1]):p.r(u,w,.022,frame,7)
                for xx in (a,c):p.r((xx,y-.35,v),(xx,y-.061,v+.141),.011,bright,6)
    if east:
        # Rehang the existing two central vent panels, previously separated from their frame.
        verts=[v for v in b.data.vertices if .173<abs(v.co.x)<2.526 and -9.298<v.co.y<-9.068 and 12.148<v.co.z<13.252]
        assert len(verts)==48,len(verts)
        for v in verts:
            z=v.co.z;v.co.y=y-.11-(13.25-z)*.33+(v.co.y+9.18)*.29
        for s in (-1,1):
            x=s*1.35
            for u in (-1.175,1.175):
                p.r((x+u,y-.477,12.15),(x+u,y-.112,13.25),.042,frame,8)
                p.r((x+u,y-.477,12.15),(x+u,y-.017,12.42),.022,trim,7)
            for z,d in ((13.25,.112),(12.15,.477)):
                p.b(x,y-d,z,2.422,.087,.077,frame)
            p.b(x,y-.051,13.26,2.414,.129,.108,trim)
    fascia=-12.70 if east else -11.05
    low=7.45 if east else 7.25
    for j in range(-5,6):
        p.b(j*1.207,fascia-.003,low+.467,.014,.015,.903,frame)
    p.b(0,fascia-.023,low+.042,13.612 if east else 13.813,.05,.065,trim)
    p.b(0,fascia-.006,low+.865,13.602 if east else 13.806,.023,.029,frame)
    for s in (-1,1):
        x=s*(6.15 if east else 6.0)
        for k in range(stories+2):
            p.b(x,(-9.4 if east else -7.895),4.196+k*dz,1.413 if east else 1.334,.012,.018,joint)
    if not east:air(b,p)
    b.data.update()

def inset(b,east):
    # Correct the archived boxes whose glazing projected 240 mm in front of the tiled wall.
    # Move glass, existing crosses, casings, glass brick jambs and second-floor corbels together.
    m=b.data
    shift={}
    for f in m.polygons:
        name=m.materials[f.material_index].name
        if name not in {'A · 喷砂不锈钢','A · 蓝灰玻璃','A · 压花玻璃','A · 矿物涂层 · b1_white_tile'}:continue
        if abs(f.center.x)<7.05 or abs(f.center.x)>29.23 or f.center.y>(-8.5 if east else -7.16):continue
        if name.endswith('white_tile') and (not east or not 6.88<f.center.z<7.22):continue
        if name.endswith('white_tile') and not all(6.88<m.vertices[j].co.z<7.22 for j in f.vertices):continue
        for j in f.vertices:shift[j]=.2 if f.center.z>4 else .054
    for v,t in shift.items():m.vertices[v].co.y+=t
    m.update()
    print('INSET',b.name,len(shift),flush=True)

def beds(b):
    # Replace the level outline of the two large clipped hedges in the door close-up.
    m=b.data
    for name in ('A · 黄绿植被 · 亚光','A · 朱红'):
        index=m.materials.find(name)
        vs={j for f in m.polygons if f.material_index==index and f.center.y<-9.6 for j in f.vertices}
        assert len(vs)==48
        for j in vs:
            pt=m.vertices[j].co
            pt.x=(abs(pt.x)-18.5)*.98*(1 if pt.x>0 else -1)+(18.5 if pt.x>0 else -18.5)
            center=-11.05 if '植被' in name else -11.45
            pt.y=center+(pt.y-center)*.913
            if pt.z>.78:pt.z-=.131
    m.update()
    p=Parts();rng=random.Random(31371);r=rng.uniform
    hedge=[mat('上园 · 修剪绿篱 '+str(i),c,.694,.013,.37,19,.071)
           for i,c in enumerate(('#475128','#525923','#5d6829','#697033','#8c472e','#914328','#a43f2b','#92311f'))]
    for side in (-1,1):
        for j in range(6):
            for i in range(35):
                x=side*18.5+(i-17)*.394+r(-.037,.037)
                y=-11.05+(j-2.5)*.421+r(-.048,.048)
                red=j in (1,2) and 2<=i<=32
                top=(.98 if red else .864)+r(-.056,.061)
                v=[];f=[]
                for k,(z,rad) in enumerate(((.601,.247),(top-.108,.295),(top-.021,.182))):
                    for h in range(7):
                        a=(h+.36*k)*2*pi/7
                        v.append((x+rad*cos(a)*r(.81,1.19),y+rad*sin(a)*r(.83,1.14),z+r(-.032,.032)))
                        if k:
                            q=k*7+h;t=k*7+(h+1)%7
                            f.append((q-7,t-7,t,q))
                v.append((x,y,top+.024))
                for h in range(7):f.append((14+h,14+(h+1)%7,21))
                p.add(v,f,hedge[rng.randrange(4)+(4 if red else 0)])
    done(b,p,'入口 · 小叶黄杨与秋色绿篱')

def wing(b,east,rng):
    group('A1 | 思源两翼 · 窗构造')
    p=Parts()
    m=b.data
    inset(b,east)
    panes=list(windows(b,'蓝灰玻璃',-7.1))
    side=[(q,ids) for q,ids in panes if abs(q[0])>7. and q[6]>2.]
    assert len(side)==(64 if east else 70),len(side)
    for i,(q,ids) in enumerate(side):
        tint(b,ids,rng.choices(room,(28,24,38,10))[0])
        returns(b,p,q,rng.choice((bright,trim,frame)),east)
    front=[(q,ids) for q,ids in panes if q[6]>10]
    assert len(front)==1
    tint(b,front[0][1],atrium[0 if east else 1])
    m.materials[m.materials.find('A · 喷砂不锈钢')]=trim
    if east:m.materials[m.materials.find('A · 压花玻璃')]=mat('上园 · 窄窗磨砂玻璃','#899a98',.36,.186,.128,27,.016)
    a=done(b,p,'南窗 · 四边窗套与帘影',.003)
    a['南窗数量']=len(side)
    shades(b,p,east)
    done(b,p,'中庭幕墙 · 开启扇与雨篷')
    for ch in b['建筑名称']:
        obj=O['题字 · '+b['建筑名称']+' · '+ch]
        obj.data.materials[0]=gilded
    if east:beds(b)
    print('SOUTH',b.name,len(side),flush=True)

def reading(b,p,rng):
    """Independent curtain crops, staggered frame detail and shading at both rotated corners."""
    g=Parts();uv=[]
    bays=[q for q,_ in windows(b,'阅览室玻璃',-18.) if q[6]>6.]
    assert len(bays)==8,bays
    cells=[(0,7),(3,7),(5,7),(7,7),(0,6),(1,6),(3,6),(4,6),(6,5),(7,5),
           (0,4),(3,4),(1,3),(7,3),(1,2),(3,2),(1,1),(3,1),(6,1),(0,0),(6,0),(7,0)]
    for x,y,z,nx,ny,_,w,h in bays:
        a=math.atan2(nx,-ny)
        u=Vector((cos(a),sin(a),0));n=Vector((sin(a),-cos(a),0))
        mid=Vector((x,y,z))
        def pt(s,d,q):return mid+u*s+n*d+Vector((0,0,q))
        def bar(s,d,q,r,t,l,ma):p.b(*pt(s,d,q),r,t,l,ma,a)
        for j in range(4):
            v=w*((j+.5)/4-.5);r=w/8-.016
            tone=rng.choices(curtains,(27,26,32,15))[0]
            t=h/2-.014
            g.add([pt(xx,.008,zz) for xx,zz in ((v-r,-t),(v+r,-t),(v+r,t),(v-r,t))],[(0,1,2,3)],tone)
            c,d=rng.choice(cells)
            mirror=rng.choice((0,1))
            uv.extend([((c+(.945 if i!=mirror else .055))/8,(d+(.95 if k else .05))/8) for i,k in ((0,0),(1,0),(1,1),(0,1))])
            # The narrow vertical ventilator divides only the lower part of a bay.
            v0=v+(.335 if j%2 else -.335)
            bar(v0,.056,-.28,.043,.104,h-.591,frame)
            bar(v0+.012,.111,-.274,.013,.014,h-.63,trim)
            bar(v0-.052,.072,-.44,.023,.139,.145,trim)
            bar(v,.057,.615,w/4-.063,.134,.019,bronze)
        bar(0,.026,-h*.5-.041,w+.167,.285,.081,ash)
        bar(0,.165,-h*.5-.070,w+.162,.026,.026,joint)
        bar(0,.045,h*.5+.018,w+.046,.182,.063,frame)
        for j in range(5):
            v=w*(j/4-.5)
            bar(v-.03,.103,0,.017,.026,h-.031,trim)
    q=done(b,g,'阅览室 · 转角垂帘')
    q.data.uv_layers.new(name='垂帘裁切',do_init=False).uv.foreach_set('vector',[v for pair in uv for v in pair]);q.data.update()
    q['窗格数量']=len(uv)//4

def cupola(b,p):
    """Follow the three faces of the existing glazed stack, including both opening vents."""
    mats=b.data.materials
    mats[mats.find('A · 钴蓝幕墙')]=atrium[2]
    mats[mats.find('A · 喷砂不锈钢')]=frame
    for x,y,w,k,a in ((0,-11.5175,7.9222,4,0),(-7.437,-8.437,7.423,3,-pi/4),(7.437,-8.437,7.423,3,pi/4)):
        def bar(s,d,z,width,depth,height,m):
            p.b(x+s*cos(a)+d*sin(a),y+s*sin(a)-d*cos(a),z,width,depth,height,m,a)
        for j in range(k):
            v=w*((j+.5)/k-.5)
            # Existing tilting vents on either side of the centre front.
            if a==0 and j in (0,3):
                for lo,hi in ((9.35,10.609),(11.957,21.705)):
                    bar(v,.048,(lo+hi)*.5,.042,.099,hi-lo,frame)
            else:bar(v,.046,15.525,.043,.104,12.344,frame)
        for j in range(1,8):
            z=7.25+j*1.81+.57
            if a==0 and j==2:bar(0,.04,z,w*.499,.108,.038,frame)
            else:bar(0,.04,z,w,.108,.038,frame)
        for j in range(1,9):
            bar(0,.091,7.217+j*1.81,w-.018,.022,.027,trim)
    for s in (-1,1):
        for x in (2.021,3.841):
            p.r((x*s,-11.954,10.63),(x*s,-11.58,11.927),.036,frame,8)
            p.r((x*s,-11.955,10.63),(x*s,-11.495,10.986),.017,trim,6)
        p.b(s*2.931,-11.961,10.629,1.855,.097,.075,frame)
        p.b(s*2.931,-11.566,11.931,1.875,.123,.066,frame)

def turnstile(b,p):
    # Footprint and clearances checked against the existing landing, soffit and old inner doors.
    y=-20.807;lo=1.350;hi=4.244
    glass=mat('图书馆 · 曲面夹胶','#829ea2',.116,.046,.05,7,.004)
    shader=next(t for t in glass.node_tree.nodes if t.type=='BSDF_PRINCIPLED')
    shader.inputs['Transmission Weight'].default_value=.79
    shader.inputs['Coat Weight'].default_value=.33
    shader.inputs['IOR'].default_value=1.511
    p.r((0,y,lo),(0,y,hi),.087,trim,20)
    p.r((0,y,hi),(0,y,hi+.222),1.638,frame,72)
    p.r((0,y,hi+.169),(0,y,hi+.205),1.653,trim,72)
    p.r((0,y,lo-.018),(0,y,lo+.015),1.581,trim,72)
    for i in range(4):
        a=.386+i*pi/2
        def pt(r,h):return (r*cos(a),y+r*sin(a),h)
        corners=[pt(r,h) for r,h in ((.083,lo+.064),(1.486,lo+.064),(1.486,hi-.032),(.083,hi-.032))]
        p.add(corners,[(0,1,2,3)],glass)
        for u,v in zip(corners,corners[1:]+corners[:1]):p.r(u,v,.031,frame,8)
        p.r(pt(.07,lo+1.105),pt(1.486,lo+1.105),.024,trim,8)
        # The rear pendant meets the lower soffit at 5.00 m.
        p.r(pt(.832,hi+.21),pt(.832,5.011 if i==1 else 5.361),.058,frame,10)
    for s in (-1,1):
        for j in range(16):
            def pt(k,h):
                a=(k-8)*.107
                return (s*1.571*cos(a),y+1.571*sin(a),h)
            corners=[pt(k,h) for k,h in ((j,lo+.056),(j+1,lo+.056),(j+1,hi),(j,hi))]
            p.add(corners,[((0,1,2,3) if s==1 else (3,2,1,0))],glass)
            if j in (0,8,15):
                k=j if j<15 else 16
                p.r(pt(k,lo),pt(k,hi),.038,trim,8)
            for z,r,ma in ((lo+.04,.046,frame),(hi-.021,.034,bright),(lo+1.09,.012,lace)):
                p.r(pt(j,z),pt(j+1,z),r,ma,7)
        for j in range(13):
            p.b(s*8.083,-18.951,1.458+j*.284,2.245,.191,.065,lace)
        for x in (6.981,8.089,9.184):
            p.b(s*x,-18.933,3.201,.061,.153,4.307,trim)
        for x in (2.975,4.103):
            p.r((x*s,-20.29,5.291),(x*s,-20.29,5.37),.153,frame,18)
            p.r((x*s,-20.29,5.283),(x*s,-20.29,5.297),.117,light,18)

def library(b,rng):
    group('A1 | 图书馆 · 主立面')
    p=Parts()
    reading(b,p,rng)
    done(b,p,'铜窗梃与窗槛',.0017)
    cupola(b,p)
    done(b,p,'斜向幕墙 · 副梃与上悬窗')
    mats=b.data.materials
    mats[mats.find('A · 图书馆 · 浅灰花岗岩')]=stone
    for ch in '图书馆':
        o=O['题字 · 图书馆 · '+ch]
        o.data.materials[0]=bronze
        o.data.bevel_depth=.012;o.data.bevel_resolution=2
        o.scale=(b.scale.x*1.116,)*3
    for z in (5.41,8.953):
        p.b(0,-22.608,z,22.376,.065,.053,joint)
    for s in (-1,1):
        for x in (7.307,8.565,9.823,11.081):
            p.b(x*s,-22.603,7.161,.014,.008,3.453,joint)
        for z in (5.742,6.701,7.663,8.621):
            p.b(s*9.19,-22.604,z,3.795,.011,.019,joint)
    turnstile(b,p)
    done(b,p,'门廊 · 旋转门与横向百叶')
    print('LIBRARY reading room plus entry complete',flush=True)

def build():
    rng=random.Random(81)
    for n in NAMES:
        b=O['外壳 · '+n]
        if b.get(MARK):continue
        palette()
        if n=='图书馆':library(b,rng)
        else:wing(b,n=='思源东楼',rng)
        b[MARK]='中庭分格及窗套按实景照片推演，详见 sources/arch/reference。'
        b.data.update()
    bpy.context.view_layer.update()

if __name__=='__main__':build()
