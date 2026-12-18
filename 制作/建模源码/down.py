"""Late-autumn Minghu detail pass.
A continuous skinned breast, neck and cranium driven by the approved swimming animation.
All coordinates are metres in the waterfowl's own right-handed local frame.
"""
from math import exp, sqrt, pi, tau, sin, cos
from mathutils import Matrix,Vector
import bpy,random,bmesh
import numpy as np
from surface import Parts,group,mat
from assets import Batch,age
O=bpy.data.objects
M=bpy.data.materials
def plume(n,c,d,rough=.6):
    m=mat('明湖水鸟 · '+n,c,rough,.016,.03,94,.001)
    if m.get('羽区'):return m
    m['羽区']=True
    t=m.node_tree;L=t.links.new
    def node(k,x,y):
        v=t.nodes.new('ShaderNode'+k);v.location=x,y;return v
    bs=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    bs.inputs['Sheen Weight'].default_value=.137
    bs.inputs['Sheen Roughness'].default_value=.687
    bs.inputs['Subsurface Weight'].default_value=.046
    bs.inputs['Subsurface Scale'].default_value=.004
    u=node('TexCoord',-1480,-587)
    noise=node('TexNoise',-1050,-789);noise.inputs['Scale'].default_value=49.
    noise.inputs['Detail'].default_value=4.;L(u.outputs['Generated'],noise.inputs['Vector'])
    co=node('VectorMath',-1220,-435);co.operation='MULTIPLY';co.inputs[1].default_value=d
    L(u.outputs['Generated'],co.inputs[0])
    fine=node('TexNoise',-988,-369);L(co.outputs[0],fine.inputs[0]);fine.inputs['Scale'].default_value=94.
    fine.inputs['Roughness'].default_value=.63;fine.inputs['Detail'].default_value=2.5
    comb=node('Math',-774,-447);comb.operation='MULTIPLY_ADD';comb.inputs[1].default_value=.47
    L(noise.outputs[0],comb.inputs[0]);L(fine.outputs[0],comb.inputs[2])
    bump=node('Bump',-514,-342);bump.inputs['Distance'].default_value=.00178;bump.inputs['Strength'].default_value=.225
    L(comb.outputs[0],bump.inputs['Height']);L(bump.outputs[0],bs.inputs['Normal'])
    stain=node('ValToRGB',-703,-745)
    r=stain.color_ramp;r.elements[0].position=.265;r.elements[1].position=.56
    r.elements[0].color=(.852,.829,.784,1.)
    r.elements[1].color=(1.003,1.001,.996,1.)
    L(noise.outputs[0],stain.inputs[0])
    tint=node('VectorMath',-325,-592);tint.operation='MULTIPLY'
    inp=bs.inputs['Base Color']
    if inp.is_linked:L(inp.links[0].from_socket,tint.inputs[0])
    else:tint.inputs[0].default_value=tuple(inp.default_value[:3])
    L(stain.outputs[0],tint.inputs[1]);L(tint.outputs[0],inp)
    return m
def catmull(path,n=3):
    p=[np.array(x,float) for x in path];p.insert(0,p[0]);p.append(p[-1])
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for j in range(n):
            t=j/n
            yield (2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)*.5
    yield p[-1]
def ease(v):
    t=min(max(v,0.),1.);return t*t*(3-2*t)
def anatomy(a,k):
    # Horizontal sections. Forward X, bill growing from x=.26, eyes fixed
    # at x=.249 z=.561. The low nape rises gently into the back of the head.
    R=random.Random(7137+k*1209)
    elong=(.0,-.004,.003)[k];s=(1.,.981,1.027)[k]
    profile=[
        (-.119,-.031,-.057,.002),(-.108,.086,-.124,.084),(-.079,.198,-.214,.133),
        (-.023,.245,-.219,.162),(.025,.277,-.253,.17),(.068,.287,-.28,.178),
        (.116,.275,-.284,.169),(.151,.251,-.264,.148),(.18,.235,-.221,.119),
        (.198,.231,-.138,.099),(.212,.233,-.023,.083),(.24,.24,.096,.068),
        (.28,.242,.131,.057),(.312,.233,.134,.049),(.365,.214,.117,.042),
        (.423,.190,.103,.038),(.468,.191,.104,.0385),(.497,.211,.111,.041),
        (.512,.248,.119,.046),(.527,.268,.127,.048),(.549,.28,.137,.052),
        (.565,.278,.143,.0538),(.578,.267,.152,.051),(.593,.253,.165,.043),
        (.605,.237,.184,.029),(.610,.221,.195,.014),(.612,.209,.206,.001)]
    vertices=[];faces=[];e=[];n=55
    for row,(z,x,b,w) in enumerate(catmull(profile,4)):
        t=ease((z-.201)/.371)
        for j in range(n):
            ang=tau*j/n;ax,ay=cos(ang),sin(ang)
            r=(x-b)*.5
            fa=.0032*sin(ang*5+.22*row+k)+.0017*cos(ang*13+.61*row)
            u=(x+b)*.5+ax*r*(1+fa) + elong*ease((.4-z)/.125)*ease((z-.224)/.051)
            v=ay*w*(1.+fa)*(.86+.14*ease((z-.115)/.108)+.14*(1.-ease((z-.093)/.065)))
            v*=1+.13*ax*ease((z-.135)/.066)*(1.-ease((z-.227)/.07))
            if .535<=z<.584:
                # Shallow socket below the crown. Fitted lid rims are attached to the bill rig.
                v+=math_copysign(.0023*exp(-((u-.248)/.024)**2-((z-.561)/.018)**2),v)
            if .210<z<.495:v*=s
            h=z+(.005*sin(ang*3+.12*row+k)+.006*ay*ay)*ease((z-.08)/.12)*(1.-ease((z-.2)/.08))
            vertices.append((u,v,h));e.append(ease((z-.146)/.287))
            if row:
                a0=(row-1)*n+j;b0=(row-1)*n+(j+1)%n
                faces.append((a0,b0,b0+n,a0+n))
    faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(vertices)-n,len(vertices)))])
    a.sm.extend(range(len(faces)));a.add(vertices,faces,body)
    return e,(len(vertices)-n*4)
from math import copysign as math_copysign
def feather(p,start,end,axis,normal,w,h,m,r,sw=1.):
    # Asymmetric vane, shallow longitudinal keel and a rounded, split outer end.
    n=len(p.v);q=[];f=[]
    d=end-start
    for u,t in enumerate((0.,.183,.386,.61,.808,.91,.979,1.)):
        rad=(.158,.475,.757,.932,1.,.872,.465,.024)[u]*w
        c=start+d*t+normal*h*(t*t*.56+sin(t*pi)*.71)+axis*(w*.075*sin(t*pi))
        for j,g in enumerate((-1,-.37,0,.36,1)):
            z=(1-abs(g)**1.49)*rad*.205+(.00185 if j==2 else 0.)*(sin(t*pi)**.6)
            q.append(c+axis*rad*g*(.89 if j<2 else 1.)+normal*z)
            if j and u:
                i=(u-1)*5+j-1
                f.append((i,i+5,i+6,i+1) if d.cross(axis).dot(normal)>0 else (i,i+1,i+6,i+5))
    p.sm.extend(range(len(p.f),len(p.f)+len(f)));p.add(q,f,m)
    # Split tips and a shallow raised rachis pick up grazing sunset highlights.
    if r.random()<.255:
        p.r(q[12]-normal*.0003,q[32]-normal*.0005,.00062,m,4,.00019)
def folded(p,k):
    r=random.Random(2924+k*984)
    # Secondary wings sink into the torso. Adjacent feathers overlap in rows.
    for sg in [-1,1]:
        p.orb((-.057,sg*.091,.127),(.223,.067,.084),body,32,16,(.0,.081,sg*.018))
        for j in range(13):
            t=(j/12)*2.-1.
            ang=(.49+.51*t)*1.447
            loc=Vector((-.106,sg*(.101+.056*cos(ang)),.128+.074*sin(ang)))
            end=Vector((-.248-.099*sin(ang*1.34)+r.uniform(-.015,.009),sg*(.061+.058*cos(ang)),.131+.047*sin(ang)+r.uniform(-.006,.005)))
            a=Vector((.0,-sg*sin(ang),cos(ang)));normal=Vector((.0,sg*cos(ang),sin(ang)))
            feather(p,loc,end,a,normal,r.uniform(.018,.022),r.uniform(.004,.009),r.choice(wing),r)
        for row in range(7):
            ang=-.594+row*.309
            for j in range(12-row//3):
                u=(j+.29*(row%2))/11.
                x=.13-(.28+.048*sin(ang))*u+.014*cos(ang*2.14)+r.uniform(-.012,.006)
                y=math_copysign(1.,sg)*(.105+.063*cos(ang)-.077*(u-.48)**2)
                z=.116+.068*sin(ang)+.012*u+.013*u*u+.004*cos(j*.782+row*.339)
                t=ang+r.uniform(-.049,.049)
                normal=Vector((.0,sg*cos(t),sin(t)));a=Vector((0,-sg*sin(t),cos(t)))
                b=Vector((x,y,z))
                end=b+Vector((-.071-.019*u,-sg*.0015,r.uniform(-.007,.004)+.004*u))
                feather(p,b-normal*.011,end,a,normal,r.uniform(.014,.022),r.uniform(.003,.007),r.choice(wing),r)
    # Upright fan of tail feathers, swept slightly higher than the caudal tract.
    for j in range(19):
        t=(j-9)/9.
        x=-.399+.118*t*t+r.uniform(-.019,.006)
        y=.105*t;z=.212-.074*t*t+r.uniform(-.014,.011)+.009*(k-1)
        start=Vector((-.223,t*.072,.142));end=Vector((x,y,z))
        feather(p,start,end,Vector((.02*t,1.,-.46*t)).normalized(),Vector((.24,t*.4,.91)).normalized(),r.uniform(.014,.021),r.uniform(.003,.009),r.choice(wing),r)
    for row in range(3):
        for j in range(10):
            y=(j-4.5)*.023
            x=-.124-.034*row+.011*(j%2)
            start=Vector((x,y,.169+.006*row-.017*abs(y/.1)))
            end=Vector((x-.119+r.uniform(-.011,.008),y,.182+.009*row-.007*abs(y/.1)))
            feather(p,start,end,Vector((0,1.,-.46*y)),Vector((.13,y*2,.94)).normalized(),r.uniform(.014,.021),.007,r.choice(wing),r)
def fit(head,v,k):
    # Preserve the existing local transform and bill animation, replace only the
    # rigid ellipsoid skull and old neck by the topology of the continuous skin.
    m=head.data
    mm=[a.name for a in m.materials]
    assert mm[0].endswith('防水羽绒'),mm
    b=bmesh.new();b.from_mesh(m)
    keep=[p for p in b.faces if p.material_index==0];assert len(keep)>350
    bmesh.ops.delete(b,geom=keep,context='FACES')
    b.to_mesh(m);b.free();m.update()
    a=Batch();weights,mark=anatomy(a,k)
    folded(a,k)
    # Keep the existing mesh object, motion blur hierarchy, guide and wake.
    shell=a.p('水鸟 · 临时网格');v.data=shell.data
    bpy.data.objects.remove(shell,do_unlink=True)
    v.data.name='明湖白鹅 · 联体羽衣 %02d'%(k+1)
    g=v.vertex_groups.new(name='羽下肩颈')
    for j in range(0,len(weights),55):
        if weights[j]>.0:g.add(list(range(j,j+55)),weights[j],'REPLACE')
    # The legacy head action has local dip and yaw blendshapes followed by
    # full object rotation. Keep the very same action and slot on both meshes,
    # then rotate both at the shoulder with the original neck object.
    ref=head.data.shape_keys
    assert [q.name for q in ref.key_blocks]==['抬首','探水','侧首']
    static=v.shape_key_add(name='抬首')
    dip=v.shape_key_add(name='探水',from_mix=False);turn=v.shape_key_add(name='侧首',from_mix=False)
    pivot=head.location + Vector((.04,0,.126))
    for ix in range(len(weights)):
        p0=static.data[ix].co
        h=p0.z-head.location.z
        if h<=.118:continue
        a=ease((h-.118)/.198);b=ease((h-.176)/.146)
        dip.data[ix].co=Matrix.Rotation(1.18*a,3,'Y')@(p0-pivot)+pivot
        turn.data[ix].co=Matrix.Rotation((-.78 if k==1 else .982)*b,3,'Z')@(p0-pivot)+pivot
    ad=v.data.shape_keys.animation_data_create()
    ad.action=ref.animation_data.action;ad.action_slot=ref.animation_data.action_slot
    w=v.modifiers.new('颈部随动 · 胸骨至头骨','HOOK')
    w.object=head;w.vertex_group=g.name;w.falloff_type='NONE';w.strength=1.
    w.matrix_inverse=Matrix.Translation(-head.location)
    v['额头标记']=mark;v['羽衣精修']=True
    print('DOWN',v.name,len(v.data.polygons),len(m.polygons),flush=True)
def build():
    global body,wing
    if O['覆羽 | 鹅 01'].get('羽衣精修'):return
    group('明湖 | 鹅舍 · 水鸟 · 水痕')
    body=plume('初霜','#e0dfd8',(2.49,2.77,.56))
    wing=[plume('翼羽 %02d'%j,h,(.754,4.79,3.71))for j,h in enumerate(['#e1dfd7','#d5d4ca','#f1ede4','#e9e5da','#e0dbce','#dad8cd'])]
    for j in range(3):
        name='鹅 %02d'%(j+1)
        fit(O['颈与喙 | '+name],O['覆羽 | '+name],j)
