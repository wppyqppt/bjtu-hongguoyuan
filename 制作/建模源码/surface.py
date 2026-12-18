from core import *
def scan(name,k,span=3,tint=(1,1,1),finish=.6,projection='BOX',grain=.3):
    m=mat(name,'#90897b',rough=finish,noise=0)
    if m.get('cc0'):return m
    m['cc0']='https://polyhaven.com/a/'+k
    nodes=m.node_tree.nodes;link=m.node_tree.links.new;p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tc=nodes.new('ShaderNodeTexCoord');tc.location=(-1320,0)
    vec=nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.location=(-1100,0)
    vec.inputs[1].default_value=(1/span,)*3 if isinstance(span,(float,int)) else tuple(1/x for x in span)
    link(tc.outputs['Object'],vec.inputs[0])
    def image(kind,y):
        q='2k' if kind=='diff' else '1k'
        path=ROOT+'/textures/'+k+'_'+kind+'_'+q+'.jpg'
        if not os.path.isfile(path):return None
        n=nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(path,check_existing=True)
        if kind!='diff':n.image.colorspace_settings.name='Non-Color'
        n.projection=projection;n.projection_blend=.12;n.location=(-870,y);link(vec.outputs[0],n.inputs[0]);return n.outputs[0]
    diff=image('diff',400);rough=image('rough',100);normal=image('nor_gl',-240)
    rgb=nodes.new('ShaderNodeVectorMath');rgb.operation='MULTIPLY';rgb.location=(-500,390);rgb.inputs[1].default_value=tint
    if diff:link(diff,rgb.inputs[0]);link(rgb.outputs[0],p.inputs['Base Color'])
    if rough:
        r=nodes.new('ShaderNodeMath');r.operation='MULTIPLY_ADD';r.inputs[1].default_value=.48;r.inputs[2].default_value=finish-.3;r.location=(-420,120)
        link(rough,r.inputs[0]);link(r.outputs[0],p.inputs['Roughness'])
    if normal:
        # Use the projected normal map detail as height for triplanar mapping (no UV tangent required).
        n=nodes.new('ShaderNodeBump');n.location=(-440,-200);n.inputs['Distance'].default_value=.006;n.inputs['Strength'].default_value=grain
        link(normal,n.inputs['Height']);link(n.outputs[0],p.inputs['Normal'])
    return m
class Parts:
    def __init__(self):self.v=[];self.f=[];self.idx=[];self.mats={}
    def add(self,v,f,m):
        i=len(self.v);self.v.extend(v);self.f.extend(tuple(j+i for j in face) for face in f)
        self.idx.extend([self.mats.setdefault(m,len(self.mats))]*len(f))
    def b(self,x,y,z,w,d,h,m,ang=0):
        a=cos(ang);b=sin(ang)
        self.add([(x+i*a-j*b,y+j*a+i*b,z+k) for k in (-h/2,h/2) for j in (-d/2,d/2) for i in (-w/2,w/2)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
    def r(self,a,b,r,m,n=8,r2=None):
        v=Vector(b)-Vector(a)
        q=v.to_track_quat('Z','Y')
        self.add([Vector(pos)+q@Vector((rad*cos(2*pi*i/n),rad*sin(2*pi*i/n),0)) for pos,rad in ((a,r),(b,r if r2 is None else r2)) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))],m)
    def end(self,name,bev=0):
        o=mesh(name,self.v,self.f,None)
        for m in self.mats:o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index',self.idx)
        if bev:
            b=o.modifiers.new('fillets','BEVEL');b.width=bev;b.segments=2;b.harden_normals=True;b.use_clamp_overlap=False
        self.__init__();return o
