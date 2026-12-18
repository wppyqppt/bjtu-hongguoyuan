"""西馆外场重排。数量及方位据北交大体育学院 2025-04-01 场地介绍，
场地外边界沿用校内底模，分格尺寸、构件及色彩据照片推定。场地坐标以西操场为基准。"""
from math import pi,tau,sin,cos,hypot,atan2,ceil,acos
import bpy,bmesh,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assets import Batch
from core import group,mat
def build():
    w=bpy.data.objects['西操场 · 400 m / 8 × 1.22 m']
    legacy=bpy.data.objects['体育场 · 田径场与球场']
    assert not bpy.data.objects.get('综合馆西 · 全场')
    assert bpy.data.objects.get('球场 01 · 篮框与护垫')
    T=w.matrix_world.inverted()@legacy.matrix_world
    bm=bmesh.new();bm.from_mesh(legacy.data)
    fs=[f for f in bm.faces if f.material_index in (2,5,9,10,11,15,16,17,19,20) and 54<(T@f.calc_center_median()).x<205]
    assert 3700<len(fs)<4500,len(fs)
    bmesh.ops.delete(bm,geom=fs,context='FACES')
    bm.to_mesh(legacy.data);bm.free();legacy.data.update()
    for n in [f'球场 {i:02} · 篮框与护垫' for i in range(1,7)]+['网球 · 四片场地的单打线']:
        bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
    co=group('综合体育馆 · 西篮南网东排')
    co['来源']='https://sports.bjtu.edu.cn/cgzx/cgjs/7c53037d7b684c729e351b1e0d9c5da7.htm'
    co['说明']='西边七半场一全场，南边六网球，东边两排球。分格推定，非测绘。'
    def M(n,c,r=.7,mt=0):return mat('室外球场 · '+n,c,r,mt,.14,4,.013)
    blue=M('晴蓝硅丙','#54aed0');key=M('天蓝禁区','#348aba')
    steel=M('海蓝粉末涂层','#115196',.39,.42);pad=M('护垫','#114884')
    white=M('白丙烯','#f5f5e8');red=M('篮圈','#e65d24',.38,.19)
    green=M('围网','#285443',.54,.3);net=M('网绳','#1e292c');slab=M('红褐边界','#975046')
    tennis=bpy.data.materials['园物 | 网球 · 秋蓝丙烯酸'];apron=bpy.data.materials['园物 | 网球 · 绿丙烯酸']
    orange=M('排球场','#db9474');glass=M('篮板玻璃','#b3d1db',.15)
    bs=next(v for v in glass.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
    bs.inputs['Transmission Weight'].default_value=.83
    z=.139
    def line(x,y,x1,y1,h=z,r=.057,m=white):
        p.b((x+x1)/2,(y+y1)/2,h,hypot(x1-x,y1-y),r,.0025,m,atan2(y1-y,x1-x))
    def rect(x,y,a,b):
        for s in [-1,1]:
            line(x+s*a,y-b,x+s*a,y+b)
            line(x-a,y+s*b,x+a,y+s*b,z+.0005)
    def arc(x,y,r,a,b):
        n=ceil((b-a)*16)
        v=[(x+R*cos(a+i*(b-a)/n),y+R*sin(a+i*(b-a)/n),z+.002)for i in range(n+1) for R in [r-.029,r+.029]]
        p.add(v,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],white)
    def hoop(s,baseline):
        def X(q):return baseline+s*q
        p.b(X(-1),0,1.99,.19,.19,3.72,steel)
        p.b(X(-1),0,1.07,.34,.34,1.88,pad)
        p.b(X(-1),0,.21,.59,.59,.16,steel)
        p.b(X(.07),0,3.49,2.15,.114,.112,steel)
        for t in [-1,1]:
            p.r((X(-1),0,3.73),(X(1.16),t*.77,3.38),.034,steel)
            p.r((X(-1),0,2.21),(X(1.16),t*.28,3.21),.042,steel)
        p.b(X(1.18),0,3.557,.04,1.8,1.05,glass)
        for cy,H,W,L,m in [(0,3.557,1.8,1.05,steel),(0,3.415,.59,.45,white)]:
            for t in [-1,1]:
                p.b(X(1.211),t*W/2,H,.046,.037,L,m)
                p.b(X(1.211),0,H+t*L/2,.046,W,.037,m)
        p.b(X(1.29),0,3.157,.195,.16,.04,red)
        p.ring((X(1.575),0,3.173),.234,.01,red,36,8)
        def K(i,j):
            r=[.224,.175,.131,.115,.119][j];a=tau*(i+.5*(j%2))/12
            return X(1.575)+r*cos(a),r*sin(a),3.165-.101*j
        for j in range(4):
            for i in range(12):
                for t in [0,1 if j%2 else -1]:p.r(K(i,j),K(i+t,j+1),.004,white,4)
        p.b(X(2.9),0,.134,5.8,4.9,.006,key)
        for t in [-1,1]:
            line(X(0),t*2.45,X(5.8),t*2.45)
            for i in (1.75,2.6,3.45,4.3):line(X(i),t*2.45,X(i),t*2.63)
            line(X(0),t*6.6,X(2.99),t*6.6)
        line(X(5.8),-2.45,X(5.8),2.45)
        a=acos((2.99-1.575)/6.75);mid=0 if s>0 else pi
        arc(X(1.575),0,6.75,mid-a,mid+a)
        arc(X(1.575),0,1.25,mid-pi/2,mid+pi/2)
        arc(X(5.8),0,1.8,mid-pi/2,mid+pi/2)
        for i in range(11):arc(X(5.8),0,1.8,mid+pi/2+i*pi/11,mid+pi/2+(i+.52)*pi/11)
    def fence(x,y,u,v,h=3.82):
        length=hypot(u-x,v-y);n=ceil(length/3.75)
        for i in range(n+1):
            p.b(x+(u-x)*i/n,y+(v-y)*i/n,h/2,.075,.075,h,green)
        for H in [.18,1.85,h]:line(x,y,u,v,H,.063,green)
        for i in range(1,ceil(length/.16)):
            a=i/ceil(length/.16)
            p.b(x+(u-x)*a,y+(v-y)*a,(h+.18)/2,.006,.006,h-.18,green)
        for i in range(1,int((h-.18)/.16)):
            line(x,y,u,v,.18+i*.16,.008,green)
    p=Batch()
    p.b(0,0,.075,16.45,109.9,.11,blue)
    for t in [-1,1]:fence(-8.15,t*54.91,8.15,t*54.91)
    for j in range(20):p.b(-8.15,-54.91+j*109.82/19,1.92,.082,.082,3.84,green)
    for H in [1.83,3.82]:line(-8.15,-54.9,-8.15,54.9,H,.074,green)
    p.p('综合馆西 · 连片晴蓝地坪',65.35,14.84,0,.0079,parent=w)
    for j in range(7):
        p=Batch();rect(.7,0,7,7.5);hoop(1,-6.3)
        t=(3-j)*15.64
        p.p('综合馆西 · 半场 %02d'%(j+1),65.35-t*.0079,14.84+t,0,.0079,parent=w)
    p=Batch();p.b(0,0,.065,31.1,17.9,.118,slab);p.b(0,0,.127,28,15,.006,blue)
    rect(0,0,14,7.5);line(0,-7.5,0,7.5);arc(0,0,1.8,0,tau)
    for s in [-1,1]:hoop(s,-14*s)
    p.p('综合馆西 · 全场',67.72,-64.87,0,pi/2+.007,parent=w)
    for tennis_mode in (True,False):
        X,Y,dx,dy=((129.63,-66.11,98.65,33.17) if tennis_mode else (165.1,-1.87,15.67,53.8))
        tag='综合馆南 · 网球' if tennis_mode else '综合馆东 · 排球'
        p=Batch();p.b(0,0,.065,dx,dy,.118,apron)
        a,b=dx/2,dy/2
        for s in [-1,1]:
            fence(-a,s*b,a,s*b)
            fence(s*a,-b,s*a,-.95);fence(s*a,.95,s*a,b)
        p.p(tag+'围网',X,Y,0,.0103,parent=w)
        for j in range(6 if tennis_mode else 2):
            p=Batch()
            u,v=((5.485,11.885) if tennis_mode else (4.5,9.))
            p.b(0,0,.127,2*u,2*v,.006,tennis if tennis_mode else orange)
            rect(0,0,u,v)
            for s in [-1,1]:
                if tennis_mode:
                    line(4.115*s,-v,4.115*s,v)
                    line(-4.115,6.4*s,4.115,6.4*s)
                    line(0,0,0,6.4*s)
                else:
                    line(-u,3*s,u,3*s)
                    line(0,0,u*s,0)
            r=u+.915;h=1.07 if tennis_mode else 2.43
            for s in [-1,1]:
                p.cylinder((s*r,0,.15+h*.5),.055,h+.06,net)
                if not tennis_mode:p.cylinder((s*r,0,1.01),.124,1.75,pad)
            def top(t):return .13+h-(.156*(1-t*t) if tennis_mode else .014*(1-t*t))
            N=ceil(2*r/.077)
            for i in range(N):
                t=i*2/N-1;k=(i+1)*2/N-1
                p.r((t*r,0,top(t)),(k*r,0,top(k)),.023,white,6)
                p.b(t*r,0,top(t)-.433,.005,.005,.866,net)
            for i in range(11):
                for m in range(10):
                    t=m*.2-1;k=t+.2
                    p.r((t*r,0,top(t)-.076*(i+1)),(k*r,0,top(k)-.076*(i+1)),.003,net,4)
            x,y=((j-2.5)*dx/6,0) if tennis_mode else (0,(j-.5)*dy/2)
            p.p(tag+' %02d'%(j+1),X+x-.0103*y,Y+y+.0103*x,0,.0103,parent=w)
    print('COURTS OK',len(fs),len(co.objects),flush=True)
