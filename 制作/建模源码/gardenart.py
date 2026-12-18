"""Three garden memorials for the existing campus master. Coordinates in local metres.

The centre, bearing and overall envelope are retained from the site model. Smaller
dimensions were fitted to BJTU photographs, not measured by a field survey.
https://news.bjtu.edu.cn/info/1009/23989.htm
https://ggw.bjtu.edu.cn/rwzj/35738.htm
No photographs are loaded by this module. No camera, animation or render changes.
"""
from math import sin, cos, pi, tau
from random import Random

import bpy
import numpy as np
if __name__ == "__main__":
    # Blender's -P launcher does not add the script directory to sys.path.
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets import Batch, age, face

REFERENCE = "https://ggw.bjtu.edu.cn/rwzj/35738.htm"
PHOTO = "https://news.bjtu.edu.cn/info/1009/23989.htm"
VERSION = "2026.12.15"
MARK = 'gardenart_revision'


def _install(q, parent, name, replace=None, bevel=0):
    """Use original collection, parent and transforms, even when run on a linked shot."""
    data = bpy.data.meshes.new(name)
    data.from_pydata(q.v, [], q.f)
    for mat in q.mats:
        data.materials.append(mat)
    data.polygons.foreach_set("material_index", q.idx)
    for n in q.sm:
        data.polygons[n].use_smooth = True
    data.update()
    if replace is not None:
        obj = replace
        old = obj.data
        obj.data = data
        if not old.users:
            bpy.data.meshes.remove(old)
    else:
        obj = bpy.data.objects.new(name, data)
        parent.users_collection[0].objects.link(obj)
        obj.parent = parent
    if bevel:
        mod = obj.modifiers.new("石材及铸件倒角", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.harden_normals = True
    return obj


def _sector(q, r1, r2, a0, a1, lo, hi, material, steps=5):
    """A jointed stone voussoir in a horizontal annulus."""
    verts = []
    faces = []
    for i in range(steps+1):
        a = a0 + (a1-a0)*i/steps
        for r, z in ((r1,lo),(r2,lo),(r2,hi),(r1,hi)):
            verts.append((r*cos(a), r*sin(a), z))
        if i:
            k = i*4-4
            for l in range(4):
                v, w = k+l, k+(l+1)%4
                faces.append((v,w,w+4,v+4))
    k = 4*steps
    faces.extend([(0,3,2,1), (k,k+1,k+2,k+3)])
    # The cross section runs CCW in the radius/height plane, normal to -theta.
    q.add(verts, [tuple(reversed(f)) for f in faces], material)


def _pentagon(q, profile, mat):
    # A flat facet faces the avenue. Profile is height, circumradius.
    verts = [(r*sin((i+.5)*tau/5),-r*cos((i+.5)*tau/5),z)
             for z,r in profile for i in range(5)]
    faces = [(4,3,2,1,0)]
    for j in range(len(profile)-1):
        for i in range(5):
            a = j*5+i
            b = j*5+(i+1)%5
            faces.append((a,b,b+5,a+5))
    faces.append(tuple(range(len(verts)-5,len(verts))))
    q.add(verts,faces,mat)


def _plinth_and_columns(root):
    shaft = age('思源 · 白麻圆柱', ['#8e8983','#bdbcb8','#d3d1cb','#dfdcd7'],.58,.015,46,.0021,187)
    lintel = age('思源 · 檐石', ['#85837e','#b8b5b0','#ccc9c3','#d7d4cb'],.55,.01,39,.0028,172)
    seam = age('思源 · 凹缝', ['#433f3c','#68625b','#79746f','#918c84'],.8,0,16,.005)
    buff = age('思源 · 池沿水痕', ['#685a51','#958676','#ae9c87','#c9bbac'],.69,.01,12,.0053,84,2.8)
    base = age('思源 · 池底石', ['#605854','#89817b','#a7a39c','#b9b3a8'],.68,.017,25,.0042,106)
    brass = age('思源 · 鎏金檐钉', ['#593b22','#977036','#b79155','#d4b276'],.34,.68,21,.0008)
    sleeve = age('思源 · 铜钉暗座', ['#312722','#503d2f','#776042','#896f48'],.48,.63,15,.0011)

    q = Batch()
    q.cylinder((0,0,.064),6.396,.128,base,184,bev=.012)
    q.cylinder((0,0,.185),1.746,.158,seam,144,bev=.012)
    q.cylinder((0,0,.400),1.827,.329,buff,144,bev=.021)
    q.cylinder((0,0,.714),1.565,.314,buff,144,bev=.016)
    q.cylinder((0,0,.996),1.326,.293,buff,144,bev=.016)
    # The upper drum has narrow upright flutes and a flat bearing course.
    for i in range(48):
        a = tau*i/48
        _sector(q,1.301,1.378,a-.039,a+.039,.863,1.204,lintel,3)
    q.cylinder((0,0,1.172),1.378,.075,lintel,144,bev=.009)
    for j in range(5):
        a = tau*(j+.5)/5
        x, y = .895*sin(a), -.895*cos(a)
        q.turn((x,y,0),[(1.207,.175),(1.217,.185),(1.334,.185),(1.346,.177)],lintel,56)
        q.turn((x,y,0),[(1.342,.178),(1.349,.19),(1.365,.19),(1.374,.181),
                        (4.047,.164),(4.059,.17),(4.081,.17)],shaft,56)
        q.cylinder((x,y,4.073),.179,.028,seam,56,bev=.004)
    _pentagon(q,[(4.082,1.154),(4.096,1.172),(4.414,1.172),(4.423,1.163)],shaft)
    _pentagon(q,[(4.417,1.152),(4.44,1.152)],seam)
    _pentagon(q,[(4.436,1.221),(4.445,1.234),(4.738,1.234),(4.752,1.217)],lintel)
    for j in range(5):
        a = tau*j/5
        nx,ny = sin(a),-cos(a)
        for k in range(-2,3):
            x = 1.172*cos(pi/5)*nx + k*.232*cos(a)
            y = 1.172*cos(pi/5)*ny + k*.232*sin(a)
            q.r((x-.003*nx,y-.003*ny,4.264),(x+.017*nx,y+.017*ny,4.264),.037,sleeve,20)
            q.orb((x+.019*nx,y+.019*ny,4.264),(.033,.022,.033),brass,16,8,(0,0,a))
    _install(q,root,'思源 · 五柱五方冠与三阶圆座',root)
    root['圆柱数'] = 5
    root['檐钉数'] = 25
    root['立面参照'] = PHOTO
    root['校史参照'] = REFERENCE
    root['尺度说明'] = '中心和总高沿用原项目。柱、檐、校标和石屏比例由照片估算。'
    # Move the two existing curve objects to the side facets, as described by BJTU.
    for side, letter in zip((-1,1), sorted((o for o in root.children if o.type=='FONT'
                                             and o.data.body=='饮水思源'),key=lambda o:o.name)):
        a = side*tau/5
        d = 1.234*cos(pi/5)+.003
        dx = abs(letter.location.x)
        letter.location = (d*sin(a)+dx*cos(a),-d*cos(a)+dx*sin(a),4.61)
        letter.rotation_euler = (pi/2,0,a)
        letter.scale.y *= .885
        letter.data.extrude = .0025
        letter.data.bevel_depth = .0012
    return base, buff, seam


def _emblem(root):
    bronze = age('思源 · 老校标青铜', ['#22272a','#373c3a','#504d43','#405852'],.46,.64,9,.0027,122,1.7)
    exposed = age('思源 · 铜棱磨痕', ['#303333','#4c5149','#696554','#827258'],.38,.72,13,.0014,139)
    dark = age('思源 · 青铜阴角', ['#1f2222','#2b3234','#3a403f','#48483c'],.51,.61,8,.0018,105)
    q = Batch()
    zc = 5.7315
    # Continuous through ring with close-set cast teeth. No solid backing.
    q.turn((0,0,zc),[(-.099,.97),(-.099,1.064),(-.093,1.072),
                      (.093,1.072),(.099,1.064),(.099,.97),
                      (.093,.961),(-.093,.961)], bronze,216,'Y',True)
    for i in range(72):
        arc = [(r*sin(tau*(i+a)/72)+zc,r*cos(tau*(i+a)/72))
               for a,r in [(-.34,1.067),(-.19,1.122),(.19,1.122),(.34,1.067)]]
        q.trough(arc,.19,bronze,'Y')
    for side in (-1,1):
        q.ring((0,side*.099,zc),.972,.0055,exposed,216,6,'Y')
    # The old badge shows a crane with a suspended hook, an anvil and books.
    q.b(0,0,4.817,.542,.473,.15,bronze)
    q.b(0,0,4.907,.581,.497,.051,exposed)
    def casting(xz,depth,mat,offset=0):
        q.trough([(z,x) for x,z in xz],depth,mat,'Y',offset)
    casting([(-.335,4.924),(.336,4.924),(.246,5.03),(.246,5.135),
             (.302,5.224),(.475,5.302),(.761,5.442),(.805,5.531),
             (.805,5.602),(-.591,5.602),(-.591,5.327),(-.415,5.327),
             (-.259,5.203),(-.239,5.055)],.401,bronze)
    q.b(.097,0,5.61,1.405,.425,.034,exposed)
    casting([(-.424,5.624),(-.424,6.012),(-.302,6.04),(-.111,6.037),(-.046,5.988),
             (.024,6.04),(.302,6.041),(.333,5.99),(.333,5.624)],.295,bronze)
    for side in (-1,1):
        q.b(-.047,.159*side,5.994,.146,.104,.773,bronze)
        q.b(-.047,.21*side,5.994,.025,.012,.748,exposed)
        q.b(-.27,.152*side,5.844,.255,.029,.338,dark)
        for j in range(3):
            q.b(-.271,.165*side,5.965+j*.018,.259,.013,.006,exposed)
    q.b(-.047,0,6.356,.127,.405,.058,bronze)
    casting([(.005,6.368),(.124,6.368),(.618,5.649),(.453,5.619),(.012,6.164)],.186,bronze)
    q.b(.748,0,5.587,.096,.317,.144,dark)
    # A short articulated linkage and open curved hook, silhouetted against the sky.
    q.r((.748,0,5.564),(.748,0,5.389),.016,exposed,12)
    q.ring((.748,0,5.38),.039,.015,bronze,20,7,'Y')
    pts = [(.748,0,5.355),(.748,0,5.327)]
    pts += [(.716+.063*cos(.99-j*.34),0,5.266+.06*sin(.99-j*.34)) for j in range(14)]
    q.path(pts,.015,bronze,10)
    q.r((-.514,0,5.399),(-.436,0,4.797),.022,bronze,12)
    part = next(o for o in root.children if o.name.startswith("思源 | 齿圈"))
    _install(q,root,'思源 · 老交大校标及吊钩',part,bevel=.0027)
    part.name = '思源 | 齿圈、铁砧与书本'


def _screen(root,base):
    """Rough split-face slabs, each with its own pitched edge and split pattern."""
    variants = [
        age('思源 · 粉麻石屏 1',['#81665c','#b59687','#c8ad99','#d9c6b2'],.76,.005,14,.019,56),
        age('思源 · 粉麻石屏 2',['#7e635e','#b49a88','#cab29f','#d7b9ad'],.79,.005,18,.022,61),
        age('思源 · 粉麻石屏 3',['#81665e','#b89b8d','#c8ac9a','#dbc5b9'],.78,.005,16,.017,84)
    ]
    q = Batch()
    rng = Random(189605)
    u = rng.uniform
    # Local +Y is towards the hall. The cut sides face the flower bed.
    for i in range(7):
        a = (i-3)*.377
        R = 5.686 + u(-.033,.033)
        x0, y0 = R*sin(a), R*cos(a)
        xw = u(.956,.989)
        yd = u(.282,.322)
        lo, hi = .248, u(1.19,1.33)
        _sector(q,5.191,6.139,pi/2-a-.186,pi/2-a+.186,.123,.265,base,9)
        verts, faces = [], []
        nx, nz = 35, 16
        phases = [u(0,6.28) for _ in range(4)]
        # Two independent faces stitched along a broken perimeter.
        for side in [-1,1]:
            for j in range(nz+1):
                for k in range(nx+1):
                    s = k/nx
                    h = j/nz
                    x = xw*(2*s-1)
                    z = lo+(hi-lo)*h
                    if k not in (0,nx):
                        x += u(-.02,.02)
                    if j not in (0,nz):
                        z += u(-.019,.019)
                    cut = max(0,1-6.9*min(s,1-s)-4.8*min(h,1-h))
                    x *= 1-.056*cut
                    x += .023*sin(z*6+phases[1]) + u(-.009,.009)
                    z -= h*h*(.105*cut+.031*sin(3*x+phases[0])+.021*sin(7*x+phases[1]))
                    z += h*u(-.015,.015)
                    edge = max(0,1-9.4*min(s,1-s,h*.52,(1-h)*.48))
                    d = yd-.069*edge + .029*sin(5*x-8*z+phases[2])+.018*sin(11*x+4*z+phases[3])+u(-.018,.018)
                    y = side*d
                    verts.append((x0+cos(a)*x+sin(a)*y,y0-sin(a)*x+cos(a)*y,z))
        n = (nx+1)*(nz+1)
        for j in range(nz):
            for k in range(nx):
                v = k + (nx+1)*j
                triangles = [(v,v+1,v+nx+2),(v,v+nx+2,v+nx+1)] if rng.random()>.5 else [(v,v+1,v+nx+1),(v+1,v+nx+2,v+nx+1)]
                for f in triangles:
                    faces.extend([f, tuple(n+k for k in reversed(f))])
        contour = (list(range(nx)) + [nx+j*(nx+1) for j in range(nz)]
                   + list(range(n-1,n-1-nx,-1)) + [j*(nx+1) for j in range(nz,0,-1)])
        for v,w in zip(contour,contour[1:]+contour[:1]):
            faces.append((v,v+n,w+n,w))
        q.add(verts,faces,variants[(i*2)%3])
    _install(q,root,'思源 | 弧形粉麻石屏')


def _blooms(root, v, data, rng):
    """Replace tall faceted buds with shallow, tilted disks and open ray florets."""
    n = len(v)
    c = v[:,15,:].copy()
    radius = np.linalg.norm(v[:,16,:2]-c[:,:2],axis=1)
    c[:,2] = v[:,16:21,2].mean(axis=1)-.022
    r = np.clip(1.11*radius,.022,.056)
    # Existing lower cones become the shadowed calyx and low centres of the flowers.
    v[:,15,2] = c[:,2]-.026
    v[:,16:21,:2] = c[:,None,:2]+(v[:,16:21,:2]-c[:,None,:2])*.436
    v[:,16:21,2] = c[:,None,2]
    v[:,21,2] = c[:,2]+.008
    # Eight cupped petals per flower, sharing the central point. A random lean keeps
    # their edges from making a level horizontal surface at the moving camera.
    phi = rng.uniform(0,tau,(n,1))
    pitch = rng.uniform(.1,1.08,(n,1))
    ang = rng.uniform(0,tau,(n,1))+np.arange(8)[None,:]*tau/8
    spread = rng.uniform(.83,1.13,(n,8))
    nx = np.column_stack((np.cos(phi)*np.cos(pitch),np.sin(phi)*np.cos(pitch),-np.sin(pitch)))
    ny = np.column_stack((-np.sin(phi),np.cos(phi),np.zeros_like(phi)))
    nz = np.cross(nx,ny)
    crown = np.empty((n,33,3),np.float32)
    crown[:,0,:] = c
    for j,(da,rad,z) in enumerate([(-.399,.62,.04),(-.221,.97,.22),(.216,1.,.25),(.406,.63,.047)]):
        a = ang+da
        dist = spread*rad*r[:,None]
        offset = (np.cos(a)*dist)[:,:,None]*nx[:,None,:] + (np.sin(a)*dist)[:,:,None]*ny[:,None,:]
        raise_by = r[:,None]*(z+rng.uniform(-.09,.18,(n,8)))
        crown[:,1+j::4,:] = c[:,None,:] + offset + raise_by[:,:,None]*nz[:,None,:]
    # One flat central triangle and one gently curved quad make each petal.
    proto = []
    for k in range(8):
        a = k*4+1
        proto.extend([(0,a,a+3),(a,a+1,a+2,a+3)])
    q = Batch()
    q.v = crown.reshape(-1,3).tolist()
    q.f = [tuple(33*i+j for j in f) for i in range(n) for f in proto]
    colors = ('#722c2b','#933934','#a1473b','#af5943','#a22c30','#c15543','#c38061')
    q.mats = {face('思源 · 重阳菊 '+str(i),color,.683):i for i,color in enumerate(colors)}
    idx = rng.choice(len(colors),n,p=[.15,.21,.23,.06,.17,.13,.05])
    tones = np.repeat(idx[:,None],8,axis=1)
    shifts = rng.random(tones.shape)<.14
    tones[shifts] = np.minimum(tones[shifts]+1,len(colors)-1)
    q.idx = np.repeat(tones.flatten(),2).tolist()
    _install(q,root,'思源 | 秋菊 · 卷瓣')
    for idx,mat in enumerate(data.materials):
        if '一串红' in mat.name:
            col = ['#643726','#814421','#8e4627','#ad673e','#bf8750'][int(mat.name[-1])]
            data.materials[idx] = face('思源 · 花心 '+mat.name[-1],col,.71)


def _bed(root,base,buff,seam):
    earth = age('思源 · 花池壤土',['#251e17','#43372a','#514327','#655135'],.88,0,25,.016,97)
    q = Batch()
    q.cylinder((0,0,.243),4.53,.235,earth,144,bev=.012)
    q.cylinder((0,0,.196),4.644,.158,seam,144,bev=.005)
    for i in range(48):
        a = i*tau/48
        _sector(q,4.484,4.681,a+.0009,a+tau/48-.0009,.166,.355,buff if i%5 in (1,4) else base,4)
    _install(q,root,'思源 | 花池弧石及地被',bevel=.006)
    flowers = next(o for o in root.children if o.name.startswith('花境 | 碑'))
    data = flowers.data
    # Each original flower consists of three folded leaves and one blossom.
    # Replant those same meshes so the stone steps are clear and foliage fills the gaps.
    coords = np.empty(len(data.vertices)*3, dtype=np.float32)
    data.vertices.foreach_get("co",coords)
    v = coords.reshape(-1,22,3)
    c = v[:,15,:2].copy()
    r = np.sqrt((c*c).sum(axis=1))
    u = np.clip((r*r-1.32**2)/(4.545**2-1.32**2),0,1)
    nr = np.sqrt(1.87**2 + u*(4.416**2-1.87**2))
    nc = c*(nr/r)[:,None]
    v[:,:,:2] += (nc-c)[:,None,:]
    rng = np.random.default_rng(189610)
    x,y = nc.T
    h = 1.24 + .44*(1-u) + .22*np.sin(5*x+1.3*y) + .17*np.cos(6*y) + rng.uniform(-.24,.25,len(v))
    v[:,:,2] = .357 + (v[:,:,2]-.48)*h[:,None]
    f = rng.uniform(.47,.94,len(v))
    v[:,15:,:2] = nc[:,None,:2] + (v[:,15:,:2]-nc[:,None,:2])*f[:,None,None]
    _blooms(root,v,data,rng)
    data.vertices.foreach_set("co",coords)
    data.update()


def _tool_marks(material):
    """Horizontal fine pitching marks interrupted by larger grains of the stone."""
    if material.get('pitching'):
        return
    nodes = material.node_tree.nodes
    new_link = material.node_tree.links.new
    bsdf = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tex = next(n for n in nodes if n.type=='TEX_COORD')
    groove = nodes.new('ShaderNodeTexWave')
    groove.bands_direction = 'Z'
    groove.location = (-1060,-451)
    groove.inputs['Scale'].default_value = 1.785
    groove.inputs['Distortion'].default_value = 1.6
    groove.inputs['Detail'].default_value = 3.25
    groove.inputs['Detail Scale'].default_value = 2.2
    new_link(tex.outputs['Object'],groove.inputs['Vector'])
    # Preserve the original mineral colour and microgeometry.
    mix = nodes.new('ShaderNodeMixRGB')
    mix.location = (-248,522)
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .194
    new_link(bsdf.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    new_link(groove.outputs['Fac'],mix.inputs[2])
    new_link(mix.outputs['Color'],bsdf.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-201,-394)
    bump.inputs['Strength'].default_value = .25
    bump.inputs['Distance'].default_value = .006
    new_link(groove.outputs['Fac'],bump.inputs['Height'])
    new_link(bsdf.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    new_link(bump.outputs['Normal'],bsdf.inputs['Normal'])
    material['pitching'] = True


def _fanghua(root):
    grain = age('學海 · 平凿浅灰花岗岩',['#807d77','#a7a59a','#c2beb0','#d7d4cb'],.72,.009,44,.0078,116)
    _tool_marks(grain)
    flank = age('學海 · 粗凿石座',['#62635f','#87877f','#a4a198','#c2bcb0'],.79,.01,15,.0135,76)
    root.data.materials[0] = grain
    root.data.materials.append(flank)
    for f in root.data.polygons:
        if f.center.z<.998 or abs(f.normal.y)<.5:
            f.material_index=1
    # The photograph of the garden shows the artist's given name in two small
    # characters at the left of 海. Keep the scene's own editable calligraphic font.
    template = next(o for o in root.children if o.type=='FONT' and o.data.body=='學')
    signatures = []
    for ch,z in [('植',1.869),('元',1.552)]:
        o = template.copy()
        o.data = template.data.copy()
        o.data.body = ch
        o.name = '學海 | 落款 · '+ch
        o.data.name = o.name
        o.data.extrude = .002
        o.data.bevel_depth = .0012
        root.users_collection[0].objects.link(o)
        signatures.append((o,z))
    bpy.context.view_layer.update()
    for o,z in signatures:
        xs,ys,_ = zip(*o.bound_box)
        sx,sy = .211/(max(xs)-min(xs)), .225/(max(ys)-min(ys))
        o.scale = (sx,sy,1)
        o.location = (-.520-.5*(max(xs)+min(xs))*sx,-.266,z-.5*(max(ys)+min(ys))*sy)
    # Small unprinted channels in the original red seal. No invented seal script.
    seal = next(o for o in root.children if o.name.startswith('朱印'))
    seal.scale.y=.52
    seal.location.y=-.266
    q = Batch()
    for i in (-1,1):
        q.b(-.52+.073*i,-.2696,1.195,.006,.001,.153,grain)
        q.b(-.52,-.2696,1.195+.073*i,.153,.001,.006,grain)
    q.b(-.52,-.2696,1.195,.004,.001,.147,grain)
    q.b(-.52,-.2696,1.195,.147,.001,.004,grain)
    _install(q,root,'學海 | 方章分界')
    root['落款参考'] = 'fanghua_park.jpg · '+REFERENCE
    root[MARK] = VERSION


def _zhixing(root):
    """Create a flush bush-hammered panel within the original peacock granite."""
    import bmesh
    rind = age('知行 · 孔雀绿原石',['#192422','#343f38','#49534b','#777c6e'],.76,.025,18,.009,109)
    face_mat = age('知行 · 磨石面',['#555e53','#757d6e','#8b9487','#a2aa98'],.64,.013,27,.0034,156)
    gild = age('知行 · 泥金',['#b17629','#d59830','#ebb84a','#ffcf62'],.365,.485,16,.00054,129)
    base = age('知行 · 磨黑底座',['#182020','#27312f','#333e39','#44504a'],.29,.04,31,.00085,185)
    root.data.materials[2] = rind
    root.data.materials[1] = base
    root.data.materials.append(face_mat)
    polished = len(root.data.materials)-1
    bm = bmesh.new()
    bm.from_mesh(root.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000025)
    edges = [e for e in bm.edges if all(v.co.z>.575 and abs(v.co.x)<1.1 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm,edges=edges,cuts=9,use_grid_fill=True)
    rng = Random(1923)
    for v in bm.verts:
        x,y,z = v.co
        if z<.603 or abs(x)>1.1:
            continue
        # Keep the quarry profile at the edges, blend into a level writing field.
        outside = max(abs(x)-.714,.94-z,z-3.515)
        u = min(1.,max(0.,outside/.112))
        v.co.x += rng.uniform(-.009,.009)*u
        v.co.z += rng.uniform(-.012,.012)*u
        if abs(y)>.409:
            d = .51 + u*(.005 + .55*(abs(y)-.51) + rng.uniform(-.012,.012))
            v.co.y = d if y>0 else -d
        else:
            v.co.y += rng.uniform(-.009,.009)*u
    bm.normal_update()
    for f in bm.faces:
        x,y,z = f.calc_center_median()
        if f.material_index!=2 or abs(y)<.486:
            continue
        dx = .687+.012*sin(z*13)+.009*sin(z*28)
        hi = 3.493-.047*x+.011*sin(24*x)
        low = .956+.02*sin(x*7)
        if abs(x)<dx and low<z<hi:
            f.material_index=polished
    bm.to_mesh(root.data)
    bm.free()
    root.data.update()
    layer = next(o for o in root.children if o.type=='MESH' and o.name.startswith('知行 |'))
    red = layer.data.materials[2]
    q=Batch()
    q.b(0,0,.341,2.363,1.392,.441,base)
    for sy in (-1,1):
        for z in (1.282,1.589):
            q.b(.578*sy,sy*.5115,z,.188,.006,.174,red)
    _install(q,root,'知行 | 石座与双印',layer)
    for m in layer.modifiers:
        if m.type=='BEVEL':
            m.width=.002
    for o in root.children:
        if o.type!='FONT':
            continue
        sy=1 if o.location.y>0 else -1
        seal = o.data.body in ('北京','交大')
        o.location.y = sy*(.516 if seal else .512)
        o.data.extrude = .0014 if seal else .0046
        o.data.bevel_depth = .0011 if seal else .0023
        if not seal:
            o.data.materials[0]=gild
    root['石材参照'] = '孔雀绿花岗岩 · '+REFERENCE
    root[MARK]=VERSION


def build():
    """Upgrade the existing monument exactly once. All geometry is local to its root."""
    root = bpy.data.objects['饮水思源碑 | 本体']
    if root.get(MARK) != VERSION:
        base,buff,seam = _plinth_and_columns(root)
        _emblem(root)
        _screen(root,base)
        _bed(root,base,buff,seam)
        root[MARK] = VERSION
    for name,fn in [('學海 · 石屏与抱鼓石',_fanghua),('知行校训石 | 本体',_zhixing)]:
        obj = bpy.data.objects.get(name)
        if obj is not None and obj.get(MARK)!=VERSION:
            fn(obj)
    return root


if __name__ == "__main__":
    build()
