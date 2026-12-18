"""Generate campus facades from OSM ways, in the project's local metric grid."""
import bpy, json, math
from pathlib import Path
from mathutils import Vector, geometry

def generate(group, source):
    data = json.loads(Path(source).read_text())['elements']
    nodes = {n['id']:Vector(((n['lon']-116.33689695)*85445,
                            (n['lat']-39.95047325)*111132,0))
             for n in data if n['type']=='node'}
    ways = {w['id']:w for w in data if w['type']=='way'}
    def outline(w):
        return [nodes[k] for k in w['nodes'][:-1] if k in nodes]
    boundary = outline(ways[266512538])
    def inside(p):
        return sum((a.y>p.y)!=(b.y>p.y) and
                   p.x < a.x+(p.y-a.y)*(b.x-a.x)/(b.y-a.y)
                   for a,b in zip(boundary,boundary[1:]+boundary[:1]))%2
    def material(name, rgb, metal=0):
        m=bpy.data.materials.new('秋园 · '+name)
        m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        m.diffuse_color=(*rgb,1)
        bs.inputs['Base Color'].default_value=m.diffuse_color
        bs.inputs['Metallic'].default_value=metal
        bs.inputs['Roughness'].default_value=.26 if metal else .74
        return m
    mats=[material('灰砂',(.55,.47,.36)),material('赤陶',(.37,.14,.073)),
          material('白瓷',(.71,.67,.57)),material('窗',(.068,.128,.17),.63),
          material('玻璃',(.134,.212,.25),.55),material('窗台',(.76,.71,.61)),
          material('屋面',(.24,.225,.21)),material('遮阳',(.23,.155,.104))]
    count=0
    for k,w in ways.items():
        tag=w.get('tags',{})
        if 'building' not in tag or w['nodes'][0]!=w['nodes'][-1]:continue
        p=outline(w)
        if len(p)<3 or not inside(sum(p,Vector())/len(p)):continue
        area=sum(a.x*b.y-b.x*a.y for a,b in zip(p,p[1:]+p[:1]))/2
        if abs(area)<14:continue
        if area<0:p.reverse()
        try:levels=int(tag['building:levels'])
        except (KeyError,ValueError):levels=2 if abs(area)<320 else 5+k%2
        levels=max(1,min(30,levels))
        h=levels*3.45+.55
        pts=[];faces=[];ids=[]
        def face(points,slot):
            j=len(pts);pts.extend(points);faces.append(list(range(j,len(pts))));ids.append(slot)
        for tri in geometry.tessellate_polygon([p]):
            face([(p[i].x,p[i].y,h) for i in tri],6)
        for a,b in zip(p,p[1:]+p[:1]):
            d=b-a;length=d.length
            if length<.05:continue
            u=d.normalized();n=Vector((u.y,-u.x,0))
            def pt(x,y,z):
                v=a+u*x+n*y
                return (v.x,v.y,z)
            def panel(x,X,y,z,Z,slot):
                face([pt(x,y,z),pt(X,y,z),pt(X,y,Z),pt(x,y,Z)],slot)
            panel(0,length,0,-.08,h,k%3)
            panel(0,length,.045,h-.31,h+.24,5)
            panel(0,length,.036,0,.57,7)
            if length<2.25:continue
            bays=max(1,round(length/3.38));span=length/bays
            for j in range(levels):
                z=j*3.45+1.02
                panel(0,length,.02,z+2.09,z+2.22,5)
                for i in range(bays):
                    x=span*(i+.15);X=span*(i+.85)
                    panel(x,X,.06,z,z+1.94,3+int((i*13+j*7+k)%11<3))
                    m=(x+X)/2
                    panel(m-.044,m+.044,.092,z,z+1.94,5)
                    panel(x,X,.091,z+1.43,z+1.50,5)
                    panel(x-.08,X+.08,.17,z-.12,z,5)
                    face([pt(x-.08,.17,z),pt(X+.08,.17,z),pt(X+.08,0,z),pt(x-.08,0,z)],5)
        name='OSM '+str(k)+' · '+tag.get('name','校园建筑')
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(pts,[],faces)
        for m in mats:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',ids)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh);group.objects.link(ob)
        ob['osm_way']=k;count+=1
    print('OSM buildings',count,flush=True)
