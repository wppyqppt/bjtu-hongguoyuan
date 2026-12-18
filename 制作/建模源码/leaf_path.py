"""A second wind pass for the camera travelling down Ginkgo Avenue.
Apply once to scenery.blend. The two fly-bys use delta channels only. Preserve
the horizontal coordinates of the macro shot. Refit the heights at rest.
"""
from pathlib import Path
from math import sin,cos,pi,tau
from random import Random
import bpy
from mathutils import Vector as Vec
from mathutils.bvhtree import BVHTree
from autumnfinish import A,B,U,V,Z,NAME,on_set,road,uvz,fcurves

LAND='41 | 道牙 · 散叶与风痕'
def ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)

def turn(i,f):
    # The nearby fan slips down the right shoulder of the rider.
    # A more distant follower travels behind the left side of the students.
    t=(f-A)/(B-A)
    if i==219:
        a=1.35+.164*sin(5.74*t)
        b=-1.36-.76*sin(t*pi*.974)+.24*sin(6.21*t-.07)
        z=-.042-.157*sin(t*tau-.6)
        w=ease((3216-f)/21.)
        return (a*U+b*V+z*Z)*w
    w=ease((3211-f)/23.5)
    a=.142*sin(t*tau+1.)
    b=.902+.123*sin(t*4.2-.63)+.131*cos(7.03*t)
    z=-.163-.103*sin(1.65*t*pi-1.2)
    return (a*U+b*V+z*Z)*w

def drift(o,i):
    # The original delta animation ends before the landing action. Rebuild
    # this one layer at 24 Hz, with short guard keys for the camera shutter.
    assert o.parent is None and o.animation_data.action.users==1
    channels=[c for c in fcurves(o) if c.data_path in ('delta_location','delta_rotation_euler')]
    assert len(channels)==6
    keys={}
    for c in channels:
        assert c.keyframe_points[0].co.x==A-1 and c.keyframe_points[-1].co.x<B
        pos=c.data_path=='delta_location'
        k=c.array_index
        v=[c.evaluate(f)+(turn(i,f)[k] if pos else 0) for f in range(A,B+1)]
        assert abs(v[-1])<1e-7
        pre=A-.72
        points=[(pre,c.evaluate(pre)),(A-.35,v[0]-.35*(v[1]-v[0]))]
        if pos:points+=list(zip(range(A,B+1),v))
        for f,x in points:
            c.keyframe_points.insert(f,x,options={'FAST'})
        for p in c.keyframe_points:
            p.interpolation='LINEAR'
        c.update()
    o['41 · 风迹']='银杏道横风 · 3121–3216。沿用落地帧、朝向和水平运动，垂直落点按叶脉和承托面复核。'
    return o

def fan(r):
    # Terminal and lateral notches, three different fold modes and a curled tip.
    length=r.uniform(.042,.084)
    width=length*r.uniform(.61,.903)
    tail=length*r.uniform(.28,.62);skew=r.uniform(-.11,.15)
    bowl=length*r.uniform(-.064,.113)
    lean=length*r.uniform(-.039,.041)
    phase=r.uniform(0.,tau);ridge=length*r.uniform(.012,.038)
    shoulder=r.uniform(.632,.842)
    verts=[(-length*.51,0.,0.)];faces=[]
    for k in (1,2):
        d=.514 if k==1 else 1.
        for j,(a,b) in enumerate(((-1.,.478),(-.888,.677),(-.695,.815),(-.51,.974),(-.21,1.001),(-.088,.952),(0.,shoulder),(.087,.977),(.285,1.017),(.544,.946),(.791,.784),(.968,.584),(1.,.454))):
            z=(bowl*a*a+lean*a+ridge*(sin(17.*a+phase)+.33*cos(9.*a)))*d+.00184*d*d
            v=(length*((b+skew*a+r.uniform(-.032,.032))*d-.51),width*a*d,z)
            i=len(verts);verts.append(v)
            if j:faces.append((0,i-1,i) if k==1 else (i-14,i-1,i,i-13))
    w=r.uniform(.00036,.00084)
    tip=-length*.51-tail
    k=len(verts)
    verts.extend([(tip,-w,0.),(-.47*length,-w,.00036),(-.47*length,w,.00036),(tip,w,0.)])
    faces.append((k,k+1,k+2,k+3))
    # Dried leaves align weakly with the gutter, with a smaller crosswind component.
    angle=r.uniform(0,tau) if r.random()<.73 else r.gauss(.25,.54)
    dx=U*cos(angle)+V*sin(angle);dy=V*cos(angle)-U*sin(angle)
    flo=min(p[2]for p in verts)
    profile=[x*dx+y*dy+(z-flo+.000207)*Z for x,y,z in verts]
    radius=max(q.xy.length for q in profile)
    return profile,faces,radius

def atlas(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    layers=[]
    for name in ('校园道路','行人区','路缘石 · 岗岩','斑马线 · 车道漆 · 排水箅'):
        obs=scene.objects[name]
        assert obs.matrix_world.translation.length<1.e-6
        layers.append(BVHTree.FromObject(obs,dg))
    def is_asphalt(p):
        q=p.copy();q.z=.17
        hit=layers[0].ray_cast(q,-Z,.205)[0]
        return hit is not None and abs(hit.z)<.00001 and not any(bv.ray_cast(q,-Z,.16991)[0] is not None for bv in layers[1:])
    return is_asphalt,layers

def fringe(s):
    # Existing macro blades form the windrow's centre. Ray test the gutter,
    # avoiding the drain, every original fan and the graded planting strip.
    is_asphalt,layers=atlas(s)
    r=Random(410042)
    claimed=[];stats=[]
    for o in s.objects:
        if o.name.startswith('落叶 · 扇'):
            mat=o.matrix_world
            u,v,_=uvz(mat@Vec((.038,0.,0.)))
            if v<-.52 and 8.<u<50.:claimed.append((u,v,.086*o.scale.x+.005))
        if o.name.startswith('leaf') and o.type=='MESH':
            a,b,z=uvz(o.matrix_world.translation)
            if 9.<a<48. and -4.98<b<-2.:
                for p in o.data.vertices:
                    u,v,_=uvz(o.matrix_world@p.co)
                    claimed.append((u,v,.044))
    def choose(side):
        # A biased mixture models loose tips, wakes and very sparse outliers.
        q=r.random()
        if side<2:
            width=4.15 if not side else 6.48
            frac=q**1.81
            u=(22.34-width*frac) if not side else (27.67+width*frac)
            v=-3.94+r.uniform(.098,.837)*(1.-.39*frac)+.122*sin(u*3.23+.6)
            if r.random()<.19:v+=r.uniform(.15,.79)
        elif side==2:
            u=r.gauss(24.29,1.86)
            v=-3.22+.628*(1.-ease(abs(u-24.41)/2.66))+r.gauss(.0,.303)
            if r.random()<.17:v+=r.uniform(.12,.78)
        else:
            u=r.choice([r.gauss(14.27,1.75),r.gauss(37.75,2.62),r.gauss(32.66,1.05)])
            v=-3.49+r.gauss(0.,.362)+(.19 if side==3 else 0.)
        return u,v
    origin=road(25.,-3.54,0.)
    allverts=[];allfaces=[];ids=[];sections=[];checks=[]
    for side,n in enumerate((54,72,53,29)):
        done=0
        for j in range(n*28):
            if done==n:break
            u,v=choose(side)
            if not (11.16<u<45.81 and -3.863<v<-1.52):continue
            verts,faces,rad=fan(r)
            if any((u-x)**2+(v-y)**2<(rad+R+.012)**2 for x,y,R in claimed):continue
            centre=road(u,v,0.)
            if not is_asphalt(centre):continue
            world=[centre+x for x in verts]
            if not all(is_asphalt(x) for x in world):continue
            claimed.append((u,v,rad))
            index=len(allverts)
            allverts.extend([p-origin for p in world])
            allfaces.extend(tuple(index+k for k in indices)for indices in faces)
            tone=r.choices(range(6),weights=(1,2,2,4,4,3))[0]
            ids.extend([tone]*(len(faces)-1)+[6])
            checks.append(min(p.z for p in world));done+=1
        sections.append(done)
    assert min(sections)>10 and len(checks)>=156
    me=bpy.data.meshes.new('银杏 · 近岸散叶')
    me.from_pydata(allverts,[],allfaces)
    for color in ('b48924','d19c22','eeb73d','9a622a','95672e','7b723e'):
        me.materials.append(bpy.data.materials['地被 | '+color])
    me.materials.append(bpy.data.materials['银杏 · 脉络'])
    me.polygons.foreach_set('material_index',ids)
    me.update()
    o=bpy.data.objects.new(LAND,me)
    bpy.data.collections[NAME].objects.link(o);o.location=origin
    on_set(o)
    o['落叶数']=len(checks);o['路面留缝 / mm']=round(max(checks)*1000,3)
    o['依据']='延续原集中落叶的风向，避开车辙、排水箅与道牙。疏密与单叶轮廓为艺术推定。'
    print('GINKGO',sections,len(checks),len(me.polygons),flush=True)
    return o

def shear(o):
    # Avoid a crossing pair in the wind. Short and local, with no change to the landing time.
    ch=list(fcurves(o))
    for c in ch:
        if c.data_path=='delta_location':
            for k in c.keyframe_points:
                f=k.co.x
                if 3177<f<3200:
                    k.co.y+=.125*V[c.array_index]*sin(pi*(f-3177)/23.)**2
            c.update()
        if c.data_path=='location' and c.array_index==2:
            k=c.keyframe_points[-3]
            assert k.co.x==3252
            k.co.y+=.0021
            k.interpolation='LINEAR'
            c.update()
    o['叶间距']='3189 帧侧风绕开相邻叶片，末段俯落于叶丛。'

def build():
    if bpy.data.objects.get(LAND):return bpy.data.objects[LAND]
    s=bpy.context.scene
    frame=s.frame_current
    fraction=s.frame_subframe
    try:
        s.frame_set(3290);bpy.context.view_layer.update()
        for n in (219,215):drift(s.objects[f'落叶 · 扇.{n:03}'],n)
        from settling import settle
        settle(s)
        shear(s.objects['落叶 · 扇.211'])
        return fringe(s)
    finally:
        s.frame_set(frame,subframe=fraction)
