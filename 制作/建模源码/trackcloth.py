"""Runner garment highlights for the stadium. No geometry or animation edits.
Apply build() after sprinters.build() to an open location scene.
The existing Generated reference and original dye ramp remain intact.
"""
import bpy

TAG='跑道 · 面料分光'
TARGET='田径 · '
# Roughness, specular level, fuzz weight and width of the yarn variation.
FABRIC={
    '轻量防风衣':(.625,.255,.093,.151),
    '拼片':(.692,.226,.087,.137),
    '卷边':(.641,.235,.082,.109),
    '弹力长裤':(.684,.245,.082,.112),
    '罩裤':(.699,.227,.078,.122),
}

def tune(mat,lane,kind):
    if mat.get(TAG):return False
    rough,spec,fuzz,width=FABRIC[kind]
    shell=lane==2 and kind=='轻量防风衣'
    if kind=='轻量防风衣' and lane in (1,4,6):
        rough=.705 if lane!=4 else .672
        spec=.219 if lane!=4 else .241
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bump=bs.inputs['Normal'].links[0].from_node
    fine=bump.inputs['Height'].links[0].from_node
    ref=fine.inputs['Vector'].links[0].from_socket
    assert fine.type=='TEX_NOISE' and ref.node.type=='VECT_MATH'
    assert not bs.inputs['Roughness'].is_linked
    def make(kind,xy,label):
        n=nodes.new('ShaderNode'+kind);n.location=xy;n.label=label
        return n
    # Low-frequency wrinkles follow the undisturbed rest coordinates. The
    # 1.5–4 cm crimp resolves between physical jacket folds and existing fibres.
    vec=make('VectorMath',(-1130,-390),'经纬方向 · 随姿态')
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(1.02,.75,1.52 if shell else 1.18)
    links.new(ref,vec.inputs[0])
    broad=make('TexNoise',(-888,-384),'轻压褶 · 穿着痕迹')
    broad.inputs['Scale'].default_value=27.+.317*lane
    broad.inputs['Detail'].default_value=1.6
    broad.inputs['Roughness'].default_value=.48
    broad.inputs['Distortion'].default_value=.22
    links.new(vec.outputs['Vector'],broad.inputs['Vector'])
    base=make('Bump',(-601,-363),'面料微褶')
    base.inputs['Distance'].default_value=.0048 if shell else .0033
    base.inputs['Strength'].default_value=.248 if shell else .183
    links.new(broad.outputs['Fac'],base.inputs['Height'])
    links.new(base.outputs['Normal'],bump.inputs['Normal'])
    # Coarser areas are fractionally more matte. A bounded linear response
    # avoids isolated hot points as moving cloth passes through the sun.
    ch=make('Math',(-387,-414),'微褶与漫反射')
    ch.operation='MULTIPLY_ADD'
    links.new(broad.outputs['Fac'],ch.inputs[0])
    ch.inputs[1].default_value=width;ch.inputs[2].default_value=rough-.5*width
    links.new(ch.outputs['Value'],bs.inputs['Roughness'])
    mat.roughness=rough
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Specular IOR Level'].default_value=spec
    bs.inputs['Sheen Weight'].default_value=fuzz
    bs.inputs['Sheen Roughness'].default_value=.714
    # A light dyed grazing component tempers the synthetic white edge.
    rgb=mat.diffuse_color[:3];v=max(max(rgb),.0001)
    bs.inputs['Sheen Tint'].default_value=tuple(.56+.44*(a/v)**.46 for a in rgb)+(1.,)
    mat[TAG]='薄壳防风衣' if shell else '运动针织与拼片'
    return True

def build():
    group={o.get('跑道'):o for o in bpy.context.scene.objects
           if o.get('shot_id')==37 and o.name.startswith('37 | 短跑训练')}
    assert set(group)=={1,2,4,6}
    updated=0;seen=set()
    for lane,o in sorted(group.items()):
        ready={TARGET+k+' %02d'%lane:k for k in FABRIC}
        for m in o.data.materials:
            if m and m.name in ready:
                updated+=int(tune(m,lane,ready[m.name]));seen.add(m.name)
        assert TARGET+'轻量防风衣 %02d'%lane in seen
    print('SPORTS MATERIALS',len(seen),'adjusted',updated,flush=True)
    return sorted(seen)
