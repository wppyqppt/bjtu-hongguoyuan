"""Measured sun sweep on a moving time-lapse and a warmer coda."""
from photo import *
from edit import shots
def build(s,sun):
    t=s.world.node_tree
    new=t.nodes.new;link=t.links.new
    env=next(n for n in t.nodes if n.type=='TEX_ENVIRONMENT')
    bg=next(n for n in t.nodes if n.type=='BACKGROUND')
    cap=next(n for n in t.nodes if n.type=='VECT_MATH')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    turn=new('ShaderNodeVectorRotate');turn.rotation_type='Z_AXIS';turn.location=(-1200,-350)
    turn.label='云影 · 移动延时'
    link(tc.outputs['Generated'],turn.inputs[0])
    rel=new('ShaderNodeVectorMath');rel.operation='MULTIPLY';rel.location=(-1010,-310)
    rel.inputs[1].default_value=(1,1,1.36)
    link(turn.outputs[0],rel.inputs[0])
    cloud=new('ShaderNodeTexEnvironment');cloud.location=(-806,-341)
    cloud.image=bpy.data.images.load(ROOT+'/textures/sky-clouds.hdr',check_existing=True)
    link(rel.outputs[0],cloud.inputs[0])
    pair=new('ShaderNodeMixRGB');pair.location=(-467,-104)
    pair.blend_type='MIX';pair.inputs[0].default_value=.447
    link(env.outputs[0],pair.inputs[1]);link(cloud.outputs[0],pair.inputs[2])
    cap.location=(-223,155);link(pair.outputs[0],cap.inputs[0])
    bg.location=(15,109)
    next(n for n in t.nodes if n.type=='OUTPUT_WORLD').location=(325,109)
    path=new('ShaderNodeLightPath');path.location=(-473,-511)
    fl=new('ShaderNodeMath');fl.operation='MULTIPLY_ADD';fl.inputs[1].default_value=.443;fl.inputs[2].default_value=.447
    link(path.outputs[0],fl.inputs[0]);fl.location=(-425,-333);link(fl.outputs[0],pair.inputs[0])
    def at(f,vec,c,p,angle,sky):
        sun.rotation_euler=Vector(vec).to_track_quat('-Z','Y').to_euler()
        sun.keyframe_insert('rotation_euler',frame=f)
        sun.data.color=c;sun.data.energy=p
        for k in ['energy','color']:sun.data.keyframe_insert(k,frame=f)
        for node,k,value in ((turn,'Angle',angle),(bg,1,sky)):
            node.inputs[k].default_value=value;node.inputs[k].keyframe_insert('default_value',frame=f)
    def autumn(f):at(f,(.72,.58,-.321),(1,.718,.414),5.35,1.83,1.43)
    a=shots[7]
    autumn(1);autumn(a['start']-1)
    at(a['start'],(.59,.724,-.478),(1,.84,.66),5.58,1.62,1.58)
    at(a['end'],(.791,.523,-.264),(1,.634,.297),5.08,2.09,1.37)
    autumn(a['end']+1)
    autumn(shots[41]['start']-1)
    at(shots[41]['start'],(.741,.538,-.295),(1,.69,.317),5.65,1.859,1.35)
    at(shots[43]['start'],(.763,.508,-.273),(1,.621,.291),5.4,1.89,1.24)
    at(shots[45]['end'],(.849,.473,-.23),(1,.547,.221),5.26,1.98,1.13)
    s.frame_set(1)
