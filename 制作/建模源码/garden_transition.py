"""Fine edge growth in Fanghua Garden, in the metric coordinates of the campus.

The grass material and original tuft and fan profiles belong to meadow.py.
Only the 学海 foreground gets softer low-growing rims.  No global change to the
shared mesh library, existing material slots, light settings or animation.
"""
from math import cos, sin, pi

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PATCH = '芳华园 · 疏草与留茬'
LEAVES = '芳华园 · 草间落叶'
STONE = '學海 · 石屏与抱鼓石'
LAWN = '地表 · 秋色'
SEED = 1896031


def ease(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3.-2.*x)


def blade_coordinates(mesh):
    xyz = np.empty(len(mesh.vertices)*3, 'f')
    mesh.vertices.foreach_get('co', xyz)
    assert xyz.size == 200*4*5*3
    return xyz.reshape(-1, 5, 3)


def soften(mesh):
    """Keep the existing central growth and taper the last third irregularly."""
    xyz = blade_coordinates(mesh)
    x, y = np.mean(xyz[:, :2, :2], axis=1).T
    theta = np.arctan2(y, x)
    r = np.hypot(x, y)
    ripple = .062*np.sin(theta*3+.2) + .046*np.sin(theta*7-2.) + .027*np.cos(theta*12.)
    outer = ease((r+ripple-.48)/.577)
    root = xyz[:, 0, 2:3].copy()
    xyz[:, :, 2] = root + (xyz[:, :, 2]-root)*(.934-.595*outer[:, None])
    width = (xyz[:, 1, :2]-xyz[:, 0, :2])*(.052+.090*outer[:, None])
    xyz[:, 0, :2] += width
    xyz[:, 1, :2] -= width
    xyz[:, 2, :2] -= width
    xyz[:, 4, :2] += width
    data = mesh.copy()
    data.name = '芳华园 · 留茬 · '+mesh.name
    data.vertices.foreach_set('co', xyz.ravel())
    data.update()
    return data


def margin(x, y):
    # Length along and perpendicular to the lawn strip. Fade to zero well
    # inside the back path and before the grassy edge of the southern walk.
    dx, dy = x-36.45, y+53.63
    u, v = .76*dx-.65*dy, .65*dx+.76*dy
    return np.minimum(np.minimum(u+4.45, 16.88-u), 11.69-.081*u-abs(v))


def mesh_object(name,col,origin,vertices,faces,materials,indices):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vertices, [], faces)
    for m in materials:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', np.asarray(indices, 'i'))
    me.update()
    o = bpy.data.objects.new(name,me)
    col.objects.link(o)
    o.location = origin
    return o


def guards(objects):
    """Geometric masks on the actual planted surface and adjoining paths."""
    ground = objects[LAWN]
    assert ground.matrix_world.is_identity and not ground.modifiers
    def tree(obj):
        assert obj.matrix_world.is_identity
        d=obj.data
        return BVHTree.FromPolygons([v.co for v in d.vertices],
                                    [tuple(p.vertices) for p in d.polygons])
    turf = tree(ground)
    walks = [tree(objects[n]) for n in ('林间径', '校园道路', '行人区', '广场')]
    local = objects[STONE].matrix_world.inverted()
    trees = [(o.matrix_world.translation.x,o.matrix_world.translation.y)
             for o in bpy.data.collections['林 | 乔木'].objects
             if 22<o.matrix_world.translation.x<57 and -71<o.matrix_world.translation.y<-38]
    def ok(x,y,r):
        # Reject so much as a blade tip in the monument's footprint or paving.
        p = Vector((x,y,0.))
        q = local@p
        if abs(q.x) < 1.264+r and abs(q.y) < .457+r:
            return False
        if any((x-tx)**2+(y-ty)**2 < (r+.183)**2 for tx,ty in trees):
            return False
        hit = turf.ray_cast((x,y,.2),(0,0,-1),.4)[0]
        if hit is None or abs(hit.z)>1.e-5:
            return False
        return not any(w.find_nearest(p,r+.035)[0] is not None for w in walks)
    return ok


def distribution(rng, patches, ok):
    # One jittered root per 12.8 cm cell before thinning. The feathering follows
    # irregular margins of existing plants rather than a new grid of circles.
    x,y = np.mgrid[24.:56.:.128, -70.:-39.:.128]
    x=x.ravel()+rng.uniform(-.059,.059,x.size)
    y=y.ravel()+rng.uniform(-.059,.059,y.size)
    good=margin(x,y)>0
    x,y=x[good],y[good]
    rim = np.zeros(len(x))
    centre = rim.copy()
    for px,py,r in patches:
        k=(abs(x-px)<r+1.15)&(abs(y-py)<r+1.15)
        d=np.hypot(x[k]-px,y[k]-py)
        edge=d-r+.087*np.sin(2.56*x[k]+.962*y[k])+.13*np.cos(3.5*y[k]-1.54*x[k])
        rim[k] = np.maximum(rim[k], np.exp(-((edge-.137)/.425)**2))
        centre[k] = np.maximum(centre[k], ease((r-d)/.432))
    # Narrow, meandering band of worn grass on the approach to the monument.
    u,v=.76*(x-36.45)-.65*(y+53.63),.65*(x-36.45)+.76*(y+53.63)
    worn = np.exp(-((v-.43*np.sin(.52*u)-.35)/.667)**2)*ease(u/3.)
    patch = (.5+.19*np.cos(1.72*x+1.3*y)+.16*np.cos(5.7*y-.42*x)
             +.15*np.sin(3.54*x-2.51*y))
    density = (.084+.29*patch+.431*rim)*(1.-.92*centre)*(1.-.679*worn)
    density *= ease(margin(x,y)/1.68)
    k=np.where(density>rng.random(len(x)))[0]
    result=[]
    for j in k:
        if ok(x[j],y[j],.108):
            size=(.025+.018*patch[j]+.028*rim[j])*(1.-.42*worn[j])
            result.append((x[j],y[j],size,rim[j]))
    return result


def sprouts(points,rng,col,origin):
    # Reuse the same two-facet blades and their colour assignments, drawing
    # a fresh root angle, bend, width and height for each individual tiller.
    ref = bpy.data.meshes['turf0']
    inputs=blade_coordinates(ref)
    crops=np.asarray(points)
    repeats=rng.choice([2,3,4],size=len(crops),p=(.27,.57,.16))
    cells=np.repeat(crops,repeats,axis=0)
    count=len(cells)
    pick=rng.integers(0,len(inputs),size=count)
    sample=inputs[pick].astype('d')
    root=sample[:, :2].mean(axis=1)
    h=cells[:,2]*rng.uniform(.61,1.18,count)
    h=np.clip(h,.014,.083)
    tilt=sample[:,3,:2]-root[:,:2]
    seedtheta=np.arctan2(tilt[:,1],tilt[:,0])
    theta=rng.uniform(-pi,pi,count)
    # Moderate common eastward lean, strongest in the shorter, brushed areas.
    wind=.0062+.004*np.sin(.62*cells[:,1]+.21*cells[:,0])
    angle=theta-seedtheta
    ca,sa=np.cos(angle),np.sin(angle)
    u=sample[:,:,:2]-root[:,None,:2]
    vx=u[:,:,0].copy()
    vy=u[:,:,1].copy()
    factor=np.clip(h/(sample[:,3,2]-root[:,2]),.43,.88)
    mag=np.max(np.hypot(vx,vy),axis=1)
    factor=np.minimum(.061/(mag+1.e-6),factor)
    x,y=cells[:,0]-origin.x,cells[:,1]-origin.y
    offset=rng.uniform(-.012,.012,(2,count))
    base=(sample[:,:,2]-root[:,2:3])/(sample[:,3:4,2]-root[:,2:3])
    sample[:,:,0]=(x+offset[0])[:,None]+factor[:,None]*(ca[:,None]*vx-sa[:,None]*vy)+wind[:,None]*base**2
    sample[:,:,1]=(y+offset[1])[:,None]+factor[:,None]*(sa[:,None]*vx+ca[:,None]*vy)
    sample[:,:,2]=-.0013+h[:,None]*base
    # Skip the few very horizontal templates bending past their nominal tip.
    inside=(np.max(np.hypot(sample[:,:,0]-x[:,None],sample[:,:,1]-y[:,None]),axis=1)<.099)
    sample=sample[inside]
    palette = np.empty(len(ref.polygons), 'i')
    ref.polygons.foreach_get('material_index',palette)
    slots=palette.reshape(-1,2)[pick[inside]].ravel()
    faces=[]
    for i in range(0,5*len(sample),5):
        faces.extend(((i,i+1,i+2,i+4),(i+2,i+3,i+4)))
    o=mesh_object(PATCH,col,origin,sample.reshape(-1,3).tolist(),faces,ref.materials,slots)
    o['短草丛数']=len(crops)
    o['草叶数']=len(sample)
    o['种子']=SEED
    o['地表']=LAWN
    return o


def scatter(points,rng,col,origin):
    """A light drift of single, ground-hugging fans, using the meadow templates."""
    ref=bpy.data.meshes['leaf0']
    src=np.asarray([tuple(v.co)for v in ref.vertices],dtype='d').reshape(-1,14,3)
    faces=[];verts=[];slots=[]
    shape=[tuple(p.vertices) for p in ref.polygons[:10]]
    candidates = np.asarray(points)
    x,y=candidates[:,0],candidates[:,1]
    # Shallow drifts in the lee of the shrubs. Sparse enough to see individual
    # uneven fans, with most leaves away from the sightline to the lettering.
    d=np.hypot(x-36.45,y+53.63)
    alignment=np.cos(.914*x+1.48*y+.32*np.sin(1.67*y))
    weight=(.45+np.maximum(0,alignment)**4*2.7)*np.clip((d-1.65)/2.4,0.,1.)
    idx=rng.choice(len(points),size=89,replace=False,p=weight/weight.sum())
    for k in idx:
        x,y,h,_=points[k]
        if any((x-origin.x-p[0])**2+(y-origin.y-p[1])**2<.143**2 for p in verts[::14]):
            continue
        n=int(rng.integers(0,len(src)))
        v=src[n].copy()
        v-=v[0].copy()
        a=rng.uniform(-pi,pi)
        scale=rng.uniform(.47,.79)
        dx=(v[:,0]*cos(a)-v[:,1]*sin(a))*scale
        dy=(v[:,0]*sin(a)+v[:,1]*cos(a))*scale
        if np.max(np.hypot(dx,dy))>.096:continue
        # The petiole touches the soil; the blade arches just above the stubble.
        z=(v[:,2]-v[:,2].min())*scale+np.hypot(dx,dy)*rng.uniform(.051,.161)
        z-=z.min()
        fan=np.column_stack((dx+x-origin.x,dy+y-origin.y,z))
        i=len(verts)
        verts.extend(fan.tolist())
        faces.extend(tuple(i+j for j in f) for f in shape)
        slots.extend([ref.polygons[n*10].material_index]*len(shape))
    o=mesh_object(LEAVES,col,origin,verts,faces,ref.materials,slots)
    o['叶数']=len(verts)//14
    o['种子']=SEED
    return o


def edge_clip(obj,source,guard):
    """Remove complete blades from an instance that borders a hard surface."""
    db=blade_coordinates(source)
    m=np.asarray(obj.matrix_world,dtype='d')
    coords=db[:,:,:2]@m[:2,:2].T + m[:2,3]
    K=coords[:,:2,:].mean(axis=1)
    radius=np.linalg.norm(coords-K[:,None,:],axis=2).max(axis=1)
    keep=np.array([guard(point[0],point[1],d+.002) for point,d in zip(K,radius)])
    if keep.all():
        return source
    if not keep.any():
        raise ValueError('Check grass placement: '+obj.name)
    idx=np.empty(len(source.polygons), 'i')
    source.polygons.foreach_get('material_index',idx)
    faces=[]
    for i in range(0,int(keep.sum())*5,5):
        faces.extend(((i,i+1,i+2,i+4),(i+2,i+3,i+4)))
    m=bpy.data.meshes.new('芳华园 · 避让 · '+obj.name)
    m.from_pydata(db[keep].reshape(-1,3).tolist(),[],faces)
    for mat in source.materials:
        m.materials.append(mat)
    m.polygons.foreach_set('material_index',idx.reshape(-1,2)[keep].ravel())
    m.update()
    return m


def build():
    objs=bpy.context.scene.objects
    if PATCH in objs:
        return objs[PATCH]
    stone=objs[STONE]
    origin=stone.matrix_world.translation.copy()
    assert (origin-Vector((36.45,-53.63,0.))).length<.003
    collection=bpy.data.collections['F | 芳华园 · 學海']
    rng=np.random.default_rng(SEED)
    ok=guards(objs)
    lib={};patches=[];plan=[];ncut=0
    for ob in sorted((v for v in objs if v.type=='MESH' and v.data.name.startswith('turf')),
                     key=lambda q:q.name):
        x,y,z=ob.matrix_world.translation
        if not (22<x<57 and -72<y<-36 and margin(x,y)>-.37):
            continue
        assert abs(z)<1.e-4 and len(ob.modifiers)==0
        if ob.data not in lib:
            lib[ob.data]=soften(ob.data)
        alt=lib[ob.data]
        r=max(ob.scale.x,ob.scale.y)
        if not ok(x,y,1.16*r):
            alt=edge_clip(ob,alt,ok)
            ncut+=int(alt is not lib[ob.data])
        patches.append((x,y,r))
        plan.append((ob,alt))
    points=distribution(rng,patches,ok)
    new=sprouts(points,rng,collection,origin)
    dry=scatter(points,rng,collection,origin)
    for ob,data in plan:
        ob['原草叶网格']=ob.data.name
        ob.data=data
    new['柔边草团']=len(plan)
    new['裁边草团']=ncut
    new['备注']='草地边界取自当前网格。仅局部实例改用留茬副本，原网格名称记录在各对象上。'
    print('FANGHUA',dict(tufts=len(plan),trimmed=ncut,blades=new['草叶数'],
                          fans=dry['叶数'],new_faces=len(dry.data.polygons)+len(new.data.polygons)),flush=True)
    return new
