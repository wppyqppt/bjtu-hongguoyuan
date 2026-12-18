"""Tianyou forecourt. Metric local patch on the existing hall, no change to the camera.
Reference for the paving, garden edging, lamp and reflection: Walter Grassroot, 2010.
"""
import bpy,math,random
from mathutils import Vector
from math import pi,cos,sin,tau,sqrt
from surface import group,mat,Parts
from assets import Batch,age
O=bpy.data.objects
M=bpy.data.materials

def stone(b):
    # The campus base survey leaves a narrow grass triangle between the path
    # and the raised paving beside the road. Extend the old tapered paving up
    # to the curb. Keep its top 6.7 mm in local space for the established walk.
    existing=O['天佑会堂 · 引道花岗石铺装']
    mesh=existing.data;material=mesh.materials[0]
    z=.0067
    bounds=[(43.35,-7.764),(54.81,-7.764),(54.81,8.50),(47.86,8.585),(45.91,9.045),(44.95,9.37),(43.35,9.37)]
    v=[(x,y,h) for h in [-.135,z] for x,y in bounds];n=len(bounds)
    f=[tuple(range(n,n*2)),tuple(reversed(range(n)))]+[(j,(j+1)%n,n+(j+1)%n,n+j)for j in range(n)]
    mesh.clear_geometry();mesh.from_pydata(v,[],f);mesh.update()
    assert len(mesh.materials)==1 and mesh.materials[0]==material
    existing['引道']='按照片补足原底图两处锐角缺口，石板延至转角路缘'
    # Top only. Damp joints on the perimeter, rougher and a little lighter
    # than the granite stair. The low curb returns to the garden to the south.
    p=Parts();r=random.Random(1807)
    cool=[mat('天佑 · 过门石 '+str(i),s,.709,.003,.133,38,.08)
          for i,s in enumerate(['#9c9790','#938c87','#a09e96','#928e86','#aaa495'])]
    edge=mat('天佑 · 嵌缝砂浆','#595451',.814,.028,.172,31,.043)
    drain=mat('天佑 · 落水小箅','#585853',.527,.457,.14,41,.063)
    slot=mat('天佑 · 落水槽内缘','#343330',.711,.307,.31,31,.057)
    for y in (-7.67,8.075):
        orient=1 if y<0 else -1
        p.b(50.49,y,z+.00044,8.624,.168,.0008,edge)
        for j in range(12):
            p.b(46.539+.7186*j,y,z+.00094,.713,.16,.00135,r.choice(cool))
        p.b(50.49,y+orient*.155,z+.00067,8.621,.011,.00135,edge)
    for x in [43.408,54.74]:
        p.b(x,.174,z+.00054,.08,15.49,.0008,edge)
        for j in range(24):
            p.b(x,.174+(j-11.5)*.6454,z+.0013,.073,.641,.00147,r.choice(cool))
    for y in [3.15,-2.54]:
        p.b(49.07,y,z+.00035,11.4,.013,.00067,edge)
    for j in range(28):
        p.b(46.35+.443*(j+.5),-7.831,.040,.434,.142,.097+r.uniform(-.009,.004),r.choice(cool))
    for j in range(21):
        p.b(46.34,-7.99-.437*j,.04,.129,.432,.088+r.uniform(-.008,.004),r.choice(cool))
    for x in (47.63,53.42):
        p.b(x,7.57,z+.00135,.518,.431,.0026,drain)
        for j in range(16):
            for i in [-1,1]:
                p.b(x+(j-7.5)*.0291,7.57+.093*i,z+.00345,.0127,.159,.00177,slot)
    q=p.end('天佑会堂 · 铺装分界、排水与园缘');q.matrix_world=b.matrix_world.copy()
    # Actor's height is in world metres, while the building has a scaled local Z.
    walker=O['24 | 步行']
    walker.delta_location.z=(b.matrix_world.to_3x3()@Vector((0,0,z))).z
    # Dry autumn debris gathers at the granite border. Use folded geometry.
    p=Parts()
    colours=[mat('前庭 · 枯叶 '+str(i),c,.754,.005,.218,50,.031,.024)for i,c in enumerate(('#975227','#ac7332','#d59e3a','#836335','#b85a31','#cca149'))]
    for i in range(187):
        if i<119:
            x=r.uniform(54.11,64.4);y=.306+r.choice((-1,1))*(2.33+.81*r.random()**3)
        elif i<152:
            x=r.uniform(46.6,54.59);y=-7.512+r.uniform(.07,.638)
        else:
            x=r.uniform(47.6,54.7);y=r.uniform(6.3,7.42)
        h=z if x<54.81 else 0.
        a=r.random()*tau;l=r.uniform(.036,.102)
        u=Vector((cos(a),sin(a),0))*l;v=Vector((-sin(a),cos(a),0))*l
        z1=Vector((0,0,l));c=Vector((x,y,h+.0014))
        p.add([c-u*.52,c-u*.21-v*.202+z1*.052,c+u*.27-v*.21+z1*.037,c+u*.51+z1*.11,c+v*.204+z1*.122,c+z1*.027],
          [(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5)],r.choice(colours))
    q=p.end('天佑会堂 · 庭前碎叶');q.matrix_world=b.matrix_world.copy()

def garden(o):
    # Small brass-green directional uplight visible in the historic forecourt photo.
    q=Batch()
    green=age('庭园 · 墨绿灯壳',['#4b6856','#31503b','#2a4739','#1c322a'],.412,.327,12,.001,182)
    dark=mat('庭园 · 防水胶圈','#151c18',.52,.063,.11,4,.027)
    glass=mat('庭园 · 压纹灯玻','#a7b7ab',.211,.46,.016,39,.018)
    screw=mat('庭园 · 镀锌螺栓','#77766c',.46,.749,.08,52,.031)
    x,y=1.45,-3.34
    d=Vector((-.35,.874,.407)).normalized()
    a=Vector((x,y,.418))
    q.r((x,y,.161),(x,y,.205),.112,dark,24)
    q.r((x,y,.192),(x,y,.373),.028,green,20)
    q.r(a-d*.157,a+d*.126,.104,green,32,.134)
    q.r(a-d*.182,a-d*.151,.081,green,22,.107)
    for j in range(6):
        q.r(a-d*(.049+.019*j),a-d*(.057+.019*j),.121-.002*j,green,32)
    q.r(a+d*.121,a+d*.129,.126,dark,32)
    q.r(a+d*.128,a+d*.13,.117,glass,32)
    u=Vector((d.y,-d.x,0)).normalized()
    for k in [-1,1]:
        e=a+k*.132*u-d*.033
        q.r((x,y,.313),e,.014,green,8)
        q.r(e-k*u*.037,e+k*u*.006,.018,screw,8)
    q.p('天佑会堂 · 草坪投光灯',parent=o)
    # Build many small, outward-facing box leaves on the clipped shrubs.
    colours=[mat('庭园 · 黄杨 '+str(i),c,.627,.015,.117,36,.018,.023)
                for i,c in enumerate(('#2d4426','#586433','#41572b','#778045','#314524','#3b4d29','#465724'))]
    r=random.Random(2388);q=Parts()
    branches=mat('庭园 · 细木','#493b29',.816,.017,.227,38,.047)
    for side in (-1,1):
        for i in range(365):
            # Two overlapping lobes. Keep the edges of the inscription clear.
            angle=r.random()*tau
            z=r.uniform(-.34,1.)
            unit=Vector((cos(angle)*sqrt(1-z*z),sin(angle)*sqrt(1-z*z),z))
            start=Vector((1.467*side,-.526 if i%2 else .438,.441))
            scale=r.uniform(.86,1.076)
            a=start+Vector((.572*unit.x,.441*unit.y,.366*unit.z))*scale
            if i%5==0:q.r(start,a,.0053,branches,4,.0017)
            for j in range(7):
                t=(j/7)*tau+angle
                axis=Vector((cos(t),sin(t),r.uniform(.16,1.3)))
                y=Vector((-sin(t),cos(t),.11))*r.uniform(.009,.019)
                p=a+axis*r.uniform(.0,.039)
                l=r.uniform(.025,.067)
                v=p+axis*l
                mid=p.lerp(v,.51)
                q.add([p,mid-y,v,mid+y,mid+Vector((0,0,.006))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice(colours))
    q.end('天佑会堂 · 黄杨嫩梢').parent=o
    # A few tufts of fresh grass along the border between trimmed green and ballast.
    for j in range(1801):
        x,y=r.uniform(-1.784,1.784),r.choice([-1,1])*r.uniform(1.81,4.849)
        a=Vector((x,y,.166))
        for k in range(r.randrange(3,7)):
            ang=tau*r.random()
            h=r.uniform(.014,.063)
            t=Vector((cos(ang),sin(ang),0))
            w=Vector((sin(ang),-cos(ang),0))*r.uniform(.0013,.0036)
            root=a+t*r.uniform(.01,.037);u=root+t*.142*h+Vector((0,0,h*.66))
            v=root+t*.384*h+Vector((0,0,h))
            q.add([root-w,root+w,u+w*.72,u-w*.72,v],[(0,1,2,3),(2,4,3)],r.choice(colours))
    q.end('天佑会堂 · 碑前草丝').parent=o

def build():
    b=O['外壳 · 天佑会堂']
    if b.get('庭前补铺'):return
    group('A1 | 天佑会堂 · 散场')
    stone(b);garden(O['詹天佑青铜像 | 本体'])
    skirt(b);casting(O['詹天佑青铜像 | 本体']);reflect(b)
    b['庭前补铺']=True

def skirt(b):
    # These grass clusters were scattered from the original landscape triangles.
    A=b.matrix_world;L=A.inverted()
    found=[]
    for o in list(bpy.context.scene.objects):
        if not o.name.startswith('turf'):continue
        x,y,z=L@o.matrix_world.translation
        if 42.6<x<55.6 and -8.74<y<9.18:
            found.append((x,o))
    for i,(_,o) in enumerate(sorted(found)):
        o.location=A@Vector((48.73+2.21*i,-9.206-i*.88,0.))
    print('Remaining old turf re-sited',[(o.name,round(x,2))for x,o in found],flush=True)

def casting(o):
    # A static, lightly chased relief on the existing project statue. Work in
    # the coordinate system of the base mesh, independent of eye/camera position.
    bronze=age('天佑铜像 · 青铜包浆',['#8e704f','#584f40','#39423f','#29534c'],.422,.745,4.7,.0019,172,2.18)
    high=age('天佑铜像 · 棱脊抛光',['#a17a50','#7b6045','#69604d','#3b635d'],.348,.812,10.25,.0013,233,1.6)
    shadow=age('天佑铜像 · 铸缝积色',['#493f36','#342e29','#282824','#273835'],.542,.706,16.2,.00175,198)
    deep=age('天佑铜像 · 阴刻',['#332c27','#201d1b','#191916','#152a24'],.611,.63,22,.0021,121)
    # Narrow bands of oxide beneath hair and clothing seams catch skylight.
    o.data.materials[7]=o.data.materials[8]=bronze
    block=O['詹天佑铜像 | 礼服与铸纹']
    for i,m in enumerate(block.data.materials):
        block.data.materials[i]=high if '反复' in m.name else bronze
    def tint(m,c,mul):
        d=m.node_tree;p=next(p for p in d.nodes if p.type=='BSDF_PRINCIPLED')
        inp=p.inputs[c]
        if inp.is_linked:
            n=d.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY'
            n.location=p.location.x-294,p.location.y+312
            d.links.new(inp.links[0].from_socket,n.inputs[0])
            n.inputs[1].default_value=mul
            d.links.new(n.outputs[0],inp)
        else:inp.default_value=tuple(a*b for a,b in zip(inp.default_value,mul))+(1,)
        return p
    brass=o.data.materials[6].copy();o.data.materials[6]=brass
    brass.name='天佑铜像 · 署名黄铜板'
    brass_p=tint(brass,'Base Color',(.61,.687,.851))
    if not brass_p.inputs['Metallic'].is_linked:brass_p.inputs['Metallic'].default_value=.57
    if not brass_p.inputs['Roughness'].is_linked:brass_p.inputs['Roughness'].default_value=.393
    plinth=o.data.materials[4];p=tint(plinth,'Base Color',(.717,.756,.8));p.inputs['Roughness'].default_value=.616
    # The original GLB has a rounded cast with a shallow nose and moustache.
    # Model the chased area as one continuous bronze surface rather than a
    # series of separate strokes. Analytic displacements are specified in metres.
    import numpy as np
    q=Batch()
    nx,nz=137,168
    xs=np.linspace(-.142,.142,nx);zs=np.linspace(6.022,6.369,nz)
    X,Z=np.meshgrid(xs,zs)
    y=np.full(X.shape,.45)
    for a,z in enumerate(zs):
        for j,x in enumerate(xs):
            hit,co,_,idx=o.ray_cast((float(x),-.57,float(z)),(0,1,0),distance=.84)
            if hit and idx>=0 and o.data.polygons[idx].material_index==8:y[a,j]=co.y
    valid=(y<0)
    H=np.where(valid,y,.0)
    for i in range(6):
        H=(H*4+np.roll(H,1,0)+np.roll(H,-1,0)+np.roll(H,1,1)+np.roll(H,-1,1))*.125
    E=lambda x,s:np.exp(-np.square(x/s))
    def ease(x):
        t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
    x=np.abs(X)
    z=Z+.0065*X+.00045*np.sin(53.*X)
    edge=ease((.14-x)/.05)*ease((z-6.032)/.057)*ease((6.367-z)/.054)
    # slope of the bridge and upper orbit
    yb=6.247+.009*E(x-.073,.044)-.011*E(x-.135,.031)
    s1=.0064*E(x-.06,.1)*E(z-6.25,.061)
    relief=.0174+.0024*E(x,.072)+s1
    relief+=.0157*E(x-.068,.068)*E(z-yb,.017)
    relief+=.0026*E(x-.067,.044)*E(z-yb-.005,.0045)
    relief+=.0041*E(x,.025)*E(z-6.252,.03)-.0027*E(x-.015,.0049)*E(z-6.269,.017)
    relief-=.0147*E(x-.068,.047)*E(z-6.221,.019)
    # upper lid, inner/outer canthus and rounded lower rim
    u=(x-.068)/.039
    w=ease(1.61-1.48*np.abs(u))
    zu=6.219+.010*(1.-np.abs(u)**1.86)+.0026*u
    zd=6.218-.007*(1.-np.abs(u)**1.9)+.0026*u
    relief+=w*(.003*E(z-zu,.004)-.0041*E(z-zu+.0032,.0025)-.0043*E(z-zu-.006,.0027))
    relief+=w*(.0038*E(z-zd,.0039)-.0025*E(z-zd+.0053,.0031))
    relief+=.0064*E(x-.067,.026)*E(z-6.219,.012)-.0046*E(x-.064,.0055)*E(z-6.22,.0057)
    relief+=.0061*E(x-.086,.048)*E(z-6.19-.088*(x-.06),.022)
    relief-=.0036*E(x-.107,.02)*E(z-6.206-.174*(x-.081),.0025)
    # cheek bones and nostrils
    relief+=.0051*E(x-.096,.036)*E(z-6.166,.043)
    relief+=.0128*E(x,.019)*E(z-6.196,.052)
    relief+=.0076*E(x,.026)*E(z-6.179,.013)
    relief+=.0117*E(x-.026,.011)*E(z-6.17,.009)
    relief-=.0088*E(x-.019,.007)*E(z-6.165-.07*(x-.016),.0038)
    relief-=.0051*E(x-.033+.74*(z-6.17),.006)*E(z-6.147,.035)
    relief-=.004*E(x,.005)*E(z-6.149,.018)
    # mouth and jaw. The projecting metal moustache in the base mesh stays intact.
    zm=6.1155-.006*E(x-.056,.032)+.0022*E(x-.014,.009)
    relief-=.0041*E(x-.064,.009)*E(z-6.108,.012)
    relief+=.0049*E(x,.049)*E(z-zm-.005,.007)
    relief-=.0059*E(x,.05)*E(z-zm,.0025)
    relief+=.0059*E(x,.039)*E(z-zm+.0085,.007)
    relief-=.0044*E(x,.042)*E(z-6.093,.0085)
    relief+=.009*E(x,.054)*E(z-6.064,.024)
    for k in range(3):
        relief-=.0013*E(x,.092)*E(z-6.287-k*.012+.008*(x/.09)**2,.0024)
    # Subtle chisel flats. Blend into the existing cast at all four borders.
    relief+=.00057*(np.sin(X*143+3.1)*np.sin(Z*93)-.62*np.cos(z*69+X*180))
    T=np.where(valid,.98*y+.02*H,H)+.00012-edge*(relief+.00012)
    T+=(H-y)*edge*.81
    verts=np.stack((X,T,Z),axis=2).reshape(-1,3)
    faces=[];mats=[]
    for a in range(nz-1):
        for j in range(nx-1):
            if min(edge[a,j],edge[a+1,j],edge[a,j+1],edge[a+1,j+1])<.004:continue
            if max(H[a,j],H[a+1,j],H[a,j+1],H[a+1,j+1])>-.038:continue
            i=a*nx+j;faces.append((i,i+1,i+1+nx,i+nx))
            side=x[a,j];k=z[a,j]
            mat=bronze
            if w[a,j]>.1 and zd[a,j]-.001<k<zu[a,j]-.002:
                if (side-.064)**2+(k-6.22)**2<.000031:mat=shadow
            if side>.016 and abs(k-yb[a,j]-.004)<(.0052*math.exp(-((side-.067)/.049)**2)):mat=shadow
            if side<.048 and abs(k-zm[a,j])<.00148:mat=shadow
            mats.append(mat)
    q.add(verts,faces,bronze)
    for i,m in enumerate(mats):q.idx[i]=q.mats.setdefault(m,len(q.mats))
    q.sm.extend(range(len(faces)))
    q.p('詹天佑铜像 · 铸面',parent=o)
    # Combed-back hair, enamel band and sideburns. The surface wraps around
    # the sides of the crown. The chased strokes die away towards the parting.
    q=Batch();rows=35;segments=148;v=[];f=[]
    for j in range(segments):
        a=j/segments*tau
        z0=6.337+.014*math.sin(a*5+.16)-.142*min(1.,(a if a<pi else tau-a)**2/2.19)
        z0+=.014*math.sin(3*a+.03)
        for k in range(rows):
            t=k/(rows-1);z=z0+(6.418-z0)*t
            r=a+.284*sin(t*1.12)+.018*sin(7*a+t)
            u=Vector((sin(r),-cos(r),0));center=Vector((0,.092,z))
            hit,p,n,idx=o.ray_cast(center+.55*u,-u,distance=.55)
            if hit:
                length=(p-center).length
                d=.0051+.0016*sin(a*62+t*.92)+.0018*sin(a*29-t*2.3)+.0013*cos(a*39-t*.18)
                d*=min(1.,t*13,(1-t)*5.5)
                if k in (0,rows-1):d=-.0017
                v.append(center+u*(length+d))
            else:v.append(center)
    for j in range(segments):
        for k in range(rows-1):
            i=j*rows+k;other=((j+1)%segments)*rows+k
            if max((v[i]-v[other]).length,(v[i]-v[i+1]).length)>.041:continue
            f.append((i,other,other+1,i+1))
    q.add(v,f,shadow);q.sm.extend(range(len(f)))
    q.p('詹天佑铜像 · 铜发錾纹',parent=o)

def reflect(b):
    for j in (4,6):
        original=b.data.materials[j]
        m=original.copy();b.data.materials[j]=m
        m.name='天佑 · '+('侧面' if j==4 else '高窗')+'镀膜玻璃'
        p=next(a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
        p.inputs['Coat Weight'].default_value=.41
        p.inputs['Coat Roughness'].default_value=.062
        p.inputs['Specular IOR Level'].default_value=.716
        p.inputs['Metallic'].default_value=.36
        for k in m.node_tree.nodes:
            if k.type=='VECT_MATH' and '玻璃后方' in k.label:k.inputs[1].default_value=(1.18,1.91,2.57)if j==4 else (1.75,2.40,3.08)
            if k.type=='MATH' and k.operation=='MULTIPLY_ADD':
                k.inputs[1].default_value=.142;k.inputs[2].default_value=.012
