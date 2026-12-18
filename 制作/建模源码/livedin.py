"""Everyday objects in the reading room, lecture theatre and badminton hall.
Local metre coordinates, parented to the interior collections. Never modifies the original sets.
"""
import math,random,bpy,sys,os
from math import cos,sin,pi,tau,atan2,sqrt,radians
from mathutils import Vector as V,Quaternion
import atelier as A
from surface import Parts
from core import mat,linear,obj
O=bpy.data.objects;M=bpy.data.materials
prefix='课间 | '
def palette():
    global ox,taupe,black,linen,indigo,green,white,silver,bronze,copper,tan,paper,lead,blue,red,edge,navy,cream,teal,rubber,net,yellow
    def fabric(n,c,v=.73,f=247):
        m=mat(prefix+n,c,v,.017,.21,f,.034)
        shader=A.bsdf(m)
        shader.inputs['Sheen Weight'].default_value=.235
        shader.inputs['Sheen Tint'].default_value=linear(c)
        A.rough(m,(1.24,.74,1.),327,.296,.79,.00012)
        return m
    ox=fabric('棉帆布 · 栗','#793127')
    taupe=fabric('棉帆布 · 陶土','#bc9262')
    indigo=fabric('牛津布 · 墨蓝','#16263b')
    linen=fabric('水洗棉 · 本白','#d9d1b9')
    green=fabric('尼龙 · 松柏','#284d46')
    black=fabric('涤纶织带','#232224')
    navy=mat(prefix+'计算器 · 深海','#1d2b3d',.417,.21,.08,121,.005)
    paper=M['内景 · 素笺'];tan=M['内景 · 棕色牛皮']
    lead=mat(prefix+'铅灰','#596473',.526,.245,.135,81,.018)
    teal=M['内景 | 孔雀绿'];red=M['内景 · 暗朱'];cream=M['内景 · 标签米黄']
    copper=M['内景 · 氧化棕铜'];white=M['内景 | 象牙白']
    silver=M['内景 · 喷砂雾铝'];bronze=M['内景 · 抛光金线'];rubber=mat(prefix+'橡胶','#292826',.614,.027,.09,83,.019)
    blue=mat(prefix+'蓝墨','#274364',.577,.044,.13,101,.008)
    edge=mat(prefix+'天青反光','#c3deeb',.234,.193,.11,93,.021)
    yellow=mat(prefix+'橙红烤漆','#e76725',.375,.137,.185,85,.017)
    net=mat(prefix+'球筐烤漆','#265471',.332,.382,.07,163,.013)
def end(p,n,bev=0,smooth=False):
    o=A.finish(p,prefix+n,bev)
    if smooth:
        for face in o.data.polygons:face.use_smooth=True
    return o
def basis(a):
    return V((cos(a),sin(a),0)),V((-sin(a),cos(a),0)),V((0,0,1))
def line(p,path,r,m,n=8):
    pp=[V(t)for t in path]
    for a,b in zip(pp,pp[1:]):
        if (a-b).length>1e-6:p.r(a,b,r,m,n)
def oval(p,base,u,v,m,rad,nu=36):
    line(p,[V(base)+V(u)*cos(t*tau/nu)+V(v)*sin(t*tau/nu) for t in range(nu+1)],rad,m,7)
def body(p,f,n,h,m,closed=True):
    q=[f(tau*i/n,j/h)for j in range(h+1)for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,j*n+(i+1)%n+n,j*n+i+n)for j in range(h)for i in range(n)]
    if closed:faces.extend([tuple(reversed(range(n))),tuple(range(n*h,n*h+n))])
    p.add(q,faces,m)
def sp(x,b):return math.copysign(abs(x)**b,x)
def bag(x,y,z,a,ma,code,w=.315,d=.168,h=.423,travel=False):
    # A rounded fabric shell with off-centre fold lines, welt, twin handles and pocket.
    u,v,k=basis(a);center=V((x,y,z+.0002));p=Parts();q=Parts()
    def loc(b,c,t):return center+u*b+v*c+k*t
    def skin(t,j):
        taper=1-.042*cos(2*pi*j)-.542*max(0,1-(1-j)*3.2)**3
        taper*=.999+.019*cos(6*t+j*4)+.010*cos(7*t-j*19)
        ridge=.0033*sin(t*7+9*j)+.00188*sin(j*7-t*9.1)
        xf=sp(cos(t),.565)*taper
        yf=sp(sin(t),.613)*taper
        return loc(w*.5*xf+.007*sin(j*5),d*.5*yf-.012*j,ridge*min(j*9,1.)+h*j)
    body(p,skin,60,24,ma)
    for o,mm,r in ((.073,black,.004),(.101,tan,.0013),(.829,black,.0043),(.84,silver,.00145)):
        line(q,[skin(i*tau/64,o)for i in range(65)],r,mm)
    for t in (-1.05,-.995):
        root=skin(t,.835)
        q.r(root,root-.008*v-.034*k,.0035,silver,8,.0024)
        q.r(root-.008*v-.019*k,root-.011*v-.049*k,.0049,tan,8)
    def pocket(t,j):
        return loc(.361*w*sp(cos(t),.52),-d*.495-.014-.027*sp(sin(t),.52)-.003*sin(j*86+t*4),h*(.104+.37*j))
    body(p,pocket,48,15,ma)
    for t in (.74,.774):
        line(q,[pocket(tau*j/46,t)for j in range(47)],.0029,black if t<.77 else silver)
    q.b(*loc(0,-d*.5-.046,h*.293),.057,.005,.037,tan,a)
    q.b(*loc(0,-d*.5-.049,h*.293),.034,.0015,.0044,cream,a)
    for s in (-1,1):
        # Loose shoulder straps follow the back plane. Hand grips span the lid.
        for j in range(2):
            path=[]
            if j==0:
                for t in range(17):
                    ph=t/16
                    path.append(loc(s*w*(.237+.052*sin(ph*pi)),d*(.405+.13*sin(ph*pi)),h*(.166+.616*ph)))
                radius=.012
            else:
                for t in range(21):
                    ph=t*pi/20
                    path.append(loc(.209*w*cos(ph),s*d*.176-.007,h*.936+(.091 if travel else .066)*sin(ph)))
                radius=.007
            line(q,path,radius,black)
    end(p,code+' · 帆布与袋身',0,True);end(q,code+' · 双提带、暗扣与拉链')
def pencil(p,fwd,pos,m):
    a,b,c=basis(fwd);x=V(pos)+c*.0042
    for s,t,r,q in ((-.087,-.076,.0039,rubber),(-.076,-.065,.0042,silver),(-.065,.071,.004,m)):
        p.r(x+a*s,x+a*t,r,q,8)
    p.r(x+a*.071,x+a*.085,.004,cream,8,.00078)
    p.r(x+a*.084,x+a*.087,.00083,lead,7,.00027)
def exercise(p,x,y,z,a,sz,seed):
    g=random.Random(seed);u,v,k=basis(a)
    def C(t,w,r):
        return V((x,y,z))+sz*(u*t+v*w+k*r)
    p.b(*C(0,0,.00095),.292*sz,.219*sz,.0018*sz,teal,a)
    for side in (-1,1):
        xx=side*.072
        p.b(*C(xx,0,.0041),.139*sz,.212*sz,.0045*sz,paper,a)
        for j in range(19):
            y0=.084-j*.009
            p.b(*C(xx,y0,.00643),.121*sz,.00047*sz,.00021*sz,lead,a)
            if j<13 and (j<6 or side==1):
                for w in range(g.randint(2,5)):
                    u0=xx-.057+w*.022+g.uniform(-.001,.002)
                    pts=[C(u0+.0016*r,y0+.002+g.random()*.0042,.0066)for r in range(g.randint(5,13))]
                    line(p,pts,.00058*sz,blue,4)
        p.b(*C(xx-.051,0,.0065),.00045*sz,.202*sz,.00025*sz,red,a)
    for j in range(16):oval(p,C(0,j*.012-.09,.007),u*.0053*sz,k*.0033*sz,lead,.00074*sz,12)
    p.b(*C(-.109,.093,.0067),.031*sz,.006*sz,.0008*sz,red,a)
    pts=[C(-.128+j*.0027,-.011+.033*sin(j*.33),.00672)for j in range(40)]
    line(p,pts,.001*sz,red,6)
def eyeglasses(p,x,y,z,a):
    u,v,k=basis(a)
    def C(l,q,r):return V((x,y,z))+u*l+v*q+k*r
    for s in (-1,1):
        oval(p,C(s*.032,0,.00175),.0255*u,.0223*v,navy,.00157,48)
        oval(p,C(s*.032,0,.0018),.0246*u,.0214*v,copper,.00072,48)
        pts=[C(s*.059,.005,.0026),C(s*.06,.005,.013),C(-s*.041,-s*.011,.014+s*.0022),C(-s*.052,-s*.009,.0145+s*.0022)]
        line(p,pts,.00154,navy)
        p.r(C(s*.055,.004,.003),C(s*.059,.004,.004),.0017,bronze)
    line(p,[C(-.008,.008,.003),C(0,.012,.0045),C(.008,.008,.003)],.00151,copper)
def machine(x,y,z,a,key,angle=1.29):
    origin=V((x,y,z+.00013));u,v,k=basis(a);p=Parts()
    def C(b,d,t):return origin+u*b+v*d+k*t
    p.b(*C(0,0,.007),.315,.218,.014,silver,a)
    p.b(*C(0,.028,.014),.283,.113,.001,navy,a)
    p.b(*C(0,-.063,.0141),.108,.062,.0005,lead,a)
    for row in range(6):
        for col in range(16):
            if row==0 and col in range(5,11):continue
            wide=.121 if row==0 and col==4 else .015
            p.b(*C(-.131+col*.0175+.5*(wide-.015),-.017+row*.018,.0155),wide,.015,.0025,rubber,a)
    p.r(C(-.132,.103,.015),C(.132,.103,.015),.007,lead,18)
    up=v*cos(angle)+k*sin(angle);face=-v*sin(angle)+k*cos(angle)
    root=C(0,.101,.015)
    def screen(w,h,y0,depth,thick,m):
        pp=[root+u*(w*sg)+up*(y0+h*uv)+face*(depth+thick*b)for b in (0,1)for uv in (0,1)for sg in (-.5,.5)]
        p.add(pp,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
    screen(.315,.206,0,-.007,.006,silver)
    screen(.311,.202,.002,-.001,.0013,rubber)
    screen(.299,.182,.015,.0004,.00035,mat(prefix+'蓝灰反射玻璃','#132438',.138,.54,.02,14))
    # Characteristic blue CAD canvas, offset tool bars and a fine bridge elevation.
    ink=mat(prefix+'线框 · 视窗','#74b5c3',.32,.25,.072,240,.002,.46)
    screen(.297,.012,.183,.00084,.00019,lead)
    screen(.297,.006,.016,.00084,.00019,navy)
    def seg(l,h,m,n,r=.00065,ma=ink):
        p.r(root+u*l+up*h+face*.00123,root+u*m+up*n+face*.00123,r,ma,4)
    for i in range(10):seg(-.125+i*.023,.188,-.113+i*.023,.188,.00132,edge)
    for y1 in (.091,.095,.062):seg(-.12,y1,.12,y1)
    for j in range(9):
        b=-.11+.024*j
        seg(b,.09,b,.118)
        seg(b,.09,b+.024,.118)
        seg(b+.024,.09,b,.118)
    seg(.106,.09,.106,.118)
    seg(-.11,.118,.106,.118)
    for b in [-.108,-.036,.036,.106]:seg(b,.062,b,.091,.0023,edge)
    q=end(p,key,.00022)
    q['说明']='桥梁侧视线稿和键盘为实际几何，屏幕用反光玻璃。'
def library():
    A.use(0);p=Parts()
    eyeglasses(p,-1.296,-3.861,.8206,.279)
    exercise(p,-.783,-3.844,.79518,.179,.937,516)
    pencil(p,1.298,(-.951,-3.907,.7951),yellow)
    pencil(p,.285,(-1.376,-4.047,.7952),teal)
    pencil(p,.53,(-.425,-3.797,.9013),red)
    end(p,'未做完的习题 · 眼镜与铅笔')
    machine(-1.286,.214,.79515,-.146,'阅览室 · 桥梁设计')
    bag(-1.262,-.409,.4845,.109,indigo,'阅览室 · 蓝布包')
    bag(-3.846,-2.479,.4845,pi-.08,taupe,'阅览室 · 休闲包',.293,.15,.355)
    bag(1.312,-2.64,.4845,pi+.05,ox,'阅览室 · 红布包',.256,.154,.389)
    bag(-4.633,-.38,.4845,.13,green,'阅览室 · 书袋',.28,.167,.425)
def build():
    if any(o.name.startswith(prefix)for o in bpy.context.scene.objects):return
    palette()
    library()
    lecture()

def pendule(x,z,r,wall_y,tag):
    p=Parts();k=V((0,0,1));u=V((1,0,0));axis=V((0,-1,0))
    loc=V((x,wall_y,z))
    for a,b,c,ma in [(0,.07,1.,rubber),(.067,.118,.972,silver),(.118,.129,.914,rubber),(.117,.136,.895,white)]:
        p.r(loc+axis*a*r,loc+axis*b*r,c*r,ma,80)
    for i in range(60):
        t=i*tau/60
        v=u*sin(t)+k*cos(t)
        p.r(loc+axis*.141*r+v*r*.813,loc+axis*.141*r+v*r*(.686 if i%5==0 else .774),r*(.0165 if i%5==0 else .007),rubber,8)
    p.r(loc+axis*.147*r,loc+axis*.26*r,r*.076,copper,32)
    end(p,tag+' · 时标',.0005)
    for i,(name,L,width,ma,period,phase)in enumerate([('时针',.496,.044,navy,43200,2*pi/3),('分针',.756,.028,navy,3600,0),('秒针',.802,.011,red,60,0)]):
        p.r((0,0,-.15*r),(0,0,L*r),width*r,ma,10,.66*r*width)
        o=end(p,tag+' · '+name)
        o.location+=loc+axis*(.175+.028*i)*r
        for f in [1,1636,3576]:
            o.rotation_euler.y=phase+tau*((f-1)/24.-68.103)/period
            o.keyframe_insert('rotation_euler',index=1,frame=f)
        data=o.animation_data
        for fcurve in data.action.layers[0].strips[0].channelbag(data.action_slot).fcurves:
            for point in fcurve.keyframe_points:point.interpolation='LINEAR'
        o['与世纪钟同步']=True
def chalk():
    ma=M['内景 | 黑板']
    if ma.get('粉痕'):return
    ma['粉痕']='横向擦痕和海绵清理后的粉末'
    B=A.bsdf(ma);T=ma.node_tree;L=T.links.new
    def n(t,x,y):
        q=T.nodes.new('ShaderNode'+t);q.location=(x,y);return q
    base=B.inputs['Base Color'].links[0].from_socket
    xyz=n('TexCoord',-1350,683);mix=n('MixRGB',-238,650);mix.blend_type='MIX'
    L(base,mix.inputs[1]);mix.inputs[2].default_value=linear('#b6bfaa')
    space=n('VectorMath',-1120,683);space.operation='MULTIPLY'
    L(xyz.outputs['Object'],space.inputs[0]);space.inputs[1].default_value=(1.43,1.,10.6)
    fac=n('TexNoise',-844,714);fac.inputs['Scale'].default_value=1.32
    fac.inputs['Detail'].default_value=3.8;fac.inputs['Roughness'].default_value=.554
    L(space.outputs[0],fac.inputs[0])
    streak=n('MapRange',-556,714)
    for i,v in enumerate((.422,.736,.0004,.051),1):streak.inputs[i].default_value=v
    L(fac.outputs[0],streak.inputs[0]);L(streak.outputs[0],mix.inputs[0])
    L(mix.outputs[0],B.inputs['Base Color'])
    rough=n('MapRange',-552,1001)
    for i,v in enumerate((.219,.751,.48,.836),1):rough.inputs[i].default_value=v
    L(fac.outputs[0],rough.inputs[0]);L(rough.outputs[0],B.inputs['Roughness'])
    spec=B.inputs.get('Specular IOR Level');spec.default_value=.317
def lecture():
    A.use(2);chalk()
    pendule(-3.933,4.415,.278,8.5,'逸夫楼 · 石英钟')
    p=Parts()
    for side in (-1,1):
        u=side*5.789
        # Rounded PA cabinets, suspension bracket, louvered grilles and screw heads.
        p.b(u,8.422,3.488,.19,.158,.296,lead)
        p.b(u,8.188,3.434,.329,.337,.56,rubber)
        p.b(u,8.02,3.434,.317,.03,.536,navy)
        for j in range(36):p.b(u,8.0,3.189+.014*j,.281,.011,.0046,lead)
        p.b(u,7.989,3.212,.045,.007,.019,cream)
        for j in (-1,1):
            for k in (-1,1):
                p.r((u+j*.148,7.996,3.433+k*.249),(u+j*.148,8.012,3.433+k*.249),.0051,silver,12)
        # Air grilles and switch plates below wall speakers.
        p.b(u,8.466,.914,.75,.067,.354,silver)
        p.b(u,8.426,.914,.72,.014,.322,rubber)
        for k in range(12):p.b(u,8.409,.764+.027*k,.713,.023,.015,silver)
        for k in range(4):
            p.b(u+(k-1.5)*.093,8.484,1.486,.092,.037,.09,paper)
            for x in (-.017,.017):p.b(u+(k-1.5)*.093+x,8.456,1.486,.031,.021,.048,white)
    for i in range(5):
        x=-4.883+i*2.431
        p.b(x,8.471,3.568,.114,.059,.169,silver)
        p.b(x,8.334,3.586,.043,.25,.054,silver)
    p.b(0,8.219,3.572,9.833,.151,.089,silver)
    p.b(0,8.206,3.532,9.75,.084,.019,white)
    end(p,'逸夫楼 · 壁挂音箱、通风百叶与板灯',.0018)
    p=Parts()
    exercise(p,.085,-4.32,1.88968,-.099,1.12,6001)
    pencil(p,-.111,(.334,-4.329,1.8897),yellow)
    exercise(p,3.862,-3.26,1.73369,-.067,.93,7026)
    pencil(p,-.348,(4.079,-3.312,1.7337),teal)
    exercise(p,-.482,-2.2,1.57765,.143,.975,721)
    exercise(p,-2.013,5.89,1.5153,-.159,1.047,512)
    pencil(p,1.763,(-2.251,5.836,1.5152),blue)
    pencil(p,.227,(-.192,-4.292,1.8896),red)
    # A few chalk fragments left on the ledge, fine powder concentrated near the eraser.
    rng=random.Random(301)
    for i in range(68):
        x=rng.gauss(-2.98,.331);y=rng.uniform(8.167,8.27);r=rng.uniform(.00078,.0024)
        p.b(x,y,.8385+r,r*4.6,r*2,r*2,paper,rng.uniform(-2,2))
    end(p,'逸夫楼 · 听课笔记与粉笔末')
    machine(-1.427,5.901,1.5152,pi-.047,'逸夫楼 · 讲义终端',1.24)
    bag(1.29,-3.685,1.4205,.038,ox,'逸夫楼 · 电脑包',.327,.157,.425)
    bag(3.901,-1.562,1.1085,-.064,green,'逸夫楼 · 深绿书包',.319,.174,.372)
