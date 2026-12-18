"""Street-facing entrance studies. References in _archive/arch/pano_* and sources/references.
All shell edits work on local, metre-based meshes of this production, never on source GLBs.
"""
import bpy,bmesh,os,sys,random
from math import pi, sin, cos, hypot,atan2,tau,sqrt
from mathutils import Vector, Euler, Matrix
import numpy as np
from surface import *
from assets import Batch,age
from arch import cleanup
from arch_data import Asset
from remembrance import lens
from edit import shots
M=bpy.data.materials
O=bpy.data.objects
R=random.Random(3341)
def palette():
    global white,skin,plinth,ashlar,maroon,dark,glass,silver,gold,bronze,border,light,enamel,red,rail,petals,leaf,terracotta
    white=age('公建 · 浅米白麻',['#b2b6af','#cfcdc5','#d9d4cd','#c1c0bf'],.58,.032,13,.00165,284,1.94)
    skin=[age('宾馆 · 锯面浅米花岗岩 '+str(i),['#9d998e',c,'#cacac8','#b4b4b3'],.585,.024,12,.00172,223,2.3)for i,c in enumerate(['#b7b8b2','#b0ada4','#bcb9af'])]
    plinth=age('宾馆 · 黑金沙抛光石',['#171b1f','#26292a','#383836','#292b2c'],.173,.21,16,.00074,229,1.1)
    ashlar=age('公建 · 火烧灰麻',['#828180','#9d9991','#a9a9a4','#8e8b83'],.673,.018,9,.0021,158,1.66)
    maroon=age('宾馆 · 红地毯',['#731817','#9f1e1c','#b02821','#8d100e'],.848,.007,44,.00213,344,1.36)
    dark=mat('公建 · 萨克森灰铝框','#222526',.347,.689,.143,25,.011)
    silver=mat('公建 · 亚光不锈钢','#b3b3ad',.256,.883,.109,43,.025)
    rail=mat('公建 · 抛光钢管','#dbd7d3',.122,.876,.092,17,.022)
    border=mat('公建 · 企口填缝','#6a6661',.791,.04,.244,26,.069)
    gold=age('公建 · 钛金字正面',['#ac7133','#ce9346','#f1c173','#ffd790'],.256,.719,12,.00085,206,1.1)
    bronze=mat('公建 · 阳极氧化古铜','#937047',.348,.829,.209,31,.03)
    light=mat('公建 · 乳白色磨砂灯罩','#ffe0a2',.217,.13,.046,19,.003,3.56)
    enamel=mat('科学会堂 · 琥珀黄安全贴','#efb332',.403,.115,.081,19,.016,.093)
    red=mat('科学会堂 · 朱砂安全贴','#c7492c',.40,.095,.081,19,.016,.091)
    glass=[]
    for j,c in enumerate(['#213336','#293a3c','#1e292d','#203338','#253b40']):
        ma=mat('公建 · 低铁反光玻璃 '+str(j),c,.095,.593,.128,4,.004)
        p=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['IOR'].default_value=1.55;p.inputs['Specular IOR Level'].default_value=.822
        p.inputs['Coat Weight'].default_value=.682;p.inputs['Coat Roughness'].default_value=.065
        glass.append(ma)
    leaf=[mat('公建 · 海芋 '+str(j),c,.48,.018,.28,12,.042,.033) for j,c in enumerate(['#6e8c33','#47662b','#798f38','#253f1e','#697e2d'])]
    petals=[mat('公建 · 比利时杜鹃 '+str(j),c,.576,.006,.219,35,.079,.072)for j,c in enumerate(['#b21e1e','#cf3732','#df211a','#871b19','#eb6538','#c24825'])]
    terracotta=age('宾馆 · 釉陶花器',['#7b3822','#914024','#b55533','#c9794e'],.37,.058,8,.00139,123,1.7)
def at(o,p,name,bev=0):
    q=p.p(name,bevel=bev);q.matrix_world=o.matrix_world
    q['arch_id']=o['arch_id']
    return q
def cut_portico(o):
    a=Asset('hongguoyuan_hotel')
    co=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    mask=np.zeros(len(co),bool);pos=0
    for name,v,f,uv,m in a.parts:
        if cleanup(a,name,v,f) is None:continue
        n=len(v)
        assert np.max(np.abs(v-co[pos:pos+n]))<.001,(name,pos)
        i={'silver_metal':10,'hgy_drum':1,'black_granite':0,'granite_grey':2,'glass_dark':2,'sign_hgy_fascia':0,'red_carpet':0}.get(name)
        if i is not None:mask[pos+24*i:pos+n]=True
        pos+=n
    assert pos==len(co)
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if mask[v.index]],context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
    back=O.get('红果园宾馆 · 背衬格栅与青铜线脚')
    if back:bpy.data.objects.remove(back,do_unlink=True)
    print('HOTEL RETRACT',int(mask.sum()))
def settext(o,name,body,c,sz,ma,rot,extr=.013):
    t=bpy.data.curves.new(name,'FONT');t.body=body;t.size=sz;t.align_x='CENTER';t.align_y='CENTER'
    t.extrude=extr;t.bevel_depth=.0025;t.bevel_resolution=2;t.resolution_u=7
    t.materials.append(ma)
    z=obj(name,t);z.matrix_world=o.matrix_world@Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4()
    z['arch_id']=o['arch_id']
    return z
def chevron(p,pt,xx,zz,t,ma):
    x,y,z=pt;dh=t*sqrt(1+(zz/xx)**2)*.5
    p.add([(x,y,z-dh),(x,y+xx,z+zz-dh),(x,y+xx,z+zz+dh),(x,y,z+dh)],[(0,1,2,3)],ma)
def sector(p,forward,a,b,zA,zB,hiA,hiB,depth,ma,over=0):
    f0=forward(a)-over;f1=forward(b)-over
    # Box with the outward normal of the front passing through -X.
    p.add([(x+dx,y,z) for x,y,l,h in ((f0,a,zA,hiA),(f1,b,zB,hiB))for dx in (0,depth)for z in (l,h)],
        [(0,1,5,4),(1,3,7,5),(3,2,6,7),(0,4,6,2),(0,2,3,1),(4,5,7,6)],ma)
def hotel_arc(o):
    p=Batch()
    front=lambda y:-30.637+.04015*y*y+.000023*y**4
    r=2.535;spring=6.59
    # Cut the lower edge on an exact semicircle, then wrap the reveal back to the arch.
    arch=lambda y:spring+sqrt(max(0,r*r-y*y))
    back=lambda y:front(y)+.94
    grid=[r*sin(j*pi/72.) for j in range(-36,37)]
    line=[-10.18+i*(10.18-r)/39 for i in range(40)]
    for g in [line,grid,[-x for x in reversed(line)]]:
        central=g is grid
        for j,(a,b)in enumerate(zip(g,g[1:])):
            zA,zB=(arch(a),arch(b))if central else (4.84,4.84)
            sector(p,front,a,b,zA,zB,10.403,10.403,1.11,skin[0])
            if central:
                sector(p,front,a,b,zA,zB,zA+.079,zB+.079,.092,border,.021)
                sector(p,back,a,b,zA-.119,zB-.119,zA+.17,zB+.17,.327,white,.015)
                sector(p,back,a,b,zA-.116,zB-.116,zA+.291,zB+.291,.053,ashlar,.037)
            for z,h,mat0,d in [(10.375,.114,dark,.052),(10.057,.051,ashlar,.026),(9.466,.019,border,.013),(8.648,.019,border,.013),(7.83,.019,border,.013),(7.012,.019,border,.013),(6.194,.019,border,.013),(5.53,.242,ashlar,.021),(5.224,.061,border,.015),(4.83,.149,white,.025)]:
                if z>=max(zA,zB)-.011:sector(p,front,a,b,z,z,z+h,z+h,d+.018,mat0,d)
            if j and j%(12 if central else 7)==0:
                p.b(front(a)-.001,a,(zA+10.37)*.5,.019,.012,10.37-zA,border)
    for side in (-1,1):
        # Matching crown and vertical jambs.
        p.b(front(r)+.552,r*side,5.718,1.119,.051,1.763,ashlar)
        p.b(front(r)+1.131,(r-.117)*side,5.441,.28,.293,2.481,white)
        p.b(front(r)+1.061,(r-.082)*side,5.397,.257,.073,2.508,bronze)
        for n in range(10):
            h=4.21+.20*n
            p.b(front(r)+1.0,(r-.107)*side,h,.129,.142,.019,border)
        p.b(-26.482,side*9.997,7.618,1.89,.354,5.604,skin[0])
        # Shadow gap and end return of the inclined side skylights.
        top=lambda y:8.764+.32482*(abs(y)-8.532)
        for k in range(7):
            a,b=sorted(((8.718+.898*k)*side,(8.718+.898*(k+1))*side))
            sector(p,lambda y:-25.452,a,b,8.762,8.762,top(a),top(b),.128,glass[1])
            y=(8.718+.898*(k+1))*side
            p.b(-25.467,y,(8.769+top(y))*.5,.148,.053,top(y)-8.72,dark)
        p.r((-25.478,8.537*side,8.749),(-25.478,15.081*side,10.884),.051,silver,8)
    for k in range(7):
        w=1.13+.058*k
        for j in range(6):
            a=w*(j/6-.5);b=a+w/6;z=9.313+.123*k
            sector(p,front,a,b,z,z,z+.067,z+.067,.053,dark,.045)
    at(o,p,'红果园宾馆 · 石材弧檐与拱券',.0021)
    q=Batch()
    # The open framework sits just behind the gilded letters. Lateral feet meet the cornice.
    for i in range(-6,7):
        x=-30.47+.046*i*i
        q.b(x,i,10.485,.221,.212,.092,bronze)
        q.r((x,i,12.11),(x+.89,i,10.39),.024,dark,6)
    for j,ch in enumerate('红果园宾馆'):
        t=O['题字 · 红果园宾馆 · '+ch]
        t.data.materials[0]=gold
        y=(2-j)*2.38;x=-30.48+y*y*.046
        t.rotation_euler=(Matrix.Rotation(o.rotation_euler.z-pi/2-math.atan(.092*y),3,'Z')@Matrix.Rotation(pi/2,3,'X')).to_euler()
        for u in(-.337,.337):q.r((x+u*.09*y-.084,y+u,11.78),(x+u*.09*y+.158,y+u,11.483),.029,bronze,7)
    at(o,q,'红果园宾馆 · 钛金字背撑与锚脚',.003)
    words='HONG GUO YUAN HOTEL'
    for j,ch in enumerate(words):
        y=-3.73-.273*j
        if ch==' ':continue
        rz=-pi/2-math.atan(.0803*y+.000092*y**3)
        settext(o,'宾馆 · 檐下铭牌',ch,(front(y)-.044,y,6.626),.419,dark,(pi/2,0,rz),.021)
def bulb(p,x,y,z,r=.111,style=0):
    p.cylinder((x,y,z-.074),r,.151,dark,12,'Z',.013)
    p.cylinder((x,y,z-.154),r*.755,.018,light,12,'Z',.006)
    if style:p.ring((x,y,z-.155),r*.889,.013,silver,12,4)
def palm(p,x,y,z,size=1):
    p.turn((x,y,z),[(0,.291*size),(.071*size,.302*size),(.558*size,.395*size),(.62*size,.429*size),(.694*size,.425*size),(.7*size,.39*size),(.643*size,.387*size)],terracotta,22)
    p.cylinder((x,y,z+.651*size),.38*size,.028,border)
    for h in (.083,.594,.655):p.ring((x,y,z+h*size),(.302 if h<.1 else .424)*size,.013*size,bronze)
    for j in range(29):
        t=j/29;a=j*2.399963;v=Vector((cos(a),sin(a),0));u=Vector((-v.y,v.x,0));zz=Vector((0,0,1))
        reach=R.uniform(.748,.911)*size*(1.28-t)
        high=R.uniform(.9,1.083)*size*(.42+1.013*t)
        nodes=[Vector((x,y,z+.634*size))+v*(.07+reach*f)+zz*(high*(.91*f+.302*sin(pi*f))) for f in np.linspace(0,1,7)]
        for k,(a1,b)in enumerate(zip(nodes,nodes[1:])):
            ma=R.choice(leaf);p.r(a1,b,.012*size,ma,5)
            if not k:continue
            for n in range(3):
                for s in (-1,1):
                    r=a1.lerp(b,(n+.192)/3)
                    d=r+(s*u*.127+v*.189+zz*.038)*size*(1.38-k*.105)
                    p.add([r-.017*v,d,r+.013*v,r.lerp(d,.68)+zz*.015],[(0,1,3),(3,1,2),(2,0,3)],ma)
def podium(o):
    p=Batch()
    p.b(-28.035,0,.207,5.745,19.89,.53,ashlar)
    p.b(-27.612,0,.437,3.397,19.97,.065,plinth)
    for j in range(5):
        x=-32.644+.431*j;top=.058+j*.104
        p.b(x,0,(top-.054)*.5,.448,10.30,top+.054,plinth)
        p.b(x-.189,0,top,.039,10.22,.012,silver)
        p.b(x,0,top+.01,.438,3.363,.022,maroon)
        p.b(x-.219,0,top-.042,.024,3.363,.117,maroon)
        for sg in(-1,1):p.b(x,sg*1.627,top+.021,.423,.016,.003,bronze)
    p.b(-28.92,0,.481,3.541,3.363,.018,maroon)
    p.b(-31.804,7.564,.208,1.84,4.836,.516,ashlar)
    # Continuous ramp at the right of the stair flight. Top and bottom meet the slab and paving.
    x0=-36.927;x1=-30.902
    h0=-.038;h1=.473
    p.add([(x,y,h) for x,y0,z in ((x0,-7.47,h0),(x1,-7.47,h1)) for y in (y0,-5.26) for h in (-.097,z)],
      [(0,1,3,2),(4,6,7,5),(0,4,5,1),(1,5,7,3),(0,2,6,4),(2,3,7,6)],ashlar)
    for y in(-7.331,-5.4):
        for h in (.1,.45,.71,.929):
            p.r((x0,y,h+h0),(x1,y,h+h1),.027 if h<.8 else .038,rail,9)
        for j in range(6):
            x=x0+(x1-x0)*j/5;z=h0+(h1-h0)*j/5
            p.r((x,y,z-.115),(x,y,z+.93),.028,silver,9)
            p.cylinder((x,y,z+.021),.084,.07,silver)
    for y in (-9.313,9.313):
        for z in (.618,.943,1.34):p.r((-30.896,y,z),(-26.31,y,z),.032,rail)
        for x in(-30.82,-29.32,-27.82,-26.47):
            p.r((x,y,.421),(x,y,1.34),.029,silver)
    at(o,p,'红果园宾馆 · 迎宾地毯、花岗石踏步与坡道栏杆',.003)
def hotel_glass(o):
    p=Batch()
    # Limestone core is retained behind an articulated, reflective glass vestibule.
    p.b(-26.144,0,5.231,1.317,16.382,9.521,plinth)
    for sg in (-1,1):
        for j in range(4):
            y=sg*(3.451+j*1.348)
            for k in range(3):
                z=1.255+k*1.482
                p.b(-26.883,y,z,.093,1.341,1.473,R.choice(glass))
                p.b(-26.969,y,z+.737,.097,1.35,.048,dark)
            p.b(-26.963,y+sg*.667,2.704,.151,.067,4.52,dark)
        for x,y,w in [(-27.618,8.259,.738),(-28.644,5.871,.933),(-29.097,3.268,.914)]:
            p.b(x,sg*y,2.684,1.124,w,4.456,plinth)
            for k in range(5):p.b(x-.557,sg*y,.56+k*.913,.017,w+.007,.015,dark)
            p.b(x-.543,sg*y,4.777,.043,w+.016,.042,bronze)
            for k in (-1,1):p.b(x-.56,sg*y+k*w*.476,2.681,.033,.021,4.457,dark)
    # Six glass leaves and a recessed fanlight behind the arch.
    p.b(-27.86,0,4.165,2.16,5.568,7.36,dark)
    for j in range(6):
        y=(j-2.5)*.904
        p.b(-29.037,y,1.865,.119,.923,2.732,glass[j%4])
        p.b(-29.048,y,3.573,.132,.913,.649,glass[(j+3)%5])
        p.b(-29.048,y,5.933,.127,.913,3.953,glass[j%5])
        p.b(-29.134,y-.447,4.341,.066,.054,7.96,bronze)
        p.b(-29.148,y,1.457,.052,.884,.053,gold)
        p.b(-29.145,y,.593,.088,.883,.221,bronze)
        v=y+.332*(-1)**j
        p.r(( -29.229,v,1.21),(-29.229,v,2.297),.025,rail,12)
        for z in(1.303,2.247):p.r((-29.229,v,z),(-29.063,v,z),.022,rail,10)
    for h in(3.209,3.927,5.097,6.616,7.236):p.b(-29.14,0,h,.103,5.515,.062,bronze)
    # A genuine arched reveal, the transom above the former square hole.
    for j in range(33):
        t=j*pi/33;t1=(j+1)*pi/33
        for r in(2.014,2.202,2.378):
            p.r((-29.213,r*cos(t),6.58+r*sin(t)),(-29.213,r*cos(t1),6.58+r*sin(t1)),.045,white,7)
        if j%3==2:p.r((-29.207,0,6.58),(-29.207,2.38*cos(t),6.58+2.38*sin(t)),.021,bronze,6)
    for sg in (-1,1):
        for w in (2.014,2.202,2.378):
            p.b(-29.207,sg*w,5.308,.129,.089,2.59,white)
    # Segmented canopy and underside downlights.
    p.b(-30.829,0,4.011,4.571,8.267,.282,ashlar)
    p.b(-30.829,0,4.167,4.71,8.398,.072,silver)
    p.b(-33.145,0,4.006,.097,8.312,.244,bronze)
    p.b(-33.159,0,3.967,.108,8.337,.021,light)
    for j in range(8):
        p.b(-30.822,(j-3.5)*1.019,3.862,4.48,1.009,.036,white)
        for x in(-32.515,-30.546):bulb(p,x,(j-3.5)*1.019,3.845,.081)
    for y in (-3.271,3.271):
        for x in(-32.741,-31.263):p.r((-29.17,y,5.74),(x,y,4.196),.024,rail,10)
    at(o,p,'红果园宾馆 · 玻璃门斗、花岗石柱与挑檐',.0037)
    q=Batch()
    for sg in (-1,1):palm(q,-30.302,sg*3.964,.47,.837)
    palm(q,-33.36,4.948,-.042,1.321)
    at(o,q,'红果园宾馆 · 釉陶盆与棕竹')
def hotel(o):
    cut_portico(o);hotel_arc(o);podium(o);hotel_glass(o)
    w=lambda *v:o.matrix_world@Vector(v)
    lens(33,'西门侧移上升 · 弧檐与门廊',w(-53.395,-5.61,2.292),w(-55.12,1.2,3.691),w(-28.7,-.43,6.718),w(-28.5,.063,7.172),29.5,6.,.0,.162)
    o['前庭复核']='弧面、开敞拱券、栏杆与门廊按红果园宾馆公开街景近似拟合。'
def science_bloom(p,pt):
    x,y,z=pt
    p.cylinder((x,y,z-.017),1.246,.079,border,32)
    p.turn((x,y,z),[(-.042,1.31),(.011,1.344),(.046,1.336),(.041,1.238)],white,36)
    for i in range(284):
        a=2.39996*i;r=sqrt((i+.32)/284)*1.201
        u=cos(a);v=sin(a);h=z+.027+.415*(1-r*r*.563)+R.uniform(-.039,.068)
        j=x+r*u;k=y+r*v
        p.r((j,k,z-.028),(j,k,h),.0091,leaf[i%4],4)
        shade=R.choice(leaf)
        p.orb((j,k,h-.121),(.129,.11,.093),shade,6,3)
        p.orb((j+.024,k+.024,h-.063),(.143,.109,.042),R.choice(leaf),6,3,(.511*R.random(),.27,.68*i))
        pal=R.choice(petals)
        p.orb((j,k,h),(.096,.087,.059),pal,7,4,(.3*u,.5*v,.98*a))
        for t in range(3):
            a+=2.09
            p.orb((j+.053*cos(a),k+.043*sin(a),h+.021),(.044,.048,.043),pal if t!=2 else R.choice(petals),5,3)
def science(o):
    p=Batch();a=Asset('science_hall')
    paving=scan('科学会堂 · 灰红透水砖','rectangular_paving',3.5,(1.213,.669,.515),.675,grain=.317)
    p.b(26.255,0,-.005,6.615,10.511,.046,paving)
    for side in (-1,1):
        p.b(26.276,side*5.276,.011,6.562,.146,.037,ashlar)
        p.b(23.201,side*5.272,.079,.251,.195,.127,ashlar)
    p.b(23.211,0,.052,.224,10.51,.107,ashlar)
    # Existing cylindrical lamp housings are retained, with individual lenses and trims.
    for name,v,f,uv,m in a.parts:
        if name!='b1_downlight':continue
        pts=v[:1440].reshape(-1,60,3)
        for raw in pts:
            x,y,z=(raw.min(0)+raw.max(0))*.5
            p.cylinder((x,y,7.115),.107,.021,light,16)
            p.ring((x,y,7.114),.135,.018,silver,16,5)
    # Preserve the original spacing at all mullions.
    for i in range(8):
        y=-7+i*2
        for j,(z,h) in enumerate(((2.841,2.587),(4.986,1.54),(6.594,1.605))):
            p.b(12.881,y,z,.072,1.884,h,glass[(i+j*3)%5])
        p.b(12.979,y,5.807,.166,1.934,.065,silver)
        p.b(12.953,y-1.,4.464,.117,.069,5.857,bronze)
    # Keep a clearly marked pedestrian door at the centre with brushed hardware.
    for i in range(-3,4):
        y=i*1.004;p.b(12.932,y,2.847,.094,.992,2.58,glass[(i+3)%5])
        p.b(13.014,y-.512,2.84,.087,.053,2.586,dark)
        p.b(13.013,y,1.632,.085,.96,.157,dark)
        p.b(13.014,y,4.129,.099,.986,.073,dark)
        for k in (-1,1):
            chevron(p,(13.072,y-.5,2.51+k*.019),.5,.452,.056,enamel)
            chevron(p,(13.073,y,2.962+k*.019),.5,-.452,.056,enamel)
        chevron(p,(13.077,y-.5,2.667),.5,.452,.072,red)
        chevron(p,(13.077,y,3.119),.5,-.452,.072,red)
        if i:
            x=13.143;u=y+(.371 if i%2 else -.371)
            p.r((x,u,2.356),(x,u,3.199),.022,rail,9)
            for z in (2.429,3.156):p.r((13.041,u,z),(x,u,z),.021,rail,9)
    p.b(13.019,3.486,2.84,.083,.048,2.582,dark)
    # An edge drip, two stone returns, panel joints and a bracket for the foyer plaque.
    p.b(20.16,0,7.532,.108,17.27,.043,silver)
    for sign in (-1,1):
        y=8.202*sign
        p.b(14.841,y,4.377,2.996,.424,6.261,white)
        for k in range(12):p.b(14.841,y-sign*.209,1.475+k*.514,3.024,.021,.014,border)
        p.b(13.001,sign*3.911,3.049,.104,.143,3.365,bronze)
        p.b(13.062,sign*3.911,3.049,.064,.039,3.365,silver)
    for k in range(7):p.b(21.542-.514*k,0,.299+k*.16,.028,16.374,.012,border)
    p.b(13.561,0,6.7,.219,2.583,1.563,dark)
    p.b(13.68,0,6.539,.088,2.556,.672,plinth)
    for y in (-1.18,1.18):p.r((13.636,y,6.797),(13.636,y,7.461),.021,bronze,8)
    at(o,p,'科学会堂 · 门梃、折线贴、檐下灯、石阶防滑条',.0035)
    t=settext(o,'科学会堂 · 门厅小铭牌','科 学 会 堂',(13.782,0,6.55),.398,gold,(pi/2,0,pi/2))
    t.data.font=O['题字 · 科学会堂 · 科'].data.font
    p=Batch()
    for y in (-9.65,9.65):science_bloom(p,(19.44,y,2.535))
    at(o,p,'科学会堂 · 两侧花钵与当季花卉')
    w=lambda *v:o.matrix_world@Vector(v)
    lens(27,'明湖西畔 · 拾级而上',w(45.516,-6.552,2.685),w(42.965,-4.407,2.349),w(17.84,-.115,6.61),w(17.737,-.11,6.289),31.16,5.46,.019,.096)
    o['入口复核']='科学会堂正门街景与原模型叠合，花坛及门廊色彩按秋日下午推演。'
def build():
    h=O['外壳 · 红果园宾馆'];s=O['外壳 · 科学会堂']
    if h.get('前庭复核')and s.get('入口复核'):return
    palette()
    group('A3 | 红果园宾馆 · 前庭')
    if not h.get('前庭复核'):hotel(h)
    group('A3 | 科学会堂 · 入口')
    if not s.get('入口复核'):science(s)
