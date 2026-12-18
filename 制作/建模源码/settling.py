"""Set rolling leaves onto their support after the final yaw and pitch are keyed.
Work from Blender's evaluated world matrices, sorted by actual landing order.
Retain both ends of the original horizontal trajectory and the contact time.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from autumnfinish import fcurves,Z

FLOOR=('地表 · 秋色','校园道路','行人区','路缘石 · 岗岩','斑马线 · 车道漆 · 排水箅','林间径','广场','思源草坪')

def surfaces(s):
    dg=bpy.context.evaluated_depsgraph_get()
    base=[]
    for name in FLOOR:
        o=s.objects.get(name)
        if o:
            assert o.matrix_world.translation.length<1e-6
            base.append((BVHTree.FromObject(o,dg),name))
    def floor(p):
        top=Vector((p.x,p.y,.42))
        return max((hit.z,n) for bv,n in base if (hit:=bv.ray_cast(top,-Z,1.)[0]) is not None)
    return floor,base

def lines(o):
    if not o.animation_data:return None
    return next(c for c in fcurves(o) if c.data_path=='location' and c.array_index==2)
def when(o):
    c=lines(o)
    return -1 if c is None else round(c.keyframe_points[-2].co.x)
def settle(s,check=False):
    assert s.frame_current>=3290
    bpy.context.view_layer.update()
    ground,supports=surfaces(s)
    seq=sorted((o for o in s.objects if o.name.startswith('落叶 · 扇')),key=lambda o:(when(o),o.name))
    assert len(seq)==268
    placed=[];report=[]
    for o in seq:
        end=when(o)
        m=o.matrix_world.copy();at=m.translation
        assert o.parent is None and o.delta_location.length<1.e-7
        world=[m@v.co for v in o.data.vertices];faces=[tuple(p.vertices) for p in o.data.polygons]
        rad=max((v-at).xy.length for v in world)
        def pose(dz):
            pts=[p+dz*Z for p in world] if dz else world
            return BVHTree.FromPolygons(pts,faces),pts
        obj,_=pose(0.)
        # Preserve XY. The railings of the grate can touch a face between vertices.
        active=[(name,t,vs) for a,r,name,t,vs in placed if (a-at).xy.length<rad+r+.002]
        contact,base=max((q[0]-v.z,q[1]) for v in world if (q:=ground(v)))
        shift=contact+.00024
        for name,t,oth in active:
            d=max([hit.z-v.z for v in world if (hit:=t.ray_cast(v+.30*Z,-Z,.60)[0]) is not None]+
                  [v.z-hit.z for v in oth if (hit:=obj.ray_cast(v-.30*Z,Z,.60)[0]) is not None]+[-1.])
            if d+.00029>shift:shift,base=d+.00029,name
        new,built=pose(shift)
        def collisions(test):
            return [nm for nm,t,vs in active if test.overlap(t)]+[nm for t,nm in supports if test.overlap(t)]
        edge=None
        # Two crossing edges need not share a vertex. Locate the final touch
        # using vertical bisection, then leave the same small paper clearance.
        hits=collisions(new)
        if hits:
            lo=shift
            for _ in range(104):
                edge=hits[0];lo=shift
                shift+=.00009;hits=collisions(pose(shift)[0])
                if not hits:break
            assert not hits,o.name
            for _ in range(9):
                mid=(lo+shift)*.5
                if collisions(pose(mid)[0]):lo=mid
                else:shift=mid
            shift+=.00024
            base=edge
        if abs(shift)<.000025:shift=0.
        if check:assert not shift,(o.name,shift)
        elif shift and end==-1:
            o.location.z+=shift
            o['着地 · 高程修正 mm']=round(shift*1e3,5)
            o['着地 · 承托']=base
            if abs(shift)>.012:print('STATIC',o.name,base,at,shift,flush=True)
        elif shift:
            c=lines(o);points=c.keyframe_points
            assert all(p.co.x>=end for p in points[-2:]) and points[-3].co.x==end-2
            assert abs(points[-1].co.y-at.z)<.00001
            z=at.z+shift
            for key in points[-2:]:key.co.y=z
            points[-3].co.y=max(z+.0065,points[-3].co.y+.69*shift)
            for key in points[-3:]:key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
            c.update()
            o['着地 · 高程修正 mm']=round(shift*1e3,5)
            o['着地 · 承托']=base

        obj,rep=pose(shift)
        assert not any(obj.overlap(t)for n,t,vs in active),('overlap',o.name)
        assert not any(obj.overlap(t)for t,n in supports),('ground',o.name)
        # Determine the lowest geometric clearance below either surface, including stacks.
        gaps=[(shift-contact,base if base in FLOOR else '路面')]
        if edge and edge in collisions(pose(shift-.000245)[0]):
            gaps.append((.00024,edge))
        for n,t,vs in active:
            lower=[d for v in rep if (d:=t.ray_cast(v,-Z,.08)[3]) is not None]
            lower.extend(d for v in vs if (d:=obj.ray_cast(v,Z,.08)[3]) is not None)
            if lower:gaps.append((min(lower),n))
        placed.append((at,rad,o.name,obj,rep))
        gap,name=min(gaps)
        assert .0001<gap<.001,(gap,o.name,edge,name)
        report.append(dict(leaf=o.name,touch=end,gap_mm=round(gap*1000,5),support=name,correction_mm=o.get('着地 · 高程修正 mm',0.)))
    print('SETTLE',len(seq),'dynamic',sum(q['touch']>=0 for q in report),'adjusted',sum(bool(q['correction_mm'])for q in report),'min/max',min(q['gap_mm']for q in report),max(q['gap_mm']for q in report),'static over 1mm',sum(q['touch']==-1 and q['gap_mm']>1 for q in report),flush=True)
    return report
