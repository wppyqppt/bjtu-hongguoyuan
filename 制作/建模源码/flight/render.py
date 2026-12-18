import bpy,sys,time,os,json
from pathlib import Path
D=Path.cwd()/"_archive/flight"
R=Path.cwd();sys.path.insert(0,str(R))
from edit import shots
s=next(z for z in bpy.data.scenes if z.name.startswith('01 '))
bpy.context.window.scene=s
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL'
for dev in prefs.get_devices_for_type('METAL'):dev.use=dev.type=='METAL'
s.cycles.device='GPU'
s.render.engine='CYCLES';s.render.use_sequencer=False
s.render.use_persistent_data=True;s.render.use_motion_blur=True
s.render.resolution_x=1920;s.render.resolution_y=1080
r=s.render;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
proof=os.getenv('PROOF','')
r.resolution_percentage=28 if proof else 100
a=s.animation_data
if proof:
 for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
  if fc.data_path=='cycles.samples':fc.mute=True
 s.cycles.samples=3
dest=D/proof if proof else D/'frames';dest.mkdir(exist_ok=True)
frames=map(int,sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else range(409,601)
for f in frames:
 p=dest/f'{f:04}.png'
 if p.exists() and not proof:continue
 s.frame_set(f);assert s.camera.name.startswith('05–07')
 r.use_border=False;r.filepath=str(p.with_suffix('.tmp.png'));t=time.time()
 bpy.ops.render.render(write_still=True,scene=s.name)
 Path(r.filepath).replace(p)
 print('SHOT',f,s.cycles.samples,round(time.time()-t,2),flush=True)
