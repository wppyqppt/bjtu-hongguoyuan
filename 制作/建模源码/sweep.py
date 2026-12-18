"""Lens path clearance check against static meshes. BVH in object coordinates."""
import bpy,os,sys,math,time
sys.path.insert(0,os.getcwd())
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from edit import shots
s=bpy.context.scene
s.frame_set(97);bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
bvh={}
def cache(o):
    if o.data not in bvh:
        if len(o.data.polygons)==0:return None
        bvh[o.data]=BVHTree.FromObject(o,deps)
    return bvh[o.data]
def worldbox(o):
    p=[o.matrix_world @ Vector(k) for k in o.bound_box]
    return [min(k) for k in zip(*p)],[max(k) for k in zip(*p)]
boxes=[(o,*worldbox(o)) for o in s.objects if o.type=='MESH' and not o.hide_render and o.visible_camera and min(map(abs,o.scale))>1e-6]
print('OBJECTS',len(boxes),flush=True)
for marker in sorted(s.timeline_markers,key=lambda m:m.frame):
    i=int(marker.name[:2]);c=marker.camera
    if '--' in sys.argv and str(i) not in sys.argv[sys.argv.index('--')+1:]:continue
    rng=range(shots[i]['start'],shots[i]['end']+1)
    action=c.animation_data.action
    bag=action.layers[0].strips[0].channelbag(c.animation_data.action_slot)
    fs={k:[q for q in bag.fcurves if q.data_path==k] for k in ('location','rotation_euler')}
    from mathutils import Euler
    at=lambda k,f:[q.evaluate(f) for q in fs[k]]
    coords=[Vector(at('location',f)) for f in rng]
    dirs=[Euler(at('rotation_euler',f)).to_quaternion() @ Vector((0,0,-1)) for f in rng]
    a=[min(k) for k in zip(*coords)];b=[max(k) for k in zip(*coords)]
    D=4 if i not in [20,29,42] else .55
    hits=[]
    for o,lo,hi in boxes:
        if any(l>v+D or h<u-D for l,h,u,v in zip(lo,hi,a,b)):continue
        m=o.matrix_world.inverted_safe()
        rot=m.to_3x3()
        bv=cache(o)
        if not bv:continue
        for f,x,d in zip(rng,coords,dirs):
            origin=m@x;direction=rot@d
            hit=bv.ray_cast(origin,direction,D*direction.length)
            if hit[0] is not None:
                dist=(o.matrix_world@hit[0]-x).length
                hits.append((f,f'{o.name} {dist:.2f}'))
    if hits:print('HIT',i,len(hits),sorted(hits)[:3],sorted(hits)[-2:],flush=True)
print('END',flush=True)
