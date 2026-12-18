"""Outdoor subjects: cloth, seed fall, foliage and roofs. Geometry is native, no handlers."""
from surface import *
import os,math,random
from mathutils import Vector
from math import sin,cos,pi
rng=random.Random(106);R=rng.uniform
def flag():
    group('F | 思源草坪 · 旗台')
    pole=mat('国旗杆拉丝','#aeb4bb',.25,.82,.034)
    red=mat('国旗 · 绸面','#dd151c',.52,.022,.027,46)
    gold=mat('国旗 · 星','#ffce2d',.48,.055,.035,55)
    stone=scan('旗台 · 青石','concrete_floor_02',1.73,(.91,.9,.83))
    x,y=-181.86,-91.86
    for j in range(4):box('花岗岩阶',(x,y,j*.145+.072),(5.68-j*.62,4.69-j*.56,.145),stone,(0,0,.219),.008)
    cyl('基座',(x,y,.973),.22,.81,pole,24)
    cyl('旗杆',(x,y,9.34),.082,17.64,pole,24)
    sphere('球顶',(x,y,18.22),.146,pole,24)
    rod('绳',(x+.135,y,1.23),(x+.135,y,18.12),.009,pole)
    chars=[(.66,.66,.368,pi/2),(1.32,.264,.131,3.68),(1.584,.528,.131,3.28),(1.584,.924,.131,2.85),(1.32,1.32,.131,2.35)]
    for j in range(2):
        p=Parts();w,h=3.96,2.64
        if j==0:
            N,M=64,36
            p.add([(w*i/N,0,h*k/M) for k in range(M+1) for i in range(N+1)],[(a,a+N+1,a+N+2,a+1) for a in range(M*(N+1)) if a%(N+1)<N],red)
        else:
            for u,z,r,theta in chars:
                v=[(u+r*(.382 if k%2 else 1)*cos(theta+k*pi/5),-.021,z-r*(.382 if k%2 else 1)*sin(theta+k*pi/5)) for k in range(10)]+[(u,-.021,z)]
                for side in (-1,1):p.add([(a,side*b,c) for a,b,c in v],[(10,k,(k+1)%10) for k in range(10)],gold)
        o=p.end('国旗 · '+('星' if j else '旗面'))
        o.location=(x+.08,y,18.01);o.rotation_euler.z=.098
        base=o.shape_key_add(name='平展')
        points=[v.co.copy() for v in base.data]
        def flow(q,t):
            a,b,c=q
            u=a/w
            return a-.093*u*(1+sin(3*a+c+t)),b+(.046+.271*u)*sin(3.3*a+.54*c-t)+.137*u*sin(6*a-.31*c-2*t),-c-.42*u+.102*u*cos(3.3*a+.45*c-t)
        for v,q in zip(base.data,points):v.co=flow(q,0)
        for i in range(1,9):
            key=o.shape_key_add(name=f'风向 {i}')
            for v,q in zip(key.data,points):v.co=flow(q,2*pi*i/9)
            for f in range(i*4-36,3581,36):
                for g,value in [(-4,0),(0,1),(4,0)]:
                    key.value=value;key.keyframe_insert('value',frame=f+g)
        if j==0:
            for f in o.data.polygons:f.use_smooth=True
def fall():
    group('F | 晚秋 · 落叶')
    vein=mat('银杏 · 脉络','#a47421',.54,noise=.125)
    library=[]
    for i,c in enumerate(['#f6bf24','#efa821','#d59123','#ffcf3c','#cf8f2c','#f9b331']):
        m=mat('金扇 · '+str(i),c,.59,noise=.18,scale=71,bump=.026,emit=.067)
        p=Parts();v=[];f=[]
        def fan(a,r):
            q=.083-.011*abs(a)**2-.018*math.exp(-188*a*a)+.002*sin(28*a+i)
            return (r*q*cos(a),r*q*sin(a),r*(.006*sin(3*a+i)+.002*cos(22*a))+.004*r**2)
        for k in range(49):
            a=-1.11+2.22*k/48
            v.extend([fan(a,t) for t in (.012,.46,.78,1)])
            if k:
                for u in range(3):
                    j=(k-1)*4+u;f.append((j,j+1,j+5,j+4))
        p.add(v,f,m);p.r((-.043,0,0),(.008,0,0),.00106,vein,5,.0008)
        for h in range(15):
            a=-1.1+2.2*h/14
            p.r(fan(a,.08),fan(a,.93),.00033,vein,3,.00014)
        leaf=p.end('银杏叶');library.append(leaf.data);bpy.data.objects.remove(leaf,do_unlink=True)
    def one(x,y,z,a,size=1):
        o=obj('落叶 · 扇',rng.choice(library),(x,y,z),(0,0,a))
        o.scale=(size,)*3;return o
    for k in range(170):
        dx=R(-2.1,3.4)
        x=-124.68+dx;y=-61.39+dx*.233+R(-.285,.55)
        side=y<(-61.872+dx*.233)
        one(x,y,.011+k%6*.0013+(.025 if side else 0),R(-pi,pi),R(.62,1.2))
    for k in range(37):
        dx=R(-1.07,1.45);dy=R(.05,1.2)
        x=-124.89+dx;y=-61.38+dx*.233+dy
        one(x,y,.011+k%5*.001,R(-pi,pi),R(.73,1.21))
    for k in range(61):
        if k<8:
            x=-125.67+R(-.6,1.17);y=-61.074+R(-.41,.42);f0=3230+k*6;h=R(.44,1.26)
        else:
            x=R(-150,-85);y=-62.9+.233*(x+150)+R(-4,4);f0=rng.randint(3165,3290);h=R(2.1,6.9)
        o=one(x,y,0,0,R(.76,1.19));phase=R(0,6.283);vel=R(.28,.88)
        for j in range(-54,3,2):
            t=j/54
            z=max(.012,-t*h)
            theta=phase+t*9
            o.location=(x+t*vel+.135*sin(theta),y+.124*cos(theta),z)
            o.rotation_euler=(min(1,-t*5)*sin(theta)*.92,min(1,-t*4)*cos(theta)*.97,phase+8*t)
            for prop in ('location','rotation_euler'):o.keyframe_insert(prop,frame=j+f0)
def plantings():
    import grove
    group('F | 池畔 · 秋园')
    for x,y,s in [(-69.5,-.19,.75),(-72.77,21.05,.91),(-62.8,46.96,.84),(-44.2,48,.86),(-29.9,46.5,1.16),(-63.86,-17,.77),(-70.85,39.01,.975),(-18.55,15,.87),(-22.8,38.95,.85)]:
        grove.plant('柳',x,y,-.035,s)
    for x,y,s in [(-212,-68,.98),(-177,-61,.93),(-162.18,-56.6,1.08),(-198,-65,.97),(-147,-273,.88),(-156.1,-248,.84),(-158.4,-230,.97),(-149,-258,1),(-198,-179,.87),(-174,-186,.72),(-87,-130,.71),(-103,-144,.72)]:
        grove.plant('松',x,y,0,s)
    for k in range(68):
        a=k*.227;X=-150.52-.202*k;Y=-259.2+1.047*k
        if k%2==1:X-=3.15
        grove.plant(rng.choice(['榆','槐','槭']),X,Y,0,R(.52,.79))
    for k in range(40):
        X=-144+k*6.4;Y=-62.43+.214*(X+144)
        if -118<X<-15 or 72<X<101:continue
        if -14<X<35:continue
        grove.plant('银杏',X,Y-7.52,0,R(1.0,1.27))
def build():
    flag();fall();plantings()
