"""Continuity either side of the cut through the arch.
All coordinates below are in metres in the local south-gate plane.
"""
from surface import *
from math import tau,atan2,radians,sqrt
import numpy as np
import random,json
S=bpy.context.scene
O=bpy.data.objects
R=random.Random(15628)
def curves(o):
    ad=o.animation_data
    if not ad or not ad.action:return []
    return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def cycle(ob,start):
    sk=ob.data.shape_keys
    assert not sk.use_relative and len(sk.key_blocks)==13 and sk.users==1
    fc=next(v for v in curves(sk) if v.data_path=='eval_time')
    fc.keyframe_points.clear()
    # Both seam keys have the same geometry. The render shutter can now cross
    # the stride boundary without exposing the twelve intermediate poses.
    for f,v in ((start,0.),(start+24,120.)):
        fc.keyframe_points.insert(f,v,options={'FAST'}).interpolation='LINEAR'
    fc.update()
    mod=fc.modifiers.new(type='CYCLES')
    mod.mode_before=mod.mode_after='REPEAT'
def motion(g):
    A=g.matrix_world.copy();T=A.inverted()
    yaw=A.to_euler().z
    S.frame_set(142)
    # Shift towards the road centre so neither backpack grazes the 4cm kerb,
    # nor does the cyclist run into the folded grille at y=2.72.
    lanes={'02 | 步行':(-4.21,-8.764,.0195),
           '02 | 步行.001':(-3.398,-8.52,.016),
           '02 | 步行.002':(4.299,-7.643,-.062),
           '03 | 骑行':(2.251,14.151,.040),
           '03 | 步行':(-2.066,17.38,.021),
           '03 | 步行.001':(-1.26,17.33,.021),
           '03 | 步行.002':(-.15,33.252,.052)}
    people=[]
    # These 6x168 corrections were measured from the evaluated shoe soles by
    # raycasting onto the asphalt and the individual crosswalk paint meshes.
    with open(ROOT+'/sources/geo/passage_contacts.json') as f:foot=json.load(f)
    assert all(len(v)==168 for v in foot.values())
    for k,(x,y,dx) in lanes.items():
        o=O[k];people.append(o);bike='骑' in k
        two=k.startswith('02')
        f0=142 if two else 193
        speed=(.315*tau*2 if bike else 1.225)/24*o.scale.x
        a=pi/2-dx if not k.endswith('002') else -pi/2-dx
        o.rotation_euler.z=yaw+a
        root=A@Vector((x,y,.0))
        ds=A.to_3x3()@Vector((speed*cos(a),speed*sin(a),0))
        for q in curves(o):
            if q.data_path=='location':q.keyframe_points.clear()
        # Use a linear cycle both before and after the edit at frame 193.
        cycle(o,95 if two else 191)
        for f in range(94,268):
            p=root+ds*(f-f0);u=T@p
            l=.00031
            if abs(u.y+6.80)<1.45 and abs(u.x)<5.66:l=.0048
            if abs(u.x)<.071:l=.0043
            if k in foot:l+=foot[k][max(0,min(167,f-97))]
            p.z=l
            o.location=p;o.keyframe_insert('location',frame=f)
        for q in curves(o):
            if q.data_path=='location':
                for h in q.keyframe_points:h.interpolation='LINEAR'
        if not bike and o.modifiers.get('衣褶 · 弧光') is None:
            sub=o.modifiers.new('衣褶 · 弧光','SUBSURF')
            sub.levels=1;sub.render_levels=1;sub.show_only_control_edges=True
        o['连续动作帧']='97…264  南门出入'
    # Previously a pair of bystanders were standing in the intersection.
    for i,(x,y) in enumerate(((7.714,12.425),(8.53,11.98))):
        o=O['学子.'+str(i+254)]
        o.location=A@Vector((x,y,.0256));o.rotation_euler.z=yaw+(0.49*pi if i else -.28*pi)
    # Two parked bicycles were set to a sidewalk height on the flat forecourt.
    for n in ['单车.027','单车.028']:
        o=O[n]
        d=min((o.matrix_world@v.co).z for v in o.data.vertices)
        o.location.z+=.00071-d;o['压实后最低点 m']=.00071
    return people

def ground(g):
    # Old paint and the stone powder in the macrotexture of the bituminous wearing course.
    def signal(mat_name,cs,rain,rough,depth):
        m=bpy.data.materials[mat_name];t=m.node_tree
        if m.get('门区风化'):return
        m['门区风化']=True
        N=t.nodes.new;L=t.links.new
        p=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
        def node(typ,x,y,name=''):
            n=N('ShaderNode'+typ);n.location=x,y;n.label=name;return n
        coord=node('TexCoord',-2080,-1220,'门轴局部坐标 m');coord.object=g
        xyz=coord.outputs['Object']
        def mathop(op,a,b,x,y):
            v=node('Math',x,y);v.operation=op
            for i,q in enumerate([a,b]):
                if hasattr(q,'is_output'):L(q,v.inputs[i])
                else:v.inputs[i].default_value=q
            return v.outputs[0]
        split=node('SeparateXYZ',-1860,-1190);L(xyz,split.inputs[0])
        X=mathop('ABSOLUTE',split.outputs[0],0,-1670,-1100)
        Y=mathop('ABSOLUTE',split.outputs[1],0,-1670,-1260)
        extent=mathop('ADD',mathop('MULTIPLY',X,.037,-1480,-1100),mathop('MULTIPLY',Y,.012,-1480,-1260),-1280,-1130)
        inv=mathop('SUBTRACT',1.57,extent,-1080,-1130);inv.node.use_clamp=True
        jitter=node('TexNoise',-1760,-1600,'轮迹与小粒磨耗')
        L(xyz,jitter.inputs[0]);jitter.inputs['Scale'].default_value=cs
        jitter.inputs['Roughness'].default_value=.671;jitter.inputs['Detail'].default_value=4.
        tiny=node('TexNoise',-1760,-1935,'浅灰骨料及沥青斑驳')
        L(xyz,tiny.inputs[0]);tiny.inputs['Scale'].default_value=72.
        tiny.inputs['Detail'].default_value=2.1
        mixed=mathop('ADD',mathop('MULTIPLY',tiny.outputs[0],.372,-1440,-1870),mathop('MULTIPLY',jitter.outputs[0],.628,-1440,-1585),-1210,-1740)
        e=node('ValToRGB',-996,-1620,'颜料磨耗')
        L(mixed,e.inputs[0]);cr=e.color_ramp
        for i,(base,col) in enumerate(rain):
            v=cr.elements[i] if i<2 else cr.elements.new(base)
            v.position=base;v.color=(*col,1)
        mix=node('MixRGB',-332,-800,'斑驳着色 · 沥青层或路面漆');mix.blend_type='MIX'
        cur=p.inputs['Base Color']
        if cur.is_linked:
            source=cur.links[0].from_socket
            L(source,mix.inputs[1])
        else:mix.inputs[1].default_value=cur.default_value
        L(inv,mix.inputs[0]);L(e.outputs[0],mix.inputs[2]);L(mix.outputs[0],cur)
        k=node('Bump',-523,-1179,'砂砾法线');L(tiny.outputs[0],k.inputs['Height'])
        k.inputs['Strength'].default_value=.279;k.inputs['Distance'].default_value=depth
        normal=p.inputs['Normal']
        if normal.is_linked:L(normal.links[0].from_socket,k.inputs['Normal'])
        L(k.outputs[0],normal)
        r=p.inputs['Roughness']
        if not r.is_linked:r.default_value=rough
    signal('道路 | 沥青',2.37,[(.304,(.020,.022,.026)),(.693,(.109,.107,.101)),(.477,(.044,.049,.056)),(.532,(.061,.061,.065))],.76,.0037)
    signal('道路 | 磨耗漆',11.4,[(.322,(.026,.028,.031)),(.638,(.811,.795,.689)),(.421,(.131,.119,.105)),(.457,(.471,.453,.396)),(.526,(.705,.688,.616))],.689,.0019)
    # A thin, iron manhole flush with the road. The ring is a separate metal casting.
    base=mat('门区 · 窨井铸铁','#484743',.59,.63,.32,41,.053)
    mark=mat('门区 · 磨亮井纹','#79736a',.424,.662,.193,64,.056)
    recess=mat('门区 · 孔口暗部','#242423',.814,.42,.172,29,.02)
    p=Parts()
    for x,y in [(-2.49,-4.221),(3.768,16.27)]:
        p.r((x,y,-.024),(x,y,.0031),.371,base,64)
        p.r((x,y,.003),(x,y,.0044),.34,recess,64)
        p.r((x,y,.0042),(x,y,.0057),.327,base,64)
        p.r((x,y,.0056),(x,y,.0071),.111,mark,40)
        for ang in (pi*.25,pi*.75):
            for k in range(-7,8):
                t=.0415*k;l=sqrt(.298**2-t*t)
                p.b(x-t*sin(ang),y+t*cos(ang),.00676,l*2,.0065,.0023,mark,ang)
        for sg in (-1,1):
            p.b(x+sg*.183,y,.0083,.019,.055,.002,recess)
    gate=p.end('门区 · 压花井盖');gate.matrix_world=g.matrix_world
def scatter(g):
    mats=[mat('门区 · 脆叶 '+str(i),c,.68,.012,.212,45,.018,.026) for i,c in enumerate(['#9e6330','#9c6b26','#e5b333','#eabe52','#e1ad29','#b68c39'])]
    stem=mat('门区 · 叶柄','#9d7532',.6,.0,.18,34,.025)
    p=Parts()
    for side in (-1,1):
        for j in range(114):
            x=side*R.uniform(4.94,5.81)
            y=R.choice([-11.,-5.1,-4.4,-3.3,1.4,1.7])+R.gauss(0,.884)
            if -8.36<y<-5.21 or y<-12.65 or y>2.42:continue
            if R.random()<.13:x*=R.uniform(.18,.91)
            if abs(x)<.24:continue
            z=.0007
            a=R.random()*tau;n=R.uniform(.043,.093)
            q=Vector((x,y,z));u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0));w=Vector((0,0,1))
            colour=R.choice(mats)
            pts=[q]+[q+n*(cos(t)*u+sin(t)*v)*(.69 if i==4 else 1.-R.random()*.11)+w*(.001+.008*abs(t)+R.random()*.003) for i,t in enumerate([-.94,-.724,-.36,-.078,0,.05,.264,.69,.881])]
            p.add(pts,[(0,h,h+1) for h in range(1,len(pts)-1)],colour)
            p.r(q-u*.034+w*.0012,q+u*.028+w*.0015,.0006,stem,4)
    o=p.end('门区 · 随风聚在路沿的扇叶');o.matrix_world=g.matrix_world
def build():
    g=O['涵洞式拱门 · 高度校准'].parent
    if g.get('通行'):return
    group('S | 门区 · 城石与秋叶')
    motion(g);ground(g);scatter(g)
    g['通行']='开场连续 168 帧'
