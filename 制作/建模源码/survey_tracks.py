"""Recover every exposure's actual XYZ and rotation, and horizontal cuts through the eight sets.
Run with the saved master. The exported survey contains numeric planar paths only.
"""
from pathlib import Path
import bpy,os,sys,json,math
import numpy as np
from mathutils import Vector,Euler
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from edit import shots
s=bpy.context.scene
folder=root/'_archive'/'portolan';folder.mkdir(exist_ok=True)
tracks={}
def channels(obj):
    a=obj.animation_data
    if not a or not a.action:return {}
    bag=a.action.layers[0].strips[0].channelbag(a.action_slot)
    return {(v.data_path,v.array_index):v for v in bag.fcurves}
def key(ch,prop,base,f):
    return [ch[(prop,k)].evaluate(f) if (prop,k)in ch else v for k,v in enumerate(base)]
def tracks_crosscheck():
    # Verify against the camera report made from this edition in verify_master.py.
    interim='proof' in bpy.data.filepath or s.get('版本','').startswith('三维摄影工作版')
    base=root/('_archive/camera_check' if interim else 'sources')
    ref=json.loads((base/'camera_report.json').read_text())
    for shot in ref['cuts']:
        n=shot['shot'];c=next(t.camera for t in s.timeline_markers if t.frame==shot['start'])
        assert not c.parent and len(c.constraints)==0
        cb,db=channels(c),channels(c.data)
        a=[]
        for f in range(shot['start'],shot['end']+1):
            v=Vector(key(cb,'location',c.location,f))
            v+=Vector(key(cb,'delta_location',c.delta_location,f))
            w=Euler(key(cb,'delta_rotation_euler',c.delta_rotation_euler,f),c.rotation_mode).to_quaternion()@Euler(key(cb,'rotation_euler',c.rotation_euler,f),c.rotation_mode).to_quaternion()@Vector((0.,0.,-1.))
            d=key(db,'dof.focus_distance',[c.data.dof.focus_distance],f)[0]
            q=v+d*w
            a.append([round(float(v),4)for v in (*v,*q)])
        for point in shot['poses']:
            assert np.allclose(a[point['frame']-shot['start']],point['position_m']+point['focal_plane_center_m'],atol=.002),(n,point['frame'])
        tracks[n]=a
    assert sum(map(len,tracks.values()))==3576
    (root/'sources/flightpaths.json').write_text(json.dumps(tracks,separators=(',',':')))
    print('TRACKS 3576 MATCHED',flush=True)
def slice_mesh(o):
    m=o.data;mat=np.array(o.matrix_world)
    m.calc_loop_triangles()
    t=np.empty(len(m.loop_triangles)*3,dtype='i');m.loop_triangles.foreach_get('vertices',t)
    xyz=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',xyz)
    v=xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    if not len(v) or not len(t):return
    center=round(float(v[:,0].mean())/80)
    if center<0 or center>=8 or v[:,1].mean()>-3100:return
    v[:,0]-=80*center;v[:,1]+=3200
    pts=v[t.reshape(-1,3)]
    low=pts[:,:,2].min(1);high=pts[:,:,2].max(1)
    # Render horizontal traces only, the visible surfaces of the floor and furnishings.
    planes=(.012,.165,.37,.748,1.115,1.572,2.225,2.896,3.175)
    result=[]
    for k,h in enumerate(planes):
        u=pts[(low<h)&(high>=h)]
        if not len(u):continue
        left=u.reshape(-1,3);right=u[:,[1,2,0]].reshape(-1,3)
        good=(left[:,2]<h)!=(right[:,2]<h)
        left=left[good];right=right[good];b=right-left
        ab=(left[:,:2]+b[:,:2]*((h-left[:,2])/b[:,2])[:,None]).reshape(-1,2,2)
        a=np.sqrt(np.sum((ab[:,0]-ab[:,1])**2,1))
        ab=ab[a>.012]
        if len(ab):result.append(np.c_[np.full(len(ab),k),ab.reshape(-1,4)])
    if result:
        sets[center].extend(result)
    if '围护' in o.name:
        sizes[center]=[float(j)for j in (*v[:,:2].min(0),*v[:,:2].max(0))]
tracks_crosscheck()
sets={k:[]for k in range(8)};sizes={}
for ob in s.objects:
    if ob.type=='MESH' and ob.matrix_world.translation.y<-3100 and not ob.hide_render:slice_mesh(ob)
for k,arr in sets.items():
    assert arr and k in sizes,k
    np.save(folder/f'set{k}.npy',np.concatenate(arr).astype('f'))
    print('CROSS SECTION',k,len(arr),sizes[k],flush=True)
(folder/'bounds.json').write_text(json.dumps(sizes))
