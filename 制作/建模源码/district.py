"""Distant northern skyline in the closing crane shot. OSM footprints plus inferred heights and trees."""
import bpy,os,sys,math,json,random
from pathlib import Path
from mathutils import Vector
from math import tau
from surface import *
def retire():
    # After all the local OSM blocks, geo.city() appended 4-sided placeholder boxes
    # with a cap and a variable number of facade strips. Retire boxes in the new map.
    import bmesh
    old=bpy.data.objects['窗影 · 西直门远景']
    bm=bmesh.new();bm.from_mesh(old.data);bm.faces.ensure_lookup_table()
    roofs=[f.index for f in bm.faces if old.data.materials[f.material_index].name=='远景 | 沥青']
    faces=[]
    for j,r in enumerate(roofs):
        x,y,_=bm.faces[r].calc_center_median()
        if not (-2150<x<1500 and 980<y<1950):continue
        if len(bm.faces[r].verts)!=4:continue
        nxt=roofs[j+1] if j+1<len(roofs) else None
        end=nxt-len(bm.faces[nxt].verts) if nxt is not None else len(bm.faces)
        faces.extend([bm.faces[k] for k in range(r-4,end)])
    print('retire distant proxy',len(faces),flush=True)
    bmesh.ops.delete(bm,geom=faces,context='FACES');bm.to_mesh(old.data);bm.free();old.data.update()
def build():
    if bpy.data.objects.get('北望 · 街坊及天际线'):return
    group('BG | 北望 · 海淀')
    data=json.loads((Path(ROOT)/'sources/geo/north_scene.json').read_text())
    retire()
    rng=random.Random(3497);R=rng.uniform
    def mats(key,colors,r=.84,g=0):return [mat('北望 · '+key+str(i),v,r,g,0) for i,v in enumerate(colors)]
    wall=mats('墙体',['#948b7c','#a19283','#bdb2a7','#a49986','#777568','#b1a694','#a99891','#aba39b','#c9c1ac','#c6b39f'])
    roof=mats('屋面',['#6b6965','#74726a','#6a625a','#83746d','#5c666e','#8c7467'])
    glass=mats('窗影',['#4d565b','#546272','#6d7273','#7a7371','#686864','#656975','#696468'],.402,.27)
    paving=mats('道路',['#666664','#827e74','#65635e'])
    p=Parts()
    for i,h,poly in data['buildings']:
        n=len(poly);m=rng.choice(wall);md=rng.choice(glass);mr=rng.choice(roof)
        if sum((u-x)*(v+y) for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]))>0:poly=list(reversed(poly))
        v=[(x,y,z) for z in (-.35,h) for x,y in poly]
        p.add(v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m)
        p.add(v[n:],[tuple(range(n))],mr)
        if h<9:continue
        fl=max(1,round(h/3.35));factor=R(.34,.56)
        for (x,y),(u,w) in zip(poly,poly[1:]+poly[:1]):
            L=math.hypot(u-x,w-y)
            if L<5.81:continue
            a=(u-x)/L;b=(w-y)/L
            if a<-.73:continue
            X=x+.087*b;Y=y-.087*a
            for j in range(fl):
                v=h*(j+.49)/fl
                G=md if rng.random()<.78 else rng.choice(glass)
                e=h*factor*.5/fl
                p.add([(X+a*z,Y+b*z,v+t) for z,t in [(.87,-e),(L-.87,-e),(L-.87,e),(.87,e)]],[(0,1,2,3)],G)
            if L>18:
                p.b((x+u)*.5,(y+w)*.5,h+.19,L,.296,.58,m,math.atan2(b,a))
                if rng.random()<.44:
                    p.b(x+a*L*.41-2.9*b,y+b*L*.41+2.9*a,h+1.322,5.54,3.84,2.65,m,math.atan2(b,a))
    o=p.end('北望 · 街坊及天际线')
    o['来源']='© OpenStreetMap contributors | sources/north.json'
    o['用途']='900 m 以北航拍背景，简化形体，未标注的建筑高度与色泽按街坊推估'
    for j,(width,path) in enumerate(data['roads']):
        z=.019+.0021*(j%8)
        for (x,y),(u,w) in zip(path,path[1:]):
            L=math.hypot(u-x,w-y)
            if L<.67 or y<893 or y>2020:continue
            a=(u-x)/L*width*.5;b=(w-y)/L*width*.5
            p.add([(x-b,y+a,z),(x+b,y-a,z),(u+b,w-a,z),(u-b,w+a,z)],[(0,1,2,3)],paving[j%3])
    p.end('北望 · 远景路网')
    foliage=mats('秋叶',['#555439','#5f542a','#4b512e','#504029','#47442c','#514933','#3d4735','#6b5835','#585742','#6c5e3a'])
    shade=mats('树下',['#363e2a','#423c27','#545033'])
    trunk=mats('树干',['#494433'])[0]
    for x,y in data['trees']:
        for j in range(rng.randint(1,2)):
            u=x+j*R(-6,6);w=y+j*R(-6,6);h=R(7,16);rad=h*R(.298,.545);m=rng.choice(foliage);k=rng.choice(shade);q=R(0,pi)
            p.r((u,w,-.4),(u,w,h*.42),.329,trunk,4)
            v=[(u+j0*rad*cos(q+tau*i/5),w+j0*rad*sin(q+tau*i/5),h*(t0+R(-.05,.06))) for j0,t0 in [(.729,.34),(1,.574),(.732,.839)] for i in range(5)]+[(u+.5,w-.5,h),(u,w,h*.277)]
            p.add(v,[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]+[(i,16,(i+1)%5) for i in range(5)],k)
            p.add(v[5:16],[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]+[(i+5,(i+1)%5+5,10) for i in range(5)],m)
    o=p.end('北望 · 城市林带')
    for f in o.data.polygons:f.use_smooth=True
