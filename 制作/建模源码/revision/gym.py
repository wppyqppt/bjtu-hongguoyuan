"""West face of the BJTU complex. Local -Y looks toward the basketball apron.
Reference https://static.bjd.com.cn/dams-res/editing/image/202401/04/6596c8f6d5dea843c00e1d08.png
Cladding pitches, roof framing, doors and side returns are inferred.
"""
import bpy,bmesh,math,random
from mathutils import Vector

def material(name, rgb, metal, rough, noise=.03):
    m=bpy.data.materials.new('北馆南馆 · '+name)
    m.use_nodes=True
    base=[(p/255.)**2.2 for p in bytes.fromhex(rgb)]
    m.diffuse_color=(*base,1)
    tree=m.node_tree
    b=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    b.inputs['Base Color'].default_value=m.diffuse_color
    if noise:
        tex=tree.nodes.new('ShaderNodeTexNoise');tex.location=(-600,0)
        vec=tree.nodes.new('ShaderNodeTexCoord');vec.location=(-820,0)
        tree.links.new(vec.outputs['Object'],tex.inputs[0])
        tex.inputs['Scale'].default_value=2.1
        tex.inputs['Detail'].default_value=5
        ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.location=(-325,0)
        for i,t in enumerate((1.-noise,1.+noise)):
            ramp.color_ramp.elements[i].color=(*[x*t for x in base],1)
        tree.links.new(tex.outputs['Fac'],ramp.inputs[0])
        tree.links.new(ramp.outputs[0],b.inputs['Base Color'])
    return m

class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.ids=[]
    def box(self,ma,x,y,z,w,d,h,ang=0):
        if ma not in self.m:self.m.append(ma)
        k=len(self.v);c=math.cos(ang);s=math.sin(ang)
        self.v.extend((x+i*w*c/2-j*d*s/2,y+i*w*s/2+j*d*c/2,z+q*h/2)
            for q in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)))
        self.f.extend(tuple(t+k for t in face) for face in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
        self.ids.extend([self.m.index(ma)]*6)
    def finish(self,g,name):
        m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f)
        for ma in self.m:m.materials.append(ma)
        m.polygons.foreach_set('material_index',self.ids)
        assert not m.validate()
        m.update()
        o=bpy.data.objects.new('综合体育馆 · '+name,m)
        g.users_collection[0].objects.link(o);o.parent=g
        return o

def build():
    g=bpy.data.objects['外壳 · 北京交通大学综合体育馆']
    assert '综合体育馆 · 银白折板西立面' not in bpy.data.objects
    # Remove the fabricated wall screen, separate storefront projecting box and sparse fins.
    m=g.data
    assert 'gym_led' in m.materials[8].name
    bm=bmesh.new();bm.from_mesh(m);trash=[]
    for f in bm.faces:
        x,y,z=f.calc_center_median()
        i=f.material_index
        if (i==8 and y< -37 or i==1 and y< -37.09 or
            i==3 and abs(x)<59.4 and y< -36.48 or
            i==5 and 21<x<55 and 7<z<17 and y< -36.6 or
            i==6 and y< -39):
            trash.append(f)
    print('GYM removed faces',len(trash))
    bmesh.ops.delete(bm,geom=trash,context='FACES')
    bm.to_mesh(m);bm.free();m.update()
    assert not any(p.center.y< -37.7 for p in m.polygons)
    rng=random.Random(357)
    white=[material('氟碳银白 %d'%i,c,.21,.347,.075) for i,c in enumerate(['e8e8e4','dfe3e4','dce0e0','e2e4e2'])]
    steel=material('不锈钢收边','adb4b9',.51,.31)
    frame=material('深灰铝型材','344049',.47,.29)
    trim=material('折板阴影侧','89959c',.41,.38)
    dark=material('深灰衬板','34404b',.28,.47,.15)
    copper=material('赭橙陶板','b16138',.09,.52,.18)
    terracotta=material('陶板分缝','794130',.14,.51,.08)
    sign=material('立体馆名 · 朱红搪瓷','e74827',.13,.305)
    glass=material('入口深蓝夹玻','223b48',.38,.128)
    concrete=material('预制浅灰檐板','bdbfbe',.04,.66,.24)
    stage=Mesh();b=stage.box
    bands=[(4.48,8.01),(8.08,11.31),(11.38,14.28),(14.35,17.55),(17.62,20.19),(20.26,22.15)]
    b(dark,0,-36.78,12.76,119.91,.14,16.85)
    for z in [4.427,8.04,11.343,14.315,17.585,20.226,22.188]:
        b(frame,0,-36.98,z,120,.30,.114)
        b(trim,0,-37.22,z,120,.22,.038)
    for i in range(160):
        x=-59.625+i*.75
        for j,(a,t) in enumerate(bands):
            # Shadow gaps and recessed strips through the louvres.
            recess=(j==2 and -37<x<-3.0) or (j in (1,3) and 24<x<51) or (j==4 and -22<x<9)
            width=.125 if recess else (.47 if abs(x)<6 and j!=5 else .654)
            if j in (0,1) and (11<x<13 or -42<x<-39):width=.16
            h=t-a;z=(t+a)/2
            b(trim,x,-37.105,z,.077,.512,h)
            b(rng.choice(white),x,-37.398,z,width,.09,h,.094)
            if width>.4:b(steel,x-width*.49,-37.391,z,.028,.14,h)
    b(white[0],0,-37.146,4.391,120.22,.73,.137)
    b(steel,0,-37.214,22.226,120.15,.72,.132)
    for z in (11.79,13.824):b(frame,-20,-37.48,z,31.82,.086,.067)
    chars=[o for o in bpy.data.objects if o.name.startswith('题字 · 北京交通大学综合体育馆 · ')]
    assert len(chars)==11
    for o in chars:
        o.data.materials[0]=sign
        x=(g.matrix_world.inverted()@o.matrix_world.translation).x
        for z in (11.79,13.824):b(frame,x,-37.573,z,.078,.184,.074)
    wall=stage.finish(g,'银白折板西立面')
    wall['参考']='https://static.bjd.com.cn/dams-res/editing/image/202401/04/6596c8f6d5dea843c00e1d08.png'
    stage=Mesh();b=stage.box
    for s in (-1,1):
        for i in range(98):
            y=-36.375+i*.75
            for j,(a,t) in enumerate(bands):
                w=.19 if (j in (1,3) and abs(y)<22) else .617
                b(trim,s*60.014,y,(t+a)/2,.704,.082,t-a)
                b(rng.choice(white),s*60.464,y,(t+a)/2,.138,w,t-a,.078)
        b(steel,s*60.06,0,22.226,.94,74.86,.132)
        for side in [-1,1]:
            b(white[1],s*60.15,side*37.105,13.308,.763,.81,17.678)
    stage.finish(g,'南北馆转角及端墙')
    stage=Mesh();b=stage.box
    # Colour through the entrance return, leaving the existing centred doors clear.
    for x,w,y in [(-39.25,14.5,-37.065),(-3.5,5.,-37.065),(-30.1,3.7,-35.919),(-8,3.375,-35.919)]:
        b(copper,x,y,2.282,w,.096,3.99)
        for i in range(int(w/.85)):
            b(terracotta,x-w/2+i*.85,y-.05,2.282,.011,.015,3.98)
        for z in [1.07,1.87,2.67,3.47]:b(terracotta,x,y-.052,z,w,.012,.01)
    for x in [-41.3,-3.61,7.45,18.35,38.1,51.3]:
        b(frame,x,-37.167,1.825,2.96,.144,3.175)
        b(glass,x,-37.255,1.834,2.75,.055,2.97)
        b(steel,x,-37.304,1.834,.056,.046,2.96)
        b(frame,x,-37.30,2.751,2.76,.05,.072)
        for dx in [-.133,.133]:b(steel,x+dx,-37.337,1.467,.033,.04,.857)
        b(concrete,x,-37.201,.183,3.137,.792,.245)
    for j in range(2):
        b(concrete,-19.1,-36.966-j*.348,.216-j*.082,19.6,.60,.166)
    for i in range(23):b(frame,-28.45+i*.85,-37.276,4.189,.052,.223,.052)
    b(copper,-19.1,-37.373,4.223,20.41,.12,.178)
    stage.finish(g,'首层橙色陶板及入口')
    stage=Mesh();b=stage.box
    # Lattice over the blue glass link. Reuse the standing seam roof and vents.
    for j in range(36):
        y=-34.65+j*1.98
        b(steel,0,y,22.766,13.85,.082,.164)
    for j in range(-4,5):b(trim,j*1.511,0,22.7,.075,70.02,.056)
    for s in (-1,1):
        b(white[2],s*59.3,0,22.235,.162,74.57,.58)
        for t in (-1,1):
            b(white[1],s*33.5,t*37.11,22.191,51.7,.208,.475)
            b(trim,s*8.51,t*36.15,22.16,1.95,2.065,.417)
            b(trim,s*58.61,t*17.94,21.985,1.17,34.5,.08)
        b(steel,s*8.22,0,22.24,.265,70.12,.69)
        for i in range(6):
            x=s*(12.71+i*8.045)
            for t in (-1,1):
                b(frame,x,36.18*t,22.15,.297,1.75,.23)
                b(steel,x,36.18*t,22.29,.492,1.799,.072)
    stage.finish(g,'共享大厅采光顶及双馆泛水板')
    bpy.context.view_layer.update()
    print('GYM complete',len(wall.data.vertices),len(chars))
