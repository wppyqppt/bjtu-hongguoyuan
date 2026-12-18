"""Fractured stone dressing for the fixed C₂ exhibit, all coordinates in local metres.
Cut only faces tagged as legacy ballast on C₂.01. The rails and sleepers retain their
original vertices, shaders and transforms. Stones form a separate editable child.
"""
from math import cos,sin,pi,floor,exp,sqrt,hypot
import random,bpy,bmesh
from mathutils import Matrix
from collections import defaultdict

TRACK='C₂.01 | 762 mm 轨枕与道钉'
ROCK='C₂.01b | 破碎花岗岩 · 道砟'
TINT='矿物底色'
TAG='碎石 · 断面'
TOP=.072
EPS=.000028
TX=.964
TY=5.789
XWOOD=.795
YWOOD=.091
TIMBER=tuple(-5.42+i*.6375 for i in range(18))

def surface():
    name='机车展台 | 风化花岗岩 · 褐铁矿染'
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.diffuse_color=(.12,.105,.094,1)
    m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    L=tree.links.new
    def n(kind,x,y,label=''):
        a=tree.nodes.new('ShaderNode'+kind);a.location=x,y;a.label=label
        return a
    out=n('OutputMaterial',670,240)
    bs=n('BsdfPrincipled',363,240,'哑光石料')
    L(bs.outputs[0],out.inputs['Surface'])
    bs.inputs['IOR'].default_value=1.49
    vertex=n('VertexColor',-772,401,'矿物与背光')
    vertex.layer_name=TINT
    tc=n('TexCoord',-1120,-93)
    def noise(scale,detail,x,y,title):
        t=n('TexNoise',x,y,title)
        t.inputs['Scale'].default_value=scale
        t.inputs['Detail'].default_value=detail
        t.inputs['Roughness'].default_value=.653
        L(tc.outputs['Object'],t.inputs['Vector'])
        return t.outputs['Fac']
    a=noise(41.,3.15,-815,166,'长石暗带')
    b=noise(259.,2.7,-811,-177,'风化麻点')
    mix=n('MixRGB',-499,25,'断面晶粒')
    mix.inputs[0].default_value=.59;L(a,mix.inputs[1]);L(b,mix.inputs[2])
    cr=n('ValToRGB',-255,142,'岩脉明暗')
    cr.color_ramp.elements[0].position=.323
    cr.color_ramp.elements[0].color=(.368,.354,.34,1.)
    cr.color_ramp.elements[1].position=.69
    cr.color_ramp.elements[1].color=(1.59,1.61,1.65,1.)
    L(mix.outputs[0],cr.inputs[0])
    pigment=n('MixRGB',40,376,'微斑与包裹体')
    pigment.blend_type='MULTIPLY';pigment.inputs[0].default_value=1.
    L(vertex.outputs[0],pigment.inputs[1]);L(cr.outputs[0],pigment.inputs[2])
    L(pigment.outputs[0],bs.inputs['Base Color'])
    r=n('MapRange',-135,-171,'落尘粗糙度')
    r.inputs[1].default_value=.23;r.inputs[2].default_value=.74
    r.inputs[3].default_value=.925;r.inputs[4].default_value=.584
    L(a,r.inputs[0]);L(r.outputs[0],bs.inputs['Roughness'])
    bump=n('Bump',124,-212,'岩面蚀孔')
    bump.inputs['Distance'].default_value=.00148
    bump.inputs['Strength'].default_value=.465;L(b,bump.inputs['Height']);L(bump.outputs[0],bs.inputs['Normal'])
    return m

def clip(poly,a,b,lim):
    if not poly:return []
    def side(k):return a*k[0]+b*k[1]-lim
    i=poly[-1];s=side(i);result=[]
    for j in poly:
        t=side(j)
        if (s>0)!=(t>0):
            f=s/(s-t)
            result.append((i[0]+(j[0]-i[0])*f,i[1]+(j[1]-i[1])*f))
        if t<=0:result.append(j)
        s=t;i=j
    return result

def scatter(rng):
    # Random, locally graded Voronoi cells clipped to the sleepers, ends and shoulders.
    # Clipped cells are shrunk before cutting. Disjoint planar footprints also
    # prevent interpenetration at sharp ridges or at the base of adjacent stones.
    R=rng.uniform
    h=.084;grid=defaultdict(list);seeds=[]
    for j in range(28600):
        x=R(-TX,TX);y=R(-TY,TY)
        if abs(x)<XWOOD+.004 and min(abs(y-d)for d in TIMBER)<YWOOD+.004:continue
        i,k=floor(x/h),floor(y/h)
        factor=.95+.105*sin(5.65*x+1.28*y)*sin(9.6*y-.13)
        spacing=(R(.028,.051) if j<16600 else R(.016,.034))*factor
        if any((x-a)**2+(y-b)**2<(spacing*.55+q*.45)**2
                for p in (i-1,i,i+1) for t in (k-1,k,k+1) for a,b,q in grid.get((p,t),())):continue
        grid[i,k].append((x,y,spacing));seeds.append((x,y,spacing))
    for x,y,q in seeds:
        i,k=floor(x/h),floor(y/h)
        left=max(-TX,x-.071);right=min(TX,x+.071)
        low=max(-TY,y-.071);high=min(TY,y+.071)
        z=min(TIMBER,key=lambda a:abs(a-y))
        if abs(x)<XWOOD+.0715 and abs(y-z)<YWOOD+.0715:
            if abs(x)-XWOOD>abs(y-z)-YWOOD:
                if x>0:left=max(left,XWOOD+.00046)
                else:right=min(right,-XWOOD-.00046)
            elif y>z:low=max(low,z+YWOOD+.00046)
            else:high=min(high,z-YWOOD-.00046)
        polygon=[(left,low),(right,low),(right,high),(left,high)]
        near=[]
        for a in range(i-3,i+4):
            for b in range(k-3,k+4):
                for u,v,rad in grid.get((a,b),()):
                    d=(x-u)**2+(y-v)**2
                    if 0<d<.203**2:near.append((d,u-x,v-y))
        r2=.071**2*2
        for d,u,v in sorted(near):
            if d>=4*r2:break
            polygon=clip(polygon,u,v,u*x+v*y+d*.5)
            r2=max((px-x)**2+(py-y)**2 for px,py in polygon)
        # Avoid thin slivers produced when four seeds almost meet.
        ring=[]
        for a,b in polygon:
            if not ring or (a-ring[-1][0])**2+(b-ring[-1][1])**2>.0028**2:ring.append((a,b))
        if len(ring)>3 and hypot(ring[0][0]-ring[-1][0],ring[0][1]-ring[-1][1])<.0028:ring.pop()
        if len(ring)<3:continue
        area=sum((a-x)*(d-y)-(b-y)*(c-x)for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))*.5
        if area<.000072:continue
        yield x,y,ring,area

def render_rock():
    rng=random.Random(7621321)
    R=rng.uniform;choose=rng.choice
    vs=[];fs=[];colors=[];stone_count=0;covered=0.
    # Charcoal, cool grey, old iron stain, occasional quartz-rich stone.
    palette=[(.046,.046,.047),(.065,.058,.051),(.072,.067,.066),(.078,.083,.088),
             (.092,.087,.081),(.106,.089,.073),(.128,.119,.104),(.169,.151,.131)]
    for x,y,polygon,area in scatter(rng):
        n=len(polygon);base=len(vs)
        dx=sum(a for a,b in polygon)/n;dy=sum(b for a,b in polygon)/n
        width=sqrt(area)
        p=R(0,pi*2);c=cos(p);s=sin(p)
        radial=R(.862,.991)
        slope=R(.16,.48)
        high=min(.068,max(.008,width*R(.56,1.15)))*(.953+.047*sin(y*6.64+x*4.))
        high*=min(1.,.6+(.962-abs(x))*4.3)
        high*=min(1.,.58+(5.79-abs(y))*4.65)
        edge=min(abs(y-z)-YWOOD if abs(x)<XWOOD else max(abs(x)-XWOOD,abs(y-z)-YWOOD) for z in TIMBER)
        stain=1-.234*exp(-max(0.,edge)*29.)
        shade=(.90+.13*sin(7.2*x+1.59*y)*sin(y*4.44-.61))*R(.88,1.18)*stain
        tone=choose(palette)
        def vert(px,py,h,value):
            vs.append((px,py,TOP+EPS+h))
            f=value*shade
            colors.extend((tone[0]*f,tone[1]*f,tone[2]*f,1.))
        verts=[];angles=[]
        for a,b in polygon:
            factor=radial*R(.938,1.)
            u=(a-dx)*factor;v=(b-dy)*factor
            verts.append((u,v))
            angles.append(min(.5,max(-.5,(c*u+s*v)/width)))
        covered+=.5*sum(u*w-v*t for (u,v),(t,w)in zip(verts,verts[1:]+verts[:1]))
        # A receding foot, jagged arris and oblique, split upper plane.
        for j,(u,v) in enumerate(verts):
            f=R(.55,.948)
            vert(dx+f*u,dy+f*v,0.,.34)
        for j,(u,v) in enumerate(verts):
            f=R(.16,.59)+.22*angles[j]
            vert(dx+u,dy+v,high*f,.71+f*.44)
        shoulder=R(.43,.855)
        for j,(u,v) in enumerate(verts):
            f=R(.66,1.)*shoulder
            g=R(.676,.90)+slope*.69*angles[j]
            vert(dx+u*f,dy+v*f,high*max(.603,min(.982,g)),R(.936,1.134))
        vert(dx,dy,high,R(.96,1.091))
        fs.append(tuple(base+j for j in reversed(range(n))))
        for j in range(n):
            a=base+j;b=base+(j+1)%n
            for d in (0,n):
                i=a+d;k=b+d
                if rng.random()<.5:fs.extend(((i,k,k+n),(i,k+n,i+n)))
                else:fs.extend(((i,k,i+n),(i+n,k,k+n)))
            fs.append((a+2*n,b+2*n,base+3*n))
        stone_count+=1
    return vs,fs,colors,stone_count,covered

def build():
    s=bpy.context.scene
    o=s.objects[TRACK]
    if ROCK in s.objects:
        result=s.objects[ROCK];assert result.parent==o;return result
    assert o.type=='MESH' and o.data.users==1 and not o.modifiers
    me=o.data
    mats=[i for i,m in enumerate(me.materials)if '道床 | 碎石' in m.name]
    assert len(mats)==6 and len(me.vertices)==18970 and len(me.polygons)==11574
    remove=set(i for p in me.polygons if p.material_index in mats for i in p.vertices)
    assert remove==set(range(2240,18970))
    assert not any(i in remove for p in me.polygons if p.material_index not in mats for i in p.vertices)
    verts,faces,tints,count,cover=render_rock()
    assert 5000<count<17000 and len(verts)<330000
    assert min(z for x,y,z in verts)>=TOP and max(z for x,y,z in verts)<.146
    rocks=bpy.data.meshes.new(ROCK)
    rocks.from_pydata(verts,[],faces)
    rocks.materials.append(surface())
    attr=rocks.color_attributes.new(name=TINT,type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',tints)
    rocks.update()
    child=bpy.data.objects.new(ROCK,rocks)
    for c in o.users_collection:c.objects.link(child)
    child.parent=o;child.matrix_parent_inverse=Matrix.Identity(4)
    child['道砟块数']=count
    child['铺面面积 m²']=round(cover,6)
    child['原位置']='C₂.01 展轨局部坐标。石料形态、铺设密度和风化色依据展台功能推定。'
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in remove],context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    assert len(me.vertices)==2240 and len(me.polygons)==1536
    print('GRAVEL',count,len(verts),len(faces),'area',cover,flush=True)
    return child
