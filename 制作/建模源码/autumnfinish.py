"""41  银杏大道  ·  临街枝冠、透光扇叶与风

Apply after polish.build to an open location stage. Original tree roots,
existing movement, lighting, lens and the next macro shot remain separate.
The new elements are a staged autumn interpretation of the campus photograph.
All geometry uses metres. No runtime handlers or external dependencies.
"""
import math
from math import sin,cos,sqrt,pi,tau,atan2
from random import Random
import bpy
import core
from surface import Parts,group,obj,mat,linear
from assets import Batch
from mathutils import Vector,Matrix,Euler

A=3121
B=3216
NAME='F | 银杏大道 · 林间秋信'
O=Vector((-149.17,-63.45,0))
U=Vector((1,.2336,0)).normalized()
V=Vector((-U.y,U.x,0))
Z=Vector((0,0,1))
ZERO=Vector((0,0,0))
RNG=Random(4193)
r=RNG.uniform
pick=RNG.choice

def road(u,v,z):return O+U*u+V*v+Z*z
def uvz(p):
    p=Vector(p)-O
    return p.dot(U),p.dot(V),p.z
def fcurves(o):
    a=o.animation_data
    if a is None or a.action is None:return []
    return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
def on_set(o):
    for f,hidden in ((A-1,True),(A,False),(B,False),(B+1,True)):
        o.hide_render=hidden
        o.keyframe_insert('hide_render',frame=f,group='41 · 镜内可见')
        o.hide_viewport=hidden
        o.keyframe_insert('hide_viewport',frame=f,group='41 · 镜内可见')
    o['唯一区间']='3121–3216'
    return o
def place(o,p,parent=None):
    o.location=p
    if parent is not None:
        o.parent=parent
        o.matrix_parent_inverse=parent.matrix_world.inverted()
    return o
def col(name,color,strength):
    """A two-sided lamina with a waxy upper surface and diffuse transmitted light."""
    m=mat('银杏道 · '+name,color,.59,0,.128,23.0,0)
    n=m.node_tree.nodes
    L=m.node_tree.links.new
    P=next(a for a in n if a.type=='BSDF_PRINCIPLED')
    P.inputs['Sheen Weight'].default_value=.047
    P.inputs['Specular IOR Level'].default_value=.198
    P.inputs['Emission Color'].default_value=linear(color)
    P.inputs['Emission Strength'].default_value=strength
    tr=n.new('ShaderNodeBsdfTranslucent')
    tr.location=(80,-355)
    tr.label='叶背散射'
    mix=n.new('ShaderNodeMixShader')
    mix.location=(358,56)
    mix.inputs[0].default_value=.372
    out=next(a for a in n if a.type=='OUTPUT_MATERIAL')
    out.location=(600,56)
    link=P.inputs['Base Color'].links[0].from_socket
    L(link,tr.inputs[0]);L(P.outputs[0],mix.inputs[1])
    L(tr.outputs[0],mix.inputs[2]);L(mix.outputs[0],out.inputs['Surface'])
    tex=next(a for a in n if a.type=='TEX_NOISE')
    tex.inputs['Detail'].default_value=1.25
    return m

def palette():
    global bark,twig,pedicel,leaf,dead,clay,ivory
    bark=bpy.data.materials['林 | 糙皮']
    twig=bpy.data.materials['林 | 枝']
    pedicel=mat('银杏道 · 叶柄','#9e7525',.8,0,.14,53,0)
    leaf=[col(k,c,b) for k,c,b in (
        ('深翠','#668025',.081),('嫩橄榄','#91a02c',.095),
        ('黄栌','#c6be22',.112),('初染','#eaca24',.109),
        ('金杏','#fdd238',.129),('杏黄','#ffde53',.136),
        ('浅金','#ffe979',.138),('蜜蜡','#db9417',.102),
        ('黄褐','#a36117',.073))]
    dead=[mat('银杏道 · 落英 %02d'%i,c,.656,0,.153,73,.034,.031) for i,c in enumerate(
        ('#d18a1c','#eda420','#e8b938','#a1662f','#764625','#ccb03c','#807032'))]
    clay=mat('树盘 · 薄土','#493a2a',.85,0,.51,14,.052)
    ivory=mat('树干 · 涂白上缘','#ad8032',.71,0,.36,16,.044)

def lamina(p,a,forward,width,scale,material,detailed=True,stem=True):
    """A rolled fan with a notch at the midrib. End scale includes the petiole."""
    D=forward.normalized()
    W=width.normalized()
    N=D.cross(W).normalized()
    W=N.cross(D).normalized()
    size=r(.056,.081)*scale
    wide=size*r(.66,.94)
    lift=size*r(-.153,.216)
    skew=r(-.16,.16)
    stem_length=r(.032,.064)*scale if stem else 0.
    c=a+stem_length*D
    # A narrow ribbon is sufficient for a sub-pixel stalk.
    tip=.00098*scale*W
    if stem:
        p.add([a-tip,c-tip,c+tip,a+tip],[(0,1,2,3)],pedicel)
    def edge(x,depth):
        return c+D*(size*(depth+skew*x))+W*(wide*x)+N*(lift*x*x+size*.035*sin(x*13))
    if detailed:
        rim=[(-.96,.465),(-.85,.716),(-.609,.879),(-.332,.996),(-.047,.951),(0,.73),(.051,.965),(.318,1.015),(.619,.87),(.84,.751),(.96,.492)]
        verts=[c]+[edge(x,y+r(-.028,.028)) for x,y in rim]
        faces=[(0,1,2,3),(0,3,4,5),(0,5,6),(0,6,7),(0,7,8,9),(0,9,10,11)]
    else:
        verts=[c,edge(-.94,.55),edge(-.658,.911),edge(-.20,1.),edge(0,.793),edge(.28,1.),edge(.62,.907),edge(.948,.529)]
        faces=[(0,1,2),(0,2,3,4),(0,4,5,6),(0,6,7)]
    # The winding follows the taper from the right-hand margin to the left.
    p.add(verts,faces,material)

def spray(tones,index,close):
    """One native branchlet prototype. Short shoots carry irregular leaf rosettes."""
    p=Parts()
    tip_x=r(.945,1.236)
    turn=r(-.27,.27)
    lift=r(-.28,.17)
    curve=r(.15,.295)
    def tip(t):return Vector((t*tip_x,turn*t*t+.055*sin(4.*t),lift*t+curve*sin(pi*t)))
    stems=[tip(i/7) for i in range(8)]
    for j,(a,b) in enumerate(zip(stems,stems[1:])):
        p.r(a,b,.0101-.00121*j,twig,5,.009-.00121*j)
    def cluster(pos,size,angle,dominant):
        n=RNG.randint(4,7) if close else RNG.randint(4,6)
        for j in range(n):
            yaw=angle+j*2.39996+r(-.41,.41)
            q=r(-.96,.59)
            f=Vector((cos(yaw)*cos(q),sin(yaw)*cos(q),sin(q)))
            w=Vector((-sin(yaw),cos(yaw),r(-.72,.72)))
            tone=dominant if r(0,1)<.65 else pick(tones)
            lamina(p,pos,f,w,r(.83,1.18)*size,leaf[tone],close)
    flavor=pick(tones)
    for j in range(8 if close else 7):
        root=(j+r(1.12,1.38))/(9.3 if close else 8.43)
        h=tip(root)
        side=1 if j%2 else -1
        yaw=side*r(.72,1.52)
        L=r(.35,.604)*(1-.35*root)
        end=h+Vector((L*cos(yaw),L*sin(yaw),r(-.255,.25)))
        mid=h.lerp(end,.49)+Vector((.026,.031*side,.047))
        p.r(h,mid,.0055,twig,4,.0036);p.r(mid,end,.00365,twig,4,.0017)
        if j%3==2:flavor=pick(tones)
        for t in (.225,.50,.754,1.) if close else (.25,.622,1.):
            d=h.lerp(mid,2*t) if t<.5 else mid.lerp(end,2*t-1)
            cluster(d,r(.96,1.11) if close else r(1.08,1.33),yaw+r(-.62,.62),flavor)
        if j%2==1:
            a=end.lerp(mid,.4)
            b=a+Vector((r(.154,.269),side*r(.063,.125),r(-.17,.24)))
            p.r(a,b,.0026,twig,4,.00114)
            cluster(b,1.,yaw,flavor)
            if close:cluster(a.lerp(b,.54),1.,yaw+.8,flavor)
    for t in (.247,.414,.511,.644,.82,.95,1.):
        cluster(tip(t),1.12 if close else 1.25,2.8*t,pick(tones))
    o=p.end('林梢 · 扇簇 %02d'%index)
    mesh=o.data
    bpy.data.objects.remove(o,do_unlink=True)
    return mesh

def varieties():
    golden=(2,3,3,4,4,4,5,5,6,7)
    clear=(2,3,3,4,4,4,5,6,6,7)
    citrus=(0,1,1,2,2,3,3,4,5)
    green=(0,0,1,1,1,2,2,3,4)
    honey=(2,3,3,4,5,7,7,8)
    return [spray(v,i,i<8) for i,v in enumerate((
        golden,golden,clear,citrus,citrus,green,honey,clear,
        golden,clear,citrus,golden))]

def axis(tree,z):
    """Use the actual tapered trunk, including each instance's nonuniform scale."""
    vv=tree.data.vertices
    out=[]
    for k in range(7):
        for half in (0,11):
            t=22*k+half
            ring=[tree.matrix_world@v.co for v in vv[t:t+11]]
            centre=sum(ring,ZERO.copy())/11
            radius=sum(math.hypot(v.x-centre.x,v.y-centre.y) for v in ring)/11
            out.append((centre,radius))
            if centre.z>=z and len(out)>1:
                a,w=out[-2];b,h=out[-1]
                f=(z-a.z)/(b.z-a.z)
                return a.lerp(b,f),w+(h-w)*f
    return out[-1]

def wind(o,phase,amount):
    """Wind at the collar is inherited from the tree, then filtered along the bow."""
    period=r(.033,.064)
    for f in range(A-2,B+6,6):
        t=f-A;wave=t*period+phase
        d=amount*(.78+.27*sin(.042*t+phase*.33))
        o.delta_rotation_euler=(d*.47*cos(wave*1.3),d*.65*sin(wave),d*(.53*sin(.8*wave)+.38*cos(1.4*wave)))
        o.keyframe_insert('delta_rotation_euler',frame=f,group='风摆')

def bough(tree,kind,end_u,end_v,end_z,base_z,lib):
    """Swept, tapering limbs with irregularly alternating forks and live leaf spurs."""
    point,radius=axis(tree,base_z)
    u,v,z=uvz(point)
    near=u<48
    sign=1 if v>0 else -1
    goal=road(end_u,end_v,end_z)
    travel=goal-point
    heading=Vector((travel.x,travel.y,0)).normalized()
    cross=Z.cross(heading)
    sag=r(-.235,.334)
    bend=r(-.38,.47)
    phase=r(0,tau)
    def stem(t):
        s=.78*t+.22*t*t
        z=travel.z*(t+.219*sin(pi*t))+sag*sin(2*pi*t)
        return heading*(math.hypot(travel.x,travel.y)*s)+Z*z+cross*(bend*sin(pi*t)+.096*sin(2*pi*t))
    n=14 if near else 9
    verts=[]
    for j in range(n+1):
        s=stem(j/n)
        if j and j<n:s+=Vector((r(-.05,.05),r(-.05,.05),r(-.031,.046)))
        verts.append(s)
    def at(t):
        i=min(n-1,max(0,int(t*n)))
        return verts[i].lerp(verts[i+1],t*n-i)
    thickness=max(.057,min(.115,radius*r(.534,.777)))
    p=Batch()
    p.fitting([(*v,thickness*(1-i/n)**1.02+.012,thickness*(1-i/n)**1.02+.014) for i,v in enumerate(verts)],bark,10 if near else 7,up=Z)
    shoots=[]
    def stemlet(source,direction,angle,scale,shade):
        key=pick({
            'A':(0,1,2,2,7,6,0),'B':(1,2,3,4,3,0,7),'C':(3,4,4,5,3,5,0),'D':(2,6,6,2,3,1,0)
        }[shade]) if near else pick((8,9,9,10,11))
        if not near and scale<1.1:scale*=1.13
        yaw=atan2(direction.y,direction.x)
        shoots.append((source,key,scale,angle,yaw,r(-.28,.28)))
    count=9 if near else 7
    for j in range(count):
        t=.18+(.767/count)*(j+r(.21,.83))
        root=at(t)
        direction=(heading*r(.32,1.04)+cross*(1 if j%2 else -1)*r(.72,1.46)).normalized()
        length=r(.72,1.61)*(1.16-.4*t)
        span=direction*length
        tip=root+span+Z*r(-.28,.854)
        mid=root.lerp(tip,.56)+Z*r(.096,.287)+cross*r(-.123,.132)
        rr=min(.041,.032*(1-t)+.012)
        p.fitting([(*root,rr,rr*1.11),(*mid,rr*.62,rr*.764),(*tip,.008,.01)],twig,6,up=Z)
        stemlet(tip,direction,r(-.46,.184),r(.92,1.29),kind)
        if j%3 or near:
            d=(direction*.63+heading*.96).normalized()
            stemlet(mid,d,r(-.198,.419),r(.797,1.12),kind)
        if near and j in (2,4,7):
            stemlet(root.lerp(mid,.679),cross*(1 if j%2 else -1),r(.037,.451),r(.73,1.01),kind)
    stemlet(verts[-1],heading,r(-.23,.17),1.116,kind)
    stemlet(at(.94),(heading*.61+cross*sign*.6).normalized(),r(.08,.36),.92,kind)
    limb=place(p.p('秋信 · 长枝 '+tree.name),point,tree)
    wind(limb,phase,r(.0032,.0082))
    for idx,(pos,k,scale,tilt,yaw,roll) in enumerate(shoots):
        ob=obj('林梢 · 风叶',lib[k],pos,(roll,-tilt,yaw))
        ob.parent=limb
        ob.scale=(scale,scale*r(.916,1.113),scale*r(.872,1.15))
        if near and idx%4==0:wind(ob,phase+idx*.194,r(.019,.048))

def canopy(s):
    lib=varieties()
    # Origin names are the actual ginkgos in this street. Height is measured
    # from the roadway. Branch tips are drawn individually in avenue axes.
    plans=[
        (74,'B',10.3,-1.62,6.55,3.92),
        (73,'C',13.2,.22,6.23,3.68),
        (175,'D',18.92,-.72,8.17,4.74),
        (40,'A',16.44,-.39,6.68,3.47),
        (40,'B',23.59,1.38,6.04,3.20),
        (72,'B',25.44,-.47,5.97,3.29),
        (176,'A',21.3,1.25,7.91,4.17),
        (39,'D',28.01,.51,6.75,3.02),
        (177,'C',31.14,.73,7.02,3.75),
        (38,'A',34.56,-.57,6.23,3.46),
        (38,'B',38.11,.91,8.11,4.61),
        (71,'B',41.71,-.49,6.47,3.43),
        (71,'A',47.31,.19,7.74,4.56),
        (70,'A',54.09,.71,6.29,3.79),
        (37,'B',51.85,-.54,7.25,4.50),
        (69,'A',58.93,-1.47,8.85,4.97),
        (36,'B',64.76,.16,7.7,4.12),
        (68,'D',67.17,-.53,6.41,3.93),
        (35,'A',73.49,-.44,8.43,4.63),
        (66,'A',80.53,.25,7.34,4.49),
        (65,'D',92.43,-.73,7.48,4.92),
    ]
    for i,shade,u,v,z,start in plans:
        tree=s.objects[f'银杏.{i:03}']
        bough(tree,shade,u,v,z,start,lib)

def drift(s):
    """Extend the leading, previously held end of the airborne leaves.
    Delta channels alone are animated; all original motion keys stay intact.
    The first subsequent landing take begins with identity deltas.
    """
    rng=Random(4123)
    rv=rng.uniform
    extended=0
    for o in list(s.objects):
        if not o.name.startswith('落叶 · 扇') or not o.animation_data:continue
        anim=fcurves(o)
        lines={f.array_index:f for f in anim if f.data_path=='location'}
        if len(lines)!=3:continue
        first=round(lines[0].keyframe_points[0].co.x)
        stop=min(B+1,first)
        if stop<=A:continue
        terminal=rv(.52,1.02)
        last=max(.02,min(2.73,(lines[2].evaluate(first)-lines[2].evaluate(first+2))*12))
        if first>B:last=.13
        wave=rv(.0,tau);travel=rv(.19,.61);across=rv(.053,.29)
        roll=rv(3.4,6.1);spin=rv(.6,2.1)*rng.choice((-1,1))
        def set_d(f,offset,angle):
            o.delta_location=offset;o.delta_rotation_euler=angle
            for prop in ('delta_location','delta_rotation_euler'):
                o.keyframe_insert(prop,frame=f,group='41 · 叶落前奏')
        set_d(A-1,ZERO,ZERO)
        for f in range(A,stop,3):
            t=(stop-f)/24.
            reach=1-math.exp(-5.*t)
            z=terminal*t+(last-terminal)*reach/5.
            u=-travel*t+.123*(sin(wave+t*3.4)-sin(wave))
            v=-across*t+.17*(cos(wave+t*3.37)-cos(wave))
            a=.90*reach*sin(t*roll+wave)
            b=.75*reach*cos(t*roll+wave)
            set_d(f,U*u+V*v+Z*z,(a,b,t*spin+.21*a))
        set_d(stop,ZERO,ZERO)
        for curve in fcurves(o):
            if not curve.data_path.startswith('delta_'):continue
            for key in curve.keyframe_points:key.interpolation='LINEAR'
            curve.update()
        extended+=1
    return extended

def skylight():
    """Long diffuse sky bounce under the arch, with narrower patches of low
    reflected sunlight projected through the real branches.
    """
    def bounce(name,a,b,w,h,power,color,slant,spread):
        data=bpy.data.lights.new('银杏道 · '+name,'AREA')
        data.shape='RECTANGLE';data.size=w;data.size_y=h
        data.energy=power;data.color=color
        data.spread=spread
        if hasattr(data,'specular_factor'):data.specular_factor=.08
        o=obj('银杏道 · '+name,data,road(*a))
        q=(road(*b)-o.location).to_track_quat('-Z','Y')
        o.rotation_euler=(q.to_matrix()@Matrix.Rotation(slant,3,'Z')).to_euler()
        o.visible_glossy=False
        if hasattr(o,'visible_transmission'):o.visible_transmission=False
        return o
    bounce('天光漫射',(22.2,1.55,4.97),(23.2,-1.1,.3),30.5,5.78,509.,(.896,.949,1.),.3,2.68)
    bounce('树隙西照 · 前段',(10.25,-6.82,7.5),(22.1,-.21,.05),2.85,.545,1387.,(1.,.813,.553),.62,1.57)
    bounce('树隙西照 · 后段',(25.43,-5.73,8.2),(37.7,.11,.16),3.18,.573,1425.,(1.,.839,.603),.19,1.62)

def build():
    s=bpy.context.scene
    if (c:=bpy.data.collections.get(NAME)) and c.get('complete'):return c
    current=s.frame_current
    original=core._active
    RNG.seed(4193)
    try:
        s.frame_set(A-1)
        c=group(NAME)
        palette()
        canopy(s)
        c['飘叶续动']=drift(s)
        skylight()
        for o in c.objects:on_set(o)
        c['complete']=1
        c['依据']='sources/references/photos/ginkgo_avenue.jpg · 形态参考。局部枝形与风动为艺术复原。'
        c['可见范围']='第 41 镜，3121 至 3216 帧'
        return c
    finally:
        core._active=original
        s.frame_set(current)
