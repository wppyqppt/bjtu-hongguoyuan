from surface import *
import json,math,core
rng=random.Random(1960)
R=rng.uniform
def sprig(tone,shape,idx):
    p=Parts()
    def leaf(v,r,t,a,c):
        dx,dy=r*cos(a),r*sin(a);u=Vector((dx,dy,t))
        d=Vector((-dy,dx,0)).normalized()*R(.023,.052)
        p.add([v,v+u*.24-d*.84,v+u*.64-d,v+u,v+u*.56+d,v+u*.25+d*.8],[(0,1,2,3,4,5)],c)
    if shape=='turf':
        for j in range(200):
            a=R(-pi,pi);r=R(.05,1)**.5
            x=cos(a)*r;y=sin(a)*r;h=R(.065,.156)*(1.23-.58*r)
            for k in range(4):
                cx=x+R(-.036,.036);cy=y+R(-.036,.036);z=-.005
                b=R(-pi,pi);q=R(.007,.019)
                v=Vector((cx,cy,z));d=Vector((q*cos(b),q*sin(b),0))
                u=Vector((R(-.05,.074),R(-.045,.05),R(.54,1.15)*h))
                p.add([v-d*.5,v+d*.5,v+u*.58+d*.62,v+u+Vector((.023,.006,-.006)),v+u*.55-d*.5],[(0,1,2,4),(2,3,4)],rng.choice(tone))
    elif shape=='leaf':
        # Trampled, pale-yellow fans mixed with remaining green leaves
        for j in range(rng.randint(9,27)):
            x=R(-.365,.365);y=R(-.84,.84);z=.0022+j*.00026
            v=Vector((x,y,z));a=R(-pi,pi);d=Vector((cos(a),sin(a),0));c=rng.choice(tone);r=R(.058,.127)
            q=[v+d*.019]+[v+Vector((r*cos(a+s),r*sin(a+s),R(-.001,.013))) for s in [-.97,-.66,-.34,-.16,-.03,.01,.08,.36,.62,.96]]
            q[5].xy=(v+d*r*.63).xy
            p.add(q,[(0,k,k+1) for k in range(1,10)],c)
            p.add([v+d*.032,v-d*.031,v+d*.032+Vector((.003,-.002,.001))],[(0,1,2)],c)
    else:
        flower=shape=='flower'
        for j in range(50 if flower else 80):
            a=R(-pi,pi);r=R(0,.65)**.5;h=(.42 if flower else .79)*R(.78,1.22)*(1.23-r*.48)
            v=Vector((r*cos(a),r*sin(a),0))
            u=v+Vector((R(-.19,.19),R(-.19,.19),h))
            c=rng.choice(tone[:3]);p.r(v,u,.006 if flower else .009,c,4,.003)
            for k in range(13):
                q=v.lerp(u,R(.43,.98))
                leaf(q,R(.056,.196),R(-.06,.119),R(-pi,pi),rng.choice(tone[:3]))
            if flower and j%3!=1:
                c=rng.choice(tone[3:])
                for k in range(10):leaf(u,.053,R(.01,.042),k*.628,c)
                p.r(u+Vector((0,0,.012)),u+Vector((0,0,.029)),.017,tone[-1],6)
    o=p.end(shape+str(idx));d=o.data;bpy.data.objects.remove(o,do_unlink=True);return d
def build():
    group('F | 林下 · 秋英 · 银杏落叶')
    D=json.load(open(ROOT+'/sources/geo/terrain.json'))
    def tones(colors):return [mat('地被 | '+c,'#'+c,.73,noise=0) for c in colors.split()]
    for shape,key,colors in [('turf','plants','696c28 656933 938441 878243 586429 848841'),('shrub','bushes','243c1e 38522b 486630 697d35'),('flower','flowers','356124 566622 405725 b65229 e8c7b4 e8ae28'),('leaf','leaves','b48924 d19c22 eeb73d 9a622a 95672e 7b723e')]:
        mats=tones(colors)
        lib=[sprig(mats,shape,i) for i in range(6)]
        for j,row in enumerate(D[key]):
            if shape=='leaf':
                x,y,z,a=row;angle=a+R(-.26,.26);size=R(.58,1.27)
                if j%2==1 and abs(y-.22*x+29)>19:continue
                if j%4==2 and (x>121 or x<-227):continue
                if z<.01:
                    x-=cos(a)*.33;y-=sin(a)*.33
            else:
                x,y,size=row;z=0;angle=R(0,6.28)
            if abs(x)>300 and shape=='turf' and j%3!=0:continue
            o=obj(shape,rng.choice(lib),(x,y,z),(0,0,angle))
            o.scale=(size,size,size*R(.69,1.26))
