import bpy;bpy.context.preferences.view.language="en_US"
import os,bpy,math,random,glob
from math import pi,sin,cos
from mathutils import Vector
ROOT=os.path.dirname(os.path.realpath(__file__))
_active=None
def group(name):
    global _active
    _active=bpy.data.collections.get(name)
    if not _active:
        _active=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(_active)
    return _active
def linear(c):
    if not isinstance(c,str): return tuple(c[:3])+(1,)
    return tuple(((int(c.lstrip('#')[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(name,color,rough=.65,metal=0,noise=.12,scale=3,bump=.04,emit=0):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True
    c=linear(color);m.diffuse_color=c;m.roughness=rough;m.metallic=metal
    tree=m.node_tree;new=tree.nodes.new;link=tree.links.new;p=next(v for v in tree.nodes if v.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emit:
        p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=emit
    if noise:
        co=new('ShaderNodeTexCoord');co.location=(-1080,150)
        t=new('ShaderNodeTexNoise');t.location=(-870,150);t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=4
        link(co.outputs['Object'],t.inputs[0]);r=new('ShaderNodeValToRGB');r.location=(-630,245)
        for e,f,x in zip(r.color_ramp.elements,(-1,1),(.26,.74)):
            e.position=x;e.color=tuple(max(0,min(1,i*(1+f*noise))) for i in c[:3])+(1,)
        link(t.outputs[0],r.inputs[0]);link(r.outputs[0],p.inputs['Base Color'])
        if bump:
            b=new('ShaderNodeBump');b.location=(-350,-210);b.inputs['Strength'].default_value=min(1,bump*3);b.inputs['Distance'].default_value=.015
            link(t.outputs[0],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
    return m
def obj(name,data,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,data);(_active or bpy.context.scene.collection).objects.link(o)
    o.location=loc;o.rotation_euler=rot
    return o
def mesh(name,verts,faces,m):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
    if m:d.materials.append(m)
    return obj(name,d)
def _finish(o,loc,rot,bevel):
    o.location=loc;o.rotation_euler=rot
    if bevel:
        b=o.modifiers.new('柔化边缘','BEVEL');b.width=bevel;b.segments=2;b.harden_normals=True
    return o
def box(name,loc,dims,m,rot=(0,0,0),bevel=0):
    x,y,z=[i*.5 for i in dims]
    o=mesh(name,[(a,b,c) for c in (-z,z) for b in (-y,y) for a in (-x,x)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
    return _finish(o,loc,rot,bevel)
def cyl(name,loc,radius,depth,m,n=16,rot=(0,0,0),bevel=0):
    v=[(cos(2*pi*i/n)*radius,sin(2*pi*i/n)*radius,z) for z in (-depth*.5,depth*.5) for i in range(n)]
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
    return _finish(mesh(name,v,f,m),loc,rot,bevel)
def rod(name,a,b,radius,m,n=8):
    a,b=Vector(a),Vector(b);d=b-a
    return cyl(name,(a+b)*.5,radius,d.length,m,n,d.to_track_quat('Z','Y').to_euler())
def sphere(name,loc,radii,m,n=12):
    if isinstance(radii,(int,float)):radii=(radii,)*3
    x,y,z=radii;h=max(3,n//2)
    v=[(x*cos(i*2*pi/n)*sin(j*pi/h),y*sin(i*2*pi/n)*sin(j*pi/h),-z*cos(j*pi/h)) for j in range(1,h) for i in range(n)]+[(0,0,-z),(0,0,z)]
    f=[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n) for k in range(0,n*(h-2),n) for i in range(n)]
    for i in range(n):
        j=(i+1)%n;k=(h-2)*n;f.extend([(len(v)-2,j,i),(len(v)-1,k+i,k+j)])
    o=mesh(name,v,f,m);o.location=loc
    for p in o.data.polygons:p.use_smooth=True
    return o
_font=None
def label(name,text,loc,size,m,rot=(pi/2,0,0),depth=.01):
    global _font
    if not _font:
        paths=glob.glob('/System/Library/AssetsV2/*Font*/*/AssetData/Kai.ttf')
        _font=bpy.data.fonts.load(paths[0] if paths else '/System/Library/Fonts/STHeiti Medium.ttc')
    d=bpy.data.curves.new(name,'FONT');d.font=_font;d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=depth
    d.materials.append(m);return obj(name,d,loc,rot)
