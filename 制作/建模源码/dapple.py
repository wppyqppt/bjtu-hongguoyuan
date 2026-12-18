"""A low-noise single-scattering approximation for Ginkgo Avenue.
_archive/amber/bake_field.py uses the evaluated canopy, buildings and solar elevation.
The RGB channels hold sunlight visibility at three sample heights. The
shader reprojects each point of the fog along the sun vector and integrates
warm light and ambient fill over the actual depth of every camera ray.
"""
import bpy,os,math,json
from mathutils import Vector
from pathlib import Path
import numpy as np
FIELD='银杏大道 · 日照分层'
DIRECTORY=Path('_archive/amber/time')
DATES=(3121,3169,3216)
def smooth(a,n):
    # A small penumbra before downsampling the visibility planes.
    for axis in (0,1):
        for _ in range(2):
            expand=[(0,0),(0,0)];expand[axis]=(n+1,n)
            b=np.pad(a,expand,mode='edge').cumsum(axis=axis)
            a=(np.take(b,np.arange(2*n+1,b.shape[axis]),axis=axis)-np.take(b,np.arange(b.shape[axis]-2*n-1),axis=axis))/(2*n+1.)
    return a
def plane(src,f):
    h=src['height']
    a,b=h.shape[0]//2,h.shape[1]//2
    tex=np.ones((a,b,4),'f')
    for k,z in enumerate((1.15,5.,9.8)):
        v=smooth(np.clip((z+.7-h)/1.4,0.,1.).astype('d'),2+k)
        tex[:,:,k]=v.reshape((a,2,b,2)).mean(axis=(1,3))
    im=bpy.data.images.new(FIELD+' · '+str(f),width=b,height=a,float_buffer=True,alpha=False,is_data=True)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(tex.ravel());im.update()
    im.file_format='OPEN_EXR'
    im.pack()
    im['日照']='由建筑和树冠沿日光方向投到地面。红绿蓝通道分别储存 1.15、5.0、9.8 米高处的日照通量比例。'
    print('SUNSHINE',im.name,tex.shape,tex.mean(axis=(0,1)),im.packed_file.size if im.packed_file else 0,flush=True)
    return im
def build():
    s=bpy.context.scene;ob=s.objects['银杏林 · 悬尘']
    if ob.get('分层日照'):return ob
    fields=[np.load(DIRECTORY/f'f{n}.npz') for n in DATES]
    h,w=fields[0]['height'].shape
    assert all(v['height'].shape==(h,w) for v in fields)
    mat=ob.data.materials[0]
    ob.location.z=6.2
    ob.scale.z*=14.4/ob.dimensions.z
    ob.visible_glossy=False;ob.visible_diffuse=False;ob.visible_shadow=False;ob.visible_transmission=False;ob.visible_volume_scatter=False
    mat.cycles.volume_step_rate=1.0
    t=mat.node_tree;L=t.links.new
    old=next(n for n in t.nodes if n.type=='VOLUME_SCATTER');old.location=(650,-590);old.label='物理散射 · 对照'
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');out.location=(1590,360)
    def node(name,x,y,label=''):
        n=t.nodes.new('ShaderNode'+name);n.location=x,y;n.label=label
        return n
    def con(i,v):
        if isinstance(v,(int,float)):i.default_value=v
        else:L(v,i)
    def mathop(op,x,y,a,b):
        n=node('Math',x,y);n.operation=op
        con(n.inputs[0],a);con(n.inputs[1],b)
        return n.outputs[0]
    def ramp(v,a,b,x,y,tag,p=0.,q=1.):
        f=node('MapRange',x,y,tag);f.interpolation_type='SMOOTHSTEP';f.clamp=True
        L(v,f.inputs[0])
        for i,j in enumerate((a,b,p,q),1):f.inputs[i].default_value=j
        return f.outputs[0]
    geom=node('NewGeometry',-3250,700,'相机射线 · 空间坐标')
    split=node('SeparateXYZ',-2680,-410)
    L(geom.outputs['Position'],split.inputs[0]);z=split.outputs[2]
    def channel(src,f,y):
        im=plane(src,f)
        combine=node('CombineXYZ',-1840,y,'日光投影 · '+str(f))
        for i,(d,N) in enumerate((('u',w),('v',h))):
            axis=src[d].copy();base=-np.dot(src['p0'],axis)
            axis[2]-=np.dot(axis,src['sun'])
            factor=1./(N*src['spacing'].item())
            dv=node('VectorMath',-2630,y+178-i*316,'沿太阳方向');dv.operation='DOT_PRODUCT'
            L(geom.outputs['Position'],dv.inputs[0]);dv.inputs[1].default_value=tuple(axis*factor)
            add=mathop('ADD',-2180,y+178-i*316,dv.outputs['Value'],float(base*factor));L(add,combine.inputs[i])
        sampler=node('TexImage',-1550,y+40,'冠层日照 · '+str(f));sampler.image=im;sampler.extension='EXTEND';sampler.interpolation='Linear'
        L(combine.outputs[0],sampler.inputs[0])
        return sampler.outputs['Color']
    lit=[channel(v,n,2600-j*776)for j,(v,n)in enumerate(zip(fields,DATES))]
    def change(a,b,k,x,y):
        mix=node('MixRGB',x,y,'日照渐变 · %d—%d'%(DATES[k],DATES[k+1]))
        mix.blend_type='MIX'
        L(a,mix.inputs[1]);L(b,mix.inputs[2])
        q=mix.inputs[0]
        for f,value in [(DATES[k],0.),(DATES[k+1],1.)]:
            q.default_value=value;q.keyframe_insert('default_value',frame=f,group='秋云 · 太阳方位')
        return mix.outputs[0]
    plane_at=change(change(lit[0],lit[1],0,-1130,2070),lit[2],1,-773,1630)
    ch=node('SeparateColor',-738,974);ch.mode='RGB';L(plane_at,ch.inputs[0])
    def blend(c1,c2,q,x,y):
        n=node('Mix',x,y);n.data_type='FLOAT'
        L(c1,n.inputs[2]);L(c2,n.inputs[3]);L(q,n.inputs[0]);return n.outputs[0]
    a=ramp(z,1.15,5.,-1520,432,'树干下段');b=ramp(z,5.,9.8,-1110,40,'穿过树冠')
    ca=blend(ch.outputs[0],ch.outputs[1],a,-493,800)
    v=blend(ca,ch.outputs[2],b,-287,765)
    sun=mathop('MULTIPLY',-80,750,v,float(os.environ.get('SUN_FIELD',.000131)))
    env=mathop('ADD',131,760,sun,.000024)
    coords=node('TexCoord',-1460,-304)
    sep=node('SeparateXYZ',-1154,-320);L(coords.outputs['Generated'],sep.inputs[0])
    edge=1.
    for i,fall in enumerate((.34,.37,.42)):
        q=mathop('SUBTRACT',-858,-287-i*259,sep.outputs[i],.5)
        q=mathop('ABSOLUTE',-666,-287-i*259,q,0.)
        q=ramp(q,fall,.5,-450,-287-i*259,'羽化'+str(i+1),1.,0.)
        edge=mathop('MULTIPLY',-150+i*194,-280-i*151,q,edge)
    flow=mathop('MULTIPLY',295,507,env,edge)
    haze=node('VolumePrincipled',700,655,'直射与天光 · 单次散射近似')
    haze.inputs['Density'].default_value=0.
    for k in ('Density Attribute','Color Attribute','Temperature Attribute'):haze.inputs[k].default_value=''
    haze.inputs['Emission Color'].default_value=(1.,.769,.505,1.)
    L(flow,haze.inputs['Emission Strength'])
    # Pure in-scattering for a very thin optical path. Extinction is
    # already represented by the scene's depth-graded atmospheric pass.
    L(haze.outputs[0],out.inputs['Volume'])
    out.location=(1130,620)
    bpy.context.view_layer.update()
    ob['分层日照']='仅第 41 镜。按太阳与树冠三个时刻的烘焙日照，三层高度加权，体积边缘羽化。影图已内嵌。'
    ob['日照采样三角面']=[int(src['triangles']) for src in fields]
    ob['阳光方向']=json.dumps([src['sun'].tolist()for src in fields])
    print('DAPPLE',ob.name,ob.dimensions,len(t.nodes),flush=True)
    return ob
