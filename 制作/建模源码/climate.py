from photo import *
def sky(s):
    lighting(s)
    s.view_settings.exposure=-.59
    s.view_settings.look='AgX - Medium High Contrast'
    t=s.world.node_tree;new=t.nodes.new;link=t.links.new
    env=next(n for n in t.nodes if n.type=='TEX_ENVIRONMENT')
    env.image=bpy.data.images.load(ROOT+'/textures/qwantani_late_afternoon_puresky.hdr',check_existing=True)
    sun=bpy.data.objects['阳光 | 15h36']
    sun.rotation_euler=Vector((.72,.58,-.321)).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=5.35;sun.data.angle=.0176;sun.data.color=(1,.718,.414)
    tc=new('ShaderNodeTexCoord');tc.location=(-1460,153);v=new('ShaderNodeVectorRotate')
    v.rotation_type='Z_AXIS';v.inputs['Angle'].default_value=1.83;v.location=(-1170,70)
    link(tc.outputs['Generated'],v.inputs[0]);link(v.outputs[0],env.inputs[0])
    env.location=(-918,68)
    cap=new('ShaderNodeVectorMath');cap.operation='MINIMUM';cap.inputs[1].default_value=(5.5,5.5,5.5);cap.location=(-595,97)
    link(env.outputs[0],cap.inputs[0])
    bg=next(n for n in t.nodes if n.type=='BACKGROUND')
    bg.inputs[1].default_value=1.31;link(cap.outputs[0],bg.inputs[0])
    s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=1024
    return sun
def aerial(s,strength=.42):
    s.view_layers[0].use_pass_mist=True;s.view_layers[0].use_pass_z=True
    mist=s.world.mist_settings;mist.start=12;mist.depth=1090;mist.falloff='LINEAR'
    t=bpy.data.node_groups.new('北京秋霭 · 空气透视','CompositorNodeTree')
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    s.compositing_node_group=t;N=t.nodes.new;L=t.links.new
    r=N('CompositorNodeRLayers');r.location=(-690,280)
    f=N('ShaderNodeMath');f.operation='MULTIPLY';f.inputs[1].default_value=strength;f.location=(-404,36)
    skyMask=N('ShaderNodeMath');skyMask.operation='LESS_THAN';skyMask.inputs[1].default_value=5300;skyMask.location=(-765,-185)
    L(r.outputs['Depth'],skyMask.inputs[0])
    air=N('ShaderNodeMath');air.operation='MULTIPLY_ADD';air.inputs[1].default_value=.82;air.inputs[2].default_value=.18;air.location=(-552,-225)
    L(skyMask.outputs[0],air.inputs[0])
    mask=N('ShaderNodeMath');mask.operation='MULTIPLY';mask.location=(-314,-197)
    L(air.outputs[0],mask.inputs[0]);L(r.outputs['Mist'],mask.inputs[1])
    L(mask.outputs[0],f.inputs[0]);mix=N('ShaderNodeMix');mix.data_type='RGBA';mix.location=(-111,199)
    L(f.outputs[0],mix.inputs[0]);L(r.outputs[0],mix.inputs[6]);mix.inputs[7].default_value=(.781,.855,.937,1)
    out=N('NodeGroupOutput');out.location=(220,216);L(mix.outputs[2],out.inputs[0])
    s.render.use_compositing=True
def fill(s):
    # Soft bounced sky modelled as large reflecting sources for backlit street subjects
    group('00 | 反射 · 柔光')
    for i,(a,b,r,power) in enumerate([((-30,-4,14),(-53,4,3),18,9720),((-58,-10,17),(-88,6,8),19,12400),((-157,-213,19),(-203,-199,7),26,26100),((-72,-178,15),(-75,-162,5.2),12,4290),((-178,3.1,12),(-203,12.7,2),14,7740),((-137,-296,14),(-139,-279,7),10,2900),((243,-116,15),(232,-99,1.5),15,9410),
        ((237.38,-101.15,2.71),(231.7,-99.02,1.67),4.38,560),
        ((234.8,-97.12,2.85),(232.61,-100.26,.88),2.18,155),
        ((-178.13,-193.12,7.91),(-185,-192.5,4.3),4.31,1230),
        ((-13,-159,13.77),(16.8,-138.8,9.6),22,24400),
        ((-134.8,-56.03,7.51),(-121.8,-58.82,2.16),11.87,1140),
        ((-126.26,-59.7,1.56),(-124.94,-61.18,.07),1.72,79),
        ((-409.6,83.1,6.4),(-407.22,67.2,1.44),14.03,5110),((42.54,-58.87,5.92),(36.45,-53.63,1.52),5.43,2740)]):
        light=bpy.data.lights.new('日光反射板','AREA');light.shape='DISK';light.size=r;light.energy=power;light.color=(1,.838,.666)
        o=obj('反射板 %02d'%i,light,a);o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler()
        o.visible_glossy=False
        if hasattr(light,'specular_factor'):light.specular_factor=.21
