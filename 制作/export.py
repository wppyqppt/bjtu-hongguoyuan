"""Render the current VSE edit without saving changes to the project."""
import bpy, tempfile, subprocess, datetime, sys
from pathlib import Path
root=Path(bpy.data.filepath).parent
s=next(s for s in bpy.data.scenes if s.name.startswith('06 ' if '--live' in sys.argv else '05 '))
bpy.context.window.scene=s
s.render.use_sequencer=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=5
s.render.resolution_percentage=100
s.render.use_file_extension=True
s.render.use_overwrite=True
s.render.use_border=False
s.frame_step=1
assert s.render.fps==24 and s.render.fps_base==1 and s.frame_start==1
if '--test' in sys.argv:s.frame_end=12
out=root/'输出'
out.mkdir(exist_ok=True)
dest=out/('红果园_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.mp4')
with tempfile.TemporaryDirectory(dir=out) as d:
 s.render.filepath=d+'/f'
 bpy.ops.sound.mixdown(filepath=d+'/mix.wav',container='WAV',codec='PCM',format='F32')
 bpy.ops.render.render(animation=True,scene=s.name)
 assert len(list(Path(d).glob('f*.png')))==s.frame_end
 subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-framerate','24','-start_number','1','-i',d+'/f%04d.png','-i',d+'/mix.wav','-t',str(s.frame_end/24),'-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p','-c:v','libx264','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',str(dest)],check=True)
print('EXPORTED',dest)
