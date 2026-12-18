"""Four independent, metre-scale runners for cuts 36 and 37.

Run build() on an opened campus_release set. Each runner keeps its object,
lane, collection and camera blocking. There are no drivers or handlers to
install. The baked absolute shape-key bank edits directly in Blender.

Local axes are forward (+X), left (+Y) and up (+Z). Two of the stride
periods are fitted to the actual shoe impacts in audio/foley.json.
"""
import os, json, math
from pathlib import Path
from math import sin, cos, radians, atan2, acos, pi, tau, sqrt, exp, tan, hypot
from functools import lru_cache
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M

HERE = Path(__file__).resolve().parent
STADIUM = '西操场 · 400 m / 8 × 1.22 m'
TAG = '田径 · 落地与腾空'
STEPS = 40
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
S = (1,-1)
# lane: y at first frame, stature factor, m/s, nominal stride frames, offset
BLOCK = {
    1:(-19.35, .995, 3.225, 16.92, -1.45),
    2:( -7.68, .985, 3.148, 13.91147636, 1.50261818),
    4:(-13.52,1.047, 3.116, 15.76,  5.88),
    6:(-12.32,1.018, 3.005, 14.58216, 3.33808),
}
COLOURS = {
    # textile, dark inset, secondary seam, leggings, shorts, trainers, accents, hair, complexion
    1:('#315964','#243943','#638695','#232931','#2c3a40','#89aaaa','#f9df92','#1c1716','#b87654'),
    2:('#aa3c2b','#853729','#c85438','#252839','#292c36','#e8e4da','#e84e24','#241b19','#d29675'),
    4:('#274c72','#1e354e','#366490','#202a37','#23384c','#99adc6','#d2e3ea','#181616','#bd8768'),
    6:('#b5852d','#80582c','#cc9943','#222732','#333a40','#333b48','#f7bf32','#211a1a','#c48260')
}

def sync(lane):
    """Use a single linear phase ramp per actor, including shutter subframes."""
    y,scale,speed,period,offset=BLOCK[lane]
    f=HERE/'audio'/'foley.json'
    if lane in (2,6) and f.is_file():
        stamps=[(entry[0]-117.)*24 for entry in json.loads(f.read_text())
                if entry[1]=='步伐 · 跑道' and (entry[4]>0)==(lane==2)]
        if len(stamps)==(10 if lane==2 else 9):
            t=np.arange(len(stamps),dtype=float)
            b=float(np.dot(t-t.mean(),stamps)/np.dot(t-t.mean(),t-t.mean()))
            c=float(np.mean(stamps)-b*t.mean())
            if 6.79<b<7.5 and max(abs(np.array(stamps)-t*b-c))<.5:
                period,offset=2*b,c
    return y,scale,speed,period,2809+offset

def clamp(x,a=0,b=1): return min(b,max(a,x))
def step(x):
    x=clamp(x)
    return x*x*(3-2*x)
def gauss(x):return exp(-x*x)
def rotz(a):return M.Rotation(a,3,'Z')
def roty(a):return M.Rotation(a,3,'Y')
def rotx(a):return M.Rotation(a,3,'X')
def unit(v):return V(v).normalized()
def vec(a):return V(a)
def layercols(rgb):
    values=[int(rgb[i:i+2],16)/255 for i in (1,3,5)]
    return tuple((v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4) for v in values)

def shader(name,col,rough=.63,sheen=0.,shade=.13,bump=.12,spec=.38,scale=180):
    """Fine heather follows the undeformed mesh; no world-locked texture crawl."""
    label='田径 · '+name
    if m:=bpy.data.materials.get(label):return m
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    rgb=layercols(col)
    m.diffuse_color=(*rgb,1)
    m.roughness=rough
    nodes=m.node_tree.nodes;new=nodes.new;wire=m.node_tree.links.new
    p=next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
    for key,val in [('Base Color',(*rgb,1)),('Roughness',rough),('Specular IOR Level',spec),('Sheen Weight',sheen)]:
        p.inputs[key].default_value=val
    if not shade:return m
    uv=new('ShaderNodeTexCoord');uv.location=(-1360,60)
    v=new('ShaderNodeVectorMath');v.location=(-1150,60);v.operation='MULTIPLY'
    v.inputs[1].default_value=(1.03,.67,1.69)
    wire(uv.outputs['Generated'],v.inputs[0])
    n=new('ShaderNodeTexNoise');n.location=(-910,60)
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.4
    wire(v.outputs[0],n.inputs[0])
    ramp=new('ShaderNodeValToRGB');ramp.location=(-630,180)
    for e,t,mult in zip(ramp.color_ramp.elements,(.21,.79),(1-shade,1+shade)):
        e.position=t;e.color=(*[f*mult for f in rgb],1)
    wire(n.outputs['Fac'],ramp.inputs[0]);wire(ramp.outputs[0],p.inputs['Base Color'])
    if bump:
        h=new('ShaderNodeBump');h.location=(-360,-80)
        h.inputs['Strength'].default_value=bump;h.inputs['Distance'].default_value=.00068
        wire(n.outputs['Fac'],h.inputs['Height']);wire(h.outputs['Normal'],p.inputs['Normal'])
    return m

def palette(lane):
    base,dark,seam,tights,shorts,shoes,accent,hair,skin=COLOURS[lane]
    k=' %02d'%lane
    return {
        'body':shader('轻量防风衣'+k,base,.47,.135,.113,.16),
        'panel':shader('拼片'+k,dark,.59,.12,.09),
        'welt':shader('卷边'+k,seam,.54,.105,.08),
        'legging':shader('弹力长裤'+k,tights,.62,.12,.089,.12),
        'shorts':shader('罩裤'+k,shorts,.54,.125,.12,.12),
        'shoe':shader('鞋面'+k,shoes,.59,.08,.135,.21),
        'accent':shader('鞋跟环带'+k,accent,.48,.045,.07),
        'hair':shader('头发'+k,hair,.47,.185,.146,.125,.38,125),
        'skin':shader('肤色'+k,skin,.52,.018,.075,.063,.36),
        'lock':shader('发绺','#33221e',.41,.13,.12,.09),
        'dark':shader('发根','#141215',.54,.12,.085,.073),
        'eye':shader('眉眼','#372125',.52,.0,0),
        'lip':shader('唇色','#a75946',.61,.0,.08),
        'sock':shader('罗纹袜口','#cecdc5',.78,.16,.13,.19),
        'graphite':shader('嵌条','#151c23',.57,.068,.14),
        'outsole':shader('碳胶底','#464443',.66,.0,.151,.2),
        'sole':shader('发泡缓冲底','#c8c9c4',.62,.0,.10,.15),
        'trim':shader('反光条','#b3c0be',.37,.019,.04,.045,.55),
        'mesh':shader('透气衬里','#464855',.66,.095,.16,.22),
        'watch':shader('腕表','#171923',.27,.0,.045,.058,.52),
    }

@lru_cache(None)
def circle(n):
    return tuple((cos(tau*j/n),sin(tau*j/n),tau*j/n) for j in range(n))

class Cloth:
    """Closed ring strips. All rings are counterclockwise along the strip axis."""
    def __init__(self,topology=False):
        self.v=[];self.f=[];self.idx=[]
        self.top=topology;self.landmarks={}
    def rings(self,rows,mat,flip=False,cap=True):
        n=len(rows[0]);base=len(self.v)
        for r in rows:
            self.v.extend(r)
        if not self.top:return
        n=len(rows[0]);b=base
        dynamic=callable(mat)
        for i in range(len(rows)-1):
            assert len(rows[i+1])==n
            for j in range(n):
                q=(j+1)%n
                face=(b+j,b+q,b+n+q,b+n+j)
                self.f.append(face[::-1] if flip else face)
                self.idx.append(mat(i,j) if dynamic else mat)
            b+=n
        if cap:
            for off,reverse,j in [(base,True,0),(b,False,len(rows)-2)]:
                face=tuple(range(off,off+n))
                self.f.append(face[::-1] if reverse!=flip else face)
                self.idx.append(mat(j,0) if dynamic else mat)
    def path(self,pts,r,mat,n=6,up=None):
        # Parallel-transport the frame to avoid kinks at nearly straight bevels.
        pts=[V(x) for x in pts];frames=[];u=up
        radii=r if isinstance(r,(list,tuple)) else [r]*len(pts)
        for i,o in enumerate(pts):
            d=unit(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)])
            if u is None or d.cross(u).length_squared<1e-5:
                u=d.orthogonal().normalized()
            else:u=unit(u-d*d.dot(u))
            v=d.cross(u)
            rr=radii[i]
            frames.append([o+u*(rr*c)+v*(rr*s) for c,s,_ in circle(n)])
        self.rings(frames,mat)
    def oval(self,center,size,mat,n=12,m=8,R=None):
        o=V(center);a,b,c=size;rows=[]
        u,v,w=(X,Y,Z) if R is None else (R@X,R@Y,R@Z)
        for j in range(m):
            t=pi*((j+.13)/(m-.74)-.5)
            h=o+w*(sin(t)*c)
            rows.append([h+u*(a*ct*cos(t))+v*(b*st*cos(t)) for ct,st,_ in circle(n)])
        self.rings(rows,mat)
    def mark(self,name,begin=None,end=None):
        if self.top:self.landmarks[name]=(begin if begin is not None else len(self.v),end if end is not None else len(self.v))
    def xyz(self):
        return np.asarray(self.v,dtype=np.float32).reshape(-1,3)

def spline(x,nodes):
    """Cubic Hermite interpolation. Slopes are velocities per complete stride."""
    for j in range(1,len(nodes)):
        b=nodes[j];a=nodes[j-1]
        if x<=b[0]+1.e-8:
            d=b[0]-a[0];t=clamp((x-a[0])/d)
            return a[1]+(b[1]-a[1])*step(t)+d*t*(1-t)*((1-t)*a[2]-t*b[2])
    return nodes[-1][1]

# Rocker profile from heel to toe. Offsets in metres from the ankle axis.
# x, half-width, ground rise, upper height above the sole.
SHOE=(
    (-.083,.012,.014,.063),(-.079,.026,.008,.081),(-.069,.037,.003,.092),
    (-.052,.043,.000,.102),(-.031,.045,.000,.107),(.005,.045,.000,.112),
    (.037,.044,.001,.110),(.064,.045,.001,.099),(.086,.050,.000,.088),
    (.113,.054,.000,.078),(.138,.053,.000,.067),(.157,.049,.002,.061),
    (.177,.042,.006,.055),(.191,.032,.012,.046),(.200,.017,.020,.034),
    (.202,.007,.023,.030))
ANKLE=.084
SOLE_SAMPLES=[(x,z-ANKLE) for x,_,z,_ in SHOE]
def rocker(t):
    return max(x*sin(t)-z*cos(t) for x,z in SOLE_SAMPLES)
def roll(t):
    # dXankle/dPitch = ankle height for a rolling shoe. Integrate the actual
    # piecewise rocker to keep the active ground contact point stationary.
    return t/28*sum(rocker(t*(j+.5)/28) for j in range(28))
def foot(u,side,stride,k):
    """Zero-slip stance then a continuous push, toe drag clearance and recovery."""
    # Touchdown is u=0; flight starts after .325. Ankle is slightly in front.
    lead=.182 if k in (2,6) else .203
    end=.325
    rollx=(.63 if k==2 else .571 if k==6 else .67)
    a0=-.071 if k in (2,4) else -.10
    pitch=spline(u,[(0,a0,0),(.07,0,0),(.17,0,0),(end,rollx,5.85),
                    (.469,1.154,1.20),(.566,1.239,-.021),(.667,1.096,-3.635),
                    (.802,.369,-5.45),(.917,-.079,-.72),(1,a0,0)])
    width=.061 if k==2 else .066
    yaw=side*(.046 if k==2 else .067)
    if u<=end:
        x=lead-u*stride+roll(pitch)
        z=rocker(pitch)
        y=width+sin(abs(yaw))*roll(pitch)
    else:
        x0=lead-end*stride+roll(rollx)
        x=spline(u,[(end,x0,-stride+5.85*rocker(rollx)),
                    (.418,-.511 if k in (1,4) else -.497,0),(.533,-.405,1.68),
                    (.646,-.145,3.38),(.768,.212,2.35),(.863,.336 if k in (1,4) else .311,0),
                    (1,lead+roll(a0),-stride)])
        # Extend the contact profile smoothly into the flight interval.
        lift={1:.413,2:.449,4:.486,6:.432}[k]
        z=spline(u,[(end,rocker(rollx),.863),(.417,.305,1.68),(.568,lift,.088),
                    (.676,.396+(lift-.449)*.6,-1.172),(.782,.237,-1.32),
                    (.904,.126,-.714),(1,rocker(a0),0)])
        z=max(z,rocker(pitch)+.018*sin(pi*(u-end)/(1-end))**2)
        t=(u-end)/(1-end)
        y=width+sin(abs(yaw))*(roll(rollx)*(1-t)+roll(a0)*t)+.043*sin(pi*t)**2
        yaw+=side*.109*sin(pi*t)**2
    return V((x,side*y,z)),rotz(yaw)@roty(pitch)

def knee(hip,ankle,side):
    # Anatomical two-link solver, with the fossa facing aft.
    a,b=.445,.434
    d=ankle-hip;L=d.length
    if L>a+b-.001:
        raise ValueError(('leg reach',round(L,4),tuple(hip),tuple(ankle)))
    d=d/L
    r=(a*a-b*b+L*L)/(2*L)
    forward=X+Y*(side*.029)
    return hip+d*r+unit(forward-d*d.dot(forward))*sqrt(max(0,a*a-r*r))

def coords(a,b):
    """Right-handed frame about directed axis. +Y stays anatomical left."""
    d=unit(b-a);u=unit(Y.cross(d))
    return u,d.cross(u),d

def shoe(g,origin,R,side,lane):
    def q(x,y,z):return origin+R@V((x,y,z-ANKLE))
    # Upper, counter binding and two-compound rocker share a watertight profile.
    shape=[(-.70,0),(-.86,0),(-.98,.004),(-1,.010),(-1.01,.022),(-.99,.029),(-.96,.032),
           (-.896,.036),(-.906,.043),(-.816,.33),(-.69,.68),(-.38,.904),(0,1),(.38,.904),
           (.69,.68),(.816,.33),(.906,.043),(.896,.036),(.96,.032),(.99,.029),(1.01,.022),
           (1,.010),(.98,.004),(.86,0),(.70,0),(0,0)]
    # In the YZ plane the previous ring walks clockwise, so reverse face order.
    rows=[]
    for i,(x,w,z,h) in enumerate(SHOE):
        line=[]
        for j,(f,e) in enumerate(shape):
            rz=z+(.046+e*(h-.046) if 9<=j<=15 else e)
            if j==25:rz+=.0038
            elif j in (0,24) and i in (4,5,6):rz+=.0017
            if 7<=j<=17 and i>=13:
                rz=z+.028+(rz-z-.028)*(.66 if i==13 else .37 if i==14 else .158)
            line.append(q(x,w*f,rz))
        rows.append(line)
    def shoesole(i,j):
        if j in (23,24,25,0,1,22):
            return 'mesh' if i in (0,1,14) else ('sole' if i in (4,5) and j in (1,22) else 'outsole')
        if j in (2,3,4,5,19,20,21,18):return 'sole'
        if j in (6,17):return 'accent' if i in (0,1,2,3,4,5,10,11,12) else 'sole'
        if i<=2 and j in (10,11,12,13):return 'accent'
        if i<=4 and j in (8,9,14,15):return 'panel'
        if i>=12:return 'trim'
        return 'shoe'
    a=len(g.v);g.rings(rows,shoesole,flip=True);g.mark('shoe'+str(side),a)
    # Instep laces, heel pull tab and moulded quarter.
    for j in range(5):
        x=.036+.0155*j;h=.113-.0068*j
        g.path([q(x,-.026,h-.012),q(x+.005,0,h+.002),q(x+.009,.026,h-.015)],.00215,'sock',5,Z)
    g.path([q(-.078,0,.059),q(-.081,0,.085),q(-.075,0,.109),q(-.067,.001,.098)],.0041,'accent',6,Y)
    for s in S:
        g.path([q(-.073,.033*s,.048),q(-.045,.043*s,.058),q(-.019,.041*s,.061),q(.009,.043*s,.049),
                q(.04,.044*s,.043),q(.075,.043*s,.060)],.003,'trim' if lane!=6 else 'accent',6,Z)
    # A split heel and separate toe tread blocks give the foot a readable underside.
    # Keep the blocks inside the sampled support profile to retain sub-mm contact.
    for j in (2,3,4,6,7,8,9,10,11,12):
        x,w,z,h=SHOE[j]
        for s in S:
            g.path([q(x-.001,s*.013,z+.0015),q(x,s*.57*w,z+.00155),q(x+.001,s*.77*w,z+.00162)],
                   .0014,'outsole',5,Z)
    # Foam channels and colour flashes are recessed, keeping tread height exact.
    for j in (2,6,7,9,10):
        x,w,z,h=SHOE[j]
        g.path([q(x-.001,0,z+.0024),q(x,.0001,z+.0023)],.00095,'accent' if lane==2 else 'sole',6,Z)
    g.path([q(x,0,z+.00205)for x,w,z,h in SHOE[2:13]],.00186,'accent' if lane==2 else 'sole',6,Y)

def skeleton(lane,phase):
    y,scale,speed,period,_=BLOCK[lane]
    stride=(speed*period/24)/scale
    a=phase*tau;female=lane==2
    drop={1:.028,2:.027,4:.031,6:.029}[lane]
    # A slight fore/aft change in COM follows the braking and propulsion phases.
    z=.876-drop*cos(2*a-1.851)
    sideways=.015*cos(a-.896)
    pelvis=V((-.0045*sin(2*a+.47),sideways,z))
    twist=-.116*cos(a+.805)
    rollHip=.043*cos(a-.891)
    P=rotz(twist)@rotx(rollHip)
    spine=rotz(.194*cos(a+.743))@roty({1:.18,2:.143,4:.188,6:.134}[lane]+.016*cos(2*a-.628))@rotx(-.035*cos(a-.76))
    headrot=rotz(.073*cos(a+.89))@roty(.066+.018*sin(a*2-.632))@rotx(-.017*cos(a-1.15))
    shoulder=.176 if female else .193
    limbs={}
    for s in S:
        u=(phase+(0 if s==1 else .5))%1
        hip=pelvis+P@V((0,s*(.087 if female else .0845),.0))
        ankle,R=foot(u,s,stride,lane)
        kn=knee(hip,ankle,s)
        # Left arm opposes the left foot. The hand crosses towards the sternum
        # on the power stroke and relaxes laterally during the backswing.
        b=tau*u
        amp={1:.539,2:.608,4:.652,6:.589}[lane]
        arm=-.16-amp*cos(b+.694)-.052*sin(2*b+.95)
        flex={1:1.424,2:1.582,4:1.516,6:1.469}[lane]
        elbowflex=arm+flex-.189*cos(b+.812)
        A=pelvis+spine@V((-.014,s*shoulder,.475))
        E=A+unit((sin(arm),s*(.195+.096*cos(b+.692)),-cos(arm)))*(.288 if female else .309)
        W=E+unit((sin(elbowflex),-s*(.193-.131*cos(b+.714)),-cos(elbowflex)))*(.247 if female else .266)
        limbs[s]=dict(phase=u,hip=hip,knee=kn,ankle=ankle,shoe=R,shoulder=A,elbow=E,wrist=W)
    return dict(lane=lane,female=female,phase=phase,a=a,pelvis=pelvis,P=P,spine=spine,headrot=headrot,limbs=limbs)

def bent_path(lo,joint,hi,lower,arc,upper,r):
    """Sweep a rounded hinge. The inside of a flexed knee cannot use a
    mitered cylinder: it would fold back through itself at recovery.
    Keep the inner arc tangent. Pull the outside over the patella separately.
    """
    a=unit(joint-lo);b=unit(hi-joint)
    turn=a.angle(b)
    axis=unit(a.cross(b));c=cos(turn*.5)
    jog=max(r*.58,tan(turn*.5)*r)
    R=jog/tan(turn*.5)
    bend=joint-jog*a
    lift=joint+jog*b
    centre=bend+axis.cross(a)*R
    out=[]
    for u,d,w in lower:out.append((lo.lerp(bend,u),a,d,w,None,0.))
    for u,d,w in arc:
        direction=M.Rotation(u*turn,3,axis)@a
        outside=direction.cross(axis)
        weight=sin(pi*u)**1.68
        out.append((centre+outside*R,direction,d,w,outside,R*(1/c-1)*weight))
    for u,d,w in upper:out.append((lift.lerp(hi,u),b,d,w,None,0.))
    return out

def thigh_gussets(g,p):
    h=p['pelvis'];rot=p['P'];k=p['lane']
    f=p['female'];a=p['a']
    dep=[(-.122,.061,.064,-.013),(-.104,.082,.102,-.014),(-.086,.098,.136,-.016),
         (-.064,.116,.157,-.019),(-.039,.124,.170,-.017),(-.004,.122,.168,-.013),
         (.024,.117,.157,-.010),(.066,.109,.148,-.005),(.092,.110,.143,-.004),(.122,.097,.132,-.003)]
    rows=[]
    for z,d,w,x in dep:
        row=[]
        for ct,st,t in circle(24):
            y=w*st
            # Cloth over glutei, soft central seam and a narrow rear pocket.
            ratio=1-.226*gauss(y/.027)*gauss((z+.073)/.055)*max(-ct,0)
            wave=.0035*sin(4*t+2*a+z*23)*gauss((z-.004)/.072)
            point=(x+ct*(d*ratio+wave),y,z+.004*sin(3*t+a))
            row.append(h+rot@V(point))
        rows.append(row)
    g.rings(rows,'shorts' if k in (1,6) else 'legging')

def leg(g,p,s):
    k=p['lane'];f=p['female'];a=p['a']
    A=p['limbs'][s];H=A['hip'];B=A['knee'];C=A['ankle'];q=A['phase']*tau
    shoe(g,C,A['shoe'],s,k)
    # Rib socks, Achilles, calf, patella and quadriceps. Radii are anatomical.
    lower=[(-.103,.026,.027),(-.045,.032,.032),(.013,.036,.033),
           (.076,.036,.034),(.099,.0365,.0345),(.114,.0371,.0358),(.167,.036,.034),
           (.197,.037,.035),(.215,.038,.036),(.236,.038,.036),(.254,.037,.035),
           (.276,.035,.033),(.313,.036,.034),(.398,.039,.035),(.517,.045,.041),
           (.634,.052,.046),(.771,.058,.051),(.863,.061,.053),(.952,.059,.051)]
    joint=[(0,.057,.051),(.16,.052,.049),(.34,.052,.049),(.50,.056,.050),
           (.67,.056,.051),(.85,.057,.054),(1,.061,.056)]
    upper=[(.092,.065,.058),(.161,.068,.059),(.235,.071,.061),
           (.352,.078,.066),(.48,.085,.071),(.606,.091,.076),(.729,.095,.079),
           (.856,.097,.081),(.942,.095,.081),(1.054,.082,.075),(1.114,.073,.063)]
    path=bent_path(C,B,H,lower,joint,upper,.091)
    rows=[];n=20
    for i,(o,d,D,W,outward,shift) in enumerate(path):
        u=unit(Y.cross(d));v=d.cross(u)
        offset=-.009*gauss((i-16.2)/3.2)+.006*gauss((i-26.8)/2.25)-.004*gauss((i-33)/3)
        depth=D*(1 if f else 1.046)
        span=W*(1 if f else 1.039)
        row=[]
        for ct,st,t in circle(n):
            side=s*st
            # Seams, tension over knee, gathers at the cuff and a two-lobed calf.
            ripple=.0016*sin(i*2.23+cos(t*2+.35)*1.8+sin(q)*.81)*gauss((i-9)/3.5)
            ripple+=.0017*sin(t*3.1+i*2.15)*gauss((i-21)/3.1)*max(0,-ct)
            muscle=.0023*gauss((i-16.33-.92*side)/2.1)*(1+sin(t*4.))
            outer=.002*gauss((i-28.6)/2.3)*max(side,0)
            if k==4 and i>4:
                ripple+=.0039*(1+.47*sin(t*4+i*1.95+.29*sin(q)))
                ripple+=.0029*gauss((i-12)/3.1)*sin(i*3.22+2.63*cos(t))
            disp=depth+ripple+muscle+outer
            facet=u*(ct*disp+offset)+v*((span+ripple+outer)*st)
            if shift:
                t0=clamp((unit(facet).dot(outward)+1)*.5)
                facet+=outward*(shift*t0**1.23*.904)
            row.append(o+facet)
        rows.append(row)
    def pants(i,j):
        outer=(j if s>0 else (n-j-1)%n)
        if i<10:
            if i in (4,7):return 'panel' if k!=4 else 'trim'
            if i==8:return 'accent'
            if k==4 and i>4:return 'graphite'
            return 'sock'
        if k==1:return 'skin'
        if k==6 and i>=27:return 'shorts'
        if i==10:return 'graphite'
        if outer in (5,6) and k==2 and 12<i<17:return 'mesh'
        if outer in (4,5) and k==4 and i>13:return 'panel'
        if outer==5 and k==4 and i>14:return 'welt'
        if outer in (5,6,7) and i in (12,13) and k in (2,6):return 'trim'
        return 'legging'
    i0=len(g.v);g.rings(rows,pants);g.mark('leg'+str(s),i0)
    if k==2:
        # Curved flatlock side seam of a compression panel.
        g.path([rows[i][6 if s>0 else 14] for i in range(14,33)],.00116,'mesh',5,Y)
    if k in (1,6):
        # Relaxed running shorts over compression fabric or bare lower legs.
        parts=[];n2=24
        D,F,T=coords(B,H)
        for i,(u,r,w) in enumerate([(.429,.085,.075),(.433,.089,.078),(.445,.091,.081),
                                  (.465,.092,.081),(.512,.092,.082),(.579,.096,.084),
                                  (.698,.102,.086),(.817,.106,.090),(.913,.111,.091),
                                  (1,.108,.088),(1.073,.097,.083),(1.143,.090,.075)]):
            line=[]
            for ct,st,t in circle(n2):
                roll=(.005*sin(t*5+.16*sin(q)+.16*i)+.003*cos(10*t+.24*i))*exp(-i*.135)
                low=max(0,s*st)**11*.031+.004*sin(t*7+q)
                point=B.lerp(H,u)+D*((r+roll)*ct-.003)+F*((w+roll)*st)+T*(low*gauss(i/2.9))
                line.append(point)
            parts.append(line)
        g.rings(parts,lambda i,j: 'trim' if i==1 and (j%12 in (4,5,6,7)) else 'shorts' if i>=2 else 'graphite')
        g.path([row[6 if s>0 else 18] for row in parts[:-1]],.00255,'body',6)
    if k==4:
        g.path([rows[i][4 if s>0 else 16] for i in range(9,20)],.00155,'trim',5)

def hands(g,p,s):
    A=p['limbs'][s];e=A['elbow'];w=A['wrist'];scale=.915 if p['female'] else 1.
    d=unit(w-e)
    # Soft running fist, fingers curling inwards and thumb on top.
    u=unit(d.cross(Y))*-1;v=d.cross(u)
    def at(x,y,z):return w+(d*x+v*y*s+u*z)*scale
    T=M((d,v,-u)).transposed()
    # d x v = -u.
    g.oval(at(.055,.001,0),(.063*scale,.027*scale,.041*scale),'skin',12,8,T)
    for j in range(4):
        r=.010-.0006*abs(j-1)
        z=(j-1.5)*.0186
        x=.094-.006*abs(j-1.2)
        g.path([at(x-.029,.012,z),at(x+.008,.017,z),at(x+.025,.009,z+.001),
                at(x+.026,-.008,z+.004),at(x+.009,-.023,z+.006),at(x-.003,-.021,z+.009)],
               [r,r,r*.98,r*.93,r*.91,r*.7],'skin',7,d)
    g.path([at(.024,-.003,.024),at(.049,-.014,.033),at(.071,-.028,.026),
            at(.092,-.029,.016),at(.099,-.026,.009)],
           [.016,.015,.0132,.0115,.0085],'skin',8,d)
    if s==1 and p['lane'] in (2,4):
        strap=[]
        for x,r in [(-.027,.034),(-.025,.036),(-.009,.035),(-.007,.033)]:
            strap.append([w+d*x+(v*c+u*st)*(scale*r) for c,st,t in circle(14)])
        g.rings(strap,'watch',flip=True)
        g.oval(at(-.017,.034,0),(.019,.007,.018),'watch',12,7,T)
        g.oval(at(-.017,.040,0),(.014,.003,.014),'trim',10,6,T)

def sleeve(g,p,s):
    k=p['lane'];A=p['limbs'][s];a=A['phase']*tau
    f=p['female'];H=A['shoulder'];B=A['elbow'];C=A['wrist']
    lower=[(-.026,.027,.026),(.039,.028,.027),(.112,.029,.028),(.126,.033,.032),
           (.155,.034,.033),(.259,.035,.034),(.275,.039,.038),(.316,.042,.040),
           (.377,.040,.039),(.452,.042,.040),(.549,.042,.041),(.685,.046,.043),
           (.816,.048,.046),(.907,.047,.044)]
    elbow=[(0,.045,.043),(.168,.044,.042),(.369,.043,.043),(.513,.044,.043),
           (.673,.045,.043),(.814,.046,.045),(1,.047,.045)]
    upper=[(.104,.049,.047),(.179,.051,.049),(.236,.052,.05),(.276,.054,.052),
           (.326,.055,.053),(.415,.057,.054),(.55,.058,.055),(.711,.062,.059),
           (.819,.066,.061),(.93,.069,.062),(1,.067,.061),(1.112,.058,.053),
           (1.194,.040,.039),(1.237,.021,.018)]
    path=bent_path(C,B,H,lower,elbow,upper,.070)
    rows=[];n=18
    for i,(o,d,D,W,outward,shift) in enumerate(path):
        u=unit(Y.cross(d));v=d.cross(u)
        # Ease the sleeve head into the shirt. The raglan line continues to the neck.
        frac=step((i-26.5)/7.)
        o=o.lerp(H+p['spine']@V((.002,-s*.045,.047)),frac)
        row=[]
        for ct,st,t in circle(n):
            ripple=.0022*(sin(4*t+i*.22+s)+.48*cos(7*t-i*.24))
            ripple+=(.0035*sin(i*2.29+st*2.6+.42*sin(a))+.0015*cos(i*3.6+3*ct))*gauss((i-10)/5)
            ripple+=.0022*sin(1.91*i+2*ct+2*st+.66*sin(a))*gauss((i-17.255)/5.1)
            if k in (1,6) and i<24:ripple*=.24
            if i<6:ripple*=.15
            rad=1 if f else 1.096
            if k in (1,6) and 5<i<24:rad*=.919
            if k in (1,6) and i>=24:rad*=1.085
            point=u*(ct*(D*rad+ripple))+v*(st*(W*rad+ripple))
            if shift:point+=outward*(shift*((1+clamp(unit(point).dot(outward),-1,1))*.5)**1.17*.903)
            row.append(o+point)
        rows.append(row)
    def jacket(i,j):
        outer=j if s>0 else n-1-j
        if i<3:return 'skin'
        if i<=5:return 'panel' if k==2 else 'graphite'
        if k in (1,6) and i<24:return 'legging'
        if k in (1,6) and i==24:return 'welt'
        if k==4 and i<28:return 'panel'
        if k==2 and i in (21,22) and outer in (3,4,5,6):return 'welt'
        if outer in (11,12,13) and i<26:return 'panel'
        if outer in (3,4) and 18<i<30 and k==4:return 'body'
        return 'body'
    # Round the deltoid cap into the body without the old flat cylinder end.
    for i in range(26,len(rows)):
        u=step((i-25)/7.)
        for j,x in enumerate(rows[i]):
            t=2*pi*j/n
            high=H+p['spine']@V((.0,-s*.048,.044))
            target=high+p['spine']@V((.041*cos(t),.031*sin(t),.020-.015*s*sin(t)))
            rows[i][j]=x.lerp(target,.62*u)
    i0=len(g.v);g.rings(rows,jacket);g.mark('arm'+str(s),i0)
    if k==2:
        g.path([row[6 if s>0 else 12]for row in rows[6:29]],.00135,'welt',5)
        g.path([rows[25][(i*s)%n]for i in range(4,8)],.0021,'trim',6)
    hands(g,p,s)

def jacket(g,p):
    """Articulate wind shell, twist at the waist and ease shoulder seams into sleeves."""
    k=p['lane'];f=p['female'];a=p['a'];P=p['P'];T=p['spine'];h=p['pelvis']
    # From hem to upper neck. Rise, depth, half-width, horizontal offset.
    profile=[
        (-.081,.126,.173,-.013),(-.076,.128,.177,-.013),(-.070,.129,.178,-.014),(-.055,.131,.179,-.014),
        (-.048,.132,.180,-.013),(-.025,.138,.182,-.012),(.001,.136,.178,-.010),(.018,.131,.174,-.009),
        (.033,.130,.171,-.008),(.049,.131,.168,-.007),(.074,.126,.166,-.008),(.093,.128,.164,-.007),
        (.115,.126,.160,-.006),(.140,.124,.156,-.006),(.168,.119,.154,-.007),(.194,.117,.152,-.006),
        (.221,.115,.153,-.005),(.255,.116,.155,-.004),(.280,.116,.159,-.004),(.308,.119,.163,-.004),
        (.332,.121,.167,-.005),(.358,.122,.175,-.005),(.379,.123,.177,-.006),(.405,.123,.182,-.009),
        (.426,.122,.185,-.011),(.445,.119,.189,-.012),(.457,.115,.194,-.014),(.469,.108,.196,-.015),
        (.476,.103,.195,-.015),(.488,.099,.193,-.015),(.502,.094,.177,-.014),(.513,.091,.154,-.012),
        (.527,.085,.120,-.007),(.538,.080,.094,-.001),(.547,.075,.077,.005),(.55,.078,.08,.006),
        (.563,.079,.079,.009),(.574,.079,.078,.012),(.58,.076,.076,.014),(.579,.071,.071,.016),
        (.554,.068,.068,.013)]
    rows=[];n=36
    for i,(z,D,W,dx) in enumerate(profile):
        tween=step((z+.036)/.466)
        ring=[]
        for j,(ct,st,t) in enumerate(circle(n)):
            # Asymmetry in a caught hem, seams, decreasing folds as the jacket stretches.
            base=gauss((z-.053)/.102);tuck=gauss((z-.28)/.148)
            wave=gauss((z-.444)/.063)
            back=max(-ct,0);front=max(0,ct)
            breadth=1-(.076*tuck+.027*wave if f else -.033*gauss((z-.298)/.24))
            depth=1-(.105*tuck if f else -.025*gauss((z-.26)/.21))
            ripple=.0046*sin(6*t+i*.278+.245*sin(a+.41))*(.25+base+.38*tuck)
            ripple+=.0037*sin(10*t+.62*st+i*.113+.324*sin(a))*(.77*base+.39*tuck)
            ripple+=.0022*sin(14*t-.99*ct+i*.761+sin(2*a-.31*i))*base
            ripple+=.0083*sin(1.41*i+.34*cos(t)*4+sin(a-.82)*st*2.44+ct*st*3.06)*base*max(.3,1.-abs(st)*.68)
            ripple+=.0047*cos(t*13+i*.25+sin(a+t)*.452)*wave
            ripple+=.0077*sin(i*1.228+ct*4.66-st*5.676+st*cos(a))*gauss((z-.37)/.097)*st*st
            if i>30:ripple*=clamp((35-i)/6,.14,1)
            if k in (4,6):ripple*=1.16
            if i<5:ripple*=.69
            d=D*depth+ripple
            if f:d+=.012*front*gauss((z-.373)/.066)
            d+=.006*back*gauss((z-.408)/.089)*gauss((abs(st)-.418)/.26)
            d+=.006*back*base
            hem=(.019*abs(st)**5-.014*back+.0085*sin(3*t+2*a+.4)+.008*cos(2*t+a))*gauss((z+.082)/.091)
            zz=z+hem+.00335*sin(4*t+.684*sin(a)+1.458*i)*base-.027*abs(st)**1.67*wave
            if i>=34:zz-=.016*front
            pt=V((ct*d+dx,(W*breadth+ripple)*st,zz))
            spinePt=T@pt
            lowPt=P@pt
            lowPt.x+=sin(.157)*max(z,0)
            ring.append(h+lowPt.lerp(spinePt,tween))
        rows.append(ring)
    def dye(i,j):
        j=min(j,n-1-j)
        if i<1:return 'welt'
        if i<3:return 'panel'
        if i>=38:return 'graphite'
        if i>=34:return 'panel' if k in (1,4,6) else ('welt' if i<37 else 'body')
        if k==2:
            if 7<=j<=9 and i<25:return 'panel'
            if i in (27,28) and j>11:return 'welt'
            if i==23 and j>=12:return 'panel'
            if i==24 and j>=12:return 'welt'
        if k==1 and (22<=i<=26 or j in (7,8,9,10)):return 'panel'
        if k==4:
            if i in (23,24):return 'welt'
            if i>=25 or j in (7,8,9):return 'panel'
        if k==6:
            if i==21 and j>7:return 'panel'
            if i==22 and j>10:return 'welt'
            if 22<i<27 and j>11:return 'panel'
            if j in (8,9):return 'panel'
        return 'body'
    i0=len(g.v);g.rings(rows,dye);g.mark('coat',i0)
    # Flatlock seams, centre zip and a short nape reflector. No text or logos.
    g.path([row[0]for row in rows[1:39]],.0031,'graphite',6,Y)
    g.path([row[0]+.003*X for row in rows[4:38]],.00121,'welt',5,Y)
    for side in S:
        g.path([rows[i][side*j]for i,j in [(22,10),(24,11),(26,11),(28,12),(30,12),
                 (31,13),(32,13),(33,13),(34,13)]],.00196,'welt',6,Y)
        if k in (2,4):
            g.path([row[(10*side)%n]for row in rows[5:22]],.0018,'welt',5,Y)
            g.path([rows[i][side*j]for i,j in [(7,6),(10,5),(13,5),(15,5)]],.00255,'panel',6,Y)
    if k in (2,6):
        g.path([row[n//2]-.0009*X for row in rows[30:35]],.0058,'trim',8,Y)
        for side in S:
            g.path([rows[4][side*j]for j in range(13,16)],.0026,'trim',6,Z)
    if k==2:
        for s in S:
            g.path([rows[i][(18+s*j)%n]-.0011*X for i,j in [(23,1),(23,2),(24,4),(24,5)]],.0019,'trim',6,Z)
    if k in (2,4,6):
        # Curved rain flap over the open back vent. The edge lifts a little as the
        # shoulders alternate and the jostle propagates towards the shoulder blades.
        bands=[]
        start=23 if k==2 else 22
        for j in range(12,25):
            w=(j-18)/6
            open_amt=.0085+.004*cos(a+2*w)+.004*sin(2*a-3*w)
            drape=gauss(w/.72)
            hem=rows[start][j]+V((-.004-drape*open_amt,0,-.004-.019*drape))
            hem_up=hem+Z*.0045
            at=rows[start+1][j]
            shoulder=rows[start+4][j]
            bands.append([hem,hem_up,at-X*.0063,shoulder-X*.002,shoulder+X*.0006,at-X*.002,hem_up+X*.0016])
        g.rings(bands,lambda j,i:'welt' if i<1 else 'panel' if k in (4,6) else ('body' if i<4 else 'panel'))
    if k==2:
        # A short raised tab and zipper on the lower back pocket.
        g.path([rows[7][j]-.0023*X for j in range(15,21)],.0029,'panel',6,Z)
        g.path([rows[7][15]-.0033*X,rows[7][15]+V((-.0043,0,-.017))],.0031,'trim',6,Y)

def head(g,p):
    k=p['lane'];a=p['a'];f=p['female'];T=p['spine'];R=p['headrot'];h=p['pelvis']
    C=h+T@V((.018,0,.521))+R@V((.019,0,.171))
    def C0(x,y,z):return C+R@V((x,y,z))
    # Neck and overlapping upper trapezius.
    g.path([h+T@V((.008,0,.486)),h+T@V((.021,0,.547)),C0(-.013,0,-.084),C0(-.012,0,-.049)],
           [.081,.063,.052 if f else .061,.058 if f else .068],'skin',16,Y)
    # Skull includes jaw angle, brow and rounded occiput. Ears are separate attached lobes.
    jaw=[(-.117,.043,.016,.019),(-.11,.036,.040,.031),(-.094,.019,.067,.052),
        (-.081,.015,.071,.059),(-.062,.006,.078,.064),(-.044,.0,.086,.069),
        (-.028,-.004,.090,.073),(-.014,-.006,.093,.076),(.002,-.008,.092,.076),
        (.016,-.008,.096,.077),(.037,-.010,.096,.078),(.06,-.011,.092,.078),
        (.078,-.015,.086,.072),(.096,-.013,.074,.062),(.111,-.011,.053,.046),
        (.119,-.011,.029,.026),(.122,-.011,.009,.009)]
    rings=[]
    for i,(z,x,d,w) in enumerate(jaw):
        rings.append([C0((x+d*ct)*(.98 if f else 1),w*st*(.968 if f else 1),z) for ct,st,t in circle(20)])
    g.rings(rings,'skin')
    g.oval(C0(.083,0,-.029),(.012,.014,.026),'skin',10,6,R@roty(-.224))
    g.oval(C0(.091,0,-.043),(.011,.015,.01),'skin',10,6,R)
    g.path([C0(.08,j*.013,-.069+abs(j)*.0015)for j in (-1,0,1)],.00245,'lip',7,Y)
    for s in S:
        e=.072 if f else .076
        g.oval(C0(-.014,s*e,-.021),(.015,.011,.032),'skin',12,8,R@roty(.176))
        g.oval(C0(-.015,s*(e+.008),-.02),(.007,.0046,.018),'lip',10,7,R@roty(.176))
        g.path([C0(.08,s*.021,-.004),C0(.077,s*.03,-.004),C0(.072,s*.042,-.003)],.00227,'eye',6,Z)
        g.path([C0(.084,s*.016,.008),C0(.08,s*.034,.013),C0(.072,s*.047,.01)],.00295,'eye',6,Z)
    hair=[]
    for i in range(14):
        q=i/13
        row=[]
        for ct,st,t in circle(32):
            # Hairline clears cheek, temple and lower ear.
            a0=.287+.327*ct-.527*max(0,-ct)**1.3-.317*abs(st)**7
            if k==4:a0-=.139
            z=a0+(1.556-a0)*q
            t0=.0027*sin(17*t+.5*i)+.0016*sin(12*t-.24*i)
            row.append(C0(-.012+(.107+t0)*ct*cos(z),(.088+t0)*st*cos(z),
                          .011+((.115 if k in (2,6) else .125)+t0)*sin(z)))
        hair.append(row)
    g.rings(hair,'hair')
    if k in (2,6):
        # Seven-panel running cap with a rear notch and adjustable retaining strap.
        cap='body' if k==2 else 'sock'
        crown=[]
        for i in range(12):
            row=[]
            for j,(ct,st,t) in enumerate(circle(36)):
                u=(0,.029,.067,.158,.263,.38,.49,.60,.71,.826,.93,.99)[i]
                phi=.12+u*1.434
                notch=gauss(((t-pi)/.329)**2)
                z=.012+.127*sin(phi)+.008*ct*(1-u)+.037*notch*(1-u)**3
                radius=cos(phi)+(.019 if i in (1,2) else 0)
                row.append(C0(-.011+.117*ct*radius,.095*st*radius,z))
            crown.append(row)
        g.rings(crown,lambda i,j:'panel' if i<1 and k==2 else 'trim' if i<1 else cap,cap=False)
        for j in range(0,36,6):
            g.path([r[j]for r in crown],.0012,'welt' if f else 'sock',5,Y)
        g.oval(C0(-.011,0,.139),(.011,.011,.006),cap,12,6,R)
        g.path([C0(-.011-.119*cos(t),.094*sin(t),.023+.003*cos(t))for t in (-.56,-.41,-.28,-.117,0,.117,.28,.41,.56)],
               .0076,'panel' if k==2 else 'trim',7,Z)
        # Peak is a softly bent, narrow shell rather than a flat plank.
        brim=[]
        for j in range(17):
            t=-1+2*j/16;y=.082*t
            start=.051-.034*t*t
            tip=.173-.119*t*t;z=.031-.024*t*t
            profile=[(start,z+.002),(tip-.021,z-.003),(tip-.003,z-.009),
                     (tip,z-.012),(tip-.002,z-.014),(tip-.022,z-.009),(start,z-.004)]
            brim.append([C0(x,y,zz)for x,zz in profile])
        g.rings(brim,lambda i,j:'panel' if j>=4 else cap)
    else:
        for i in range(21):
            j=(i*5+3)%32
            g.path([hair[u][(j+(1 if u>5 else 0))%32]for u in range(3,12,2)],
                   [.002,.004,.0041,.003,.0018],'lock' if i%4==0 else 'dark',6,Y)
    if f:
        # Six independently phased locks sweep back and up after the runner's
        # vertical impulse. The cloth collar always remains in front of the tail.
        controls=[]
        for i in range(13):
            t=i/12
            b=a-1.093*t
            xx=-.102-.096*t-.051*t*t+.026*t*t*sin(2*b-.756)
            yy=.102*t*t*sin(b-.822)+.018*t*sin(3*b+.527)
            zz=.037-.249*t**1.436+.029*t*t*cos(2*b+.473)
            controls.append(C0(xx,yy,zz))
        g.oval(controls[0],(.025,.039,.034),'hair',12,7,R)
        g.path(controls,[.018,.024,.029,.032,.032,.031,.028,.027,.023,.021,.016,.009,.004],'hair',12,Y)
        g.path([controls[1],controls[2]],.0329,'graphite',12,Y)
        for j in range(8):
            lock=[];rr=[]
            for i,hairpoint in enumerate(controls[1:]):
                t=(i+1)/12
                alpha=t*1.716+j*.785+sin(a)*.185
                r=.024+.009*sin(t*3.8)-.021*t+.011*t*t
                z0=-.012*t*t*cos(j*1.29)
                lock.append(hairpoint+R@V((cos(alpha)*r*.79,sin(alpha)*r,z0-cos(alpha)*r*.45)))
                rr.append(.0125*(1-.951*t**2))
            g.path(lock,rr,'lock' if j%4==0 else 'dark' if j%3==0 else 'hair',6,Y)

def pose(k,q,topology=False):
    return pose_from_joints(skeleton(k,q),topology)

def pose_from_joints(p,topology=False):
    """Dress the articulated joint set, including non-running athletic poses."""
    g=Cloth(topology)
    thigh_gussets(g,p)
    for s in S:leg(g,p,s)
    # Tuck underlayers into the shell, with an easing band along the lower
    # edge. Tights and shorts have a smaller circumference at the waistband.
    iq=V((-.009,0.,0.))
    for i,v in enumerate(g.v):
        if v.z<p['pelvis'].z-.158:continue
        local=p['P'].transposed()@(v-p['pelvis'])
        h=step((local.z+.142)/.092)
        if not h:continue
        u=local-iq
        radius=hypot(u.x/.109,u.y/.146)
        if radius<.90:continue
        gain=(1-h)+h*min(.982,.98/radius)
        u.x*=gain;u.y*=gain
        g.v[i]=p['pelvis']+p['P']@(u+iq)
    jacket(g,p)
    for s in S:sleeve(g,p,s)
    head(g,p)
    return g

def curves(dat):
    ad=dat.animation_data
    if ad and ad.action:
        return [f for l in ad.action.layers for strip in l.strips
                for bag in strip.channelbags if bag.slot_handle==ad.action_slot_handle
                for f in bag.fcurves]
    return []

def paint(x,y):
    """Height over the 0.239 m blue wearing course. Local stadium coordinates."""
    # At the centre of a straight lane only the two relay triangles rise
    # above the rubber. All 8 hurdle ticks are outside the width of the shoes.
    d=np.abs(y)-22.195
    return np.where((d>=0)&(d<=.32)&(abs(x)<=.256*(1-d/.32)),.0025,0.)

def altitude(bank,parts,scale,f,origin,period,y0,speed,k):
    q=((f-origin)/period)%1.
    b=q*STEPS;i=int(b)
    zmin=.5
    for s in S:
        u=(q+(0 if s==1 else .5))%1.
        if .373<u<.895:continue
        block=slice(*parts['shoe'+str(s)])
        a=bank[i,block,:]*(1-(b-i))+bank[i+1,block,:]*(b-i)
        h=a[:,2]*scale
        if h.min()>.003 and .325<u<.968:continue
        surface=paint(a[:,1]*scale,y0-(f-2809)*speed/24.-a[:,0]*scale)
        gap=float(np.min(h-surface))
        zmin=min(zmin,gap)
    # Across a painted band, keep the tread above paint. Otherwise let the
    # sampled toe-off run out to a natural flight rather than glue it down.
    return .239+.00024-max(-.0025,min(0.,zmin))

def _ramp(fc,keys):
    a=fc.keyframe_points
    a.clear();a.add(len(keys))
    a.foreach_set('co',np.array(keys,dtype=np.float32).ravel())
    for pt in a:pt.interpolation='LINEAR'
    fc.update()

def actor(o,stadium,k):
    y0,scale,speed,period,origin=sync(k)
    mats=palette(k)
    g=pose(k,0,True)
    xyz=g.xyz()
    bank=np.empty((STEPS+1,len(g.v),3),dtype=np.float32)
    bank[0]=bank[-1]=xyz
    for j in range(1,STEPS):
        q=pose(k,j/STEPS).xyz()
        assert q.shape==xyz.shape
        bank[j]=q
    assert np.isfinite(bank).all()
    me=bpy.data.meshes.new('田径 · 第 %d 道'%k)
    me.from_pydata(xyz.tolist(),[],g.f)
    me.update()
    assert not me.validate(verbose=True)
    names=list(dict.fromkeys(g.idx))
    for n in names:me.materials.append(mats[n])
    me.polygons.foreach_set('material_index',np.array([names.index(s) for s in g.idx],dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(g.f),dtype=np.bool_))
    before=o.data
    for m in list(o.modifiers):
        if m.type=='SUBSURF':o.modifiers.remove(m)
    o.data=me
    base=o.shape_key_add(name='落地 · 左',from_mix=False)
    sk=me.shape_keys;sk.use_relative=False
    sk.name='田径 · 第 %d 道 · 步态相位'%k
    base.interpolation='KEY_LINEAR'
    for j in range(1,STEPS+1):
        name=('落地 · 右' if j==STEPS//2 else '落地 · 左 · 闭合' if j==STEPS else '步态 %02d / %02d'%(j,STEPS))
        kb=o.shape_key_add(name=name,from_mix=False)
        kb.interpolation='KEY_LINEAR'
        kb.data.foreach_set('co',bank[j].ravel())
        assert abs(kb.frame-10*j)<.002,(kb.frame,j)
    for f,t in ((origin,0.),(origin+period,STEPS*10.)):
        sk.eval_time=t;sk.keyframe_insert('eval_time',frame=f)
    fc=next(z for z in curves(sk) if z.data_path=='eval_time')
    for j in fc.keyframe_points:j.interpolation='LINEAR'
    fc.modifiers.new('CYCLES');fc.update()
    T=stadium.matrix_world
    fx=[fc for fc in curves(o)if fc.data_path=='location']
    assert len(fx)==3
    o.scale=(scale,)*3
    o.rotation_euler.z=stadium.rotation_euler.z-.5*pi
    x=36.5+(k-.5)*1.22
    for fc in fx:
        h=fc.array_index
        if h in (0,1):
            _ramp(fc,[(f,(T@V((x,y0-(f-2809)*speed/24.,0)))[h])for f in (2710,2884)])
        else:
            zz=[(j/4,altitude(bank,g.landmarks,scale,j/4,origin,period,y0,speed,k)) for j in range(2710*4,2884*4+1)]
            _ramp(fc,[(t,z) for i,(t,z)in enumerate(zz) if i==0 or i==len(zz)-1 or
                      abs(zz[i+1][1]-z)+abs(zz[i-1][1]-z)>.000001])
    if before.users==0:bpy.data.meshes.remove(before)
    o[TAG]='一周期 %d 步态样本与闭合帧。左脚着地相位为零，右脚为半周期。'%STEPS
    o['左脚参考帧']=origin;o['同脚步周期（帧）']=period;o['跑速（米每秒）']=speed
    o['服装编号']={1:'墨绿短袖与弹力护臂',2:'朱红轻壳与小檐帽',4:'水蓝长袖与窄裤',6:'麦黄短袖与白帽'}[k]
    if k in (2,6):o['声音对位']='audio/foley.json  ·  步伐 · 跑道'
    me['顶点区间']=json.dumps(g.landmarks,ensure_ascii=False)
    print('ATHLETE',o.name,k,xyz.shape,len(g.f),round(origin,6),round(period,6),len(sk.key_blocks),flush=True)

def build():
    stadium=bpy.data.objects[STADIUM]
    runners=[o for o in bpy.context.scene.objects if o.get('shot_id')==37 and o.name.startswith('37 | 短跑训练')]
    assert len(runners)==4 and {o.get('跑道') for o in runners}==set(BLOCK)
    for o in runners:
        if TAG not in o:actor(o,stadium,o.get('跑道'))
