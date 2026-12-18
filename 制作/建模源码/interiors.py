from camera import *
from surface import *
from mathutils import Matrix
import core
rng=random.Random(1896)
R=rng.uniform
def palette():
    global oak,walnut,pale,wall,brass,paper,coal,lamp,teal,velvet,silver,ink,slate,linen,floor,cement,shade,books
    oak=scan('内景 | 蜂蜜橡木','wood_floor',2.4,(1.35,1.25,1.1),.36)
    walnut=scan('内景 | 胡桃木','wood_floor',2,(.46,.37,.32),.32)
    floor=scan('内景 | 拼花木地板','rectangular_parquet',4,(1,1,1.18),.29)
    cement=scan('内景 | 水磨石','concrete_floor_02',4,(1.5,1.65,1.83),.32)
    wall=scan('内景 | 石灰墙','white_plaster_02',4,(1.7,1.74,1.9),.83)
    pale=mat('内景 | 象牙白','#e9dfce',.39,noise=.018)
    brass=mat('内景 | 拉丝黄铜','#d3a154',.28,.84,.12,96)
    paper=mat('内景 | 米纸','#efe1cc',.86,noise=.04,scale=90)
    coal=mat('内景 | 铁灰','#24262a',.32,.48,.06)
    lamp=mat('内景 | 灯带','#ffdfa3',.4,noise=0,emit=7)
    teal=mat('内景 | 孔雀绿','#255458',.51,noise=.1,scale=110)
    velvet=mat('内景 | 枣红绒面','#92232a',.79,noise=.23,scale=80)
    silver=mat('内景 | 磨砂铝','#abb1b5',.26,.8,.09,80)
    ink=mat('内景 | 漆黑','#11141a',.14,.27,.02)
    slate=mat('内景 | 黑板','#203c35',.77,noise=.21,scale=2)
    linen=mat('内景 | 亚麻','#b2a083',.84,noise=.24,scale=84)
    shade=mat('内景 | 青瓷','#295e5d',.2,.26,.13)
    books=[mat('装帧 '+str(i),c,.6,noise=.09,scale=27) for i,c in enumerate('#943428 #233d5a #536566 #b7a188 #9f8056 #384d48 #e9dfc2 #d8cbb7 #7e5f45 #385069 #693730 #424343 #677b8b #67504a #dbbd83 #b29c6a'.split())]
def area(name,pos,target,size,power,color=(1,.8,.58),length=None):
    l=bpy.data.lights.new(name,'AREA');l.energy=power;l.color=color;l.shape='RECTANGLE';l.size=size;l.size_y=length or size
    o=obj(name,l,pos);o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler();return o
def room(i,name,w,d,h,fl=None,window=True):
    global off,col
    off=(i*80, -3200,0)
    col=group('INT %02d | '%i+name)
    p=Parts();b=p.b
    b(0,0,-.12,w+.5,d+.5,.24,fl or floor);b(0,0,h+.16,w+.5,d+.5,.3,pale)
    for side in [-1,1]:
        b(0,side*(d/2+.12),h/2,w+.5,.24,h,wall)
        b(0,side*(d/2-.03),.09,w,.07,.18,walnut)
        X=side*w/2
        if side>0 or not window:b(X+side*.12,0,h/2,.24,d,h,wall)
        else:
            b(X,0,.35,.36,d,.7,wall);b(X,0,h-.26,.36,d,.52,wall);b(X,0,.71,.55,d,.06,oak)
            for j in range(int(d*1.5)+1):
                y=-d/2+d*j/int(d*1.5)
                b(X,y,h/2,.17 if j%4 else .42,.051 if j%4 else .32,h,coal if j%4 else pale)
                if not j%4:
                    b(X+.26,y,h/2,.1,.45,h,oak)
            for z in [.8,h*.69,h-.6]:b(X,0,z,.12,d,.066,coal)
            area('天光', (X-.42,0,h*.63),(0,1,1),d*.82,84*d,(.55,.72,1),h*.66)
        b(X-side*.08,0,.08,.16,d,.16,walnut)
    for j in range(int(d/3)):
        y=(j-(int(d/3)-1)/2)*3
        b(0,y,h-.06,w,.16,.12,walnut)
        for x in [-.29*w,0,.29*w]:
            b(x,y,h-.14,w*.215,.086,.07,lamp)
    p.end('围护 · 窗梃 · 顶棚',.008)
    area('漫反射',(0,0,h-.27),(0,0,0),w*.8,w*d*3.45,(1,.87,.71),d*.8)
def close():
    for o in col.objects:o.location+=Vector(off)
def cam(i,*args,**kw):shot(i,*args,offset=off,**kw);group(col.name)
def chair(p,x,y,z=0,side=1,m=None):
    b=p.b
    for a in (-1,1):
        for c in (-1,1):
            p.r((x+a*.225,y+c*.205,z),(x+a*.18,y+c*.17,z+.46),.019,coal)
        b(x+a*.19,y+side*.201,z+.615,.026,.03,.41,coal)
    b(x,y,z+.457,.46,.437,.055,m or teal);b(x,y+.22*side,z+.77,.451,.048,.24,m or teal)
def spread(p,x,y,z):
    for a in (-1,1):
        p.b(x+a*.109,y,z+.01,.211,.29,.021,paper)
        for j in range(25):
            p.b(x+a*.109,y+.118-j*.0095,z+.021,R(.109,.173),.0014,.0006,coal)
    p.r((x+.27,y-.125,z+.006),(x+.32,y+.04,z+.006),.005,brass)
def shelves(p,x,y,w,n,ht):
    b=p.b
    for a in (-1,1):b(x+a*(w/2-.02),y,ht/2,.04,.38,ht,walnut)
    b(x,y+.18,ht/2,w,.035,ht,oak)
    step=(ht-.11)/n
    for j in range(n+1):
        z=.07+j*step;b(x,y,z,w,.38,.04,oak)
        if j==n:break
        xx=x-w/2+.04
        while xx<x+w/2-.11:
            sz=R(.022,.069);h=R(.6,.88)*step;yy=y-R(.015,.07)
            c=rng.choice(books);b(xx+sz/2,yy,z+.02+h/2,sz-.001,.226,h,c)
            for s in (.045,h-.04):b(xx+sz/2,yy-.114,z+.02+s,sz*.88,.003,.006,brass if rng.random()<.58 else paper)
            if rng.random()<.78:b(xx+sz/2,yy-.115,z+.112,sz*.77,.003,.028,paper)
            xx+=sz
def library():
    room(0,'图书馆 · 阅览室',16,22,5)
    p=Parts();b=p.b
    for i in range(10):shelves(p,(i-4.5)*1.53,10.68,1.53,8,3.15)
    p.end('书墙 · 开架馆藏')
    label('馆训','饮 水 思 源     知 行 合 一',(0,10.85,3.92),.58,brass)
    for x in [-5.1,0,5.1]:
        for y in [-7.5,-3.5,.5,4.5,8.5]:
            b(x,y,.755,3.54,1.23,.08,oak)
            for u in [-1.56,1.56]:
                b(x+u,y,.36,.075,1.08,.72,walnut)
                b(x+u,y,1.025,.026,.026,.46,brass)
            b(x,y,1.254,3.22,.19,.083,shade);b(x,y,1.207,3.16,.17,.017,lamp)
            b(x,y,.86,3.29,.09,.125,walnut)
            for a in [-1,1]:
                for j in range(4):
                    xx=x+(j-1.5)*.847
                    chair(p,xx+R(-.05,.05),y+a*R(.86,1.04),0,a,walnut)
                    if rng.random()<.45:
                        for k in range(rng.randint(1,4)):b(xx,y+a*.31,.814+k*.035,.198,.26,.034,rng.choice(books),R(-.14,.14))
    p.end('阅读桌 · 绿釉长灯',.007)
    book()
    for j in range(5):b(-.945,.168,.812+j*.03,.203,.27,.03,books[j],j*.035)
    p.end('借阅中的书')
    for x in (-5.1,0,5.1):
        for y in (-3.5,.5,4.5,8.5):area('案头光',(x,y,1.184),(x,y,.8),3,26,(1,.69,.38),.14)
    for x in [-7.3,-2.55,2.55,7.3]:
        for y in [-8,-1,6]:
            box('柱',(x,y,2.5),(.47,.47,5),pale,bevel=.024)
            box('护墙',(x,y,.6),(.52,.52,1.2),oak,bevel=.02)
    close()
    cam(9,(-2.52,-6.92,1.69),(-2.18,-5.51,1.63),(.85,4.3,1.62),(1.18,4.7,1.63),24,5)
    cam(10,(-.17,-.55,1.255),(-.29,-.524,1.231),(-.4,.16,.82),(-.414,.162,.82),48,4.5)
    room(1,'图书馆 · 书库',11,16,3.8)
    for x in (-3.8,-1.1,1.6,4.3):
        for j in range(7):
            for a in (0,pi):
                shelves(p,0,0,1.42,7,2.61)
                o=p.end('双面钢木书架');o.rotation_euler.z=pi/2+a;o.location=(x+(.18 if not a else -.18),j*1.42-3.5,0)
    label('库区','交 通 运 输',(.25,7.9,2.15),.32,walnut)
    close();cam(11,(.3,-5.37,1.45),(.22,-3.88,1.51),(.24,1.5,1.65),(.21,2,1.6),35,2.8)
def classroom():
    room(2,'逸夫楼 · 阶梯教室',14,17,6,cement)
    p=Parts();b=p.b
    for j in range(11):
        y=3.1-j*1.06;z=.156*j
        if j:b(0,y,z/2,13.85,1.06,z,oak)
        for x in [-4.56,0,4.56]:
            b(x,y,z+.77,3.46,.4,.055,oak);b(x,y+.15,z+.53,3.38,.045,.43,walnut)
            for a in (-1.44,1.44):b(x+a,y,z+.37,.06,.24,.74,coal)
            for k in range(5):chair(p,x+(k-2)*.659,y-.423,z,-1,books[2])
    b(0,6.43,.12,12.4,3.84,.24,oak)
    b(0,8.41,2.12,10.45,.13,2.75,silver)
    for x in (-3.4,0,3.4):b(x,8.325,2.12,3.35,.073,2.65,slate)
    b(-2.01,5.9,.85,1.52,.66,1.2,walnut);b(-2.01,5.9,1.48,1.62,.77,.07,oak)
    for j in range(55):
        t=j*.086
        for k in (-1,1):
            p.r((0.06+t,8.28,2+.53*sin(t*2)*k),(.146+t,8.28,2+.53*sin((t+.086)*2)*k),.008,paper)
    p.end('阶梯 · 桌椅 · 讲台',.006)
    for j,txt in enumerate(['轨道动力学    /    03','M q″ + C q′ + K q = F(t)','v = λ f          ω = 2π f']):
        label('板书',txt,(-2.8,8.273,2.87-j*.67),.34,paper,depth=.001)
    label('校训','知  行  合  一',(0,8.33,4.41),.54,velvet)
    close();cam(14,(4.08,-6.53,3.13),(3.08,-6.73,3.02),(0,5.45,1.84),(-.6,5.5,1.91),27,5)
def image_mat(name,path):
    m=mat(name,'#ffffff',rough=.67,noise=0);t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    a=t.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(ROOT+'/textures/'+path,check_existing=True);a.location=(-520,20)
    t.links.new(a.outputs[0],p.inputs[0]);return m
def texmesh(name,v,f,uv,m):
    o=mesh(name,v,f,m);l=o.data.uv_layers.new()
    for loop in o.data.loops:l.data[loop.index].uv=uv[loop.vertex_index]
    return o
def book():
    x,y,z=-.408,.165,.796
    box('布面精装',(x,y,z+.002),(.433,.3,.004),teal,bevel=.001)
    m=image_mat('线路设计 · 插图','study.png')
    for sign in [-1,1]:
        for j in range(10):
            vs=[];fs=[];uv=[]
            for k in range(41):
                t=k/40;dx=sign*(.0008+t*(.209+.00025*(10-j)))
                dz=.005+j*.0018+(.006+j*.001)*(1-math.exp(-t*17))*(1-t**1.4)
                for a in [0,1]:
                    vs.append((x+dx,y+(a-.5)*.29,z+dz));uv.append((.5+sign*t*.5,a))
                i=k*2
                if k:fs.append((i-2,i,i+1,i-1) if sign==1 else (i-1,i+1,i,i-2))
            o=texmesh('铁路工程 · 书页',vs,fs,uv,m if j==9 else paper)
            for f in o.data.polygons:f.use_smooth=True
            o.modifiers.new('纸张','SOLIDIFY').thickness=.00165
    rod('笔杆',(x+.238,y-.105,z+.007),(x+.266,y+.056,z+.007),.0065,ink,20)
    rod('金笔帽',(x+.256,y+.004,z+.007),(x+.266,y+.056,z+.007),.0072,brass,20)
def theatre():
    room(3,'天佑会堂 · 舞台',29,36,12,floor,False)
    p=Parts();b=p.b
    # veneered, stepped acoustic side panels
    for a in [-1,1]:
        for j in range(21):
            Y=-17+j*1.68
            b(a*14.19,Y,5.86,.32,1.66,11.72,walnut,.13*a)
            for k in range(10):b(a*(13.928-.019*k),Y-.72+.16*k,6,.12,.066,10.7,oak)
            b(a*13.77,Y-.79,6,.048,.042,9.85,lamp)
        for j in range(6):
            b(a*12.3,12-j*.48,5.5,2.17,.27,11,walnut)
            b(a*11.17,11.83-j*.48,5.5,.077,.09,10.9,brass)
        for r in range(6):
            for k in range(24):
                x=a*(8.7+.114*k+.171*r)
                p.r((x,9.69+r*1.22+.076*sin(k),1.12),(x,9.69+r*1.22+.076*sin(k),9.84),.094,velvet,10)
        for k in range(6):
            p.r((a*8.62,9.19,8.64+.087*k),(a*11.2,9.19,9.44+.087*k),.061,brass,10)
        for k in range(9):
            y=6.8+k*.37
            p.r((a*10.87,y,7.9),(a*10.87,y,8.25),.131,coal,16)
            p.r((a*10.87,y,7.87),(a*10.87,y,7.91),.107,lamp,16)
    b(0,13,.544,26,10,1.09,walnut);b(0,12.93,1.11,26,10.2,.07,floor)
    for j in range(5):b(0,7.84-.36*j,.11*(5-j),5.8,.4,.22*(5-j),oak)
    for j in range(152):
        x=(j-75.5)*.144;b(x,16.1+.09*sin(j*.86),5.64,.158,.22,9.1,velvet)
    b(0,9.2,10.47,23,1.1,2.68,walnut)
    for j in range(6):b(0,8.62,9.15+j*.132,22,.11,.048,brass)
    for j in range(9):
        y=6.38-j*2.78
        b(0,y,11.45,27.6,2.25,.59,oak);b(0,y-1.1,11.1,27,.065,.069,lamp)
        for k in range(12):
            p.r(((k-5.5)*2.1,y,11.05),((k-5.5)*2.1,y,11.16),.143,lamp,12)
    p.end('声学反射板 · 侧台',.012)
    label('天佑会堂','天 佑 会 堂',(0,8.48,10.53),1.09,brass)
    label('题字','饮 水 思 源     知 行 合 一',(0,15.67,6.48),1.28,brass)
    for j in range(21):
        y=4.78-j*1.04;z=j*.146
        if j:b(0,y,z*.5,26.7,1.041,z,walnut)
        for h in [-9.2,0,9.2]:
            for k in range(12):
                x=h+(k-5.5)*.65
                b(x,y,z+.27,.095,.42,.54,coal);b(x,y,z+.513,.551,.5,.138,velvet)
                b(x,y-.228,z+.842,.56,.131,.661,velvet);b(x,y-.303,z+.806,.505,.039,.513,walnut)
                b(x+.307,y,z+.517,.055,.427,.331,walnut);b(x+.307,y,z+.704,.065,.475,.044,oak)
        if j%4==3 or j==20:p.end('池座 · '+str(j+1),.017)
    # piano looking into auditorium from stage
    b(0,12.5,1.9,1.53,1.77,.29,ink);b(0,11.52,1.842,1.53,.27,.099,ink)
    for j in range(52):
        x=(j-25.5)*.02345;b(x,11.505,1.906,.0227,.182,.036,pale)
        if j%7 not in (1,4) and j<51:b(x+.0117,11.543,1.935,.014,.098,.026,ink)
    b(0,11.635,2.018,1.446,.044,.14,ink);b(0,11.61,1.965,1.45,.005,.006,brass)
    for x in [-.677,.677]:
        b(x,11.47,1.931,.15,.31,.078,ink)
        p.r((x,11.84,1.195),(x,11.84,1.78),.053,ink,12,.083)
        p.r((x,11.84,1.14),(x,11.84,1.196),.056,brass)
    p.r((0,13.12,1.14),(0,13.12,1.79),.064,ink)
    p.end('钢琴 · 象牙键',.0016)
    label('铭牌','B E I J I N G',(0,11.609,2.026),.034,brass,depth=.001)
    box('琴盖',(0,12.5,2.35),(1.58,1.82,.046),ink,(0,.38,0),.01)
    rod('支撑',(-.55,11.78,2.03),(-.62,11.82,2.585),.015,ink)
    for a in [-1,1]:
        area('洗幕',(a*5,13,8.78),(a*4,16,4.67),3,330,(1,.38,.13),.7)
        area('追光',(a*4,7,8),(0,12,1.45),3.4,840,(1,.71,.41))
    area('琴光',(-1.2,10.71,3.16),(0,11.55,1.9),1.32,72,(1,.71,.32))
    close();cam(25,(-2.1,-10.85,4.21),(-.79,-9.76,4.11),(0,10.5,4.88),(0,10.8,4.73),24,5.6)
    cam(26,(.78,11.106,2.046),(.57,11.046,2.054),(.183,11.522,1.936),(.041,11.493,1.934),53,3.5)
def rail():
    room(4,'轨道交通实验室',18,26,9,cement)
    p=Parts();b=p.b
    blue=mat('试验台蓝','#245675',.34,.45);yellow=mat('安全黄','#e4a638',.39,.31)
    for j in range(7):
        y=(j-3)*3.68
        for a in [-1,1]:
            b(a*8.21,y,4.38,.32,.38,8.76,blue)
            b(a*7.9,0,6.89,.46,25.7,.35,yellow)
        b(0,y,7.32,16.4,.18,.21,blue)
        for k in range(16):p.r((-8+k,y,7.37+k%2*1.1),(-7+k,y,7.37+(1-k%2)*1.1),.061,blue)
    for y in range(-9,12):
        b(0,y,.09,3.23,.28,.18,walnut)
        for a in [-1,1]:
            b(a*.75,y,.203,.186,.994,.05,coal);b(a*.75,y,.26,.06,1,.09,silver);b(a*.75,y,.332,.093,1,.072,silver)
            b(a*2.28,y,.006,.109,.998,.011,yellow)
    for j in range(5):
        y=8-j*4
        b(7.7,y,1.16,1.37,2.42,2.32,pale);b(6.983,y,1.44,.093,1.66,.84,blue)
        for k in range(8):b(6.945,y-.71+k*.2,.63,.04,.11,.118,yellow if k%3==0 else teal)
    for y in [-2,1.4,5]:
        for a in [-1,1]:
            b(a*2.9,y,2.81,.51,.66,5.62,blue);b(a*2.9,y,.124,1,.96,.248,coal)
            for k in range(7):b(a*2.9,y-.34,k*.6+.6,.31,.044,.05,pale)
        b(0,y,5.35,6.54,.7,.572,blue);b(0,y-.37,5.31,6,.09,.161,yellow)
        for x in [-.92,.92]:
            p.r((x,y,3.06),(x,y,5.12),.182,yellow,24);p.r((x,y,1.59),(x,y,3.24),.092,silver,24)
    for y in [-2,1.4,5]:
        for a in [-1,1]:
            for z in [1.8,2.97,3.11,4.94]:
                p.r((a*.92,y,z),(a*.92,y,z+.077),.206 if z>2 else .149,coal,24)
            for k in range(6):
                for h in [-1,1]:
                    p.r((a*2.9+h*.174,y-.35,.221+k*.927),(a*2.9+h*.174,y-.39,.221+k*.927),.033,silver,6)
            for k in range(25):
                def q(u):return (a*(.92+1.97*u),y-.11-.31*sin(pi*u),4.11+.764*u-1.33*sin(pi*u))
                p.r(q(k/25),q((k+1)/25),.027,coal)
    p.end('轨枕 · 龙门 · 液压装置',.01)
    for y in [-2,1.4,5]:
        p.r((-1.35,y,.831),(1.35,y,.831),.115,silver,32)
        for a in [-1,1]:
            for x1,x2,r,m in [(.661,.705,.494,coal),(.7,.817,.463,silver),(.815,.843,.39,coal),(.84,.91,.2,silver),(.91,1.231,.156,blue)]:
                p.r((a*x1,y,.831),(a*x2,y,.831),r,m,64)
            for j in range(12):
                t=2*pi*j/12;p.r((a*.838,y+.296*cos(t),.831+.296*sin(t)),(a*.873,y+.296*cos(t),.831+.296*sin(t)),.029,silver,6)
            b(a*1.07,y,.915,.343,.44,.427,blue)
            for h in [-1,1]:
                b(a*1.09,y+h*.389,.82,.326,.434,.125,blue)
                for j in range(72):
                    def point(k):return (a*1.09+.102*cos(k*.48),y+h*.403+.102*sin(k*.48),.894+k*.00665)
                    p.r(point(j),point(j+1),.0185,coal)
    for a in [-1,1]:b(a*1.069,1.5,1.49,.451,8.28,.306,blue)
    for y in [-2,1.4,5]:
        for a in [-1,1]:
            p.r((a*1.23,y,.831),(a*1.27,y,.831),.128,coal,32)
            p.r((a*1.27,y,.831),(a*1.28,y,.831),.084,blue,32)
            for j in range(8):
                t=pi*j/4;Y=y+.103*cos(t);Z=.831+.103*sin(t)
                p.r((a*1.261,Y,Z),(a*1.298,Y,Z),.015,silver,6)
    p.end('轮缘 · 悬挂 · 轴箱',.003)
    label('实验室','轨 道 交 通   /   动 力 学 实 验 室',(0,12.81,4.18),.68,blue)
    area('冷光',(0,-3.62,5.7),(0,-2,.86),5,410,(.71,.85,1))
    close();cam(17,(-5.31,-9.54,2.42),(-4.32,-8.78,2.11),(0,1,2.31),(0,1.41,2.25),27,5)
    cam(18,(-2.23,-4.07,.691),(-2.31,-3.65,.795),(-.808,-1.94,.824),(-.823,-1.89,.842),47,3.5)
def studio():
    room(5,'交通展厅',14,14,6.4)
    p=Parts();b=p.b
    b(0,6.79,3.12,13.8,.28,6.23,walnut)
    b(0,6.61,3.29,7.41,.126,4.94,brass)
    texmesh('山河行 · 主题壁画',[(-3.605,6.538,.89),(3.605,6.538,.89),(3.605,6.538,5.69),(-3.605,6.538,5.69)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],image_mat('山河行','railway.png'))
    for a in [-1,1]:
        for j in range(15):b((3.88+j*.196)*a,6.52,3,.09,.17,6,oak)
        for j,ch in enumerate('饮水思源' if a<0 else '知行合一'):label('展陈题字',ch,(a*5.08,6.25,4.61-j*.91),.69,brass)
        area('展灯',(a*2,5.23,5.83),(a*1.5,6.6,3),3.1,162)
    b(0,1.12,.523,7.63,1.295,1.046,walnut);b(0,1.12,1.078,7.7,1.35,.064,pale)
    b(0,.458,.792,7.2,.028,.029,brass)
    for i in range(120):b((i-60)*.06,1.12,1.13,.03,.56,.04,coal)
    for a in [-1,1]:b(0,1.12+a*.144,1.174,7.41,.026,.049,silver)
    for j in range(16):
        x=-1.73+j*.314
        b(x,.841,1.612,.224,.048,.137,ink)
        if j%4==0:
            for a in [-1,1]:p.r((x-.052,1.12+a*.148,1.275),(x-.052,1.12+a*.24,1.275),.078,coal,18)
    b(.51,.844,1.435,5.55,.038,.048,velvet)
    p.end('基座 · 列车模型',.009)
    v=[];f=[]
    for j in range(101):
        x=-3.44+.068*j;t=min(1,(j+.01)/24);fac=math.sqrt(t*(2-t))
        for k in range(32):
            a=k*pi/16
            v.append((x,1.12+.284*fac*math.copysign(abs(cos(a))**.59,cos(a)),1.39+.172*t+.274*fac*math.copysign(abs(sin(a))**.63,sin(a))))
            if j:
                h=32*(j-1);n=(k+1)%32;f.append((h+k,h+n,h+n+32,h+k+32))
    f.append(tuple(range(3200,3232)))
    train=mesh('动车 · 流线型车头',v,f,pale);train.data.materials.append(ink)
    for j,q in enumerate(train.data.polygons):
        q.use_smooth=True
        if 9<=j//32<=16 and 3<=j%32<=12:q.material_index=1
    label('展陈','从 蒸 汽 到 高 速',(0,.44,.522),.238,brass)
    close();cam(22,(-3.82,-5.23,2.14),(-2.98,-5.62,2.09),(-.32,2.9,2.46),(-.07,2.92,2.51),28,6.3)
    room(6,'体育馆 · 羽毛球场',34,36,13,cement)
    blue=mat('球场地胶','#397774',.6,noise=.12,scale=14)
    for x in [-10,0,10]:
        for y in [-8,8]:
            b(x,y,.02,9.97,15.96,.04,blue)
            for a in [-1,1]:
                for k in [2.59,3.05]:b(x+a*k,y,.043,.04,13.4,.006,pale)
                for k in [1.98,5.94,6.7]:b(x,y+a*k,.043,6.1,.04,.006,pale)
                b(x,y+a*4.34,.043,.04,4.72,.006,pale);p.r((x+a*3.05,y,.046),(x+a*3.05,y,1.6),.04,brass)
            b(x,y,1.59,6.12,.036,.051,pale)
            for k in range(18):b(x,y,.845+k*.0415,6.1,.005,.004,coal)
            for k in range(148):b(x-3.05+.0415*k,y,1.211,.004,.004,.74,coal)
    for j in range(11):
        y=-16.5+j*3.3;b(0,y,10.4,33.8,.142,.16,silver)
        for k in range(32):p.r((-16+k,y,10.47+k%2*2),(-15+k,y,10.47+(1-k%2)*2),.074,silver)
    b(0,17.65,4.8,33,.22,9.6,teal)
    p.end('球场 · 网架')
    label('馆名','北 京 交 通 大 学',(0,17.41,6),1.66,pale)
    close();cam(35,(-5.1,-14.53,2.92),(-4.1,-13.45,2.58),(1,6,3.3),(1,6.8,3.21),23,6)
    room(7,'建筑设计教室',13,16,4.6)
    for j in range(7):shelves(p,(j-3)*1.7,7.7,1.7,7,2.61)
    p.end('设计资料')
    for x in [-4.2,0,4.2]:
        for y in [-4.6,-1.2,2.2,5.6]:
            b(x,y,.84,3.36,1.44,.087,oak)
            for a in [-1,1]:
                for r in [-1,1]:b(x+a*1.41,y+r*.57,.4,.072,.072,.8,coal)
                chair(p,x+a,y+1.023,0,1)
            b(x,y,.902,3.17,1.28,.036,paper)
            for k in range(21):
                X=x+R(-1.36,1.36);Y=y+R(-.51,.51)
                if abs(X)<1.68 and abs(Y+1.2)<.76:continue
                h=R(.046,.324);b(X,Y,.92+h/2,.19,.17,h,pale)
    p.end('设计长桌 · 城市沙盘',.004)
    for j in range(15):
        x=(j-7)*.2
        for a in [-1,1]:
            b(x,-1.2+a*.137,1.08,.03,.043,.319,oak)
            b(x,-1.2+a*.137,1.24,.2,.038,.035,walnut)
            if j<14:
                p.r((x,-1.2+a*.145,1.24+.15*(j%2)),(x+.2,-1.2+a*.145,1.24+.15*(1-j%2)),.0065,brass)
                b(x+.1,-1.2+a*.145,1.39,.21,.013,.013,oak)
        b(x,-1.2,1.24,.041,.295,.022,oak)
    for j in range(90):b((j-45)*.032,-1.2,1.26,.018,.221,.018,walnut)
    for a in [-1,1]:b(0,-1.2+a*.063,1.276,2.97,.009,.012,brass)
    p.end('桁架 · 木构模型',.0014)
    close();cam(40,(-1.64,-2.29,1.559),(-1.34,-2.44,1.54),(-.361,-1.2,1.26),(-.21,-1.2,1.24),44,3.5)
