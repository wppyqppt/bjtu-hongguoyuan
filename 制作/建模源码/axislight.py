"""Lens study, Tianyou forecourt to the centennial clock. Local X outward from the facade."""
import os,bpy
from mathutils import Vector
from remembrance import lens
from surface import *
S=bpy.context.scene
O=bpy.data.objects;M=bpy.data.materials
def angles(b):
    w=lambda xyz:b.matrix_world@Vector(xyz)
    def hall(i,txt,a,z,t,u,*params):
        c=lens(i,txt,w(a),w(z),w(t),w(u),*params)
        if i==24:c.data['天佑会堂']=txt
    if os.getenv('PROFILE','side')=='side':
        hall(21,'秋树 · 檐外天光',(68.12,-10.92,2.253),(68.885,-8.566,2.707),(59.11,-.396,4.745),(59.075,-.305,4.893),58.78,2.51,.0,.061)
    elif os.getenv('PROFILE')=='other':
        hall(21,'天佑铜像 · 侧前低机位',(69.23,8.92,1.667),(70.67,5.26,1.555),(59.24,.055,4.428),(59.17,-.197,4.614),49.12,3.48,.0,.119)
    else:
        hall(21,'天佑铜像 · 侧前低机位',(69.537,-8.696,1.718),(70.869,-5.74,1.692),(59.24,-.091,4.479),(59.19,-.326,4.62),49.62,3.36,.0,.147)
    if os.getenv('APRON','court')=='court':
        hall(24,'会堂东面 · 庭前低位横移，门厅与铜像错位',(73.983,-6.125,3.826),(74.53,-2.516,2.765),(31.47,.438,6.456),(31.50,.305,6.356),28.72,7.1,.011,.083)
    elif os.getenv('APRON')=='fromsouth':
        hall(24,'会堂东面 · 贴近庭园，从石碑右侧显露门厅',(73.663,-7.65,3.813),(74.639,-3.788,2.727),(31.56,.71,6.387),(31.47,.73,6.319),29.67,7.11,.012,.114)
    elif os.getenv('APRON')=='close':
        hall(24,'会堂东面 · 草地边缘低位横移',(71.816,3.26,1.873),(72.761,.844,2.189),(31.56,.03,6.635),(31.47,.093,6.418),27.86,7.11,.012,.071)
    else:
        hall(24,'会堂东面 · 银杏旁横移，铜像与中轴错开',(74.05,1.97,3.356),(75.371,5.53,2.505),(31.56,.14,6.441),(31.47,-.31,6.319),30.66,7.11,.014,.094)
    lens(23,'世纪钟 · 留出天空与基座',(-80.77,-179.673,1.539),(-74.788,-179.539,2.693),(-75.32,-163.32,5.226),(-75.32,-163.32,5.086),22.922,5.6,.0,.113)
def build():
    b=O['外壳 · 天佑会堂']
    if b.get('庭前运镜'):return
    angles(b)
    # Move one downstage walker to the opposite side of the granite apron
    # for a clear silhouette against the hall rather than the copper name plate.
    a=O['24 | 步行']
    offset=b.matrix_world.to_3x3()@Vector((0,-5.636,0))
    # Use the local offset of this walker only. Preserve the shared walk action.
    ad=a.animation_data
    layer=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    assert not any(f.data_path=='delta_location' for f in layer.fcurves)
    assert not a.parent and max(abs(a.delta_location.x),abs(a.delta_location.y))<.001
    a.delta_location+=offset
    a['庭前通行']='贴近石板南侧，错开铜像。'
    mat=b.data.materials[6];node=next(q for q in mat.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    node.inputs['Coat Weight'].default_value=.623
    node.inputs['Coat Roughness'].default_value=.044
    node.inputs['Metallic'].default_value=.265
    for n in mat.node_tree.nodes:
        if n.type=='VECT_MATH' and '玻璃后方' in n.label:n.inputs[1].default_value=(1.85,2.65,3.56)
        if n.type=='MATH' and n.operation=='MULTIPLY_ADD':
            n.inputs[1].default_value=.088;n.inputs[2].default_value=.009

    b['庭前运镜']='21 · 23 · 24'
    bpy.context.view_layer.update()
