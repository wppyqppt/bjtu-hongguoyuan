"""Relocate only the trees whose original axes crossed actual campus or district roofs.
Input points are checked before any scene operation. Positions are in metres.
"""
from pathlib import Path
import bpy,json
from mathutils import Vector
FOLDER=Path('_archive/arbor')
TAG='庭院移栽 · 原位'
def locations():
    return json.loads((FOLDER/'positions.json').read_text())
def build():
    sites=locations()
    objects=bpy.context.scene.objects
    assert len(sites)==221
    for name,q in sites.items():
        o=objects[name]
        assert o.type=='MESH' and o.parent is None and o.animation_data is None
        expected=q['after']if TAG in o else q['before']
        assert (o.location-Vector(expected)).length<.001,(name,o.location,expected)
    for name,q in sites.items():
        o=objects[name]
        if TAG in o:continue
        o[TAG]=q['before']
        o['庭院移栽 · 初始比例']=list(o.scale)
        o['原投影楼体']='，'.join(k for k,h in q['original_crossings'])
        o.location=q['after']
        if q['uniform_scale']<.999999:o.scale*=q['uniform_scale']
    return sorted(sites)
