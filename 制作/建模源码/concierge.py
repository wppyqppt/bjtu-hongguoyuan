"""Street furniture and reflected surroundings for the west side of the Hongguoyuan hotel.
The external kerb, the old roof sign and all existing steps stay fixed. Metres local to the hotel.
"""
import math,random,bpy
from math import sin,cos,pi,tau
from mathutils import Vector
from core import mat,linear,group
from surface import Parts
from assets import Batch,age
from remembrance import lens
from civic import at
O=bpy.data.objects
M=bpy.data.materials
def apron(b):
    # Match the height of the parked car apron to the existing artificial limestone ground.
    jnt=mat('西苑 · 分缝','#75675b',.776,.023,.146,38,.016)
    stone=M['宾馆 · 铺砖前院']
    patina=age('车止 · 黑褐铸铁',['#61594b','#524940','#45392d','#352d26'],.636,.528,26.2,.0019,143)
    recess=mat('西苑 · 箅缝','#302824',.684,.214,.15,24,.032)
    alloy=mat('西苑 · 磨亮铁面','#8b8279',.471,.634,.147,43,.039)
    white=age('西苑 · 路面旧漆',['#e9e4ce','#e0e0d0','#dcd9c6','#9e8e7e'],.675,.036,17.3,.0021,187)
    yellow=mat('西苑 · 橙黄漆','#d89435',.58,.068,.272,23,.017)
    black=mat('西苑 · 黑橡胶','#181917',.658,.049,.211,31,.021)
    orange=age('西苑 · 警示橙',['#8c260b','#c83b1c','#e35224','#c3451e'],.483,.037,18.3,.00097,123)
    # Parking bay and its continuous hatch. The drive goes behind the planter.
    z=-.02985;p=Batch()
    p.b(-31.302,-11.846,z-.047,10.91,8.603,.094,stone)
    p.b(-32.878,10.292,z-.047,7.91,10.618,.094,stone)
    def line(a,c,width=.081,m=white,height=z+.00161):
        dx=c[0]-a[0];dy=c[1]-a[1]
        p.b((a[0]+c[0])*.5,(a[1]+c[1])*.5,height,math.hypot(dx,dy),width,.003,m,math.atan2(dy,dx))
    for y in [-10.38,-12.948,-14.21]:
        line((-32.92,y),(-26.264,y))
    line((-32.92,-10.35),(-32.92,-14.239))
    line((-26.264,-10.35),(-26.264,-14.239))
    for j in range(9):
        x=-32.897+.688*j
        line((x,-12.95),(x+.95,-14.21),.072)
    # Cast parking stop and high-contrast accessible parking stencil.
    for y in (-12.312,-11.04):
        p.b(-27.238,y,z+.058,.164,.759,.116,black)
        for k in (-1,1):p.b(-27.25,y+.16*k,z+.111,.151,.117,.016,yellow)
    x=-31.961;y=-11.655
    for i in range(18):
        a=(i/18*1.576+.193)*pi;c=a+1.576*pi/18
        line((x+.29*cos(a),y+.29*sin(a)),(x+.29*cos(c),y+.29*sin(c)),.048)
    def symbol(u,v):return x-u,y-v
    for a,c in [((-.431,-.088),(.071,-.03)),((-.157,-.064),(-.157,.219)),((.064,-.033),(.06,.326)),((.06,.309),(.287,.392)),((.287,.392),(.26,.462))]:
        line(symbol(*a),symbol(*c),.056,height=z+.002)
    p.cylinder((*symbol(-.41,-.088),z+.0029),.084,.004,white,22,'Z')
    # Inspection covers sit flush in the paving. Aim the support posts into the pavement.
    for x,y,r in [(-32.85,-8.743,.297),(-33.65,-9.293,.241),(-34.031,9.465,.261)]:
        p.cylinder((x,y,z-.004),r+.022,.018,patina,48,'Z')
        p.cylinder((x,y,z+.0041),r,.006,recess,48,'Z')
        p.cylinder((x,y,z+.006),r-.013,.005,patina,48,'Z')
        for j in (-1,1):
            p.b(x,y+.667*r*j,z+.01,.062,.023,.005,recess)
        for j in range(1,5):
            p.ring((x,y,z+.008),r*.163*j,.0027,alloy,40,4)
    for x,y in [(-34.802,-7.851),(-29.649,-9.911),(-30.93,8.922)]:
        h=z+.027
        if y>0:continue
        p.b(x,y,h-.004,.352,.352,.048,black,.187)
        p.turn((x,y,h),[(0,.139),(.063,.141),(.54,.036),(.553,.031),(.555,.024),(.521,.015)],orange,22)
        for a,d in [(.179,.063),(.32,.086)]:
            p.r((x,y,h+a),(x,y,h+a+d),.156-.22*a,white,24,.156-.22*(a+d))
    for yy in [-7.532,-16.109,5.029,15.53]:
        x0=-36.698;x1=-25.992 if yy<0 else -32.83
        line((x0,yy),(x1,yy),.067,jnt)
    at(b,p,'红果园宾馆 · 砖地、车位和铸铁井盖')
def frontage(b):
    # The original shell carries two untextured tan blocks. Reface them in the
    # same pale stone as the parapet, broken into individual dry-hung panels.
    m=b.data.materials[7].copy()
    m.name='西苑 · 石灰石高台'
    s=age('西苑 · 檐边白麻石',['#96938b','#c5c3bc','#d2cec7','#c2bdb4'],.631,.027,17,.0017,126,1.79)
    b.data.materials[7]=s
    seam=mat('西苑 · 窗间缝','#7e7a71',.64,.056,.216,54,.031)
    window=mat('西苑 · 银灰压边','#aba99d',.315,.556,.092,24,.016)
    stone=mat('西苑 · 烧面灰石','#6e665f',.558,.08,.193,34,.03)
    towel=mat('西苑 · 窗帘亚麻','#928368',.782,0,.231,48,.064)
    black=mat('西苑 · 窗缝','#201f1e',.627,.196,.143,20,.013)
    blue=mat('西苑 · 侧窗贴膜','#283e43',.129,.573,.179,16,.032)
    p=Batch()
    for side in (-1,1):
        for z in (3.908,4.67,5.431,6.193,6.991,7.795,8.573):
            p.b(-25.759,side*12.808,z,.026,5.771,.014,seam)
        for z in (6.66,7.201,7.736,8.171):
            p.b(-25.906,side*12.592,z,.012,4.171,.013,seam)
        for j in range(4):
            p.b(-25.908,side*(10.954+1.141*j),7.387,.014,.011,1.55,seam)
        p.b(-25.853,side*12.604,6.566,.231,4.274,.066,stone)
        p.b(-25.812,side*12.778,8.798,.225,5.984,.094,window)
        p.b(-25.765,side*12.768,.356,.092,5.771,.703,stone)
        for z in (1.023,3.399):
            p.b(-25.952,side*11.717,z,.163,4.988,.068,window)
        for y in [9.33,10.553,11.784,13.017,14.19]:
            p.b(-25.978,y*side,2.212,.094,.063,2.357,window)
        for y in (9.944,11.174,12.405,13.604):
            p.b(-25.967,y*side,2.76,.064,1.203,.04,window)
    # A small condenser in the side bay, its brackets fixed to the low plinth.
    pale=mat('西苑 · 烤漆白钢','#c7c9c0',.553,.235,.143,13,.024)
    dull=mat('西苑 · 栅网','#686d68',.518,.248,.136,36,.039)
    for side in (-1,1):
        y=11.87*side;x=-26.262
        p.b(x,y,.347,.438,.886,.649,pale)
        for d in [-.283,.283]:p.b(x,y+d,-.010,.481,.102,.078,black)
        p.cylinder((x-.22,y,.371),.251,.031,dull,36,'X')
        for j in range(1,10):p.ring((x-.241,y,.371),j*.026,.005,pale,36,5,'X')
        for j in range(6):
            a=j*pi/6;v=Vector((0,cos(a),sin(a)))*.242;c=Vector((x-.245,y,.371))
            p.r(c-v,c+v,.0053,pale,5)
        p.cylinder((x-.251,y,.371),.047,.03,pale,18,'X')
        p.r((x,y+.422,.426),(-25.764,y+.522,.272),.025,dull,8)
    at(b,p,'红果园宾馆 · 东西配楼挂板分格与空调')
    # The existing baffles are in shadow. Add a narrow lobby reflection,
    # squaring off the formerly unbroken black area inside the steel columns.
    porch=O['红果园宾馆 · 玻璃门斗、花岗石柱与挑檐']
    for ob,idx in [(b,[8]),(porch,[j for j,k in enumerate(porch.data.materials)if '低铁反光' in k.name])]:
        for j in idx:
            current=ob.data.materials[j];m=current.copy();ob.data.materials[j]=m
            m.name='西苑 · 门厅反射 '+str(j)+('侧' if ob==b else '正')
            bs=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
            a=bs.inputs['Base Color']
            if a.is_linked:m.node_tree.links.remove(a.links[0])
            a.default_value=linear(['#486067','#464b49','#354c54','#434a4f','#444f53'][j%5])
            bs.inputs['Metallic'].default_value=.514
            bs.inputs['Coat Weight'].default_value=.768
            bs.inputs['Coat Roughness'].default_value=.026
            bs.inputs['Specular IOR Level'].default_value=.763
            b0=bs.inputs['Roughness']
            if b0.is_linked:m.node_tree.links.remove(b0.links[0])
            b0.default_value=.079
def shade(b,g):
    # Actual nearby trees reflect into the fanlight. Trunks root in the existing
    # turf. Local plane is -0.03884 below the shell datum.
    R=random.Random(742)
    t=Batch()
    fescue=[mat(f'西苑 · 秋草 {i}',k,.686,.02,.22,34,.041,.035)for i,k in enumerate(['#6d762d','#81853f','#57592b','#958442'])]
    for i,(source,x,y,h,w,r) in enumerate([('槐.176',-38.369,-11.528,10.405,.97,.895),('槭.061',-38.04,10.159,9.874,1.06,-.069),('榆.082',-39.808,-17.241,9.732,1.03,1.163)]):
        original=O[source];k=original.copy();k.animation_data_clear()
        k.name='红果园宾馆 · ' + ['庭槐','秋枫','近榆'][i]
        g.objects.link(k);k.parent=None
        k.location=b.matrix_world@Vector((x,y,-.03884))
        k.rotation_euler.z+=r
        size=h/max(.001,original.dimensions.z)
        k.scale=tuple(v*size*(w if j<2 else 1.) for j,v in enumerate(original.scale))
        k['种植']='草地 · 西苑'
        for n in range(177):
            a=n*2.3999
            u=Vector((x+cos(a)*R.uniform(.36,1.04),y+sin(a)*R.uniform(.32,.965),-.045))
            for j in range(6):
                v=Vector((sin(j*a),cos(j*a),0));w=Vector((v.y,-v.x,0))*R.uniform(.002,.0046)
                z=Vector((0,0,R.uniform(.063,.162)))
                m=u+z*.704+v*.029
                t.add([u-w,u+w,m+w*.58,m-w*.58,u+z+v*.066],[(0,1,2,3),(3,2,4)],R.choice(fescue))
    at(b,t,'红果园宾馆 · 庭树下草叶')
def build():
    b=O['外壳 · 红果园宾馆']
    if b.get('宾馆回廊'):return
    g=group('A3 | 红果园宾馆 · 前庭')
    apron(b);frontage(b);shade(b,g)
    # Remove the legacy isolated turf patches from the surfaced forecourt.
    T=b.matrix_world.inverted()
    planted=0
    for o in list(bpy.context.scene.objects):
        if not o.name.startswith('turf'):continue
        x,y,z=T@o.matrix_world.translation
        if (-41.53<x<-32.35 and abs(y)<5.6) or (-37.16<x<-25.4 and abs(y)<16.77):
            gx=-38.5-.72*(planted%3)
            gy=(-1 if planted%2 else 1)*(8.84+1.91*(planted//2))
            o.location=b.matrix_world@Vector((gx,gy,-.03884))
            o.scale*=.595
            planted+=1
    print('Resited',planted,'patches on the hotel verge',flush=True)
    W=lambda *x:b.matrix_world@Vector(x)
    lens(33,'西门 · 弧檐、归人与秋荫',W(-53.395,-5.61,2.195),W(-54.82,.24,3.16),W(-28.7,-.43,5.349),W(-28.5,.063,5.823),25.62,6.,0.,.089)
    b['宾馆回廊']='迎宾西立面原全景与秋日艺术推演'
