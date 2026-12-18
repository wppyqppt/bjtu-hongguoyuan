from core import *
def optics(name,a,t,lens=40,ap=8):
    d=bpy.data.cameras.new(name);o=obj(name,d,a)
    v=Vector(t)-Vector(a);o.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
    d.lens=lens;d.clip_start=.05;d.clip_end=6000;d.dof.use_dof=ap>0;d.dof.aperture_fstop=max(.7,ap);d.dof.focus_distance=v.length;d.dof.aperture_blades=9
    bpy.context.scene.camera=o;return o
def lighting(s,inside=False):
    group('00 | 光 · Late October')
    s.world.use_nodes=True;w=s.world.node_tree;w.nodes.clear()
    env=w.nodes.new('ShaderNodeTexEnvironment')
    env.image=bpy.data.images.load('/Applications/Blender.app/Contents/Resources/5.3/datafiles/studiolights/world/'+('forest' if inside else 'sunrise')+'.exr',check_existing=True)
    bg=w.nodes.new('ShaderNodeBackground');bg.inputs[1].default_value=.5 if not inside else .63
    env.location=(-550,0);bg.location=(-220,0)
    w.links.new(env.outputs[0],bg.inputs[0]);w.links.new(bg.outputs[0],w.nodes.new('ShaderNodeOutputWorld').inputs[0])
    sun=bpy.data.lights.new('夕照','SUN');sun.energy=5.8 if not inside else 6;sun.color=(1,.762,.493);sun.angle=.018
    o=obj('阳光 | 15h36',sun,(0,0,120));o.rotation_euler=Vector((.72,.58,-.48)).to_track_quat('-Z','Y').to_euler()
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.05
def config(s,samples=8,pct=100):
    s.render.engine='CYCLES';s.cycles.device='GPU'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='METAL'
    for d in prefs.get_devices_for_type('METAL'):d.use=d.type=='METAL'
    s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transmission_bounces=2
    s.cycles.sample_clamp_indirect=3;s.cycles.use_animated_seed=False
    s.render.use_persistent_data=True;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=pct
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
