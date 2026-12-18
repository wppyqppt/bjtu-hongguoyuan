"""Micro-blocking at the library square and in front of the auditorium.
Character topology, key poses, view and speed remain independent of this staging.
"""
import bpy,math
from mathutils import Vector
TAG='通行 · 位置复核'
STEPS={
    '08 | 步行': (2.042,-.84,0.),
    '08 | 步行.001': (2.042,-.84,0.),
    '08 | 步行.002': (math.cos(2.658)*5.94,math.sin(2.658)*5.94,0.),
    '24 | 步行': (0.,0.,-.006393),
}
def build():
    s=bpy.context.scene
    for k,d in STEPS.items():
        o=s.objects[k]
        if TAG in o:
            assert (o.delta_location-Vector(o[TAG])-Vector(d)).length<1e-5
            continue
        assert not o.parent
        ad=o.animation_data
        assert all(x.data_path!='delta_location' for x in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves)
        o[TAG]=list(o.delta_location)
        o.delta_location+=Vector(d)
        if k.startswith('08'):_step_height(o)
        o['走位说明']='避让茅以升坐像铭牌和路缘石。' if k.startswith('08') else '鞋底与广场石材贴合。'
    return sorted(STEPS)

def _step_height(o):
    # Support point on the 3.8 mm brass grid. Sole checks are against the actual
    # metal strips. Look two shutter widths ahead for a gentle lift past the lip.
    from mathutils import Vector as V
    from passage import curves
    import numpy as np
    mat=np.asarray(o.matrix_world.to_3x3())
    coords=[]
    for shape in o.data.shape_keys.key_blocks:
        p=np.empty(3*len(shape.data),'f')
        shape.data.foreach_get('co',p)
        coords.append(p.reshape(-1,3)@mat.T)
    bank=np.stack(coords);bank=bank[:,bank[:,:,2].min(0)<.01,:]
    q=bpy.context.scene.objects['馆前广场 · 嵌条']
    inv=q.matrix_world.inverted_safe();d=inv.to_3x3()@V((0,0,-1))
    keys=sorted([a for a in curves(o) if a.data_path=='location'],key=lambda a:a.array_index)
    assert len(keys)==3 and all(abs(p.co.y)<.0001 for p in keys[2].keyframe_points)
    frames=np.arange(599.,698.1,.25);err=[]
    for time in frames:
        root=np.array([keys[j].evaluate(float(time))+o.delta_location[j] for j in range(3)])
        t=((time-599.)%24)/2;k=int(t)
        xyz=bank[k]*(1-(t-k))+bank[k+1]*(t-k)+root
        gap=xyz[:,2].min()
        for x,y,z in xyz[xyz[:,2]<gap+.004]:
            yes,h,*_=q.ray_cast(inv@V((x,y,.024)),d,distance=.033*d.length)
            if yes:gap=min(gap,z-(q.matrix_world@h).z)
        err.append(float(gap))
    exact=.00062-np.array(err)
    fit=np.maximum.reduce([exact,np.roll(exact,1),np.roll(exact,-1)])
    fit[0],fit[-1]=exact[0],exact[-1]
    # Three samples of anticipation lengthen the contact transition by 1.5 frames.
    fit=np.maximum(fit,np.convolve(fit,np.array([1,2,3,4,5,4,3,2,1])/25,mode='same'))
    # Keep the support foot within 2 mm of the new tread, including transfer at the grid.
    fit=np.clip(fit,exact,exact+.00135)
    # Compress non-changing spans, keep a constant base height on long flat sections.
    x=keys[2];x.keyframe_points.clear()
    for k,(f,v) in enumerate(zip(frames,fit)):
        if 0<k<len(fit)-1 and abs(fit[k-1]-v)<.00002 and abs(fit[k+1]-v)<.00002:continue
        y=x.keyframe_points.insert(float(f),float(v),options={'FAST'})
        y.interpolation='LINEAR'
    x.update()
    o['嵌条净高修正 mm']=[float(fit.min()*1000),float(fit.max()*1000)]
    print('STEP HEIGHT',o.name,len(x.keyframe_points),[round(t,3) for t in o['嵌条净高修正 mm']],flush=True)
