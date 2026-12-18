"""Shot 35. Four forehand drives, contact-locked to audio/foley.json.
A two-link arm solver, planted feet, joint-driven fabric and a drag-limited
shuttle path are baked into stock Blender keys. No run-time handler.
"""
from __future__ import annotations
import bpy,sys,math,os,json,time,functools
from pathlib import Path
import numpy as np
from math import cos,sin,pi,tau,sqrt,exp
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from surface import Parts
from core import mat,obj,linear
import sprinters as S
from sprinters import X,Y,Z,rotz,roty,rotx,unit,gauss
import atelier as A
import livedin as L
ROOT=Path(__file__).resolve().parent
SOUND=json.loads((ROOT/'audio/foley.json').read_text())
HITS=[round(f[0]*24+1,6)for f in SOUND if f[1]=='球拍']
assert len(HITS)==4
CUES=[HITS[0]-13.6,*HITS,HITS[-1]+13.5]
F0,F1=2664,2713
DATE='北馆 · '
PEOPLE=[(1,1.064,.85,4.308,pi*.5+.267),(2,.986,-.816,11.84,-pi*.5+.27)]
OFF=V((480.,-3200.,0))
def solve(a,b,lo,hi,pole):
    U=b-a;d=U.length;U.normalize()
    assert abs(lo-hi)<d<lo+hi-.0001,('reach',d,lo,hi)
    q=(lo**2-hi**2+d**2)/(2*d)
    return a+U*q+unit(pole-U*pole.dot(U))*sqrt(lo**2-q**2)
def posture(i,f):
    lane,size,x,y,turn=PEOPLE[i]
    female=lane==2
    tlist=CUES[(i+1)%2::2]
    shift=0.;prep=0.;swing=0.;follow=0.;drive=0.;skip=0.;aft=0.;toe=0.;loft=0.;hit=0.;raise_arm=0.
    for n,time0 in enumerate(tlist):
        t=(f-time0)/24.
        shift+=gauss((t-.048)/.207)
        prep+=gauss((t+.152)/.115)
        follow+=gauss((t-.119)/.145)
        drive+=gauss(t/.108)
        swing+=1.465*(gauss((t-.095)/.127)-gauss((t+.095)/.127))
        skip+=gauss((t-.315)/.077)
        aft+=gauss((t+.246)/.114)
        toe+=gauss((t-.045)/.136)
        loft+=gauss((t+.034)/.247)*(.5 if n==0 else -.54 if n==1 else .3)
        hit+=gauss((t-.009)/.047)
        raise_arm+=gauss((t+.036)/.173)
    phase=(f-HITS[0]-(13. if i else 0))/26.7;a=phase*tau
    low=.785+.034*skip-.045*aft+.013*prep+.028*toe-.017*sin(a+.619)**2
    pelvis=V((-.028+.124*shift-.052*aft,-.085*shift+.053*aft,low))
    trunk=.121-.357*prep+.415*follow-.086*aft+.11*drive
    P=rotz(trunk*.45)@rotx(.057*(shift-.74*aft))
    torso=rotz(trunk)@roty(.189-.075*raise_arm+.036*follow)@rotx(.082*shift-.039*prep)
    head=rotz(-.083-.218*drive+.121*follow)@roty(-.126+.081*drive-.044*cos(a*2.0))@rotx(-.044*shift)
    limbs={}
    for side in (-1,1):
        hip=pelvis+P@V((0,side*(.087 if female else .0845),0))
        if side==1:
            pitch=.238*toe+.052*skip
            ym=.251+.041*sin(a-.22)*skip
            xm=-.183+.063*skip
            lift=.026*skip
            yaw=.273
        else:
            pitch=.123*aft+.012*skip
            ym=-.286-.028*aft;xm=.182-.145*aft
            lift=.036*aft
            yaw=-.164
        # During a heel roll, advance the ankle by the arc of the outsole.
        ankle=V((xm,ym,S.rocker(pitch)+lift))+rotz(yaw)@X*S.roll(pitch)
        knee=solve(hip,ankle,.445,.434,X+side*.143*Y)
        shoulder=pelvis+torso@V((-.014,side*(.176 if female else .193),.475))
        maxarm=(.535 if female else .575)
        if side<0:
            d=V((.953-.57*prep-.51*follow,-.117-.92*prep-.39*drive+.654*follow,-.296+.358*prep+.339*drive+.312*follow+.197*loft))
            amount=.649+.129*prep+.285*drive+.086*follow
            target=shoulder+unit(d)*maxarm*min(.966,amount)
            pole=V((-.42,-.562,-1))
        else:
            d=V((.746-.602*follow,.116+.768*follow-.064*prep,-.55+.647*prep+.24*aft))
            target=shoulder+unit(d)*maxarm*(.58+.23*prep+.091*follow)
            pole=V((-.853,.76,-.688))
        elbow=solve(shoulder,target,.288 if female else .309,.247 if female else .266,pole)
        limbs[side]=dict(phase=(phase+.13*side)%1.,hip=hip,knee=knee,ankle=ankle,shoe=rotz(yaw)@roty(pitch),
                         shoulder=shoulder,elbow=elbow,wrist=target)
    p=dict(lane=lane,female=female,phase=phase%1.,a=a,pelvis=pelvis,P=P,spine=torso,headrot=head,limbs=limbs)
    a=limbs[-1]
    forward=unit(a['wrist']-a['elbow'])
    grip=a['wrist']+(.076 if female else .083)*forward-.005*unit(forward.cross(Y))
    # The smash face is playable from both sides of the court, with residual
    # supination in the backswing, full pronation and a crossing follow-through.
    sweep=roty(swing-.098+.105*loft+.246*(1.-raise_arm))@rotx(.242+.354*raise_arm)
    long=rotz(.469*follow-.226*prep)@sweep@Z
    normal=unit( X+Y*(.096+.155*follow-.153*prep) + Z*(.124+.164*prep) )
    across=unit(long.cross(normal))
    face=across.cross(long)
    hoop=M((face,across,long)).transposed()
    world=rotz(turn)
    base=V((x,y,.04046))
    hand=base+world@grip*size
    return p,base,world,hand,world@hoop
def sweet(i,f):
    _,_,_,h,m=posture(i,f)
    return h+m@V((.013,.0,.459))
def contact(n):
    return sweet((n+1)%2,CUES[n])
def test_pose():
    for i in (0,1):
        for n in range((F1-F0)*8+1):posture(i,F0+n/8)
    for n,f in enumerate(CUES):
        j=(n+1)%2
        a=sweet(j,f)
        direction=posture(j,f)[4]@X
        velocity=(sweet(j,f+.02)-sweet(j,f-.02))*600
        print('HIT',n,f,'xyz',tuple(round(x,3)for x in a),'normal',tuple(round(x,3)for x in direction),'speed',round(velocity.dot(direction),3),flush=True)
# A feather shuttle decelerates strongly. Numerically shoot for the next string-bed
# position, including gravity and quadratic drag. All units are SI in this solver.
class Flight:
    def __init__(self,n):
        self.n=n;self.t0=CUES[n];self.t1=CUES[n+1]
        t=(self.t1-self.t0)/24.;p,q=contact(n),contact(n+1)
        self.dt=t/144.
        k=.144
        self.gravity=-9.80665*Z
        def walk(v,record=False):
            x=p.copy()
            if record:self.arr=[(x.copy(),v.copy())]
            for i in range(144):
                # Midpoint integration, with a typical time step below 4 ms.
                w=v+(self.gravity-v*(k*v.length))*(self.dt*.5)
                x=x+w*self.dt;v=v+(self.gravity-w*(k*w.length))*self.dt
                if record:self.arr.append((x.copy(),v.copy()))
            return x
        v=unit(q-p)*((exp(k*(q-p).length)-1)/(k*t))-.5*t*self.gravity
        for _ in range(8):
            x=walk(v)
            if (x-q).length<.00002:break
            D=M([list((walk(v+u*.01)-x)/.01)for u in (X,Y,Z)]).transposed()
            v+=D.inverted()@(q-x)
        z=walk(v,True)
        self.error=(z-q).length
        assert self.error<.00008
        self.arr[-1]=(q,self.arr[-1][1])
        self.crossing=min(self.arr,key=lambda p:abs(p[0][1]-8))[0]
        print('RALLY',n,'speed',round(self.arr[0][1].length,3),round(self.arr[-1][1].length,3),'net clearance',round(self.crossing.z-1.55-.034,3),'error',round(self.error,6),flush=True)
        assert self.crossing.z>1.655 and abs(self.crossing.x)<2.95
    def sample(self,f):
        t=S.clamp((f-self.t0)/(self.t1-self.t0))*144
        n=min(143,int(t));k=t-n
        return tuple(a.lerp(b,k) for a,b in zip(self.arr[n],self.arr[n+1]))
def keys(data):
    for fc in S.curves(data):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
def frame(o,f,pos,rot):
    o.location=OFF+pos;o.rotation_mode='QUATERNION'
    q=rot.to_quaternion() if isinstance(rot,M) else rot
    if o.rotation_quaternion.dot(q)<0:q.negate()
    o.rotation_quaternion=q
    o.keyframe_insert('location',frame=f)
    o.keyframe_insert('rotation_quaternion',frame=f)
def racket(n,ma):
    p=Parts()
    for z0,z1,r,mm,r2 in [(-.067,-.053,.0163,L.rubber,.015),(-.053,.104,.0143,ma,.0127),(.104,.126,.0139,L.navy,.0058),(.124,.34,.00465,L.edge,.0051),(.298,.331,.0052,ma,.0057),(.319,.341,.0042,L.silver,.0081)]:
        p.r((0,0,z0),(0,0,z1),r,mm,14,r2)
    for h in range(13):p.r((0,0,-.05+h*.012),(0,0,-.0485+h*.012),.0146,L.rubber,14,.014)
    # Small closed hoop and woven strings. The striking point is z=.459 m.
    c=Z*.459;h=.127;w=.096
    for j in range(64):
        t=tau*j/64;t1=t+tau/64
        p.r(c+Y*w*cos(t)+Z*h*sin(t),c+Y*w*cos(t1)+Z*h*sin(t1),.0047,[ma,L.rubber,L.white,L.navy,ma,L.rubber,L.white,L.navy][j//8],10)
    for q in range(-10,11):
        x=.009*q
        v=sqrt(1-(x/w)**2)*h
        p.r(c+Y*x+Z*v,c+Y*x-Z*v,.00056,L.paper,4)
    for q in range(-11,12):
        z=.01054*q
        v=sqrt(1-(z/h)**2)*w
        p.r(c+Z*z+X*.00091+Y*v,c+Z*z+X*.00091-Y*v,.00053,L.linen,4)
    return L.end(p,'训练拍 · '+n)
def make_shuttle(p,root,rot):
    # Cork nose centred at the origin. Negative Z points towards the skirt.
    base=V(root);k=rot@Z
    at=lambda v:base+rot@V(v)
    for z,r,z2,r2,m in [(.013,.003,.009,.01,L.white),(.009,.01,.004,.0124,L.white),(.004,.0124,-.009,.0128,L.paper),(-.009,.01285,-.013,.0129,L.green)]:
        p.r(base+z*k,base+z2*k,r,m,18,r2)
    for j in range(16):
        a=tau*j/16
        u=rot@V((cos(a),sin(a),0));v=k.cross(u)
        o=base+u*.0101-k*.012
        b=base+u*.032-k*.072
        p.r(o,b,.000814,L.cream,4,.0005)
        p.add([o,o.lerp(b,.412)-v*.0047,b-v*.0065-u*.0009,
               b+v*.0068+u*.00076,o.lerp(b,.412)+v*.0051],[(0,1,2,3,4)],L.paper)
    for h,r in [(.03,.0165),(.038,.01995)]:
        L.oval(p,base-k*h,rot@X*r,rot@Y*r,L.linen,.00086,22)
def shuttle():
    p=Parts();make_shuttle(p,(0,0,0),M.Identity(3))
    o=L.end(p,'白羽 · 四次平抽')
    flights=[Flight(n)for n in range(len(CUES)-1)]
    times=sorted(set([f/6 for f in range(F0*6,F1*6+1)]+[f for a in HITS for f in (a-.04,a,a+.03,a+.085,a+.18,a+.27,a+.44)]))
    for f in times:
        q=next(q for q in flights if q.t0<=f<=q.t1)
        pos,v=q.sample(f)
        orient=unit(v).to_track_quat('Z','Y')
        if q.n>0 and f-q.t0<.44:
            d=flights[q.n-1].arr[-1][1]
            old=unit(d).to_track_quat('Z','Y')
            orient=old.slerp(orient,S.step((f-q.t0)/.44))
        frame(o,f,pos,orient@Q(Z,(f-F0)*.37))
    keys(o)
    o['触拍帧']=HITS;o['飞行']='二次空气阻力 · 五段轨迹，实际击球时间取自 48 kHz 拟音分轨'
    o['飞越网带的净空 m']=[float(q.crossing.z-1.584) for q in flights]
    return o
def player(i):
    lane,size,x,y,angle=PEOPLE[i]
    tag=['近场 · 墨绿','远场 · 绯红'][i]
    t=time.monotonic();ma=S.palette(lane)
    # Distinct fabric dye lots from the athletes on the track.
    for k,col in zip(['body','panel','welt','shoe','accent'],([
        '#317675','#184756','#95ad9d','#e4e2cf','#4078a9'],[
        '#bd3922','#752534','#e98147','#e6dbd7','#cb6727'])[i]):
        ma[k]=S.shader('北馆 · '+tag+' '+k,col,.47,.119,.117,.089)
    rac=racket(tag,[L.yellow,L.edge][i])
    times=sorted(set([float(f) for f in range(F0,F1+1)]+[f for h in HITS[i::2] for f in (h-.42,h,h+.42)]))
    errors=[];ground=[];maxrise=0.;delta=[];last=None;reach=[]
    for j,f in enumerate(times):
        p,base,world,hand,r=posture(i,f)
        g=S.pose_from_joints(p,j==0)
        xyz=g.xyz()
        if j==0:
            baseparts=g.landmarks
            mesh=bpy.data.meshes.new(DATE+tag)
            mesh.from_pydata(xyz.tolist(),[],g.f);mesh.update()
            assert not mesh.validate(verbose=True)
            names=list(dict.fromkeys(g.idx))
            for name in names:mesh.materials.append(ma[name])
            mesh.polygons.foreach_set('material_index',np.array([names.index(k)for k in g.idx],dtype=np.int32))
            mesh.polygons.foreach_set('use_smooth',np.ones(len(g.f),dtype=np.bool_))
            o=obj(DATE+tag+' · 接发',mesh)
            o.location=OFF+base;o.rotation_euler.z=angle;o.scale=(size,)*3
        else:
            assert xyz.shape==last.shape
            delta.append((float(np.max(np.linalg.norm(xyz-last,axis=1))/(f-times[j-1])),f))
        assert np.isfinite(xyz).all()
        last=xyz
        lows=[]
        for sign in (-1,1):
            a,b=baseparts['shoe'+str(sign)]
            lows.append(float(xyz[a:b,2].min())*size+.00046)
        ground.append(min(lows))
        maxrise=max(maxrise,max(lows))
        name=f'步法和回球 · {f:.3f}'
        if f in HITS:name=f'触拍 · {f:.3f}'
        kb=o.shape_key_add(name=name,from_mix=False)
        if j==0:
            sk=mesh.shape_keys;sk.use_relative=False;sk.name=DATE+tag+' · 对练'
        kb.interpolation='KEY_LINEAR'
        if j:kb.data.foreach_set('co',xyz.ravel())
        sk.eval_time=kb.frame;sk.keyframe_insert('eval_time',frame=f)
        # The handle has the same motion samples as the modelled hand.
        frame(rac,f,hand,r)
    keys(rac);keys(sk)
    print('PLAYER',i,len(mesh.vertices),len(mesh.polygons),len(times),'LOW',min(ground),max(ground),'RISE',maxrise,'PEAK STEP',max(delta),'SEC',round(time.monotonic()-t,2),flush=True)
    assert min(ground)>0 and max(ground)<.002
    o['接球帧']=HITS[i::2];o['鞋底与地坪间隙 m']=[min(ground),max(ground)]
    o['服装与动作']='肩、髋、膝及前臂双骨解算。收拍、接球和回位使用绝对形态键。'
def build():
    if any(o.name.startswith(DATE+'近场')for o in bpy.context.scene.objects):return
    A.use(6);L.palette();test_pose();shuttle()
    for i in (0,1):player(i)
    lens()
    training()

def lens(a=(-3.94,-6.98,3.52),b=(-2.013,-5.768,3.145),t=(.173,7.39,2.645),w=(.04,7.31,2.50),mm=35.5):
    scene=bpy.context.scene
    c=next(m.camera for m in scene.timeline_markers if m.frame==2665)
    a,b,t,w=[V(p)+OFF for p in (a,b,t,w)]
    c.data.lens=mm;c.data.dof.aperture_fstop=5.
    for f in range(2665,2713):
        u=(f-2665)/47;u=.73*u+.27*u*u*(3-2*u)
        c.location=a.lerp(b,u)+V((0,0,.215*u*(1-u)))
        aim=t.lerp(w,u)
        c.rotation_euler=(aim-c.location).to_track_quat('-Z','Y').to_euler()
        c.data.dof.focus_distance=(aim-c.location).length
        for prop in ('location','rotation_euler'):c.keyframe_insert(prop,frame=f)
        c.data.dof.keyframe_insert('focus_distance',frame=f)
    c['机位']='越过前场球网，沿场内边线向对练者靠近。'

def training():
    # Four casters on the green mat. The trolley stays clear of the playing area.
    A.use(6)
    p=Parts();x,y,z=-4.07,7.844,.04014
    a=-.167
    u,v,k=L.basis(a)
    def c(s,t,h):return V((x,y,z))+s*u+t*v+h*k
    def rim(w,d,h,r,m):
        L.line(p,[c(s*w,t*d,h)for s,t in [(-1,-1),(-1,1),(1,1),(1,-1),(-1,-1)]],r,m)
    for s in (-1,1):
        for t in (-1,1):
            o=c(s*.26,t*.183,.03413)
            p.r(o-u*.015,o+u*.015,.034,L.rubber,32)
            p.r(o-u*.016,o+u*.016,.019,L.silver,18)
            p.r(o+v*.012,c(s*.26,t*.183,.105),.009,L.lead,9)
            p.r(c(s*.26,t*.183,.087),c(-s*.26,t*.183,.607),.0091,L.silver,8)
            p.r(c(s*.26,t*.183,.586),c(s*.274,t*.204,.911),.0093,L.net,9)
        p.r(c(s*.26,-.183,.101),c(s*.26,.183,.101),.009,L.navy)
        p.r(c(-.26,s*.183,.596),c(.26,s*.183,.596),.0088,L.navy)
        p.r(c(0,s*.167,.347),c(0,s*.203,.347),.016,L.net,12)
    p.b(*c(0,0,.595),.529,.375,.012,L.net,a)
    p.b(*c(0,0,.751),.514,.369,.287,L.indigo,a)
    rim(.265,.184,.604,.008,L.navy)
    rim(.269,.194,.859,.004,L.linen)
    rim(.274,.204,.909,.011,L.yellow)
    for t in (-1,1):
        p.b(*c(0,t*.188,.747),.117,.004,.053,L.linen,a)
        p.b(*c(-.034,t*.192,.746),.026,.005,.024,L.yellow,a)
        for j in range(3):p.b(*c(.014,t*.192,.733+j*.012),.05-j*.008,.005,.004,L.lead,a)
    L.end(p,'训练用品 · 布筐和折叠推车')
    import random
    g=random.Random(37);p=Parts()
    for j in range(6):
        for n in range(4):
            loc=c((j-2.5)*.082+g.uniform(-.012,.011),(n-1.5)*.084+g.uniform(-.011,.011),.895)
            rot=rotz(g.random()*tau)@roty(math.pi-g.random()*.99)
            make_shuttle(p,loc,rot)
    L.end(p,'训练用品 · 备用羽球')
    # Equipment sits on the mat, behind the doubles boundary.
    L.bag(3.81,15.10,.04,-.164,L.ox,'羽球馆 · 运动包',.673,.272,.314,True)
    p=Parts()
    for px,py,h,m in [(3.28,15.124,.254,L.silver),(3.39,15.09,.201,L.teal),(4.31,15.090,.328,L.paper)]:
        p.r((px,py,.0402),(px,py,.04+h),.037,m,22)
        p.r((px,py,.04+h),(px,py,.067+h),.038,L.yellow,22)
        p.r((px,py,.04+h*.698),(px,py,.04+h*.778),.0377,L.blue,22)
    L.end(p,'训练用品 · 不锈钢水杯与球筒')
