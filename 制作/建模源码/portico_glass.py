"""Deep blue laminated canopy above the inscription of Siyuan building.
Two solid panes, 24 triangles total. Keep the previous swatch as a separate
datablock. Do not modify the curtain wall, the building mesh or any other site.
Authoring values are linear RGB. See _archive/glass43 for camera comparisons.
"""
import bpy
SHELL='外壳 · 思源楼'
OLD='思源 · 孔雀蓝夹胶玻璃'
NEW='思源 · 蓝灰夹胶玻璃 · 南门廊'
SLOT=9
TAG='思源楼 · 采光顶复核'
REF='sources/arch/reference/pano_siyuan_main_south.png'
TINT=(.349,.441,.833)
LOW,HIGH=.051,.111
FILL=.108
TRANSMIT=.854

def build():
    o=bpy.context.scene.objects[SHELL]
    mats=o.data.materials
    if mats[SLOT].name==NEW and mats[SLOT].get(TAG):return mats[SLOT]
    old=mats[SLOT]
    assert old.name==OLD,(old.name,mats.keys())
    assert [f.index for f in o.data.polygons if f.material_index==SLOT]==list(range(26940,26964))
    assert o.data.users==1 and bpy.data.materials.get(NEW) is None
    old.use_fake_user=True
    m=old.copy();m.name=NEW;m.use_fake_user=False
    nt=m.node_tree
    n=nt.nodes;link=nt.links.new
    def make(typ,x,y,label):
        a=n.new('ShaderNode'+typ);a.location=x,y;a.label=label;return a
    p=next(a for a in n if a.type=='BSDF_PRINCIPLED')
    out=next(a for a in n if a.type=='OUTPUT_MATERIAL')
    p.location=410,260;p.label='蓝灰夹胶 · 反射和折射';out.location=760,260
    p.inputs['Base Color'].default_value=(*TINT,1.)
    p.inputs['Metallic'].default_value=0.
    p.inputs['IOR'].default_value=1.51
    p.inputs['Roughness'].default_value=(LOW+HIGH)/2
    p.inputs['Transmission Weight'].default_value=TRANSMIT
    p.inputs['Emission Strength'].default_value=0.
    p.inputs['Emission Color'].default_value=(*TINT,1.)
    # Use local metres. Stretch mineral deposits along the slope and keep the
    # polished glass flat, so the opposite panes retain their straight lines.
    tc=make('TexCoord',-1220,450,'局部米制坐标')
    streak=make('VectorMath',-983,450,'顺坡 · 轻微水痕')
    streak.operation='MULTIPLY';streak.inputs[1].default_value=(.46,4.3,.46)
    link(tc.outputs['Object'],streak.inputs[0])
    grit=make('TexNoise',-752,450,'玻璃表面 · 水渍')
    grit.noise_dimensions='3D';link(streak.outputs[0],grit.inputs['Vector'])
    for key,value in [('Scale',3.52),('Detail',2.4),('Roughness',.61),('Distortion',.085)]:grit.inputs[key].default_value=value
    r=make('MapRange',-428,432,'表面粗糙度上下限');r.clamp=True;r.interpolation_type='SMOOTHSTEP'
    for k,val in enumerate((.219,.749,LOW,HIGH),1):r.inputs[k].default_value=val
    link(grit.outputs['Fac'],r.inputs[0]);link(r.outputs[0],p.inputs['Roughness'])
    # The material no longer emits coloured illumination into the entrance.
    # A small view-only term stands in for daylight scattered in the laminate.
    # At grazing angles, reduce transmitted diffuse light with the Fresnel term.
    from_cam=make('LightPath',-988,-184,'仅相机可见')
    fr=make('Fresnel',-734,-489,'掠射角的透光衰减')
    fr.inputs['IOR'].default_value=1.51
    atten=make('Math',-493,-455,'夹胶层 · 透射率')
    atten.operation='SUBTRACT';atten.inputs[0].default_value=1.;link(fr.outputs[0],atten.inputs[1])
    veil=make('Math',-260,-177,'漫透射 · 近似')
    veil.operation='MULTIPLY';link(from_cam.outputs['Is Camera Ray'],veil.inputs[0]);link(atten.outputs[0],veil.inputs[1])
    strength=make('Math',12,-201,'柔光 · 相机补偿')
    strength.operation='MULTIPLY';strength.inputs[1].default_value=FILL
    link(veil.outputs[0],strength.inputs[0]);link(strength.outputs[0],p.inputs['Emission Strength'])
    m.diffuse_color=(*TINT,1.);m.roughness=(LOW+HIGH)/2;m.metallic=0.
    m[TAG]=True;m['依据']=REF
    m['说明']='正门两坡蓝灰夹胶。夹层漫透光采用随视角变化的镜头补偿，原材质作为独立数据块保留。色相参考当地全景，具体系数为美术推定。'
    m['原留样']=OLD
    mats[SLOT]=m
    print('GLAZED',m.name,'only',o.name,'faces',24,'local',len(n),flush=True)
    return m
