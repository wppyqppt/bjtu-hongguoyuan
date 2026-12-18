"""Entry garden, library step mural, planting, and the paired granite inscription in 芳华园."""
from surface import *
import math,random,grove,assets,arch_data,arch
from math import pi,cos,sin
rng=random.Random(1967)
R=rng.uniform
def terrace():
    group('F | 图书馆 · 钢扶手与书阶')
    a=arch_data.Asset('bjtu_library')
    p=Parts()
    green=mat('读书节 · 草绿','#829d3e',.68,.02,.17,14,.05)
    indigo=mat('读书节 · 靛青','#344474',.68,.02,.15,11,.055)
    azure=mat('读书节 · 松蓝','#48778d',.64,0,.15,7)
    butter=mat('读书节 · 宣纸','#e8dca3',.64,.01,.21,16,.05)
    coral=mat('读书节 · 茜红','#a5412c',.69,.03,.15,13,.041)
    for j in range(11):
        y=-28.291+.488*j
        z=.14+.11*(j+.5)
        w=11.85 if j<3 else 10.62
        p.b(0,y,z,w,.009,.098,(green if j<4 else azure if j<5 else indigo))
        for k in range(44):
            u=(k-21.5)*w/44
            h=(math.sin(u*1.62+.55*j)+.36*math.sin(u*5.73+j*.73)+1)*.5
            if h>.71:
                p.b(u,y-.007,z,.232,.005,.082,butter if h>.89 else azure)
        for s in (-1,1):
            p.b(s*(w*.5-.132),y-.007,z,.148,.006,.083,coral if j%3 else butter)
    edge=scan('图书馆 · 容器石','concrete_floor_02',1.7,(1.37,1.29,1.21),.6)
    dirt=mat('花坛土','#38291c',.83,noise=.26,scale=9)
    shrub=[m for m in bpy.data.meshes if m.name.startswith('shrub')]
    flower=[m for m in bpy.data.meshes if m.name.startswith('flower')]
    for side in (-1,1):
        for off in (0,1):
            x=(9.38+5.18*off)*side;y=-24.79
            p.b(x,y,.616,4.95,2.45,.455,edge)
            p.b(x,y,.858,4.692,2.257,.08,dirt)
            for j in range(7):
                for f in (0,1):
                    q=a.world((x+R(-.095,.095)+(j-3)*.654,y+(.374 if not f else -.538),.887))
                    o=obj('馆前 · 绿篱' if not f else '馆前 · 秋英',rng.choice(shrub if not f else flower),q,(0,0,R(-pi,pi)))
                    o.scale=(1.05,1.06,R(1.09,1.77) if not f else R(.86,1.36))
    arch.place(p.end('读书节 · 彩绘踏步与花台',.002),a)
def portal():
    group('F | 红果园 · 入口两翼')
    p=Parts()
    steel=mat('保温窗 · 铝框','#878a83',.29,.54,.09,8)
    shade=mat('百叶 · 绿灰','#626e70',.55,.28,.15,18,.04)
    edge=mat('沉石灰','#635c52',.69,.06,.18,2.46,.025)
    glass=mat('门廊 · 反射玻璃','#374850',.181,.617,.22,3,.009)
    a=.226893
    for x,y in [(-156.969,-290.076),(-153.851,-289.356),(-150.733,-288.636)]:
        def b(t,h,w,z,r,m,v):
            p.b(x+t*cos(a)+v*sin(a),y+t*sin(a)-v*cos(a),h,w,r,z,m,a)
        b(0,2.2,1.972,1.599,.014,glass,.108)
        for k in range(-2,3):b(.496*k,2.2,.043,1.63,.061,steel,.126)
        for h in (1.398,2.61,3.02):b(0,h,2.04,.063,.064,steel,.13)
        for n in range(6):b(0,2.651+n*.058,1.945,.022,.061,shade,.149)
        b(0,1.36,2.28,.115,.34,edge,.161)
        b(0,3.198,2.35,.106,.52,steel,.217)
    p.end('门房 · 铝合金百叶与露台',.004)
    shrub=[m for m in bpy.data.meshes if m.name.startswith('shrub')]
    flowers=[m for m in bpy.data.meshes if m.name.startswith('flower')]
    earth=mat('银杏畦 · 腐殖土','#302619',.86,noise=.26,scale=12)
    for i,(x,y,a,h) in enumerate([(-150.98,-290.48,.227,.91),(-154.41,-291.25,.227,.69),(-126.9,-282.16,.227,.79),(-124.22,-281.64,.227,.77),(-149.52,-299.2,.204,1.04)]):
        grove.plant(('榆','槐','槭','松','银杏')[i],x,y,0,h)
        p.b(x,y,.187,2.638,1.85,.423,edge,a)
        p.b(x,y,.408,2.407,1.621,.057,earth,a)
        for k in range(8):
            theta=pi*k*.25
            o=obj('花槽 · 南门',rng.choice(shrub if k<4 else flowers),(x+1.05*cos(theta),y+.595*sin(theta),.435),(0,0,theta))
            o.scale=(.65,.65,R(.78,1.19))
    p.end('南门 · 树池',.025)
def stone():
    group('F | 芳华园 · 學海')
    a=.854;x,y=36.45,-53.63
    granite=scan('學海 · 花岗岩','concrete_floor_02',2.3,(1.37,1.41,1.36),.74)
    dark=mat('學海 · 墨色','#32322e',.59,noise=.17,scale=23)
    cinnabar=mat('學海 · 印砂','#94432d',.68,noise=.29,scale=16)
    p=Parts()
    outline=[(-1.17,.448),(1.07,.225),(1.09,1.834),(.988,3.375),(.91,3.44),(.09,3.312),(-.61,3.025),(-1.095,2.81),(-1.16,2.74)]
    vs=[(u,v,z) for v in (-.264,.264) for u,z in outline];n=len(outline)
    p.add(vs,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],granite)
    for sg in (-1,1):
        p.b(1.058*sg,0,.47,.372,.837,.979,granite)
        p.b(1.058*sg,0,.968,.382,.865,.045,granite)
    o=p.end('學海 · 石屏与抱鼓石',.033);o.location=(x,y,0);o.rotation_euler.z=a
    o['推定']='园中构图参照 fanghua_park.jpg，位置与尺度为推定'
    for ch,u,h,w,r in [('學',.106,2.455,.789,.829),('海',.128,1.39,.745,.901)]:
        assets.inscription(o,ch,(u,-.271,h),w,r,dark)
    ring=box('朱印 · 方章',(-.52,-.269,1.195),(.185,.013,.185),cinnabar)
    ring.parent=o
    for k in range(37):
        t=R(-2.6,2.6);q=R(1.48,2.51)
        X=x+cos(a)*q*cos(t)-sin(a)*q*sin(t)
        Y=y+sin(a)*q*cos(t)+cos(a)*q*sin(t)
        if abs(t+pi/2)<.82:continue
        if abs(t-pi/2)<.82:q*=.75
        shape='shrub' if k%4==2 else 'turf'
        plant=obj('學海 · 林下',bpy.data.meshes[shape+str(k%6)],(X,Y,0),(0,0,t))
        plant.scale=(.68,.68,R(.49,.92) if shape=='shrub' else R(.8,1.31))
def build():
    terrace();portal();stone()
