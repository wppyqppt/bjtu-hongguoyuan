"""Wind above the 400m, switchyards and the two campuses.
Additional visible roof coverings and furnishings are designed details.
Operate on a copy of the 3-D stage only, in object-local survey coordinates.
"""
import bpy, random, math, zlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from surface import group, Parts, mat, linear
import rooftops as rt, trackfinish, machined
from assets import age
from math import pi
O=bpy.data.objects
M=bpy.data.materials

def tennis():
    o=O[trackfinish.LEGACY];w=O[trackfinish.WEST]
    matx=w.matrix_world.inverted()@o.matrix_world
    me=o.data
    # Exactly the perimeter slab and four small courts. Do not shift the baskets.
    apron=age('网球 · 绿丙烯酸',['#294849','#3e6661','#487267','#637e72'],.751,0,1.27,.0007,194)
    resin=age('网球 · 秋蓝丙烯酸',['#214c67','#285c7d','#34699a','#5481a2'],.796,0,2.64,.0008,205)
    for j in (5912,5913):
        face=me.polygons[j]
        assert face.area>1600 and abs((matx@face.center).z-.12)<.001
    machined.assign(me,[5912,5913],apron)
    p=Parts()
    for k in range(4):
        a=5926+12*k
        vs={i for j in (a,a+1)for i in me.polygons[j].vertices}
        assert all(abs((matx@me.vertices[i].co).z-.12)<.001 for i in vs)
        cen=sum((matx@me.vertices[i].co for i in vs),V())/len(vs)
        # The imported top face has separate indices from its vertical wall.
        # Move every occurrence of its upper corners and leave the bottom fixed.
        for j in {v for f in me.polygons[a-10:a+2] for v in f.vertices}:
            pos=matx@me.vertices[j].co
            if (pos.xy-cen.xy).length<17. and abs(pos.z-.12)<.001:me.vertices[j].co.z+=.013
        machined.assign(me,[a,a+1],resin)
        # Include inner singles sidelines. Existing doubles lines and tape remain in the survey mesh.
        y=math.atan2(.124,11.8)
        for sg in (-1,1):
            p.b(cen.x+sg*4.115*math.cos(y),cen.y+sg*4.115*math.sin(y),.1345,.057,23.91,.003,me.materials[2],y)
    me.update()
    for k in range(4):assert abs((matx@me.polygons[5926+12*k].center).z-.133)<.0001
    t=p.end('网球 · 四片场地的单打线');t.parent=w
    print('TENNIS SURFACES 4 +.013 m',flush=True)

def glazing():
    # Maintain the UV variation inside the existing 8 x 8 blind texture atlas.
    out=[]
    for idx,(tone,weight,coat) in enumerate((
        ('#465b67',(1.42,1.65,1.75),.265),('#475962',(2.17,2.07,2.02),.202),
        ('#6a6d6b',(2.84,2.64,2.30),.151),('#364a58',(1.27,1.46,1.58),.301),
        ('#5a7078',(1.54,1.66,1.92),.276),('#3f4953',(1.,1.17,1.29),.255),
        ('#746d5e',(3.04,2.85,2.50),.146))):
        g=M['A · 深色玻璃'].copy()
        g.name='教研楼 · 低辐射玻璃 · '+str(idx+1)
        g.diffuse_color=linear(tone)
        t=g.node_tree;bs=next(v for v in t.nodes if v.type=='BSDF_PRINCIPLED')
        blinds=next(v for v in t.nodes if '玻璃后方'in v.label)
        blinds.inputs[1].default_value=weight
        v=t.nodes.new('ShaderNodeVectorMath')
        v.operation='ADD';v.location=(-194,521);v.label='室内衬层 · 素纱与涂膜'
        v.inputs[1].default_value=linear(tone)[:3]
        t.links.new(blinds.outputs[0],v.inputs[0]);t.links.new(v.outputs[0],bs.inputs['Base Color'])
        for n in t.nodes:
            if n.type=='MATH' and n.operation=='MULTIPLY_ADD':
                n.inputs[1].default_value=.116;n.inputs[2].default_value=.057+.011*(idx%3)
        for key,b in [('Coat Weight',.37),('Coat Roughness',.086),('Metallic',coat),('IOR',1.51),('Specular IOR Level',.645)]:bs.inputs[key].default_value=b
        out.append(g)
    return out

def elevation(b,looks,graph):
    name=b['arch_id'];me=b.data
    assert me.users==1
    material='蓝灰玻璃' if name in ('activity_center','aux_east_lab_4') else '深色玻璃'
    glass=list(machined.boxes(me,material))
    # Electrical and Yifu already have inner and outer window frames.
    framed=name in ('electrical_bldg','yifu_building')
    tree=BVHTree.FromObject(b,graph);rng=random.Random(zlib.crc32(b.name.encode()))
    p=Parts();n=0;bay=0
    cill=mat('教研楼 · 洗石子窗台','#a79e8f',.715,.039,.12,3.45,.026)
    mid=mat('教研楼 · 烤漆铝合金','#928976' if name=='arch_art_bldg' else '#686d6b',.37,.446,.097,10.2,.022)
    bright=mat('教研楼 · 反光外框','#beb6aa',.313,.529,.107,9,.028)
    frame=mid if name!='arch_art_bldg' else bright
    for c,s,ids,fs in glass:
        if s[2]>2.65 or min(s[:2])>.21:continue
        idx=rng.choices(list(range(7)),weights=(27,14,8,21,15,12,3))[0]
        machined.assign(me,fs,looks[idx]);bay+=1
        if framed:continue
        ax=int(s[1]<s[0]);d=s[ax];w=s[1-ax];h=s[2]
        def distance(sgn):
            v=V((0,sgn,0)) if ax else V((sgn,0,0))
            origin=V(c)+v*(d*.5+.0041)
            hit=tree.ray_cast(origin,v,1.9)
            return hit[3] if hit[0] is not None else 2.
        sides=distance(-1),distance(1)
        side=1 if sides[1]>sides[0] else -1
        if abs(sides[1]-sides[0])<.0001:
            side=1 if c[ax]>0 else -1
            if name=='activity_center' and ax==1 and abs(c[1]-12.45)<.27:side=1
        ang=0 if ax else -pi*.5
        def bar(u,v,z,W,D,H,m):
            v=side*(d*.5+v)
            p.b(c[0]+(u if ax else v),c[1]+(v if ax else -u),c[2]+z,W,D,H,m,ang)
        for sg in (-1,1):
            bar(sg*(w*.5-.019),.008,0,.081,.087,h+.075,frame)
            bar(0,.009,sg*(h*.5-.018),w-.119,.079,.074,frame)
        for off in ((-.174*w,.174*w) if w>2.8 else (0.,)):
            bar(off,.019,0,.064,.071,h-.091,mid)
        bar(0,.038,.214*h,w-.119,.052,.057,frame)
        bar(0,-.008,-.5*h-.062,w+.164,.241,.096,cill)
        n+=1
    if p.v:
        o=p.end('窗台与分扇 · '+b.name.split(' · ')[-1]);o.parent=b
        o['构造']='按原立面玻璃包围盒及室外射线推设，屋面、窗框色为表现性复原'
    print('BAYS',name,bay,'frames',n,flush=True)

def membrane(label,colors,frequency):
    m=age('屋面 · '+label,colors,.781,.051,frequency,.00128,140)
    # Real-metre torch-on rolls, independently mottled overruns and pale joints.
    t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    roll=t.nodes.new('ShaderNodeTexBrick');roll.label='卷材错缝与压边'
    roll.location=(-941,838);roll.offset=.333;roll.offset_frequency=3
    t.links.new(tc.outputs['Object'],roll.inputs['Vector'])
    for k,v in [('Scale',1.),('Mortar Size',.017),('Mortar Smooth',.76),('Brick Width',7.8),('Row Height',1.04),('Color1',(.61,.61,.58,1)),('Color2',(.97,.94,.89,1)),('Mortar',(.21,.215,.22,1))]:roll.inputs[k].default_value=v
    q=t.nodes.new('ShaderNodeMixRGB');q.blend_type='MULTIPLY';q.inputs[0].default_value=.563;q.location=(-219,600);q.label='卷材与矿粒砂面'
    t.links.new(p.inputs['Base Color'].links[0].from_socket,q.inputs[1])
    t.links.new(roll.outputs['Color'],q.inputs[2]);t.links.new(q.outputs[0],p.inputs['Base Color'])
    return m
def glass_roof(b):
    # Match the four measured corners of each panel. One panel is partly
    # embedded in the stair head. Omit this opening where the head interrupts.
    import bmesh
    me=b.data
    m=M['A · 钴蓝幕墙']
    p=Parts();rem=set()
    bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
    for f in bm.faces:
        c=f.calc_center_median()
        if not(-23.3<c.x<-16.7 and -15.9<c.y<-11.1 and 8.70<c.z<10.83):continue
        if any(abs(v.co.x+20)>3.23 or abs(v.co.y+13.5)>2.35 for v in f.verts):continue
        if me.materials[f.material_index].name in [m.name,'A · 矿物涂层 · concrete_mid','A · 矿物涂层 · concrete_light']:rem.add(f)
    count=len(rem)
    assert count==36,count
    if count:
        bmesh.ops.delete(bm,geom=list(rem),context='FACES')
        bm.to_mesh(me);me.update()
    bm.free()
    panes=[f for f in me.polygons if me.materials[f.material_index]==m and .96<f.normal.z<.981 and f.center.z>9.98 and f.area>8.]
    assert len(panes)==38,len(panes)
    machined.assign(me,[v.index for v in panes],rt.M.glass)
    for x in (-20,-10,0,10,20):
        for y in (-13.5,-4.5,4.5,13.5):
            if x==-20 and y==-13.5:continue
            for i in range(6):
                u=x-2.9+i*1.16
                p.r((u,y-1.947,9.758),(u,y+1.745,10.681),.046 if i in (0,5) else .034,rt.M.silver,6)
            for j in range(3):
                v=y-1.946+j*1.8435;h=9.761+j*.4595
                p.b(x,v,h,5.91,.062,.056,rt.M.metal)
            p.b(x,y-2.018,9.656,6.025,.136,.159,rt.M.fins)
            p.b(x,y-2.074,9.757,6.069,.059,.063,rt.M.silver)
    # Centre gutter and repeated downspout channels over roof, well clear of bays.
    for y in (-9.,0.,9.):
        p.b(0,y,9.237,54.55,.113,.043,rt.M.drain)
        p.b(0,y+.086,9.244,54.54,.045,.05,rt.M.foot)
        for x in (-26.73,26.73):
            p.b(x,y,9.267,.59,.43,.045,rt.M.rubber)
            for j in range(5):p.b(x-.19+.095*j,y,9.298,.039,.391,.036,rt.M.fins)
    ob=p.end('机械实验馆 · 采光窗压条、檐沟及雨篦');ob.parent=b
    print('SKYLIGHTS',len(panes)//2,'removed blocked geometry',count,flush=True)

def gym(b):
    # Profile the sheets around the existing transverse expansion ribs.
    p=Parts()
    alu=age('屋面 · 直立锁边板',['#798180','#9ea6a6','#acb5b5','#bbc1bf'],.44,.423,.9,.00066,134)
    me=b.data
    panels=[f.index for f in me.polygons if abs(f.center.z-22.5)<.001 and f.normal.z>.99 and f.area>1600]
    assert len(panels)==4,len(panels)
    machined.assign(me,panels,alu)
    for sg in (-1,1):
        for k in range(79):
            x=sg*(9.78+k*.607)
            p.b(x,0,22.532,.052,70.395,.069,rt.M.metal)
        for q in (-1,1):
            p.b(sg*33.5,34.94*q,22.59,47.91,.083,.18,rt.M.fins)
            p.b(sg*33.5,35.09*q,22.584,47.93,.155,.175,rt.M.metal)
        for y in (-33.7,32.8):
            for k in range(8):
                x=sg*(14.19+5.41*k)
                p.b(x,y,22.634,.94,1.102,.267,rt.M.foot)
                p.b(x,y,22.841,.828,1.015,.163,rt.M.fins)
                p.b(x,y,22.976,1.048,1.179,.137,rt.M.silver)
        p.b(sg*7.022,0,22.737,.138,70.08,.269,rt.M.fins)
    o=p.end('综合体育馆 · 屋面折边与低位排气帽');o.parent=b

def fit_roofs(buildings,graph):
    offwhite=membrane('浅灰矿粒砂面卷材',['#817972','#a4a4a2','#b4b3af','#babeae'],.43)
    taupe=membrane('灰褐色预铺面层',['#605d56','#868583','#96958d','#8c8677'],.23)
    grey=membrane('石英防水层',['#6c716d','#8f9493','#a29f9d','#8b8b83'],.362)
    rt.SITES['scitech_tower']=[
      ('room',5.2,4.9,2,10.7),('room',-13.1,-5.6,0,7.4),
      ('supply',-4.,.29,0,25.81),('supply',15.67,4.32,1,8.04),
      ('ac',-13.39,3.37,0,6),('ac',-13.39,6.13,0,6),
      ('cap',3.96,-6.12,1,4),('ac',10.02,-4.05,2,5),
      ('rail',-2.45,10.61,0,37.09),('rail',-5.61,-9.77,0,33.52),
      ('rail',-24.9,0,1,17.81),('line',-21.32,-.58,1,19.87)]
    rt.SITES['mech_lab']=[
       ('ac',-25.45,6.75,1,6),('supply',25.61,-3.22,1,22.41),('cap',-13.41,18.79,0,6),
       ('cap',11.94,18.79,0,5),('cap',1.31,-18.68,0,4),('supply',11.86,-18.76,2,10.2),
       ('rail',4.43,20.67,0,38.2)]
    rt.SITES['zhixing_tower']=[('cap',-21.97,-2.16,0,5),('room',4.75,1.37,0,7.7),
       ('ac',-11.17,3.61,0,5),('ac',24.2,4.05,0,6),('supply',26.18,-2.1,0,16.86)]
    for key,base,zs,area in [('scitech_tower',taupe,(49.05,43.15),.001),
        ('electrical_bldg',offwhite,(27.79,),500.),('yifu_building',offwhite,(28.22,),500.),
        ('mech_lab',grey,(9.22,),1000.)]:
        b=buildings[key];me=b.data
        inds=[f.index for f in me.polygons if any(abs(f.center.z-z)<.004 for z in zs)and f.normal.z>.999 and f.area>area]
        assert inds,key
        machined.assign(me,inds,base)
    for key,z in [('dorm_23',17.05),('shijiyuan_dorm',13.25),('aux_east_lab_4',15.7)]:
        me=buildings[key].data
        targets=[f.index for f in me.polygons if f.normal.z>.998 and abs(f.center.z-z)<.006 and f.area>115.]
        assert targets,key
        machined.assign(me,targets,grey)
    rt.SITES['dorm_23']=[('cap',-7.4,1.49,0,3),('room',5.,1.47,0,5.12),('ac',-2.41,-3.7,0,3)]
    rt.SITES['shijiyuan_dorm']=[('cap',0,5.36,1,3),('supply',.45,-4.56,1,8.6)]
    rt.SITES['aux_east_lab_4']=[('supply',-6.41,0,0,12.5),('cap',4.24,0,0,3),('ac',12.25,1.,0,3)]
    canopy=buildings['west_rostrum']
    me=canopy.data
    top=[f.index for f in me.polygons if f.normal.z>.998 and abs(f.center.z-10.)<.0001 and f.area>300.]
    assert len(top)==2
    machined.assign(me,top,rt.M.metal)
    q=Parts()
    for j in range(52):
        x=-20.91+.82*j
        q.b(x,-.95,10.038,.049,14.55,.083,rt.M.silver)
    for v in [-8.14,6.24]:
        q.b(0,v,10.067,42.46,.105,.151,rt.M.fins)
    q.end('西校场 · 看台金属屋盖与排水').parent=canopy
    glass_roof(buildings['mech_lab'])
    gym(buildings['comp_gym'])
    bpy.context.view_layer.update()
    count=0
    for key in ('scitech_tower','mech_lab','zhixing_tower','dorm_23','shijiyuan_dorm','aux_east_lab_4'):
        count+=rt.prepare(buildings[key],graph,True)[0]
    east={
     '东教一楼':[('supply',-5,2.45,0,22.28),('room',18.,2.05,0,8.42),('cap',24.6,3.2,1,4),
       ('ac',-9.63,6.07,0,5),('ac',-9.63,8.95,0,5),('rail',-22.7,10.7,0,41.7),
       ('cap',-33.3,6.01,0,6),('supply',31.,5.47,2,8.91),('lantern',6.,-1.64,0,6),
       ('line',-12.,-8.,0,71.43),('ac',39.,-7.7,0,4)],
     '东教二楼':[('lantern',-7,.28,0,10),('lantern',7,.28,0,10),
       ('supply',-24.5,5.09,0,14.04),('ac',-13.11,4.87,0,4),
       ('ac',25.56,4.67,0,4),('ac',35.,4.67,0,4),('cap',-.47,5.91,0,4),
       ('cap',-42.6,-.5,1,3),('rail',-1.,-7.,0,78.4)],
     '东教三楼':[('supply',.38,-.5,2,12.7),('ac',10.04,4.37,2,4),
       ('cap',-11.41,4.46,0,4),('rail',.25,7.84,0,40.62)],
     '东区食堂':[('supply',0,-7.22,0,35.6),('supply',9.6,-.18,1,9.4),
       ('cap',4.,-12.32,0,6),('cap',-12.,-12.32,0,5),('ac',-12.5,4.54,1,4),
       ('cap',15.46,-3.,1,3),('lantern',2.,10.,0,5),('rail',-9.12,14.7,0,16.35)],
     '东四公寓':[('cap',-5.67,-.07,0,4),('cap',5.67,-.07,0,4),('supply',-11.1,4.05,0,12.97),
       ('ac',16.,4.1,2,3),('line',-2.6,6.3,0,37.2)],
     '东五公寓':[('cap',2.65,0,0,5),('cap',-9.62,.16,0,5),('ac',18.84,4.47,2,3),('supply',7.,4.36,2,13.9),
       ('ac',-22.43,4.46,0,3),('rail',-1.5,-6.65,0,50.26)],
     '科教大楼':[('ac',6.,-3.93,0,4),('cap',12.15,2.5,0,5),('supply',-1.,-.65,0,13.9)],
     '继续教育':[('cap',7.58,1.34,0,4),('ac',-4.06,1.33,0,4)],
     '东区图书馆':[('cap',-8.3,1.22,0,3)]}
    for j,(key,locations) in enumerate(east.items()):
        shell=O['东 | '+key];me=shell.data
        assert not shell.get('arch_id')
        sheet=me.materials.find('东区 | 平屋面防水层')
        assert sheet>=0
        me.materials[sheet]=[taupe,grey,offwhite,grey][j%4]
        rt.SITES[key]=locations
        shell['arch_id']=key
        try:
            # Roll edges are 9.5 mm above membrane level in the eastern buildings.
            count+=rt.prepare(shell,graph,True,seam_mm=11)[0]
        finally:del shell['arch_id']
    print('NEW PLANT',count,flush=True)
    assert count>=50

def build():
    mark='A6 | 秋风 · 立面窗扇与屋盖'
    assert mark not in bpy.data.collections
    group(mark)
    rt.palette();tennis()
    graph=bpy.context.evaluated_depsgraph_get()
    gl=glazing()
    bs={o.get('arch_id'):o for o in bpy.context.scene.objects if o.name.startswith('外壳 · ') and o.type=='MESH'}
    distant=bs['env-nw-family-historic'].data
    r=random.Random(472)
    for c,s,ids,fs in list(machined.boxes(distant,'深色玻璃')):
        if s[2]<2.2:machined.assign(distant,fs,r.choice(gl[:6]))
    for k in ('electrical_bldg','yifu_building','arch_art_bldg','activity_center','zhixing_tower','mech_lab','dorm_23','shijiyuan_dorm','aux_east_lab_4','civil_bldg'):
        elevation(bs[k],gl,graph)
    fit_roofs(bs,graph)
    bpy.context.view_layer.update()
