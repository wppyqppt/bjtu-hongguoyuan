"""银杏大道的车位。Geometric parking fit on the two 25 mm raised pavements.

Call build() once on the exterior stage. A fresh instance of each of seven
campus profiles carries a shorter side stand. A second variant of the most
common profiles keeps the lean diverse while preserving linked editing.
Fitted vehicles and their accessories stay in world space in all shots.
No keyframes, materials shared with moving subjects, handlers or output paths
are altered. Positions and personal items are art direction, not a census.
"""
from math import radians, degrees, asin, cos, sin, atan2, pi, tau
from random import Random
import bpy
from mathutils import Vector as Vec, Euler
from mathutils.bvhtree import BVHTree
from autumnfinish import U, V, Z, road, uvz
from assets import Batch, age, face

TAG='林荫车位 · 两轮和脚撑'
KIT='银杏道 · 随车小件'
SHAPE='林荫车位 · 支撑'
GROUND=('地表 · 秋色','校园道路','行人区','路缘石 · 岗岩','斑马线 · 车道漆 · 排水箅','林间径','广场')
ANGLE=atan2(U.y,U.x)

# Longitudinal position, signed setback and heading in the lane plane.
# The two pens are independent. E-bike positions are placed in wider gaps.
# Bays 8 and 12 also preserve the original falling fan and fallen leaf cluster.
LAYOUT=(
    (25.734,4.462,82.6), (26.545,4.393,90.1), (27.301,4.478,85.0),
    (28.087,4.444,78.6), (28.998,4.449,95.4), (29.927,4.488,90.4),
    (30.683,4.397,86.9), (31.386,4.499,79.6), (32.284,4.425,97.2),
    (33.027,4.491,94.1), (33.877,4.406,88.3), (34.754,4.499,91.6),
    (35.465,4.401,86.0), (36.252,4.494,82.7),
    (34.905,-4.951,96.3), (35.697,-4.862,91.2), (36.460,-4.934,81.5),
    (37.382,-4.875,99.8), (38.301,-4.988,91.6), (39.022,-4.852,85.1),
    (39.742,-4.929,82.6), (40.572,-4.889,91.9), (41.342,-5.008,90.3),
    (42.191,-4.941,101.4), (42.932,-4.868,92.0), (43.768,-4.944,98.8),
    (44.477,-4.863,94.7))
MOTORS={4:5,10:6,17:6}
COVERS={0:0,3:1,7:0,9:2,12:1,15:1,18:2,21:0,24:1}
LOCKS=frozenset((0,1,3,5,8,9,12,13,14,16,18,20,21,23,24,26))
def name(i):
    return '单车'+('.%03d'%i if i else '')
def kit_name(i):
    return KIT+' %02d'%(i+1)

class Ground:
    """Use actual support triangles instead of a fixed height or bounding box."""
    def __init__(self,s):
        dg=bpy.context.evaluated_depsgraph_get()
        self.surfaces={}
        for n in GROUND:
            o=s.objects[n]
            assert o.matrix_world.translation.length<1.e-7 and max(abs(k-1) for k in o.scale)<.000001,n
            self.surfaces[n]=BVHTree.FromObject(o,dg)
    def point(self,p):
        start=Vec((p.x,p.y,.24))
        return max((q.z,n)for n,bvh in self.surfaces.items()
                   if (q:=bvh.ray_cast(start,-Z,.37)[0]) is not None)

def shell(k,alt):
    source=bpy.data.meshes['车库 | %d'%k]
    target=SHAPE+' %d%s'%(k,'B' if alt else 'A')
    me=bpy.data.meshes.get(target)
    if me:return me
    me=source.copy();me.name=target
    # The final two support struts of each original profile meet in the
    # penultimate ring. Move both copies of that ring by exactly the same amount.
    foot=[v for v in me.vertices[-20:] if v.co.z<.022]
    assert len(foot)==15 and all(v.co.y<-.10 and -.33<v.co.x<-.24 for v in foot)
    shift=Vec((.006,-.013 if alt else -.002,.0104 if alt else .0066))
    for vertex in foot:vertex.co+=shift
    me.update()
    me['车库原型']=source.name
    me['脚撑收短量 / mm']=round(shift.z*1000,2)
    return me

def fit(o,u,v,heading,k,roadbed):
    half=.523 if k>=5 else .543
    yaw=ANGLE+radians(heading)
    base=road(u,v,0.)
    a=o.scale.x
    assert max(o.scale)-min(o.scale)<1e-5 and .964<a<1.034
    along=Vec((cos(yaw),sin(yaw),0.))
    # The two lowest tyre vertices are on the local X-axis. Below 1.6 degrees
    # of pitch the contact pair remains on the same facets in these profiles.
    rear,rname=roadbed.point(base-along*(a*half))
    front,fname=roadbed.point(base+along*(a*half))
    assert rname==('校园道路' if v>0 else '行人区') and fname=='行人区',(o.name,rname,fname)
    pitch=-asin((front-rear)/(2*half*a))
    height=(rear+front)/2
    vertices=[q.co.copy() for q in o.data.vertices[-20:] if q.co.z<.04]
    assert len(vertices)==15
    # The side stand is on the -Y side. Its terminal polygon slopes slightly
    # so solve against the lowest vertex, never the centre of the foot.
    foot,sname=roadbed.point(base+Euler((.09,pitch,yaw)).to_matrix()@(vertices[-1]*a))
    assert sname==rname,(o.name,rname,sname)
    lo=0.;hi=radians(12.)
    for _ in range(29):
        roll=.5*(lo+hi)
        z=-sin(pitch);b=cos(pitch)*sin(roll);c=cos(pitch)*cos(roll)
        gap=min(z*q.x+b*q.y+c*q.z for q in vertices)*a+height-foot
        if gap>0:lo=roll
        else:hi=roll
    assert radians(1.5)<roll<radians(9.),(o.name,roll)
    o.location=base+Z*height;o.rotation_euler=(roll,pitch,yaw)
    o['脚撑侧倾角 / °']=round(degrees(roll),4)
    o['前后轮高差 / mm']=round((front-rear)*1000.,3)
    o['停放类别']='电动自行车' if k>=5 else '自行车'
    o['路面 / 由后向前']=rname+' → '+fname

def dress():
    # Low-sheen textile and oxidised steel, in metre space with no image links.
    return dict(
        alloy=age('车位 · 铝白',['#e8e3d3','#b0ada9','#a5a199','#8e8a82'],.36,.84,17,.00036,164),
        paint=age('车位 · 烤漆',['#424447','#34383f','#2b3032','#212427'],.43,.53,18,.00029,157),
        rubber=face('车位 · 线皮','#292929',.67,.02),
        cap=face('车位 · 软胶','#191b22',.51,.03),
        seal=face('车位 · 肩条','#bbb49d',.52,.09),
        cherry=face('车位 · 后灯','#ba382a',.27,.33),
        amber=face('车位 · 轮辐荧片','#f0ae4a',.32,.32),
        labels=[face('车位 · 锁扣 '+str(i),c,.39,.48) for i,c in enumerate(('#a94728','#ce9237','#292d31','#476a77'))],
        cloth=[age('车位 · 织物 '+str(i),colors,.763,.01,25,.00052,240)for i,colors in enumerate((
            ('#5b4740','#463735','#513d32','#7c5c4a'),
            ('#41424e','#345165','#28384f','#4a5f69'),
            ('#9b624e','#753d33','#874f40','#98564a')))],
        yellow=[bpy.data.materials['地被 | '+n]for n in ('d19c22','eeb73d','9a622a','b48924')],
        stalk=bpy.data.materials['银杏 · 脉络'])

def mesh(o,i,p):
    nm=kit_name(i)
    assert nm not in bpy.data.objects
    me=bpy.data.meshes.new(nm)
    me.from_pydata(p.v,[],p.f)
    for m in p.mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',p.idx)
    for j in p.sm:me.polygons[j].use_smooth=True
    me.update()
    q=bpy.data.objects.new(nm,me)
    o.users_collection[0].objects.link(q)
    q.parent=o
    return q

def wheel_lock(b,i,m):
    # Tail stays meet the rear wheel at the clipped horseshoe lock. The
    # lower cross pin sits between adjacent spokes, under the rear mudguard.
    t=1.016
    def a(r,y):
        return (-.543+r*cos(t),y,.315+r*sin(t))
    for j in (-1,1):
        b.path([a(.226,.047*j),a(.360,.047*j),a(.376,.032*j)],.012,m['paint'],7)
        b.r((-.335,j*.043,.582),a(.321,.048*j),.008,m['alloy'],6)
        b.r(a(.227,.046*j),a(.268,.046*j),.014,m['labels'][i%4],8)
    b.r(a(.376,-.033),a(.376,.033),.012,m['paint'],7)
    b.r(a(.234,-.047),a(.234,.047),.005,m['alloy'],6)

def saddle(b,i,m):
    cloth=m['cloth'][COVERS[i]]
    # Tucked hem and slightly uneven drawstring edge hugging the saddle.
    n=24
    layers=[(.885,.111,.068),(.895,.126,.078),(.913,.120,.073),(.925,.095,.060),(.937,.035,.021)]
    pt=[]
    for h,x,y in layers:
        pt.extend([(-.211+x*cos(t),y*sin(t),h+.0014*cos(5*t+.28*i))for j in range(n)for t in (j*tau/n,)])
    fs=[(h*n+j,h*n+(j+1)%n,(h+1)*n+(j+1)%n,(h+1)*n+j) for h in range(4) for j in range(n)]
    b.sm.extend(range(len(b.f),len(b.f)+len(fs)))
    fs.append(tuple(range(4*n,5*n)));b.add(pt,fs,cloth)
    b.path(pt[:n]+[pt[0]],.0018,m['seal'] if i%3==0 else m['cap'],4)
    b.path([(-.315,.012,.887),(-.281,.034,.85),(-.263,.023,.851),(-.309,.025,.886)],.0015,m['rubber'],4)

def ginkgo(b,x,y,h,t,k,m):
    # A folded fan and petiole on the inside of the basket.
    r=.049+.0028*(k%4)
    def p(a,c,z):
        return (x+r*(a*cos(t)-c*sin(t)),y+r*(a*sin(t)+c*cos(t)),h+z)
    verts=[p(-.62,0,0)]
    for j,(u,v) in enumerate(((.03,-.61),(.24,-.52),(.315,-.33),(.46,-.23),(.37,-.05),(.24,0),(.44,.10),(.34,.26),(.26,.42),(.13,.53),(.03,.60))):
        verts.append(p(u,v,.001+v*v*.009+sin(j*1.86)*.0009))
    b.add(verts,[(0,j,j+1) for j in range(1,len(verts)-1)],m['yellow'][k%4])
    b.r(p(-1.10,.04,.0004),p(-.50,0,.00055),.00061,m['stalk'],4)

def basket(b,i,m):
    # Brace the underside to both fork ends. Fine wire bars bow out
    # from the floor, and hoop reflections vary with the sun direction.
    for j in (-1,1):
        b.r((.543,j*.071,.315),(.608,j*.116,.671),.0039,m['paint'],5)
        b.r((.390,j*.017,.718),(.418,j*.122,.761),.0051,m['paint'],5)
        for k in range(1,8):
            y=(-.142+.284*k/8)
            b.r((.548+.129*j,y,.679),(.552+.133*j,y,.837),.0017,m['paint'],4)
        for x in (.451,.514,.598,.66):
            b.r((x,.140*j,.682),(x,.144*j,.838),.0016,m['paint'],4)
    b.path([(.419,-.143,.817),(.686,-.143,.817),(.686,.143,.817),(.419,.143,.817),(.419,-.143,.817)],.002,m['paint'],5)
    q=Random(788+i)
    for n,(x,y) in enumerate([(.487,.081),(.605,-.054),(.607,.075),(.492,-.063)]):
        if n>i%4:break
        ginkgo(b,x,y,.68216,q.uniform(0,tau),i+n,m)
    if i in (0,8,16,21,25):
        # Narrow yellow inspection tab and dark clamp on the side of a few baskets.
        b.b(.517,.146,.770,.071,.004,.032,m['cap'])
        b.b(.517,.1485,.770,.057,.002,.022,m['seal'] if i%3 else m['amber'])

def bicycle(b,i,k,m):
    # Crossed lacing complements the original radial spokes. Preserve the two
    # tyre contacts and the already authored seat and frame.
    for axle in (-.543,.543):
        for n in range(14):
            t=(n+.50)*tau/14
            c=t+.106*(-1)**n
            b.r((axle+.024*cos(c),.029*(-1)**n,.315+.024*sin(c)),
                (axle+.280*cos(t),0.,.315+.280*sin(t)),.00112,m['alloy'],4)
        if i%3!=1 or axle<0:
            # Clip through the actual radial spoke on its alternating hub side.
            spoke=(i*5+(8 if axle<0 else 2))%14
            t=spoke*tau/14
            def clip(d):
                return (axle+d*cos(t),.023*(-1)**spoke*(1.-d/.282),.315+d*sin(t))
            b.r(clip(.141),clip(.210),.009,m['amber'],6)
    # The base meshes leave both mudguards clear of the tyre. Attach each
    # at an existing arc vertex on both sides, without drawing through the tread.
    for hub,arc in ((-.543,.32+.154*14),(.543,.69+.153)):
        x=hub+.339*cos(arc);z=.315+.339*sin(arc)
        for sign in (-1,1):
            b.path([(hub,.066*sign,.315),(x,.038*sign,z),(x,.0045*sign,z)],.00385,m['alloy'],6)
            b.r((x,.017*sign,z),(x,.027*sign,z),.0063,m['paint'],6)
    # Rear carrier tab, then fork crown bridge at the rear of the front guard.
    b.b(-.536,0,.665,.032,.026,.036,m['paint'])
    arc=.69+.153*9
    x=.543+.339*cos(arc);z=.315+.339*sin(arc)
    d=(z-.315)/(.746-.315)
    for sign in (-1,1):
        b.path([(.543+d*(.366-.543),sign*(.047+d*(.028-.047)),z),
                (x,.025*sign,z),(x,.006*sign,z)],.0058,m['paint'],6)
    # Bell, lever blades, brake housings, front and rear bowden cables.
    b.cylinder((.334,.129,.987),.018,.023,m['cap'],8)
    b.orb((.334,.129,.998),(.019,.018,.012),m['alloy'],10,4)
    for j in (-1,1):
        b.r((.333,.143*j,.967),(.377,.163*j,.951),.0068,m['alloy'],6)
        b.r((.377,.163*j,.951),(.345,.265*j,.950),.0048,m['alloy'],5)
        b.r((.334,.146*j,.969),(.329,.111*j,.969),.015,m['cap'],8)
        b.path([(.372,.161*j,.953),(.397,.125*j,.940),(.411,.08*j,.906),(.404,.047*j,.831),(.367,.028*j,.743)],.003,m['rubber'],5)
    b.path([(.367,.028,.743),(.314,.027,.726),(.109,.027,.621),(-.153,.027,.526),(-.242,.027,.572),(-.312,.043,.596)],.0027,m['rubber'],5)
    if k in (0,1,3):basket(b,i,m)
    if i in LOCKS:wheel_lock(b,i,m)
    if i in COVERS:saddle(b,i,m)
    if i in (0,1,6,11,14,19,22,26):
        # Elastic luggage cords over the rack. A little bow where tension is low.
        for j in (-1,1):
            b.path([(-.696,.065*j,.690),(-.690,.065*j,.705),(-.563,0,.708),(-.432,-.064*j,.706),(-.422,-.063*j,.690)],.0048,m['labels'][(i+3)%4],5)

def electric(b,i,k,m):
    # Steering neck, switch housing, mirror edge, brake levers and tail-light.
    b.path([(.345,0,.729),(.355,0,.889),(.339,0,.969)],.032,m['paint'],12)
    b.orb((.312,0,.972),(.047,.096,.039),m['paint'],12,5)
    b.orb((.307,0.,1.),(.031,.067,.014),m['cap'],12,5)
    for j in (-1,1):
        b.r((.34,.158*j,.979),(.388,.213*j,.957),.008,m['alloy'],6)
        b.r((.388,.213*j,.957),(.361,.28*j,.951),.005,m['alloy'],5)
        b.orb((.330,j*.228,1.142),(.003,.045,.033),m['alloy'],10,5)
        b.r((.251,j*.141,.282),(.301,j*.154,.650),.012,m['labels'][i%4],6)
        b.r((-.537,j*.087,.543),(-.528,j*.084,.310),.022,m['paint'],9)
    b.b(-.608,0,.586,.043,.227,.064,m['cherry'])
    for j in range(4):
        b.b(-.632,0,.565+.013*j,.006,.187,.0037,m['amber'])
    if i in (4,17):
        # Supported cargo box with an overhanging lid, rear reflector and clasp.
        for j in (-1,1):
            b.path([(-.442,j*.132,.596),(-.639,j*.117,.712),(-.846,j*.112,.716)],.013,m['alloy'],7)
            b.r((-.524,j*.104,.371),(-.721,j*.122,.715),.009,m['paint'],7)
        b.b(-.73,0,.722,.297,.261,.023,m['paint'])
        b.fitting([(-.746,0,.730,.116,.130),(-.749,0,.747,.139,.141),(-.752,0,.878,.157,.175),(-.752,0,.897,.151,.169)],m['cap'],18)
        b.fitting([(-.752,0,.895,.158,.178),(-.752,0,.929,.152,.167),(-.748,0,.958,.131,.144),(-.748,0,.973,.079,.090)],m['paint'],18)
        b.b(-.904,0,.849,.017,.157,.038,m['cherry'])
        b.b(-.917,0,.843,.013,.047,.057,m['cap'])
        b.cylinder((-.926,0,.849),.008,.009,m['alloy'],8,'X')
    else:
        b.fitting([(-.298,0,.705,.298,.164),(-.298,0,.730,.305,.165),(-.298,0,.770,.242,.143),(-.298,0,.801,.085,.062)],m['cloth'][1],22)

def build():
    s=bpy.context.scene
    objects=[s.objects[name(i)]for i in range(len(LAYOUT))]
    if all(o.get(TAG) for o in objects):
        assert all(s.objects[kit_name(i)].parent==o for i,o in enumerate(objects))
        return objects
    assert not any(o.get(TAG)for o in objects)
    before=[o.data.name for o in objects]
    assert all(v.startswith('车库 | ')for v in before)
    assert all(o.parent is None and o.animation_data is None and o.type=='MESH' for o in objects)
    assert all(abs(uvz(o.location)[0]-u)<.54 and abs(uvz(o.location)[1]-v)<.44 for o,(u,v,_) in zip(objects,LAYOUT))
    contact=Ground(s);pal=dress()
    for i,(ob,(u,v,yaw)) in enumerate(zip(objects,LAYOUT)):
        k=MOTORS.get(i,int(before[i][-1]))
        ob['车库 · 原网格']=before[i]
        ob['车库 · 原位']=tuple(ob.location)
        ob['车库 · 原朝向']=tuple(ob.rotation_euler)
        ob.data=shell(k,(i%4==1 or i%5==2) and k<5)
        fit(ob,u,v,yaw,k,contact)
        b=Batch()
        if k>=5:electric(b,i,k,pal)
        else:bicycle(b,i,k,pal)
        q=mesh(ob,i,b)
        q['使用痕迹']='电动车尾箱或防雨座套、反光灯' if k>=5 else '交叉辐条、制动线与铃铛，按车位搭配车锁、织物座套和筐中银杏叶'
        ob[TAG]=i+1
    bpy.context.view_layer.update()
    print('PARKING FIT',len(objects),len(set(o.data.name for o in objects)),len(MOTORS),flush=True)
    return objects
