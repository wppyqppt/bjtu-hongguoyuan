import bpy,sys,time,os,json
from pathlib import Path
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
r.resolution_percentage=40 if proof else 100
a=s.animation_data
if proof:
 for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
  if fc.data_path=='cycles.samples':fc.mute=True
 s.cycles.samples=5
for arg in sys.argv[sys.argv.index('--')+1:]:
 k=int(arg.split(':')[0]);d=shots[k];start,end=d['start'],d['end']
 target=R/'_archive/revision'/(proof or 'rolls')/str(k)
 target.mkdir(parents=True,exist_ok=True)
 frames=range(start,end+1) if not proof else [(start+end)//2]
 if ':' in arg:frames=list(map(int,arg.split(':')[1:]))
 for f in frames:
  p=target/f'{f:04}.png'
  if p.exists() and not proof:continue
  s.frame_set(f);r.use_border=False
  assert s.camera==next(m.camera for m in s.timeline_markers if m.frame==start)
  from revision.region import crop,bounds
  if k in bounds and not proof:
   box=crop(k,f)
   if box is None:continue
   x,X,y,Y=box
   r.use_border=True;r.use_crop_to_border=True
   r.border_min_x=(x+.125)/1920;r.border_max_x=min(1,(X+.125)/1920)
   r.border_min_y=(1080-Y+.125)/1080;r.border_max_y=min(1,(1080-y+.125)/1080)
  r.filepath=str(p.with_suffix('.tmp.png'));t=time.time()
  bpy.ops.render.render(write_still=True,scene=s.name)
  Path(r.filepath).replace(p)
  print('SHOT',k,f,s.cycles.samples,round(time.time()-t,2),flush=True)
