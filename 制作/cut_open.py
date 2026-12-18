"""Construct the two release timelines. Run only on a working copy."""
import bpy, csv, os, sys
from pathlib import Path

def cut(scene, camera_scene, rows, root, stills):
    scene.sequence_editor_clear()
    scene.animation_data_clear()
    scene.timeline_markers.clear()
    scene.frame_start,scene.frame_end=1,2160
    scene.render.resolution_percentage=100
    scene.render.resolution_x,scene.render.resolution_y=1920,1080
    scene.render.fps=24
    scene.render.use_sequencer=True
    scene.render.filepath='//输出/'
    scene.view_settings.view_transform='Standard' if stills else 'AgX'
    seq=scene.sequence_editor_create().strips
    def fade(strip,points):
        strip.blend_type='ALPHA_OVER'
        for f,v in points:
            strip.blend_alpha=v
            strip.keyframe_insert('blend_alpha',frame=f)
    for j,(name,src,first,last,key) in enumerate(rows):
        scene.timeline_markers.new(name,frame=first)
        if stills:
            path='//素材/静帧/'+str(key)+'.png'
            ob=seq.new_image(name,str(root/path[2:]),1+j%2,first)
            ob.directory='//素材/静帧/'
            ob.frame_final_end=last+1+(11 if j<len(rows)-1 else 0)
            ob.transform.scale_x=ob.transform.scale_y=2
            fade(ob,[(first,0),(first+11,1)] if j%2 else [(first,1)])
            if j%2 and j<len(rows)-1:fade(ob,[(last+1,1),(last+11,0)])
        else:
            ob=seq.new_scene(name,camera_scene,1,first-src+1)
            ob.frame_offset_start=src-1
            ob.frame_final_end=last+1
            assert ob.frame_final_start==first and ob.frame_final_end==last+1
    for k,n in enumerate(['配乐','环境','拟音']):
        p='素材/声音/'+n+'.wav'
        ob=seq.new_sound(n,str(root/p),6+k,1)
        ob.sound.filepath='//'+p
    def title(text,start,length,channel,size,y,cn=False):
        st=seq.new_effect(text,'TEXT',channel,start,length=length)
        st.text=text
        if cn:st.font=bpy.data.fonts['秋园题字']
        st.font_size=size;st.location=(.5,y)
        st.color=(1,.97,.84,1)
        st.use_shadow=True
        fade(st,[(start,0),(start+14,1),(start+length-15,1),(start+length-1,0)])
    title('红 果 园',1,94,3,128,.58,True)
    title('H O N G G U O Y U A N    /    A U T U M N',1,94,4,26,.46)
    title('风 从 上 园 来',2065,96,3,72,.60,True)
    title('Open campus edition   /   CC BY 4.0',2065,96,4,32,.46)
    title('Map data © OpenStreetMap contributors   ·   openstreetmap.org/copyright   ·   ODbL',2065,96,5,26,.32)
    scene.frame_set(1)

def build(root):
    d=bpy.data
    src=next(s for s in d.scenes if s.name.startswith('01 '))
    edit=next(s for s in d.scenes if s.name.startswith('05 '))
    live=next((s for s in d.scenes if s.name.startswith('06 ')),None) or d.scenes.new('06  秋园 · 动态摄影')
    font=d.fonts.get('秋园题字') or d.fonts.load(str(root/'制作/sources/arch/MaShanZheng-Regular.ttf'))
    font.name='秋园题字'
    if not font.packed_file:font.pack()
    font.filepath='//制作/sources/arch/MaShanZheng-Regular.ttf'
    with (root/'素材/摄影与剪辑.csv').open(encoding='utf-8-sig') as fp:
        rows=list(csv.reader(fp))[1:]
    rows=[(n,int(a),int(b),int(c),int(k)) for n,a,b,c,k in rows]
    for sc,still in [(edit,True),(live,False)]:cut(sc,src,rows,root,still)
    bpy.context.window.scene=edit
if __name__=='__main__':
    build(Path(bpy.data.filepath).parent)
