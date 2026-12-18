"""Electrical court, 4pm dial fill, and the pedestrian walking past the hotel."""
import sys,os,bpy,bmesh
from math import pi,cos,sin
from mathutils import Vector
from surface import *
import assets
from assets import Batch,age
from arch_data import Asset
from remembrance import lens
from edit import shots
from passage import cycle
S=bpy.context.scene;O=bpy.data.objects;M=bpy.data.materials
def fill(i,name,pt,target,w,h,power,col,gloss=True):
    lamp=bpy.data.lights.new(name,'AREA');lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.color=col
    light=obj(f'{i:02} | '+name,lamp,pt);light.visible_glossy=gloss
    light.rotation_euler=(Vector(target)-Vector(pt)).to_track_quat('-Z','Y').to_euler()
    lamp.energy=power;only(light,i)
    return light
def only(o,i):
    a,b=shots[i]['start'],shots[i]['end']
    o['shot_id']=i
    for f,h in ((a-1,True),(a,False),(b,False),(b+1,True)):
        o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
        o.hide_viewport=h;o.keyframe_insert('hide_viewport',frame=f)
def touch():
    group('G | 外景局部回光')
    u=O['世纪钟 | 本体'].matrix_world
    w=lambda *a:u@Vector(a)
    fill(23,'钟楼 · 浅色楼面反光',w(-.47,-8.07,8.853),w(0,-2.663,7.14),4.05,3.64,243.,(1.,.893,.701))
    u=O['外壳 · 思源楼'].matrix_world
    fill(43,'思源 · 斜窗反光',w(5.11,-25.161,7.347),w(.588,-17.65,5.929),3.691,1.69,185.,(1.,.865,.553))
    mat0=O['题字 · 思源楼 · 思'].data.materials[0]
    p=next(n for n in mat0.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    mat0.node_tree.links.new(p.inputs['Base Color'].links[0].from_socket,p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=.094
    # The upper rim of the fascia catches clear daylight under the roof.
    ma=O['题字 · 红果园宾馆 · 园'].data.materials[0];p=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Coat Weight'].default_value=.09;p.inputs['Coat Roughness'].default_value=.217
def hotel_guest():
    group('D | 红果园 · 归人')
    b=O['外壳 · 红果园宾馆'];person=O['学子.172']
    u=b.matrix_world
    assert (u.inverted()@person.location-Vector((-42.65,.69,-.02))).length<.32
    assets.palette()
    frame=shots[33]['start'];end=shots[33]['end']
    me,step=assets._stride_bank('walk',5,(frame-2,end+2),.52)
    person.data=me
    cycle(person,frame)
    person.name='33 | 归人';person['shot_id']=33
    a=b.rotation_euler.z+pi*.5
    fwd=Vector((cos(a),sin(a),0));person.rotation_euler.z=a
    scale=.981;person.scale=(scale,)*3
    p0=u@Vector((-42.662,1.16,-.018))
    for f in range(frame-2,end+3):
        pos=p0+fwd*(f-(frame+end)*.5)*step*scale
        # Use the interpolated gait itself to place each shoe on the pavement.
        sk=me.shape_keys
        ph=((f-frame)%24)*.5
        h=int(ph);r=ph-h
        z=min((1.-r)*a.co.z+r*b.co.z for a,b in zip(sk.key_blocks[h].data,sk.key_blocks[h+1].data) if a.co.z<.164)
        pos.z=.0246-z*scale
        person.location=pos;person.keyframe_insert('location',frame=f)
    only(person,33)
    # The sidewalk and paving meet edge to edge. Keep the ramp clear.
    stone=scan('宾馆 · 铺砖前院','rectangular_paving',3.22,(1.041,.838,.716),.692,grain=.275)
    p=Batch()
    p.b(-36.99,0,-.037,8.074,9.922,.021,stone)
    p.b(-38.998,-6.227,-.035,4.061,2.526,.022,stone)
    for j in (-1,1):
        p.b(-37.211,5.041*j,-.018,7.573,.121,.047,next(m for m in M if m.name.endswith('公建 · 火烧灰麻')))
    p.b(-32.936,0,-.033,.207,9.943,.031,next(m for m in M if m.name.endswith('公建 · 火烧灰麻')))
    p.b(-41.363,0,-.015,.677,9.951,.039,next(m for m in M if m.name.endswith('公建 · 火烧灰麻')))
    k=p.p('红果园宾馆 · 前庭铺地',bevel=.002);k.matrix_world=u
def electrical():
    from arch_detail import inscription
    el=O['外壳 · 电气工程楼'];g=group('A2 | 电气工程楼 · 西面')
    a=Asset('electrical_bldg')
    assert (Vector(a.base)-el.location).length<.012
    bm=bmesh.new();bm.from_mesh(el.data)
    flat=[f for f in bm.faces if 'sign_ee_vert' in el.data.materials[f.material_index].name]
    assert len(flat)==2,len(flat)
    bmesh.ops.delete(bm,geom=flat,context='FACES')
    bm.to_mesh(el.data);bm.free();el.data.update()
    inscription(a,'电气工程楼',(29.106,22.90,16.50),2.214,3.052,O['题字 · 红果园宾馆 · 园'].data.materials[0],pi/2,True,depth=.192)
    p=Batch()
    concrete=age('电气 · 清水压顶',['#999893','#b8b6b2','#d9d7d1','#bebfb8'],.528,.046,7,.003,145,1.84)
    t=M['公建 · 亚光不锈钢'];dark=M['公建 · 萨克森灰铝框'];z=27.786
    for i in range(2):
        y=4.025+23.132*i
        p.b(0,y,z+.185,58.34,.242,.384,concrete)
        p.b(0,y,z+.395,58.34,.294,.054,t)
        for j in range(14):p.b(-27.774+j*4.29,y,z+.415,.055,.318,.023,dark)
        p.b(-29.016+58.012*i,15.58,z+.187,.258,23.107,.391,concrete)
        p.b(-29.016+58.012*i,15.58,z+.399,.291,23.16,.049,t)
    for x in (-29.016,-12.961):
        p.b(x,-11.661,z+.184,.266,31.29,.381,concrete)
        p.b(x,-11.661,z+.390,.306,31.343,.063,t)
    p.b(-21.,-27.226,z+.184,16.191,.258,.381,concrete)
    p.b(-21.,-27.226,z+.396,16.212,.303,.063,t)
    for k in range(5):
        x=-27.657+k*12.345
        for y in (4.015,27.169):
            p.r((x,y,z+.389),(x,y,z+1.329),.022,t,7)
            p.cylinder((x,y,z+.464),.056,.172,dark,10)
            if k<4:p.r((x,y,z+.517),(x+12.345,y,z+.517),.019,t,6)
    # Small rain leaders and the clamps on the return corner. Set beyond the glazed openings.
    for x in (-28.454,28.633):
        p.r((x,27.607,.377),(x,27.607,z-.035),.079,concrete,10)
        for j in range(9):
            h=1.22+j*3.08
            p.r((x,27.226,h),(x,27.635,h),.027,t,8);p.ring((x,27.607,h),.086,.017,t,10,4)
        p.r((x,27.607,.387),(x,27.901,.144),.079,concrete,10)
        p.r((x,27.607,z-.056),(x,27.336,z+.222),.081,concrete,10)
    p.b(-14.939,4.638,29.446,.109,1.743,3.297,dark)
    p.b(-14.882,4.638,29.482,.119,.048,3.229,t)
    for h in (28.733,29.552,30.158,30.847):p.b(-14.882,4.638,h,.076,1.689,.046,t)
    q=p.p('电气工程楼 · 檐沟、避雷带与天台出入口',bevel=.003)
    q.matrix_world=el.matrix_world;q['arch_id']=el['arch_id']
    lens(39,'院系组团 · 西南向电气工程楼、逸夫教学楼', (94,-158,69),(82,-129,58),(164,-62,16.2),(158,-64,14.5),35,7,0,.712)
    el['西侧处理']='依照原立面字样制作立体金字，补屋顶女儿墙、金属泛水和檐沟。'
def build():
    if 'G | 外景局部回光' in bpy.data.collections:return
    touch();hotel_guest();electrical()
