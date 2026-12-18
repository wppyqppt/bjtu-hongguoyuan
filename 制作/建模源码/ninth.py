"""Shot 15. South entrance, elevations of Teaching Building 9 and seven pines.

The survey only resolves the building envelope. The stone module, glazing,
sheet-metal profile, hardware and vegetation are plausible local details.
No filesystem writes, frame or rendering operations. Idempotent on the master.
"""
import bpy,bmesh,math,random,core
from mathutils import Vector
from math import pi,sin,cos
from surface import Parts,mat,linear,group
from assets import age
O=bpy.data.objects;M=bpy.data.materials
MARK='九教 · 构造修订'

def complete(b,parts,n,bev=0.):
    o=parts.end('九教 · '+n,bev)
    o.matrix_world=b.matrix_world.copy()
    o[MARK]=True
    o['隶属']='第九教学楼'
    return o

def glaze(base,n,tone,tint,metal,coat,rough):
    """Vary reflected daylight, blinds and coating without copying the image."""
    title='九教 · '+n
    if M.get(title):return M[title]
    m=base.copy();m.name=title
    nt=m.node_tree
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    q=next(n for n in nt.nodes if '玻璃后方' in n.label)
    q.inputs[1].default_value=tint
    t=nt.nodes.new('ShaderNodeVectorMath');t.operation='ADD';t.label='吸热层散色'
    t.location=(-191,482);t.inputs[1].default_value=linear(tone)[:3]
    nt.links.new(q.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],p.inputs['Base Color'])
    for v in nt.nodes:
        if v.type=='MATH' and v.operation=='MULTIPLY_ADD':
            v.inputs[1].default_value=.134;v.inputs[2].default_value=rough
    p.inputs['Specular IOR Level'].default_value=.621
    p.inputs['IOR'].default_value=1.516;p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.087
    m.diffuse_color=linear(tone)
    return m

def palette():
    global foil,polished,brass,alum,gasket,sill,joint,frame,concrete,bulb,trim,proof,clad
    foil=mat('九教 · 雾银收边','#a8a49c',.328,.721,.12,72,.016)
    polished=mat('九教 · 拉丝不锈钢','#a9b4bb',.237,.831,.085,106,.012)
    brass=age('九教 · 茶铜板',['#695038','#99826a','#9d7246','#826343'],.374,.61,12,.0006,142,1.9)
    alum=mat('九教 · 灰蓝内衬','#5c7279',.401,.373,.06,16,.013)
    gasket=mat('九教 · 门窗密封胶','#222223',.694,.026,.153,83,.021)
    sill=age('九教 · 浅麻石',['#b7ac9c','#cdc4b7','#c7bdae','#a49983'],.692,.042,13,.0009,112,1.84)
    joint=mat('九教 · 嵌缝料','#73675a',.741,.021,.18,56,.026)
    frame=age('九教 · 氟碳铝',['#4f4b42','#655f56','#71675c','#81766c'],.372,.615,14,.00056,177,1.45)
    concrete=age('九教 · 灰麻柱脚',['#6d6960','#797570','#867f73','#696459'],.57,.067,12,.00088,133,1.9)
    bulb=mat('九教 · 雨棚筒灯','#ffdda5',.35,.21,.023,31,.007,.741)
    trim=mat('九教 · 亚光石材截面','#c2b7a2',.72,.017,.177,13,.039)
    proof=age('九教 · 屋面防水',['#625d55','#79746c','#746e67','#574f43'],.854,.032,2.51,.0016,231,1.2)
    clad=[age('九教 · 暖褐石 '+str(k),tones,.589,.042,4.02,.00121,137,4.75)
          for k,tones in enumerate([
            ['#8a6d57','#a68a75','#af9682','#96755b'],
            ['#79644c','#907c66','#a08778','#785f4c'],
            ['#a18263','#b9987a','#be997f','#9a775b'],
            ['#856957','#997963','#ac876c','#8b694e']])]

def windows(b):
    """Derive each head depth and façade normal from the measured reveal."""
    me=b.data
    assert me.users==1
    glass=me.materials[4]
    assert '蓝灰玻璃' in glass.name and '钴蓝幕墙' in me.materials[6].name
    r=random.Random(44107)
    choices=[glaze(glass,'窗玻 '+str(i),tone,tint,metal,.361,rough)
             for i,(tone,tint,metal,rough) in enumerate([
             ('#445865',(1.31,1.68,2.025),.24,.072),
             ('#52616c',(1.52,1.66,1.786),.226,.082),
             ('#506069',(2.455,2.382,2.176),.163,.109),
             ('#375062',(1.22,1.651,1.817),.317,.065),
             ('#333e48',(1.23,1.40,1.78),.303,.081),
             ('#535c61',(3.043,2.63,2.049),.178,.071),
             ('#3f4b58',(.992,1.29,1.803),.263,.061)])]
    me.materials[6]=glaze(me.materials[6],'中庭夹层幕墙','#384f62',(1.32,2.04,2.77),.371,.468,.066)
    me.materials[8]=glaze(me.materials[8],'门斗钢化玻璃','#3a505a',(1.03,1.76,2.041),.312,.427,.082)
    me.materials[5]=frame
    ids=[f for f in me.polygons if f.material_index==4]
    assert len(ids)==385*12
    me.materials[4]=choices[0];first=len(me.materials)
    for m in choices[1:]:me.materials.append(m)
    inds=[4]+list(range(first,first+len(choices)-1))
    p=Parts();q=Parts()
    def bounds(i):
        vs=[me.vertices[j].co for j in range(i,i+24)]
        return Vector(tuple(min(v)for v in zip(*vs))),Vector(tuple(max(v)for v in zip(*vs)))
    for j in range(385):
        lo,hi=bounds(17016+j*24)
        c=(hi+lo)/2
        a,z=bounds(26256+j*120)
        front=(a+z)/2-c;front.z=0
        assert .092<front.length<.16,(j,front)
        vx,vy=[int(round(v)) for v in front.normalized()[:2]]
        ang=math.atan2(vx,-vy)
        half=(z-a)*.5
        d=abs(vx)*half.x+abs(vy)*half.y+front.length
        # Split by complete bay, preserving the existing 64-cell UV atlas and weather normals.
        idx=r.choices(inds,[36,17,12,15,8,4,8])[0]
        for f in ids[12*j:12*j+12]:f.material_index=idx
        def local(t,x,y,h,w,depth,height,m):
            t.b(c.x-vy*x+vx*y,c.y+vx*x+vy*y,h,w,depth,height,m,ang)
        # Projecting drip, anodised seal and aluminium cap.
        local(p,0,d+.04,lo.z+.030,3.229,.051,.044,sill)
        local(p,0,d+.058,lo.z+.005,3.184,.022,.013,joint)
        local(p,0,d+.004,hi.z+.011,3.202,.016,.102,foil)
        for direction in [-1,1]:
            local(p,direction*1.543,d+.006,c.z, .067,.016,hi.z-lo.z-.044,foil)
        local(q,0,.131,c.z,.039,.022,hi.z-lo.z-.121,foil)
        local(q,0,.13,hi.z-.478,2.98,.021,.03,foil)
        if r.random()<.26:
            # Shallow underside seals soften the strongest uniform grid lines.
            local(q,0,.062,hi.z-.158,2.943,.055,.083,alum)
    complete(b,p,'窗头压边与滴水')
    complete(b,q,'中梃、上悬扇及卷帘匣')
    b['已复核窗组']=385

def portico(b):
    """Panelised granite canopy, folded roof edges, sheltered lobby and drainage."""
    r=random.Random(9029)
    p=Parts();q=Parts()
    # Original portico sits between x=-4.20..8.20, y=-38.02..-31.22, z=5.60..10.80.
    # Recess the original surface optically as bedding visible in 13 mm joints.
    b.data.materials[7]=joint
    def cladding(x,y,w,depth,z0,z1,n,k,rows):
        h=(z1-z0)/rows
        for j in range(rows):
            a=z0+(j+.5)*h
            for sign in [-1,1]:
                for i in range(n):
                    p.b(x+w*((i+.5)/n-.5),y+sign*(depth*.5+.014),a,w/n-.013,.038,h-.011,r.choice(clad))
                for i in range(k):
                    p.b(x+sign*(w*.5+.014),y+depth*((i+.5)/k-.5),a,.038,depth/k-.013,h-.011,r.choice(clad))
    cladding(2.,-34.62,12.4,6.8,5.605,10.778,12,7,7)
    for x in (-3.2,7.2):
        cladding(x,-37.02,1.85,1.85,1.141,5.585,2,2,6)
        p.b(x,-37.02,.924,1.973,1.973,.351,concrete)
        p.b(x,-37.02,1.108,1.948,1.948,.046,foil)
        p.b(x,-37.02,1.137,1.914,1.914,.064,concrete)
        p.b(x,-37.02,5.559,1.966,1.966,.076,brass)
    complete(b,p,'门廊 · 分块暖褐花岗石',.003)
    # Folded metal bands, rebated fascia, roof selvedge and scupper grilles.
    def outline(w,d,z,h,depth,m,y=-34.62):
        for side in (-1,1):
            q.b(2,y+side*d/2,z,w+depth,depth,h,m)
            q.b(2+side*w/2,y,z,depth,d-depth,h,m)
    outline(12.497,6.897,5.714,.26,.082,brass)
    outline(12.569,6.969,5.589,.058,.043,foil)
    outline(12.521,6.921,5.904,.104,.074,gasket)
    outline(12.618,7.018,5.993,.084,.186,sill)
    outline(12.494,6.894,8.561,.089,.058,frame)
    outline(12.509,6.909,8.63,.057,.118,brass)
    outline(12.508,6.908,10.665,.162,.075,brass)
    outline(12.62,7.02,10.768,.071,.24,gasket)
    outline(12.721,7.121,10.932,.171,.176,concrete)
    outline(12.82,7.22,11.159,.176,.079,sill)
    outline(12.838,7.238,11.049,.042,.044,joint)
    outline(12.628,7.028,11.337,.187,.18,concrete)
    outline(12.634,7.034,11.45,.053,.246,foil)
    q.b(2,-34.62,11.268,12.467,6.866,.041,proof)
    for i in range(10):q.b(-3.123+1.137*i,-34.62,11.293,.025,6.78,.012,joint)
    # A shallow drip and slotted return above both growing ends of the canopy.
    for side in (-1,1):
        x=2+side*6.244
        q.b(x,-34.62,6.381,.043,5.743,.379,frame)
        for j in range(4):
            q.b(x+side*.032,-34.62,6.255+.084*j,.061,5.681,.031,brass)
        for y in (-37.373,-36.062,-34.62,-33.167,-31.876):
            q.b(x+side*.068,y,6.383,.051,.071,.399,foil)
        for x in [-3.298,7.298]:
            y=-34.62+3.442*side
            q.b(x,y,8.183,.057,.064,4.278,brass)
            q.b(x+.041,y,8.183,.024,.046,4.278,frame)
    for x in (-3.58,7.58):
        q.b(x,-31.817,11.297,.49,.51,.019,frame)
        for i in range(7):q.b(x-.192+i*.064,-31.817,11.311,.041,.452,.017,gasket)
        # Pipe clips bite into the rear face of the stone piers. The collector
        # runs inside the canopy assembly to a real contact at the apron.
        q.r((x,-35.944,.735),(x,-35.944,10.961),.074,frame,20)
        q.r((x,-35.944,10.919),(x,-31.81,11.106),.077,frame,16)
        q.r((x,-31.81,11.061),(x,-31.81,11.290),.069,frame,16)
        q.r((x,-35.944,.739),(x,-35.944,.887),.104,concrete,20)
        for z in [1.29,2.99,4.75,5.366]:
            q.r((x,-35.944,z-.032),(x,-35.944,z+.032),.089,foil,18)
            q.b(x,-36.027,z,.09,.136,.077,frame)
    complete(b,q,'门廊 · 压顶、天沟与雨落管',.003)
    # Clear upper gap above the recessed entry, with a recessed blue glazed vestibule.
    glass=b.data.materials[8];plaza=b.data.materials[0]
    p.b(2,-30.42,5.601,8.608,1.719,.32,concrete)
    p.b(2,-30.38,5.818,8.674,1.78,.13,foil)
    p.b(2,-30.38,5.899,8.607,1.753,.037,proof)
    for side in (-1,1):
        x=2+side*3.815
        p.b(x,-31.15,3.315,.053,3.117,4.212,alum)
        for y in [-32.671,-31.203,-29.786]:
            p.b(x+side*.042,y,3.326,.1,.092,4.24,foil)
        for z in [1.287,3.698,5.354]:
            p.b(x+side*.043,-31.174,z,.109,2.899,.093,foil)
        p.b(x,-32.038,.987,.119,1.281,.466,concrete)
        p.b(x,-31.15,1.201,.198,3.11,.188,concrete)
    for j in range(9):
        x=2+.95*(j-4)
        p.b(x,-33.101,3.014,.068,.115,4.541,polished)
        if j not in (0,8):
            p.b(x,-33.091,4.933,.079,.095,.869,foil)
    for z,w in ((.79,.079),(3.687,.123),(4.766,.054),(5.321,.238)):
        p.b(2,-33.12,z,7.668,.187,w,foil)
    p.b(2,-33.114,5.251,7.69,.204,.387,frame)
    for j in (1,3,5,7):
        for side in (-1,1):
            x=2+.95*(j-4)+side*.139
            p.r((x,-33.233,1.63),(x,-33.233,2.41),.022,polished,12)
            for z in (1.67,2.37):
                p.r((x,-33.235,z),(x,-33.04,z),.016,polished,10)
    for j in range(4):
        p.b(2,-32.523+.237*j,.75+.056*(j+1),7.484,.244,.112*(j+1),plaza)
    for j in range(5):
        p.b(2,-40.492+j*.44,.163+j*.15,11.158,.038,.0068,foil)
        p.b(2,-40.439+j*.44,.164+j*.15,11.158,.021,.0054,joint)
    for x in [-3.32,7.32]:
        for j in range(3):
            y=-40.375+j*.88;z=.16+j*.3
            p.r((x,y,z-.018),(x,y,z+.821),.028,polished,14)
            p.r((x,y,z-.008),(x,y,z+.029),.076,polished,16)
        for h in (.527,.813):
            p.r((x,-40.432,h+.139),(x,-38.564,h+.777),.033,polished,16)
    p.b(2,-35.39,5.568,12.24,5.088,.092,sill)
    for j in range(10):p.b(-3.39+1.196*j,-35.398,5.518,.012,5.061,.012,joint)
    for x in [-2.227,-.106,2,4.106,6.227]:
        for y in [-35.531,-34.017]:
            p.r((x,y,5.481),(x,y,5.529),.152,frame,16)
            p.r((x,y,5.477),(x,y,5.493),.129,bulb,20)
    complete(b,p,'门廊 · 内门斗、扶手与灯盘')
    for x in (-6.754,-3.836,-.917,2,4.917,7.836,10.754):
        p.b(x,-29.805,11.1,.052,.04,19.816,foil)
    for z in (1.2,4.5,7.8,11.1,14.4,17.7,21):
        p.b(2,-29.79,z,17.492,.035,.042,foil)
    for z in [3.5,6.54,9.58,12.62,15.66,18.69]:
        p.b(-53.217,-21.92,z,.019,3.62,.064,foil)
    for y in [-20.12,-21.92,-23.72]:
        p.b(-53.226,y,11.08,.02,.068,15.245,foil)
    # The suspended horizontal header returns to the curtain wall at the end fins.
    for x in (-9.652,13.652):
        p.b(x,-30.064,17.204,.916,1.137,1.481,trim)
        p.b(x,-30.151,17.993,1.027,1.136,.091,sill)
    for x in (-7.601,-2.80,6.80,11.60):
        p.b(x,-30.077,17.216,.746,1.196,1.423,concrete)
        p.b(x,-30.049,17.953,.79,1.185,.106,sill)
    p.b(2,-31.821,18.087,24.409,2.452,.093,sill)
    for i in range(9):p.b(-7.6+2.4*i,-33.029,17.187,.016,.022,1.532,joint)
    p.b(2,-33.073,16.533,24.48,.141,.13,sill)
    complete(b,p,'中庭 · 楼桥构造与幕墙披水')

def grass(expert,bm):
    """Keep the two patches only where the measured ground underneath is turf.

    The source GLB has two entire blocks of green 158 mm above finished grade.
    The northern one sits on a street. Clip each ground triangle to the blocks,
    retaining the real drive, sidewalks, trees and architectural forecourt.
    """
    def clip(poly,i,u,sign):
        if not poly:return []
        out=[];a=poly[-1];L=(a[i]-u)*sign
        for b in poly:
            R=(b[i]-u)*sign
            if (L>=0)!=(R>=0):
                p=a.lerp(b,L/(L-R));p[i]=u;out.append(p)
            if R>=0:out.append(b)
            a=b;L=R
        return out
    g=O['地表 · 秋色'];m=expert.matrix_world.inverted()@g.matrix_world
    v=[m@p.co for p in g.data.vertices]
    ids={};area=0.;clips=0
    def vertex(q):
        key=tuple(round(c,5)for c in q.xy)
        if key not in ids:ids[key]=bm.verts.new((q.x,q.y,.0024))
        return ids[key]
    for f in g.data.polygons:
        tri=[v[i]for i in f.vertices]
        if max(q.x for q in tri)<-33 or min(q.x for q in tri)>33:continue
        if max(q.y for q in tri)<-21 or min(q.y for q in tri)>21:continue
        for w,y,Y in ((32.8,9.675,20.175),(31.8,-20.175,-10.175)):
            poly=tri
            for i,u,s in ((0,-w,1),(0,w,-1),(1,y,1),(1,Y,-1)):
                poly=clip(poly,i,u,s)
            if len(poly)<3:continue
            vr=list(dict.fromkeys(vertex(q)for q in poly))
            if len(vr)<3:continue
            t=bm.faces.new(vr)
            t.normal_update()
            if t.normal.z<0:t.normal_flip()
            t.material_index=7
            area+=t.calc_area()
            clips+=1
    assert 296.6<area<297.3,area
    expert['草地净面积_m2']=round(area*expert.scale.x*expert.scale.y,4)
    expert['草地裁切面数']=clips
    expert['道路与步道让出面积_m2']=round((1324.8-area)*expert.scale.x*expert.scale.y,4)

def pines(expert):
    # Reuse the original planting count while clearing roads and sidewalks.
    me=expert.data
    assert me.users==1 and len(me.vertices)==13746
    ids=[v.index for v in me.vertices if
        12858<=v.index or (216<=v.index<576 and abs(v.co.y)>12.0)]
    assert len(ids)==1224,len(ids)
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in ids],context='VERTS')
    assert len(bm.verts)==12522
    grass(expert,bm)
    bm.normal_update()
    bm.to_mesh(me);bm.free();me.update()
    me.materials[7]=M['绿化 | 杂色早熟禾']
    original=((-22,14.125),(-6,15.625),(14,14.325),(27,15.125),(-18,-15.175),(4,-14.675),(21,-15.475))
    positions=((-24.64,19.83),(-8.19,20.017),(9.36,20.736),(27.445,21.464),(-18,-15.175),(4,-13.194),(20.802,-12.319))
    r=random.Random(393)
    names=('叶脉 · 松 | 08','叶脉 · 松 | 09','叶脉 · 松 | 00','叶脉 · 松 | 01')
    sizes=[7.201,7.657,7.411,6.934,7.976,7.282,7.65]
    col=group('林 | 乔木')
    for i,((x,y),j,h) in enumerate(zip(positions,(1,0,1,0,3,0,2),sizes)):
        data=bpy.data.meshes[names[j]]
        ob=bpy.data.objects.new('留学生公寓4号楼 · 油松 %02d'%(i+1),data)
        col.objects.link(ob)
        lo,hi=[Vector(tuple(fn(a) for a in zip(*ob.bound_box))) for fn in (min,max)]
        assert hi.z>lo.z and hi.x>lo.x,ob.bound_box[:]
        # A different crown spread, azimuth and height for each instance.
        width=r.uniform(4.021,4.631)
        ob.scale=(width/(hi.x-lo.x),r.uniform(.905,1.053)*width/(hi.y-lo.y),h/hi.z)
        ob.rotation_euler.z=r.random()*2*pi
        ob.location=expert.matrix_world@Vector((x,y,0))
        ob['源点']=list(original[i]);ob['移栽点']=[x,y]
        ob['树高目标']=h;ob[MARK]=True

def build():
    b=O['外壳 · 第九教学楼']
    if b.get(MARK):return
    old=core._active
    try:
        group('A2 | 教学群 · 院系馆')
        palette();windows(b);portico(b);pines(O['外壳 · 留学生公寓4号楼'])
        b[MARK]=True
    finally:
        core._active=old
