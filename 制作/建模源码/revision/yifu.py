"""P053 | upper teaching wings, glazed podium and circulation. Site axes rotated 180° for façade drafting."""
import bpy, math, random
from mathutils import Matrix
from math import pi,cos,sin
def build():
 s=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
 name='逸夫教学楼 & 研究生院'
 g=bpy.data.objects['外壳 · '+name]
 old=g.data
 mats=list(old.materials)
 c=bpy.data.collections.new('P053  |  逸夫教学楼 · 八层及玻璃裙楼')
 s.collection.children.link(c)
 for o in list(s.objects):
  if o.name.startswith('题字 · '+name) or o.name=='屋面 · '+name:bpy.data.objects.remove(o,do_unlink=True)
 for k in list(g.users_collection):k.objects.unlink(g)
 c.objects.link(g)
 g['依据']='35121f8be7a40a89c53b329a9f816d44.jpg · 校基建处 2007-09-03 · 北侧为照片主立面推定'
 g['地上层数']=8
 rng=random.Random(331)
 def mat(n,color,r,m=0):
  v=bpy.data.materials.new('逸夫 · '+n);v.use_nodes=True
  a=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
  p=next(n for n in v.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  p.inputs['Base Color'].default_value=a;p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
  v.diffuse_color=a
  return v
 brick=mats[1].copy();brick.name='逸夫 · 秋赤陶砖'
 tree=brick.node_tree;b=tree.nodes.get('Principled BSDF').inputs['Base Color']
 tint=tree.nodes.new('ShaderNodeMixRGB');tint.blend_type='MIX';tint.inputs[0].default_value=.3;tint.inputs[2].default_value=(.32,.069,.039,1)
 if b.links:tree.links.new(b.links[0].from_socket,tint.inputs[1]);tree.links.new(tint.outputs[0],b)
 ivory=mat('暖白石材','ded7c9',.59);metal=mat('银灰栏杆','a4a39a',.31,.64);char=mat('深铜框','3d3835',.33,.52)
 silver=mat('钛银字','ece3d8',.26,.44);dark=mat('窗洞阴影','191d20',.69)
 br=mat('陶砖阴角','773e30',.78);vent=mat('百叶','434040',.44,.43)
 glass=[mat('幕墙 %d'%i,v,.115,.36) for i,v in enumerate(['384745','36444a','394548','44565b','3e5055','495050'])]
 for i,m in enumerate(glass):
  bs=m.node_tree.nodes.get('Principled BSDF')
  bs.inputs['Emission Color'].default_value=(.085+.016*i,.119+.014*i,.138+.019*i,1)
  bs.inputs['Emission Strength'].default_value=.36 if i!=5 else .75
  bs.inputs['Coat Weight'].default_value=.42
  bs.inputs['Coat Roughness'].default_value=.063
 roof=mats[3];stones=mats[7]
 V=[];F=[];I=[];M=[]
 def B(x,y,z,w,d,h,m,axis=0,ang=0):
  p=len(V)
  for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
   u,v,t=i*w*.5,j*d*.5,k*h*.5
   if ang:v,t=v*cos(ang)-t*sin(ang),v*sin(ang)+t*cos(ang)
   if axis:V.append((-(y+v),-(x+u),z+t))
   else:V.append((-(x+u),-(y+v),z+t))
  for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
   F.append(tuple(p+q for q in (f[::-1] if axis else f)))
  if m not in M:M.append(m)
  I.extend([M.index(m)]*6)
 def flush(tag,bevel=0,base=False):
  me=bpy.data.meshes.new('逸夫 · '+tag);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  me.polygons.foreach_set('material_index',I);me.update()
  uv=me.uv_layers.new(name='立面通缝').data
  for f in me.polygons:
   a=max(range(3),key=lambda j:abs(f.normal[j]))
   for i in f.loop_indices:
    t=me.vertices[me.loops[i].vertex_index].co
    uv[i].uv=(t[1 if not a else 0]/3.8,t[1 if a==2 else 2]/3.8)
  if base:g.data=me;o=g
  else:
   o=bpy.data.objects.new('逸夫 · '+tag,me);c.objects.link(o);o.parent=g
  if bevel:
   a=o.modifiers.new('柔边','BEVEL');a.width=bevel;a.segments=2;a.use_clamp_overlap=False;a.harden_normals=True
  V.clear();F.clear();I.clear();M.clear()
 def rail(x,y,z,w,axis=0):
  n=math.ceil(w/1.16)
  for i in range(n+1):B(x-w/2+w*i/n,y,z+.535,.04,.044,1.07,metal,axis)
  for j in range(3):B(x,y,z+.16+.45*j,w,.055,.052,metal,axis)
  for j in range(n*8):B(x-w*.5+w*j/(n*8),y,z+.366,.019,.019,.479,metal,axis)
 def curtain(x,y,z,w,h,n,k,axis=0,sign=-1):
  step=w/n;ht=h/k
  for j in range(k):
   for i in range(n):
    u=x-w*.5+step*(i+.5);t=z+(j+.5)*ht
    B(u,y,t,step-.03,.08,ht-.03,rng.choice(glass),axis)
    if axis==0 and sign<0 and j%2 and rng.random()<.23:
     B(u,y-.18,t,step-.09,.045,ht-.12,glass[4],axis,-.15)
     B(u,y-.315,t-ht*.46,step-.05,.066,.06,char,axis)
  for i in range(n+1):B(x-w*.5+step*i,y+sign*.055,z+h/2,.068,.124,h,char,axis)
  for j in range(k+1):B(x,y+sign*.055,z+ht*j,w,.12,.084,char,axis)
 # Core volumes and recessed arcades. 3 podium + 5 teaching floors.
 B(0,0,-1.8,112,23.65,3.6,mats[2])
 B(0,.3,1.96,103,17.8,3.92,mats[2])
 B(-31,0,7.36,48,21,6.88,mats[2])
 B(-32.8,0,19.73,46,22.7,17.86,brick)
 B(18.75,0,19.73,49.3,22.7,17.86,brick)
 B(47.8,0,19.73,12,22.7,17.86,ivory)
 B(45.1,-10.49,19.73,16.8,2,17.86,brick)
 B(37.6,-11.6,19.53,4.8,.24,17.46,dark)
 B(38.1,-11.82,19.52,4,.22,17.49,dark)
 B(0,.1,28.73,112,23.6,.28,roof)
 B(-55.62,0,19.33,.94,21.90,17.49,brick)
 for x in [-55.63,55.18]:
  B(x,0,28.1,1.63,23.9,1.42,brick)
  for y in [-11.19,11.19]:B(x,y,19.4,1.63,1.53,17.5,brick)
 B(-4.4,-.02,16.26,14.9,20.3,24.68,mats[2])
 for x in range(-52,56,6):
  for y in [-11,10.7]:
   if x<=48:B(x,y,1.93,.59,.59,3.86,ivory)
 B(22.68,-.24,3.93,65.83,25.5,.45,ivory)
 B(22.68,-.24,10.26,65.83,25.5,.18,char)
 B(23,0,7.2,62.3,23.6,6.15,dark)
 for j in range(6):
  z=10.74+j*3.54
  B(54.82,.1,z,2.3,21.44,.22,ivory)
  B(38,-12,z,4.4,.83,.21,ivory)
 for j in range(2):B(-36+j*76,2,30.11,7.1,5.25,2.52,ivory)
 flush('教学翼 · 架空层 · 地下围护',.022,True)
 # West entrance seen in IMG_3918. Front wall returns inside deep portal.
 granite=mat('踏步浅麻石','b9b4a8',.53);edge=mat('防滑黑钛','575550',.32,.38)
 def col(x,y,z0,z1,r,m):
  if m not in M:M.append(m)
  p=len(V);N=32
  for z in [z0,z1]:
   for j in range(N):V.append((-x+r*cos(j*2*pi/N),-y+r*sin(j*2*pi/N),z))
  F.append(tuple(p+j for j in reversed(range(N))));F.append(tuple(p+N+j for j in range(N)))
  for j in range(N):
   k=(j+1)%N;F.append((p+j,p+k,p+N+k,p+N+j))
  I.extend([M.index(m)]*(N+2))
 B(57.3,0,.035,13.35,25.6,.09,stones)
 B(53.6,0,.34,5.34,21,.54,granite)
 for j in range(4):
  x=56.27+.365*j;h=.61-.133*j
  B(x+.182,0,h/2,.365,21,h,granite)
  B(x+.343,0,h-.021,.041,21,.041,ivory)
  for i in [0,1]:B(x+.23+i*.04,0,h+.002,.019,20.98,.004,edge)
  for k in range(-10,11):B(x+.182,k,h+.001,.365,.007,.002,edge)
 for y in [-10.68,10.68]:
  B(54.36,y,.56,6.9,.35,1.02,granite)
  B(54.36,y,1.084,6.93,.387,.055,ivory)
 for y in [-9.45,-5.66,4.69,8.98]:
  col(54.28,y,.609,3.91,.347,ivory)
  col(54.28,y,.61,.76,.372,granite)
  col(54.28,y,3.63,3.78,.377,metal)
 B(51.79,0,2.06,.35,20.78,3.98,dark)
 B(53.07,0,3.78,5.59,21.24,.13,ivory)
 for y in (-9.86,9.86):
  B(52.85,y,2.17,2.1,.47,3.11,brick)
 for y in [-7.25,6.92]:
  B(52.04,y,2.18,.28,4.24,3.14,br)
  for i in range(8):B(52.19,y-1.94+i*.55,2.18,.064,.035,3.14,char)
 for j in range(10):
  y=-4.86+j*1.027
  B(52.08,y,1.82,.065,1.004,2.39,glass[1+j%3])
  B(52.09,y,3.33,.067,1.005,.50,glass[1])
  B(52.129,y-.514,2.095,.093,.062,2.98,metal)
  if 1<j<8:
   yy=y+(.389 if j%2==0 else -.389)
   col(52.235,yy,1.29,2.26,.021,silver)
   for z in (1.4,2.15):B(52.181,yy,z,.108,.026,.028,metal)
 for z in [.701,2.95,3.071,3.598]:B(52.13,-.238,z,.12,10.34,.071,metal)
 for y in range(-8,9,2):col(53.65,y,3.692,3.718,.116,silver)
 B(55.56,-.47,3.964,.43,25.64,.397,ivory)
 B(22.77,-12.78,3.966,65.81,.39,.393,ivory)
 B(54.36,.03,10.443,4.44,22.14,.37,ivory)
 B(55.86,.0,10.76,.26,21.31,.97,ivory)
 for j in range(1,5):B(55.86,0,10.69+j*3.54,.265,21.31,.34,ivory)
 for yy in [-9,5.4]:
  for j in range(5):B(53.95,yy,12.93+3.54*j,.222,.36,.13,metal)
 flush('西入口 · 花岗石踏步与架空圆柱')

 # Glazed podium and circulation towers
 curtain(22.55,-12.79,4.15,65.54,6.02,48,2)
 curtain(-.22,55.38,4.15,25.1,6.02,20,2,1,1)
 curtain(23,12.31,4.15,66.3,6.23,48,4,0,1)
 curtain(0,-8.71,.21,99,3.48,66,2)
 curtain(0,9.33,.21,99,3.48,66,2,0,1)
 curtain(0,51.62,.21,16.6,3.48,12,2,1,1)
 curtain(-4.4,-15.97,4.22,13.87,20.76,10,12)
 for sign in (-1,1):curtain(-12.95,-4.4+sign*6.95,4.22,6.1,20.76,5,12,1,sign)
 curtain(-4.4,12.15,4.22,13.87,21,10,12,0,1)
 curtain(-32.77,-11.76,4.03,45.81,6.56,37,4)
 curtain(-32.77,11.76,4.03,45.81,6.56,37,4,0,1)
 B(-4.4,-13.55,4.05,14,5.8,.34,ivory)
 for x in [-10.7,1.93]:
  B(x,-15,1.97,.59,.59,3.94,ivory)
 for i in range(30):B(-11.28+i*.47,-16.24,14.62,.054,.24,20.88,metal)
 for j in range(6):B(-4.4,-16.35,4.31+3.43*j,14.2,.11,.172,metal)
 for j in range(4):
  B(-4.4,-16.34,6.42+j*4.87,14.2,.2,.43,char)
 for j in range(3):
  B(22.55,-12.855,4.16+j*3.,65.54,.21,.15,metal)
  B(-.22,55.45,4.16+j*3.,25.1,.17,.15,metal,1)
 rail(22.51,-12.75,10.35,65.47)
 flush('玻璃裙楼 · 通高交通核')
 # Fenestration: brick piers with 220 mm reveals, dark fanlights, vents.
 def windows(l,r,n,side):
  pitch=(r-l)/n;w=min(1.39,pitch*.58)
  for j in range(5):
   z=10.74+3.54*j
   B((l+r)/2,side*11.68,z+.43,r-l,.64,.86,brick)
   B((l+r)/2,side*11.68,z+3.34,r-l,.64,.4,brick)
   for i in range(n+1):
    a=pitch-w;u=l+i*pitch
    if i==0:u+=a/4;a/=2
    if i==n:u-=a/4;a/=2
    B(u,side*11.68,z+2,a,.64,2.28,brick)
   for i in range(n):
    u=l+(i+.5)*pitch
    B(u,side*11.4,z+2,w,.12,2.28,dark)
    B(u,side*11.59,z+2.37,w-.078,.067,1.47,rng.choice(glass))
    B(u,side*11.64,z+1.21,w-.079,.12,.69,vent)
    for h in range(7):B(u,side*11.726,z+.95+h*.091,w-.095,.067,.027,char)
    for h in [-1,1]:B(u+h*(w*.5-.022),side*11.71,z+2,.044,.118,2.29,char)
    for h in [1.61,3.105]:B(u,side*11.71,z+h,w,.15,.065,char)
    if rng.random()<.34:
     B(u,side*11.89,z+2.38,w-.116,.06,1.445,glass[5],0,side*.249)
     B(u,side*12.078,z+1.695,w-.092,.057,.055,char)
 for side in [-1,1]:
  for a,b,n in [(-54.81,-11.7,18),(2.6,28.1,11),(40.13,51.62,5)]:windows(a,b,n,side)
  for a,b in [(-11.7,2.6),(28.1,35.85),(51.62,54.38)]:
   if a<0:
    B(-4.55,side*11.74,26.89,14.3,.61,3.6,brick)
   else:B((a+b)/2,side*11.73,19.72,b-a,.54,17.94,brick)
  B(38,side*11.75,28.08,4.35,.5,1.16,brick)
  B(0,side*11.74,28.68,112.15,.71,.173,char)
 flush('赤陶面砖 · 逐层上悬窗及百叶')
 for j in range(5):
  z=10.85+3.54*j
  rail(.0,55.74,z,20.96,1)
  rail(38,-12.22,z,4.16)
  B(53.87,-1.76,z+1.24,.13,2.25,2.48,vent)
  B(53.97,-1.76,z+1.7,.09,1.89,1.21,glass[1])
  for yy in [-9,5.4]:
   B(53.89,yy,z+2.43,.18,.58,.24,char)
  for q in range(7):B(53.84,-9+q*3,z+1.7,.064,.031,3.36,mats[2])
 for yy in [1.25,3.28,5.31,7.34]:
  B(56.24,yy,18.54,.11,.1,15.47,char)
  for j in range(5):B(55.93,yy,10.78+j*3.54,.77,.1,.1,char)
 for j in range(65):B(56.24,4.3,10.87+j*.235,.196,6.62,.069,char)
 for yy in [-10.36,9.1]:
  for xx in [-15,-5,5,15]:
   B(xx,yy,30.28,.28,.27,3.11,metal)
  B(0,yy,31.75,30.4,.29,.43,metal)
 for i in range(21):B(-15+i*1.5,-.6,31.76,.152,19.55,.241,metal)
 for j in range(13):B(0,-9.45+j*1.49,31.71,30,.12,.18,metal)
 for j in range(6):
  B(-21,-11.84-j*.38,.08*(6-j),11.2,.391,.16*(6-j),stones)
  B(11,10.5+j*.38,.071*(6-j),11.8,.39,.142*(6-j),stones)
 for x in [-21,11]:
  sy=-1 if x<0 else 1
  B(x,sy*11.91,3.56,11.6,4.51,.21,metal)
 flush('开放式走廊 · 横遮阳 · 顶层格栅')
 for i,ch in enumerate('逸夫教学楼'):
  f=bpy.data.curves.new('银字 · '+ch,'FONT');f.body=ch
  f.font=bpy.data.fonts.get('Ma Shan Zheng Regular');f.align_x='CENTER';f.align_y='CENTER'
  f.size=1.76;f.resolution_u=6;f.extrude=.087;f.bevel_depth=.011;f.materials.append(silver)
  o=bpy.data.objects.new('逸夫 · 银字 · '+ch,f);c.objects.link(o);o.parent=g
  o.location=(-53.08,12.08,26.22-i*2.14);o.rotation_euler=(pi/2,0,pi)
 bpy.context.view_layer.update()
 print('YIFU',g.name,g.dimensions,len(c.objects),sum(len(o.data.vertices) for o in c.objects if o.type=='MESH'))
 return g
