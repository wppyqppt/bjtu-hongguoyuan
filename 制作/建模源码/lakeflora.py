"""Floating leaves with real cuts, wet rims and small wave motions. Native scene units in metres."""
import sys,os,math,bpy,json,random
from pathlib import Path
from mathutils import Vector
from math import pi,tau,cos,sin,exp,sqrt,atan2
from surface import Parts,mat,group,obj,linear
from assets import age
r=random.Random(196411);R=r.uniform
ORIGIN=Path(__file__).resolve().parent
def palette():
    global pads,sprig,reed,mid,bead,warm,cuticle
    pads=[age('明湖 · 浮叶 '+str(i+1),colors,.422,.058,24,.00087,120) for i,colors in enumerate((
       ['#64532c','#777738','#96883d','#b9b465'],['#62532b','#565f26','#70742e','#777636'],
       ['#60552a','#8b7528','#b49a44','#817833'],['#482d22','#8b5122','#b57832','#af9253']))]
    warm=[mat('明湖 · 秋信'+str(i),'#'+c,.355,.038,.248,94,.019) for i,c in enumerate(['c98931','b55b1e','c09737','ba8221','d3962d'])]
    cuticle=mat('明湖 · 枯脉','#9f793c',.32,.04,.169,90,.021)
    sprig=mat('明湖 · 低苇','#927634',.613,.03,.156,24,.023)
    reed=mat('明湖 · 苇穗','#67492c',.649,.013,.26,29,.01)
    mid=mat('明湖 · 叶脉','#726432',.316,.042,.24,36,.016)
    bead=mat('明湖 · 水膜','#60582f',.162,.151,.169,8,.007)
    for m in pads+warm+[bead]:
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Coat Weight'].default_value=.417;bs.inputs['Coat Roughness'].default_value=.124
def geometry(plant):
    p=Parts();rng=r.random()
    matid=r.choice(pads if plant else warm)
    ax=R(.799,1.14);ay=R(.86,1.03);ph=R(0,tau)
    ru=R(.038,.16);angle=R(.11,.28) if plant else 1.16
    K=35 if plant else 25
    def f(q,t):
        if plant:
            a=-pi+angle+(tau-angle*2)*q
            nominal=(.121+.019*cos(a))*(1.+.062*sin(3*a+ph)+.048*cos(7*a-ph)-.011*cos(11*a))
            u=nominal*t
            x=ax*u*cos(a);y=ay*u*sin(a)
            h=.00155+.00256*sin(3*a+ph)*t+.0054*t**8*(.45+cos(5*a+ph)*.51)+.0018*cos(13*a)*t**5
        else:
            a=(q-.5)*angle*2
            u=t*(.076-.010*a*a-.015*exp(-152*a*a)+.0021*sin(19*a+ph))
            x=(u*cos(a)-.021)*ax;y=u*sin(a)*ay
            h=.0015+.0023*t*sin(a*3+ph)+.0015*t*cos(a*26)-.0005*t**7
        return Vector((x,y,h))
    vs=[f(0,0)];faces=[]
    for i in range(K+1):
        q=(i+.000001)/K
        vs.extend(f(q,t) for t in (.262,.61,.91,1.))
        if i>0:
            a=1+(i-1)*4
            faces.append((0,a,a+4))
            for j in range(3):faces.append((a+j,a+j+1,a+j+5,a+j+4))
    p.add(vs,faces,matid)
    if plant:
        for j in range(1,10):
            q=(j-.3)/10
            p.r(f(q,.04),f(q,.65),.0006,mid,4,.00031)
            p.r(f(q,.65),f(q,.94),.00031,mid,4,.00015)
        for j in range(8):
            q=rng*(j+1.6)%1;pos=f(q,R(.32,.81))
            p.r(pos,pos+Vector((0,0,.0016)),R(.00087,.00211),bead,6,.00041)
    else:
        p.r((-.054,.004,.0011),(-.018,0,.0014),.00062,cuticle,4)
        for j in range(4):p.r(f((j+.5)/4,.075),f((j+.5)/4,.88),.00026,cuticle,3,.00011)
    o=p.end(('浮萍叶' if plant else '浮银杏')+' · 秋水')
    d=o.data;d.use_fake_user=False;bpy.data.objects.remove(o,do_unlink=True)
    return d
def inside(x,y,shore):
    a=False
    for (x1,y1),(x2,y2) in zip(shore,shore[1:]):
        if (y1>y)!=(y2>y) and x<x1+(x2-x1)*(y-y1)/(y2-y1):a=not a
    return a
def floaters():
    shore=json.load(open(ORIGIN/'sources/geo/terrain.json'))['shore']
    old=bpy.data.objects.get('风落 · 浮叶')
    assert old is not None
    locs=[(p.center.x,p.center.y) for p in old.data.polygons]
    bpy.data.objects.remove(old,do_unlink=True)
    models=[geometry(j<8) for j in range(14)]
    beds=[(-23.84,-6.29,1.46,2.29,44),(-28.11,-4.73,1.35,2.1,17),(-31.92,-6.44,1.3,1.2,19),
          (-65.41,8,.48,4.16,24),(-56.12,24.24,1.3,2.61,20),(-37.39,10.996,1.04,.17,15),
          (-52.2,13.738,.9,.71,12),(-36.2,23.31,1.2,1.51,15),(-30.0,7.39,2.65,.18,17),(-50.3,21.29,1.3,.73,11)]
    coords=[(x,y,True) for x,y in locs if r.random()<.78]
    for x,y,r1,r2,n in beds:
        for j in range(n):
            q=r.random()**.65;t=R(0,tau)
            coords.append((x+q*r1*cos(t),y+q*r2*sin(t),r.random()<.34))
    # Occasional russet leaves pushed along the field of view of the geese.
    for j in range(21):
        coords.append((R(-45.4,-39.41),R(13.551,16.141),False))
    used=[];drift=[]
    for x,y,plant in coords:
        if (x+60.96)**2+(y-26.06)**2<5.81**2 or (x+47.12)**2+(y-26.56)**2<1.88**2:continue
        if abs(y-(5.97+(x+68.25)*.1007))<.465 or (y<-13.65 and -46.5<x<-30.6):continue
        if not inside(x,y,shore) or not inside(x+.34,y+.47,shore):continue
        scale=R(.43,1.108) if plant else R(.61,1.19)
        size=scale*(.133 if plant else .061)
        if any((a-x)**2+(b-y)**2<(sz+size+.034)**2 for a,b,sz in used):continue
        used.append((x,y,size));yaw=R(-pi,pi);k=R(0,tau)
        o=obj('明湖 · '+('浮叶' if plant else '落叶'),r.choice(models[:8] if plant else models[8:]),(x,y,-.2497),(0,0,yaw))
        o.scale=(scale,scale,scale)
        if (-34<x<-21 and -7.8<y<0 or -46<x<-38 and 13<y<16.6 or -40<x<-29 and 17<y<23.3) and len(drift)<123:
            drift.append(o)
            for base,end in [(2016,2281),(3384,3481)]:
                # Small oval Lagrangian excursions on ripples, with almost no vertical lift.
                for f in range(base-4,end+7,8):
                    t=f/24.;a=3.16*t+k+x*.8+y*.3
                    o.location=(x+.008*cos(a)+.022*sin(.521*t+k),y+.006*sin(a)-.014*cos(.522*t+k),-.24984+.00026*sin(a+.3))
                    o.rotation_euler=(.014*sin(a),.021*cos(.89*a),yaw+.046*sin(.834*t+k))
                    for prop in ('location','rotation_euler'):o.keyframe_insert(data_path=prop,frame=f,group='波纹与回流')
    print('PAD',len(used),len(drift),flush=True)
def planted_edges():
    p=Parts()
    for x,y,d in [(-66.93,5.13,1.5),(-65.25,.47,1.35),(-53.52,-20.67,1.6),(-57.72,-16.84,1.4),(-67.78,16.36,.69),(-69.575,28.26,.76),(-26.01,23.77,1.2),(-28.25,36.19,1.2)]:
        for j in range(18):
            x0=x+R(-.15,.15);y0=y+R(-d,d);z=R(.15,.539);a=R(0,tau);lean=R(.038,.293)
            o=Vector((x0,y0,-.36));u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
            peak=Vector((x0,y0,z))+u*lean
            p.r(o,peak,.0047,sprig,5,.00245)
            if r.random()<.317:
                p.r(peak,peak+(peak-o).normalized()*.145,.0168,reed,7,.009)
            for s in (-1,1):
                tip=o+u*(s*R(.239,.551))+Vector((0,0,R(.244,.498)))
                verts=[]
                for k in range(7):
                    t=k/6;cen=o.lerp(tip,t)+Vector((0,0,.224*sin(t*pi)))
                    w=.0136*(1.-t**4)
                    verts.extend([cen-v*w,cen+v*w])
                p.add(verts,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(6)],sprig)
    p.end('明湖 · 湖隅枯苇')
def build():
    if bpy.data.objects.get('明湖 · 湖隅枯苇'):return
    group('H | 明湖 · 水草与秋叶')
    palette();floaters();planted_edges()
