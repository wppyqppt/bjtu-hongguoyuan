"""West and east athletics practice viewed from the two campus aerials.
Unbranded jerseys, actual stride shape keys and two different physical education sessions.
"""
from math import pi,tau,sin,cos,sqrt,hypot
from itertools import combinations
from mathutils import Vector
import bpy,random,sys
import numpy as np
from surface import Parts,group,mat,obj
import assets
import trackfinish as tr
from sprinters import curves
R=random.Random(27132976)
def pigment(n,c,v=.722):
    return mat('分组训练 · '+n,c,v,.027,.061,32,.012)
def prepare():
    global shirts,black,white,line,amber,blue
    shirts=[[pigment(k+str(i),col)for i,col in enumerate(row)]for k,row in [
         ('猩红',('#cd2d28','#a42921','#e2452b')),('明黄',('#ebae35','#fbca47','#f8a930')),
         ('白衫',('#e3e4d8','#d9d6cd','#f1e7d7')),('水蓝',('#4dabc1','#2d849c','#276ba6')),
         ('藏蓝',('#1d2844','#23304c','#21334c'))]]
    black=pigment('深色裤装','#1f2834')
    white=pigment('鞋与袜口','#ddd9ca')
    line=pigment('临时边线','#e7db9f')
    amber=pigment('标志筒','#e75119',.43)
    blue=pigment('天蓝路锥','#3184c4',.43)
    assets.palette()
def runner(ground,i,team,x,y,phi,z,begin,end,mode='run',speed=1.0):
    prefix='西' if begin==2713 else '东'
    phase=R.uniform(.0,tau)
    k=R.choice([0,3,5,7,9])if mode!='run'else R.randrange(10)
    scale=R.uniform(.949,1.07);start=begin-2;stop=end+2
    period=R.uniform(15.5,19.2)/speed if mode=='run' else R.uniform(22,27)
    step=(2.19 if mode=='run'else 1.225 if mode=='walk'else 0)*scale
    v=step/period
    p=assets._person(k,mode,phase)
    o=p.p(prefix+'场 | 体能课 %02d'%i,parent=ground)
    o['位置单位']='m';o['服装组']=team
    for t,ma in enumerate(o.data.materials):
        n=ma.name
        if '上装'in n:o.data.materials[t]=R.choice(shirts[team])
        elif '下装'in n and R.random()<.81:o.data.materials[t]=black
        elif '鞋面'in n or '领口'in n:o.data.materials[t]=white
    o.scale=(scale,)*3
    def comp(pts):
        a=np.asarray(pts,dtype='f')
        return a
    a=comp([v.co[:]for v in o.data.vertices]);bottom=float(np.min(a[:,2]))
    offset=.00048-bottom*scale
    o.location=(x,y,z+offset)
    o.rotation_euler.z=phi
    if mode!='pause':
        bs=o.shape_key_add(name='训练 · 触地',from_mix=False);bs.interpolation='KEY_LINEAR'
        bank=o.data.shape_keys;bank.use_relative=False
        for j in range(1,25):
            p=assets._person(k,mode,phase+j*tau/24)
            b=comp(p.v)
            assert b.shape==a.shape
            # The shoe mesh, rather than the ankle centre, defines contact.
            # Leave one brief, natural airborne phase on each running step.
            q=((phase/tau+j/24.)%.5)
            rise=.029*sin(pi*(q-.325)/.175)**2 if mode=='run' and q>.325 else 0.
            b[:,2]+=bottom+rise-float(b[:,2].min())
            kb=o.shape_key_add(name=f'体能 · {j:02} / 24',from_mix=False)
            kb.data.foreach_set('co',b.ravel());kb.interpolation='KEY_LINEAR'
        # The basis must have the same lift as the closing step.
        last=kb
        if np.max(abs(a-b))>.0001:
            bs.data.foreach_set('co',b.ravel())
        for f,t in ((start,0),(start+period,240)):
            bank.eval_time=t;bank.keyframe_insert(data_path='eval_time',frame=f)
        fc=curves(bank)[0]
        for q in fc.keyframe_points:q.interpolation='LINEAR'
        fc.modifiers.new('CYCLES');fc.update()
        for f in (start,stop):
            o.location=(x+cos(phi)*v*(f-begin),y+sin(phi)*v*(f-begin),z+offset)
            o.keyframe_insert('location',frame=f)
        for fc in curves(o):
            for q in fc.keyframe_points:q.interpolation='LINEAR'
        o['米每秒']=v*24
    else:
        # Idle weight shift on both feet.
        for f in range(start,stop+24,24):
            o.rotation_euler.z=phi+.052*sin((f-start)*.06+phase)
            o.keyframe_insert('rotation_euler',index=2,frame=f)
    return [o,x,y,cos(phi)*v,sin(phi)*v]
def stools(p,x,y,z,m=0):
    p.b(x,y,z+.018,.345,.345,.036,black,.136)
    p.r((x,y,z+.028),(x,y,z+.32),.145,amber if not m else blue,14,.039)
    p.r((x,y,z+.163),(x,y,z+.223),.101,white,14,.078)
    p.r((x,y,z+.321),(x,y,z+.322),.026,black,12)
def drill(west=True):
    g=bpy.data.objects[tr.WEST if west else tr.EAST]
    if west:
        group('T | 西操场 · 分组训练')
        a,b=2713,2880;z=.2485
    else:
        group('E | 东操场 · 分组训练')
        a,b=2881,2976;z=.0905
    p=assets.Batch();track=[];markers=[]
    def add(team,x,y,dir=0,kind='run',speed=1.):
        track.append(runner(g,len(track)+1,team,x,y,dir,z,a,b,kind,speed))
    def cone(x,y,m=0):
        markers.append((x,y))
        stools(p,x,y,z+.00015,m)
    def ball(x,y):
        markers.append((x,y))
        p.orb((x,y,z+.111),(.109,.109,.112),white,12,8)
        for j in range(5):
            t=pi*.4*j
            p.orb((x+.091*cos(t),y+.091*sin(t),z+.162),(.025,.025,.023),black,6,4)
    if west:
        # Four variable-length shuttle lanes. The focus remains on the near curve
        # of the track in the following travelling shot.
        for j in range(4):
            y=-27.7+j*4.1
            add(1 if j<2 else 0,-18.1+R.uniform(-2.2,2.2),y,R.uniform(-.028,.028),'run',.91)
            add(1 if j<2 else 0,-24.13+R.uniform(-.37,.4),y+R.uniform(-.54,.21),.083,'pause')
        for j in range(5):
            y=-29.75+4.1*j
            for k,x in enumerate((-22.52,-8.,6.4)):cone(x,y,k%2)
        add(4,-13.8,-10.93,-.946,'pause')
        add(2,-16.58,-10.747,-1.343,'pause')
        for dx,dy in [(-1.38,-.22),(-.77,-.48),(.835,-.435)]:ball(-13.83+dx,-10.95+dy)
        for x,y in [(15.5,19.9),(18.91,22.6),(16.9,26.5),(22.3,29.24)]:
            add(2,x,y,pi+.063,'run',.91)
        add(3,7.735,12.61,3.033,'walk')
        add(4,-21.836,24.56,.122,'pause')
        for j in range(9):cone(23.44-j*5.5,17.611,1)
    else:
        for j in range(3):
            for k in range(3):
                add(0 if j==0 else 2,2.21+j*6.33+R.uniform(-1.33,1.17),14.21+5.14*k+R.uniform(-.63,.64),pi-.15+R.uniform(-.035,.035),'run',.847)
        add(4,-14.37,26.027,-.428,'pause')
        add(3,-16.25,24.681,.26,'pause')
        for i in range(5):cone(-12.2,12.056+4.31*i,i%2)
        for i in range(7):
            t=tau*i/7.
            add(2 if i<4 else 3,-3.8+4.93*cos(t),-21.1+5.29*sin(t),pi+t+.12,'pause')
        add(4,-4.65,-20.215,-.73,'pause')
        for j in range(3):ball(-3.46+j*.347,-20.95-.13*j)
    obj=p.p(('西'if west else '东')+'场 · 路锥与足球',parent=g)
    def at(q,t):return Vector((q[1]+q[3]*t,q[2]+q[4]*t))
    margin=min(((at(one,t)-at(two,t)).length,one[0].name,two[0].name,t)for t in range(-2,b-a+3)for one,two in combinations(track,2))
    clear=min(((at(one,t)-Vector(v)).length,one[0].name,t,v)for t in range(-2,b-a+3)for one in track for v in markers)
    assert all(abs(pt.x)<30 and 9.44<abs(pt.y)<33.4 for item in track for pt in [at(item,-2),at(item,b-a+2)])
    print('LEAGUE',a,len(track),'players: min gap',margin,'cones',clear,flush=True)
    assert margin[0]>1.04 and clear[0]>.53
def build():
    if any(o.name.startswith('西场 | 体能课')for o in bpy.context.scene.objects):return
    R.seed(27132976)
    prepare()
    for west in [True,False]:drill(west)
