from photo import *
from edit import shots
from mathutils import Euler
def shot(i,a,b,t,u,lens=40,ap=5.6,offset=(0,0,0),focus=None,bow=0):
    s=bpy.context.scene;data=shots[i];name=f"{i:02}  {data['name']}"
    group('CAM | '+('室内' if data['indoor'] else '外景'))
    a,b,t,u=[Vector(j)+Vector(offset) for j in (a,b,t,u)]
    c=optics(name,a,t,lens,ap)
    mark=s.timeline_markers.new(name,frame=data['start']);mark.camera=c
    prev=c.rotation_euler.copy()
    for f in range(data['start'],data['end']+1):
        x=(f-data['start'])/(data['end']-data['start'])
        x=.72*x+.28*x*x*(3-2*x)
        c.location=a.lerp(b,x)+Vector((0,0,bow*4*x*(1-x)))
        v=t.lerp(u,x)-c.location
        c.rotation_euler=v.to_track_quat('-Z','Y').to_euler('XYZ',prev);prev=c.rotation_euler.copy()
        c.data.dof.focus_distance=v.length if focus is None else focus[0]*(1-x)+focus[1]*x
        for k in ('location','rotation_euler'):c.keyframe_insert(k,frame=f)
        if ap:c.data.dof.keyframe_insert('focus_distance',frame=f)
    c['shot']=i;return c
