"""Late take. Run against the saved pre-polish location stage only.
All placement fixes and motion are baked into Blender objects and F-curves.
"""
import os,sys,json,time,statistics
sys.path.insert(0,os.getcwd())
from surface import *
from mathutils import Euler
from mathutils.bvhtree import BVHTree
from edit import shots
from pathlib import Path
S=bpy.context.scene
audit={}
def curves(o):
    a=o.animation_data
    return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
def key_cut(o,prop,func):
    last=None
    for i,d in shots.items():
        v=func(i)
        if v==last:continue
        setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=d['start'],group='分镜 · 场记')
        last=v
    for c in curves(o):
        if c.data_path==prop:
            for k in c.keyframe_points:k.interpolation='CONSTANT'
def cut_bounces():
    # Keep archival takes as photographed. The rest of the film uses local flags.
    cue=[{8,28,29,30,44},{27,28,29,30,44},{21,24},{23},{32},{2,3},{16,19,20},{19,20},{19,20},{21,24},{33},{41},{42},{37},{31}]
    energy=[.82,.91,.88,.79,.9,1,.83,.83,.86,.91,.72,.39,.92,.88,.54]
    for j,ids in enumerate(cue):
        o=bpy.data.objects['反射板 %02d'%j]
        m=o.data;p=m.energy
        o['首选分镜']=' · '.join('%02d'%k for k in sorted(ids))
        m['额定功率 W']=p
        # Blender physically sampled emitters have separate glossy visibility.
        key_cut(m,'energy',lambda i: p if i<=8 and i!=3 else p*energy[j] if i in ids else 0.)
        if j in (2,9,10,11,14):
            # Reduce the recognizable disc reflected in large flat windows.
            m.shape='RECTANGLE';m.size*=1.48;m.size_y=m.size*.74
            if hasattr(m,'specular_factor'):m.specular_factor=.103 if j==9 else .049
            o.visible_glossy=False
        if j==9:
            m.size=2.51;m.size_y=4.1
            o.location=(-181.77,-195.37,6.97)
            o.rotation_euler=(Vector((-185,-192.5,4.79))-o.location).to_track_quat('-Z','Y').to_euler()
            m.spread=math.radians(84)
    group('00 | 反射 · 柔光')
    m=bpy.data.lights.new('晚光 · 铜像边缘','AREA')
    m.shape='RECTANGLE';m.size=1.64;m.size_y=3.02;m.spread=1.19
    m.color=(1,.777,.494)
    o=obj('秋阳 · 侧逆光',m,(-187.35,-189.76,5.95))
    o.rotation_euler=(Vector((-185,-192.5,4.74))-o.location).to_track_quat('-Z','Y').to_euler()
    o.visible_glossy=False
    key_cut(m,'energy',lambda i:332 if i==21 else 0.)
    audit['lights']=[{'index':j,'shots':sorted(ids),'factor':energy[j]} for j,ids in enumerate(cue)]
def rehouse():
    # The two original passers-by remain present as the drone comes up to the gate.
    pos=[(-134.387,-264.788),(-133.72,-265.41)]
    for j in range(2):
        o=bpy.data.objects['学子.%03d'%(254+j)]
        before=o.location.copy()
        key_cut(o,'location',lambda i:tuple(before) if i<=2 or 4<=i<=8 else (*pos[j],.025))
    # Keep the edge planting, free the line of sight to the portico.
    o=bpy.data.objects['槭.062'];o.location+=Vector((-.64,3.96,0));o.scale*=.954
    # Light bronze cut lettering sits proud of a darker, finely louvred wind screen.
    b=bpy.data.objects['外壳 · 红果园宾馆']
    group('A3 | 文体生活 · 公共设施')
    alloy=mat('宾馆 · 氟碳漆深栗色百叶','#53342b',.45,.34,.23,5,.018)
    edge=mat('宾馆 · 古铜收边','#907043',.31,.71,.19,13,.013)
    p=Parts()
    for j in range(60):
        y=(j-29.5)*.2088
        a=-pi/2+math.atan(.092*y)
        p.b(-30.337+.046*y*y,y,11.77,.203*math.sqrt(1+(.092*y)**2),.066,2.182,alloy,a)
    for z in (10.648,12.888):
        for j in range(24):
            a,b1=(j-12)*.522,(j-11)*.522
            p.r((-30.37+.046*a*a,a,z),(-30.37+.046*b1*b1,b1,z),.043,edge,9)
    screen=p.end('红果园宾馆 · 背衬格栅与青铜线脚',.006)
    screen.matrix_world=b.matrix_world.copy()
    audit['portico']={'location':tuple(b.location),'dimensions':tuple(b.dimensions)}
def macro():
    S.frame_set(3400);bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    atlas=[]
    up=Vector((0,0,1));down=-up
    for nm in ('地表 · 秋色','校园道路','行人区','路缘石 · 岗岩','斑马线 · 车道漆 · 排水箅','林间径','广场','思源草坪'):
        ob=bpy.data.objects.get(nm)
        if ob:
            assert ob.matrix_world.translation.length<.000001
            atlas.append((BVHTree.FromObject(ob,deps),nm))
    def base(x,y):
        t=Vector((x,y,.42))
        return max([(p.z,n) for tree,n in atlas if (p:=tree.ray_cast(t,down,1)[0]) is not None],default=(0.,'路面'))
    objs=[o for o in S.objects if o.name.startswith('落叶 · 扇')]
    assert len(objs)==268
    def touch(o):
        if not o.animation_data:return -1
        return int(round(curves(o)[0].keyframe_points[-2].co.x))
    settled=[];rows=[];centres=[]
    for o in sorted(objs,key=touch):
        end=touch(o);at=o.matrix_world.translation.copy()
        x,y=at.x,at.y
        # Construct the final posed surface with the stem and veins, ready for downward sweeps.
        transform=o.matrix_world.to_3x3()
        cen=transform@Vector((.041,0,0))
        if end==-1:
            # Loosen a few overly dense piles by up to a blade's width without
            # disturbing the shapes of the bands blown along the kerb.
            def spacing(dx,dy):
                u=x+cen.x+dx;v=y+cen.y+dy
                return min(.099,min((math.hypot(a-u,b-v) for a,b in centres),default=1.))-.24*math.hypot(dx,dy)
            if spacing(0,0)<.073:
                dx,dy=max([(0,0)]+[(r*math.cos(j*2.4),r*math.sin(j*2.4)) for r in (.038,.064,.097) for j in range(13)],key=lambda q:spacing(*q))
                x+=dx;y+=dy;o.location.x=x;o.location.y=y
        centres.append((x+cen.x,y+cen.y))
        pts=[transform@v.co+Vector((x,y,0)) for v in o.data.vertices]
        inds=[tuple(p.vertices) for p in o.data.polygons]
        def pose(offset):
            locs=[q+up*offset for q in pts]
            return BVHTree.FromPolygons(locs,inds),locs
        z0,material=base(x,y)
        if end==-1:z=.00024-min(p.z for p in pts)
        else:z=.00024+max(base(p.x,p.y)[0]-p.z for p in pts)
        g=z
        # Two-way sweeps prevent a narrow vein or overhanging blade from piercing the next leaf.
        adj=[(t,vs) for a,b,t,vs in settled if (a-x)**2+(b-y)**2<.214**2]
        if adj:
            tn,_=pose(0)
            for t,vs in adj:
                for v in pts:
                    q=t.ray_cast(v+up*.28,down,.58)[0]
                    if q is not None:z=max(z,q.z-v.z+.00029)
                for v in vs:
                    q=tn.ray_cast(v-up*.28,up,.58)[0]
                    if q is not None:z=max(z,v.z-q.z+.00029)
        tr,mv=pose(z)
        for rep in range(72):
            if not any(tr.overlap(t) for t,_ in adj):break
            z+=.00018;tr,mv=pose(z)
        assert not any(tr.overlap(t) for t,_ in adj),o.name
        settled.append((x,y,tr,mv))
        if end<0:o.location.z=z
        else:
            # The last two frames used to carry the falling pitch through the asphalt.
            # Retain the trajectory until frame -4, settle flat over the final 1/6 second.
            lines={(c.data_path,c.array_index):c for c in curves(o)}
            xy=[c.evaluate(end+2) for c in (lines['location',0],lines['location',1])]
            yaw=lines['rotation_euler',2].evaluate(end+2)
            for (k,j),c in lines.items():
                pts1=c.keyframe_points
                v=(xy+[z] if k=='location' else [0,0,yaw])[j]
                for a in pts1[-2:]:
                    a.co.y=v;a.interpolation='LINEAR';a.handle_left_type=a.handle_right_type='AUTO_CLAMPED'
                q=pts1[-3]
                q.co.y=v+.31*(pts1[-4].co.y-v)
                if k=='location' and j==2:q.co.y=max(z+.0065,q.co.y)
                q.handle_left_type=q.handle_right_type='AUTO_CLAMPED'
                c.update()
        rows.append({'leaf':o.name,'touch':end,'surface':material,'mm_base':round(g*1000,3),'mm_extra':round((z-g)*1000,3),'mm_height':round(z*1000,3)})
    audit['leaves']=rows
    print('CONTACT',len(rows),'overlaps resolved',sum(r['mm_extra']>.12 for r in rows),'peak',max(q['mm_extra'] for q in rows),'mm',flush=True)
    # A fine, directionally fan-shaped vein texture follows each leaf's own local origin.
    for i in range(6):
        m=bpy.data.materials.get('金扇 · '+str(i));n=m.node_tree.nodes;L=m.node_tree.links.new
        tc=next(a for a in n if a.type=='TEX_COORD')
        bs=next(a for a in n if a.type=='BSDF_PRINCIPLED')
        def number(t,x,y,op=None):
            a=n.new(t);a.location=(x,y)
            if op:a.operation=op
            return a
        v=number('ShaderNodeSeparateXYZ',-1270,-625);L(tc.outputs['Object'],v.inputs[0])
        ang=number('ShaderNodeMath',-1060,-681,'ARCTAN2');L(v.outputs[1],ang.inputs[0]);L(v.outputs[0],ang.inputs[1])
        a=number('ShaderNodeMath',-867,-672,'MULTIPLY');a.inputs[1].default_value=191+i*4;L(ang.outputs[0],a.inputs[0])
        b=number('ShaderNodeMath',-653,-672,'SINE');L(a.outputs[0],b.inputs[0])
        c=number('ShaderNodeMath',-410,-676,'MULTIPLY_ADD');L(b.outputs[0],c.inputs[0])
        c.inputs[1].default_value=.064;c.inputs[2].default_value=.951
        g=number('ShaderNodeVectorMath',-165,221,'SCALE');g.label='叶脉 · 二歧分叉'
        L(bs.inputs[0].links[0].from_socket,g.inputs[0]);L(c.outputs[0],g.inputs['Scale']);L(g.outputs[0],bs.inputs[0])
        d=number('ShaderNodeBump',-120,-413);d.inputs['Distance'].default_value=.000077;d.inputs['Strength'].default_value=.27
        L(bs.inputs['Normal'].links[0].from_socket,d.inputs['Normal']);L(b.outputs[0],d.inputs['Height']);L(d.outputs[0],bs.inputs['Normal'])
        bs.inputs['Subsurface Weight'].default_value=.0
        bs.inputs['Sheen Weight'].default_value=.076
        bs.inputs['Roughness'].default_value=.56+.026*i
    S.frame_set(3400);bpy.context.view_layer.update()
    diffs=[abs((ob.matrix_world.translation.z*1000)-r['mm_height']) for ob,r in zip(sorted(objs,key=touch),rows)]
    assert max(diffs)<.02,max(diffs)
def branches():
    rng=random.Random(1017)
    moved=[]
    for o in list(S.objects):
        if o.type!='MESH' or o.animation_data or not o.name.startswith(('银杏','槭','柳','榆','槐')) or '远' in o.name:continue
        x,y,z=o.location
        if o.dimensions.z<4.7:continue
        if -167<x<-79 and abs(y-(-63.6+.233*(x+149)))<11.2:flights=[(3120,3290)]
        elif -78<x<-12 and -17<y<55:flights=[(1958,2287),(3382,3485)]
        elif 10<x<81 and -72<y<-29:flights=[(2279,2378)]
        elif -238<x<-164 and -222<y<-170:flights=[(1480,1884)]
        else:continue
        p=rng.uniform(0,2*pi);w=rng.uniform(.049,.114);a=rng.uniform(.0018,.0054)
        if '柳' in o.name:a*=1.58
        for begin,end in flights:
            for f in [begin,*range(begin+6,end-4,6),end]:
                phase=f*w+p
                bri=min(1.,(f-begin)/18,(end-f)/18)
                o.delta_rotation_euler=(a*bri*(.44*cos(phase)+.58*sin(f*.057+x*.321)),a*bri*(.79*sin(phase)+.27*sin(f*.15+y*.28)),a*bri*.42*cos(phase*1.3))
                o.keyframe_insert('delta_rotation_euler',frame=f,group='十月 · 风')
        moved.append(o.name)
    audit['wind']=moved
    print('SWAY',len(moved),flush=True)
def haze():
    group('00 | 光 · 林间微尘')
    ma=bpy.data.materials.new('丁达尔 · 银杏林');ma.use_nodes=True
    t=ma.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(0,0)
    vol=t.nodes.new('ShaderNodeVolumeScatter');vol.location=(-364,0)
    vol.inputs['Density'].default_value=.00061
    vol.inputs['Color'].default_value=(1,.885,.689,1)
    vol.inputs['Anisotropy'].default_value=.21
    t.links.new(vol.outputs['Volume'],out.inputs['Volume'])
    fog=box('银杏林 · 悬尘',(-113,-55.4,7.5),(86,27.5,10.4),ma,(0,0,.228))
    fog.display_type='WIRE';fog.hide_select=True
    key_cut(fog,'hide_render',lambda i:i!=41)
    key_cut(fog,'hide_viewport',lambda i:i!=41)
    S.cycles.volume_bounces=0
def gestures():
    # Necks are flexible above the shoulder. Ease the arc into a low feeding
    # posture and keep the bill rigid beyond the last cervical segment.
    from mathutils import Matrix
    for j in range(1,4):
        ob=S.objects[f'颈与喙 | 鹅 {j:02d}']
        ob.shape_key_add(name='抬首')
        dip=ob.shape_key_add(name='探水')
        turn=ob.shape_key_add(name='侧首')
        for ix,v in enumerate(ob.data.vertices):
            h=v.co.z
            k=Vector((.04,0,.126))
            a=max(0,min(1.,(h-.118)/.198));a=a*a*(3-2*a)
            b=max(0,min(1.,(h-.176)/.146));b=b*b*(3-2*b)
            dip.data[ix].co=Matrix.Rotation(1.18*a,3,'Y')@(v.co-k)+k
            turn.data[ix].co=Matrix.Rotation((-.78 if j==2 else .982)*b,3,'Z')@(v.co-k)+k
        for f in range(2080,2219,3):
            dip.value=(.63,.123,.252)[j-1]*math.exp(-((f-(2148,2166,2133)[j-1])/(11.8,15.,9.2)[j-1])**2)
            turn.value=(.43,.84,.66)[j-1]*math.exp(-((f-(2174,2129,2162)[j-1])/14.6)**2)
            dip.keyframe_insert('value',frame=f,group='嬉水')
            turn.keyframe_insert('value',frame=f,group='嬉水')
        for f in range(3360,3519,4):
            dip.value=(.16,.48,.22)[j-1]*math.exp(-((f-(3468,3443,3400)[j-1])/14.8)**2)
            turn.value=(.61,.21,.58)[j-1]*math.exp(-((f-(3420,3407,3463)[j-1])/18.)**2)
            dip.keyframe_insert('value',frame=f,group='嬉水')
            turn.keyframe_insert('value',frame=f,group='嬉水')
def build():
    assert len(S.timeline_markers)==34
    assert not S.get('film_finish')
    S.frame_set(1);bpy.context.view_layer.update()
    rehouse();cut_bounces();macro();branches();haze()
    if not os.getenv('LIGHT_ONLY'):
        import trackfinish,lakefinish
        trackfinish.build()
        lakefinish.build()
        gestures()
    S['film_finish']='红果园 · 拍摄修订 2'
    S.frame_set(408);bpy.context.view_layer.update()
    dest=os.getenv('STAGE','hero_next')
    Path(ROOT,'_archive',dest+'.json').write_text(json.dumps(audit,indent=1,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(ROOT,'_archive',dest+'.blend')),compress=True)
    print('POLISHED',len(S.objects),dest,flush=True)
if __name__=='__main__':build()
