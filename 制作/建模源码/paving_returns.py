"""Close exposed 25 mm elevations around the actual sandstone paving surface.
Surfaces and ground stay unmodified. Build a separate, selectable curb face.
"""
import bpy
from collections import defaultdict
from mathutils import Vector as V
SOURCE='行人区'
EDGE='方砖步道 · 露明侧边'
MATERIAL='方砖 | 砂岩断面'
def perimeter(ob):
    edges=defaultdict(list);me=ob.data
    for face in me.polygons:
        pt=tuple(face.vertices)
        for a,b in zip(pt,pt[1:]+pt[:1]):edges[(min(a,b),max(a,b))].append((a,b))
    return [v[0] for v in edges.values() if len(v)==1]
def build():
 s=bpy.context.scene
 if EDGE in s.objects:return s.objects[EDGE]
 ob=s.objects[SOURCE];me=ob.data;rim=perimeter(ob)
 verts=[];faces=[];lookup={}
 def end(i):
    if i not in lookup:
        v=ob.matrix_world@me.vertices[i].co
        assert .02499<v.z<.02501,(ob.name,v)
        lookup[i]=len(verts)
        verts.extend([tuple(v),(v.x,v.y,-.015)])
    return lookup[i]
 for a,b in rim:
    i,j=end(a),end(b)
    if (me.vertices[a].co-me.vertices[b].co).length<1.e-5:continue
    faces.append((i,i+1,j+1,j))
 edge=bpy.data.meshes.new(EDGE)
 edge.from_pydata(verts,[],faces);edge.update()
 obj=bpy.data.objects.new(EDGE,edge);ob.users_collection[0].objects.link(obj)
 material=ob.data.materials[0].copy();material.name=MATERIAL
 nt=material.node_tree;bsdf=next(k for k in nt.nodes if k.bl_idname=='ShaderNodeBsdfPrincipled')
 old=bsdf.inputs['Base Color'];src=old.links[0].from_socket
 bsdf.location.x+=330
 output=next(k for k in nt.nodes if k.type=='OUTPUT_MATERIAL');output.location.x+=330
 fresh=nt.nodes.new('ShaderNodeMixRGB');fresh.location=(bsdf.location.x-236,bsdf.location.y+42)
 fresh.label='踏步侧面 · 积灰';fresh.blend_type='MULTIPLY';fresh.inputs[0].default_value=1.
 fresh.inputs[2].default_value=(.765,.739,.68,1.)
 nt.links.new(src,fresh.inputs[1]);nt.links.new(fresh.outputs[0],old)
 edge.materials.append(material)
 obj['做法']='根据现有步道的单侧边界挤出竖向收边。顶面标高 +0.025 米，底面埋入地表 15 毫米。'
 obj['收边段数']=len(faces)
 obj['平面边界长度 m']=sum((me.vertices[i].co-me.vertices[j].co).length for i,j in rim)
 print('PAVING RETURNS',len(rim),len(faces),obj['平面边界长度 m'],flush=True)
 return obj
