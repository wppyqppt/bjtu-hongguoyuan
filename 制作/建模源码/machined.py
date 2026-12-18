"""Southern facade of the Mechanical Engineering building. Operates in its local metre axes.
Photographic guide: sources/arch/reference/pano_mech_south_main.png. The west end,
seen in rolls 19 + 20, remains intact. All additions are in the original collection.
"""
import bpy
import random
from math import cos,sin,pi,tau
from mathutils import Vector
from surface import Parts,mat,linear
from assets import age
import core

TAG='机械楼 · 南立面校核'
AC='机械楼 · 冷凝机架及管束'
BAYS='机械楼 · 南窗及泛水'
HALL='机械楼 · 入口及陶砖腰线'
BEDS='机械楼 · 门前冬青'
CENTRES=(-31.,-25.5,-18.5,-11.5,-4.5,2.5,9.5,15.2)
M=bpy.data.materials
def boxes(me,material):
    slot=me.materials.find('A · '+material)
    assert slot>=0
    faces=[p for p in me.polygons if p.material_index==slot]
    assert len(faces)%12==0
    for i in range(0,len(faces),12):
        block=faces[i:i+12]
        ids=sorted({j for p in block for j in p.vertices})
        assert len(ids)==24
        cols=list(zip(*(me.vertices[j].co for j in ids)))
        center=tuple(round((min(v)+max(v))/2,4) for v in cols)
        size=tuple(round(max(v)-min(v),4) for v in cols)
        yield center,size,ids,[f.index for f in block]

def remap(me,box,c,s):
    center,size,ids,faces=box
    for j in ids:
        v=me.vertices[j].co[:]
        me.vertices[j].co=[c[k]+(v[k]-center[k])*s[k]/size[k]for k in range(3)]

def assign(me,faces,m):
    i=me.materials.find(m.name)
    if i<0:i=len(me.materials);me.materials.append(m)
    for j in faces:me.polygons[j].material_index=i

def savepart(b,p,name):
    m=bpy.data.meshes.new(name)
    m.from_pydata(p.v,[],p.f);m.update()
    for a in p.mats:m.materials.append(a)
    m.polygons.foreach_set('material_index',p.idx)
    o=bpy.data.objects.new(name,m);b.users_collection[0].objects.link(o)
    o.matrix_world=b.matrix_world.copy()
    o['arch_id']=b['arch_id'];o[TAG]=True
    return o

def material():
    global iron,sill,seal,fan,cable,wire,frames,cases,window,marble,shadow,water,coil,marks
    iron=age('机楼 · 角锌板',['#4f504b','#848887','#9a9a94','#856044'],.541,.56,12,.0016,129,2.)
    sill=age('机楼 · 窗盘滴水',['#a39985','#c4c2b7','#cac6b4','#9c8c77'],.65,.09,8,.0019,134,1.35)
    shadow=mat('机楼 · 纱窗胶条','#363738',.564,.065,.219,27,.027)
    seal=mat('机楼 · 防震垫','#29292a',.878,.21,.166,43,.052)
    fan=mat('机楼 · 轴流叶扇','#373733',.661,.342,.13,23,.018)
    coil=mat('机楼 · 盘管通风孔','#1d2628',.819,.16,.14,30,.027)
    wire=mat('机楼 · 防触格栅','#939289',.472,.561,.121,32,.019)
    water=mat('机楼 · 明槽漏水管','#898480',.516,.373,.183,14,.026)
    cable=mat('机楼 · 管束保温包覆','#b8b09e',.68,.07,.17,18,.02)
    marble=mat('机楼 · 柱脚灰麻','#857f73',.55,.03,.23,26,.068)
    frames=[mat('机楼 · 窗铝 '+str(i),c,.334+i*.038,.38,.087,14,.013)for i,c in enumerate(('#c7c8bd','#c7c6bf','#d4d4ca','#a9aaa1','#c7c2b3'))]
    cases=[mat('机楼 · 外机 '+str(i),c,.452+i*.034,.237,.129,14,.019)for i,c in enumerate(('#d7d7ce','#d0cdbf','#bcbdb5','#abaea4','#d5cfbc','#adada9'))]
    marks=[mat('机楼 · 珐琅铭牌 '+str(i),c,.49,.4,.064,14,.01)for i,c in enumerate(('#8a2e20','#245584','#4c525e'))]
    from sidelight import layer
    window=[layer('阅览室玻璃','机楼南窗 '+str(i),c,g,.382,.444) for i,(c,g) in enumerate([
       ('#3b4a54',(.93,1.135,1.29)),('#3e525f',(1.16,1.24,1.31)),('#27363e',(.88,.98,1.115)),
       ('#20303d',(1.017,1.136,1.282)),('#485358',(1.18,1.307,1.372)),('#343c41',(1.09,1.12,1.19))])]
    for w in window:
        for n in w.node_tree.nodes:
            if n.type=='MATH' and n.operation=='MULTIPLY_ADD':
                n.inputs[1].default_value=.125;n.inputs[2].default_value=.071

def refit(b,boxes_Al,boxes_Dk,r):
    # Use the original 35 movable shells. Move several boxes to adjoining floors.
    # The leftmost low unit, its face plate and five covered windows stay fixed.
    old=[a for a in boxes_Al if a[0][1]==-10.48 and a[1]==(.72,.34,.48)]
    panel=[a for a in boxes_Dk if a[0][1]==-10.66 and a[1]==(.32,.04,.32)]
    assert len(old)==len(panel)==36 and old[0][0][0]<-30
    assert all(abs(a[0][0]-c[0][0]-.12)<1e-4 and a[0][2]==c[0][2] for a,c in zip(old,panel))
    # Each sign gives the side of the window, magnitudes are one-based bays.
    per_floor=[(2,-3,5,-6,8),(2,-3,4,-5,-6,7),(1,-2,3,-4,5,-6,7),(-1,3,-4,7,-8),(1,2,-4,5,-6,8),(-2,3,4,-5,6,-7)]
    assert sum(map(len,per_floor))==35 and all(len(set(map(abs,v)))==len(v)for v in per_floor)
    k=0;points=[];p=Parts()
    for n,lanes in enumerate(per_floor):
        base=12.975+3.65*n
        for signed in lanes:
            k+=1;j=abs(signed)-1;side=1 if signed>0 else -1
            w,h,d=r.choice([(.764,.539,.298),(.826,.572,.331),(.912,.612,.352),(.811,.544,.302),(.783,.53,.293)])
            x=CENTRES[j]+side*((.508 if j in (0,7) else 1.997)+r.uniform(-.113,.079))
            z=base-1.586+r.uniform(-.091,.079)
            y=-10.2-r.uniform(.086,.157)-d*.5
            c=(x,y,z);front=y-d*.5;bottom=z-h*.5;rad=min(w*.245,h*.367)
            cx=x-w*.123
            assert z+h*.5<base-1.118 and bottom-.31>base-2.574 and min(abs(x-x0)-w*.5-.325 for x0 in range(-29,14,7))>.08
            remap(b.data,old[k],c,(w,d,h))
            remap(b.data,panel[k],(cx,front-.003,z),(rad*2.072,.010,rad*2.072))
            assign(b.data,old[k][3],r.choice(cases));assign(b.data,panel[k][3],coil)
            # Vent disk and the recessed fan. Spiral blades stand behind wire guard.
            p.r((cx,front-.005,z),(cx,front-.009,z),rad*1.015,coil,20)
            for u in range(4):
                a=tau*u/4+.25*k
                pts=[(cx+rad*d0*cos(a+q),front-.0102,z+rad*d0*sin(a+q)) for d0,q in ((.1,-.14),(.78,.08),(.912,.47),(.72,.85),(.28,.73))]
                p.add(pts,[(0,1,2,3,4)],fan)
            p.r((cx,front-.008,z),(cx,front-.026,z),rad*.191,iron,12)
            for t in range(3):
                a=tau*t/6.
                p.r((cx-rad*cos(a),front-.018,z-rad*sin(a)),(cx+rad*cos(a),front-.018,z+rad*sin(a)),.0065,wire,5)
            for ring in (.53,.975):
                rr=rad*ring
                for l in range(16):
                    a=tau*l/16;f=tau*(l+1)/16
                    p.r((cx+rr*cos(a),front-.019,z+rr*sin(a)),(cx+rr*cos(f),front-.019,z+rr*sin(f)),.0046 if ring<.6 else .0087,wire,4)
            p.b(x+w*.23,front-.003,z,.009,.01,h*.95,iron)
            p.b(x+w*.35,front-.004,z+h*.255,w*.146,.012,h*.084,r.choice(marks))
            for m in range(5):
                p.b(x+w*.347,front-.004,z-h*.31+.031*m,w*.127,.013,.0078,fan)
            # Bottom pads, wall brackets and braces meeting the masonry.
            for sign in (-1,1):
                foot=x+sign*w*.327
                p.b(foot,y,bottom-.015,.093,d*.72,.03,seal)
                p.b(foot,(front-10.175)*.5,bottom-.051,.043,-10.157-front,.042,iron)
                p.b(foot,-10.209,bottom-.159,.049,.036,.304,iron)
                p.r((foot,-10.218,bottom-.266),(foot,y-d*.21,bottom-.051),.018,iron,5)
            # Two bends cover pipe penetration. Return bends toward the wall.
            px=x+side*(w*.5-.028)
            for line in range(2):
                yy=y+.036+line*.051
                path=[(px,yy,z-.136),(px+side*.088,yy,z-.136),
                      (px+side*.136,yy+.025,z-.078),(px+side*.18,yy+.058,z+.097),
                      (px+side*.192,yy+.106,z+.15),(px+side*.192,-10.168,z+.188)]
                for a,bb in zip(path,path[1:]):p.r(a,bb,.021 if not line else .013,cable if not line else seal,7)
            # Preserve dimensions with the object so future refits can be checked.
            points.extend([x,y,z,w,d,h,base])
    o=savepart(b,p,AC);o['冷凝机座']=points;o['重装数']=k
    return k

def upper(b,boxes_Al,boxes_Gl,r):
    p=Parts();n=0
    for pane in boxes_Gl:
        (x,y,z),(w,d,h),ids,faces=pane
        if y!=-10.23:continue
        if z<10 and x< -10 or z<13.1 and x< -27:continue
        n+=1
        typ=r.choice([0,0,1,2,3,4,5])
        assign(b.data,faces,window[typ])
        al=r.choice(frames)
        # A drip edge below each window, thin dark gasket and stepped sill.
        lo=z-h*.5;hi=z+h*.5
        p.b(x,-10.308,lo-.076,w+.158,.232,.048,sill)
        p.b(x,-10.407,lo-.115,w+.159,.034,.039,iron)
        p.b(x,-10.353,lo+.049,w-.087,.021,.022,shadow)
        p.b(x,-10.352,hi-.057,w-.087,.019,.029,shadow)
        p.b(x,-10.355,hi-.487,w+.029,.033,.018,al)
        for sign in (-1,1):
            p.b(x+sign*(w*.5-.058),-10.335,z,.023,.033,h-.098,shadow)
            if r.random()<.4:
                p.b(x+sign*(w*.5-.113),-10.36,z-.34,.048,.035,.205,iron)
        # Vents at the top of selected panes. Real fins cast shallow shadows.
        if w>3 and r.random()<.341:
            side=r.choice((-1,1));cx=x+side*2.004
            for k in range(7):p.b(cx,-10.327,hi-.115-k*.049,1.207,.054,.021,al)
    assert n==51,n
    for v in boxes_Al:
        (x,y,z),(w,d,h),ids,fs=v
        if y not in (-10.26,-10.27) or z<11.8 and x<-8 or z<14.65 and x<-28.5:continue
        assign(b.data,fs,frames[(int(12.5+abs(x/4.6)+z*.271))%len(frames)])
    o=savepart(b,p,BAYS);o['分窗数']=n

def podium(b,r):
    p=Parts()
    mo=b.data.materials[b.data.materials.find('A · 饰面 · mech_terracotta')]
    # A slightly irregular bond prevents the second storey reading as a monolith.
    clay=[mat('机楼 · 烧结面砖 '+str(i),c,.696,.032,.09,22,.041) for i,c in enumerate(['#9d523e','#ae5d48','#a86149','#9f5744','#b26750','#ab604c'])]
    al=frames[1];stone=marble
    a0=-5.039;a1=12.683
    def block(xa,xb,za,zb):
        w=xb-xa;h=zb-za
        p.b((xa+xb)/2,-7.095,(za+zb)/2,w,.305,h,mo)
        for y0 in (za,zb):
            p.b((xa+xb)/2,-7.268,y0,w+.014,.076,.052,sill)
        # Separate headers and half-tiles with proper returns on both ends.
        n=round(w/.317);levels=round(h/.131)
        for k in range(levels):
            for j in range(n+(k%2)):
                x0=max(xa,xa+(j-(k%2)*.5)*w/n)
                x1=min(xb,xa+(j+1-(k%2)*.5)*w/n)
                p.b((x0+x1)/2,-7.25,(k+.5)*h/levels+za,x1-x0-.008,.019,h/levels-.007,r.choice(clay))
    block(a0,a1,3.789,4.956)
    # Service windows to the right of the original central doors.
    vertical=(-1.871,2.5,5.995,9.5,12.526)
    for x in vertical:
        block(x-.153,x+.153,.687,3.785)
        p.b(x,-7.265,.816,.36,.084,.251,marble)
    for x in (-4.846,-1.871,2.5,5.995,9.5,12.526):block(x-.153,x+.153,4.963,6.981)
    pieces=[]
    for level,edges in enumerate((vertical,(-4.846,*vertical))):
        bottom,top=(.698,3.753) if level==0 else (4.986,6.973)
        for j,(s,t) in enumerate(zip(edges,edges[1:])):
            x=(s+t)*.5;w=t-s-.306;h=top-bottom;cz=(top+bottom)/2
            sections=3 if w<3.5 else 4
            for k in range(sections):
                x0=s+.153+k*w/sections;x1=x0+w/sections
                first=len(p.f)
                pane=window[(k//2+j*3+2+level)%len(window)]
                p.b(.5*(x0+x1),-7.096,cz,x1-x0-.012,.071,h-.032,pane)
                pieces.append((first,first+6,x0,x1,bottom,top))
            for k in range(sections+1):
                u=s+.153+k*w/sections
                p.b(u,-7.162,cz,.067 if k not in (0,sections) else .093,.094,h+.015,al)
                p.b(u+.046,-7.169,cz,.013,.082,h-.059,shadow)
            for v in [bottom+.04,top-.04,top-.46] if level else [bottom+.062,bottom+.944,top-.791,top-.04]:
                p.b(x,-7.174,v,w+.013,.091,.067 if level else .087,al)
            p.b(x,-7.186,bottom-.004,w+.055,.243,.045,sill)
    # Surrounds catch light under the entrance soffit without adding lights.
    for x in (-4.5,2.5,9.5):
        p.r((x,-9.55,.684),(x,-9.55,.858),.499,stone,30)
        p.r((x,-9.55,.851),(x,-9.55,.89),.492,iron,30)
        p.r((x,-9.55,6.842),(x,-9.55,6.94),.512,stone,30)
    for x in (-1.024,5.983):
        p.b(x,-8.75,6.913,5.783,.192,.081,iron)
        p.b(x,-8.754,6.859,5.74,.153,.032,mat('机楼 · 门楣雾白灯片','#e8dace',.362,.027,.049,15,.009,1.73))
    for x in [12.37]:
        p.r((x,-7.41,.71),(x,-7.41,7.023),.057,water,14)
        for j in range(6):
            p.b(x,-7.301,1.013+j*1.1,.081,.236,.061,iron)
            p.r((x,-7.41,.987+j*1.1),(x,-7.41,1.054+j*1.1),.066,iron,14)
    o=savepart(b,p,HALL)
    uv=o.data.uv_layers.new(name='玻璃 · 垂帘')
    for start,stop,x0,x1,l,h in pieces:
        u=r.randrange(8);v=r.randrange(8)
        for k in range(start,stop):
            f=o.data.polygons[k]
            for loop in f.loop_indices:
                q=o.data.vertices[o.data.loops[loop].vertex_index].co
                uv.data[loop].uv=((u+.082+.84*(q.x-x0)/(x1-x0))/8,(v+.082+.84*(q.z-l)/(h-l))/8)
    o['垂帘单元']=len(pieces)

def hedge(b,r):
    p=Parts()
    # Clipped crown with short stems on top of the original shrub bed.
    leaves=[mat('机楼 · 小叶女贞 '+str(i),c,.71,.017,.08,24,.038,.022) for i,c in enumerate(('#475426','#57623b','#697942','#7a8947','#86914b','#647443','#455023'))]
    for j in range(2200):
        x=r.uniform(2.795,9.219);y=r.uniform(-11.461,-10.35)
        h=r.uniform(1.265,1.365)+.043*sin(5*x+2*y)+.019*sin(9*x)
        if j<1035:
            a=r.random()
            if a<.74:y=-11.467
            else:x=r.choice((2.748,9.251))
            h=r.uniform(.74,1.312)
        c=Vector((x,y,h))
        for k in range(5):
            th=tau*r.random();d=Vector((cos(th),sin(th),r.uniform(.156,.93)))
            a=c+d*r.uniform(.001,.049)
            v=Vector((-sin(th),cos(th),.123))*r.uniform(.017,.029)
            tip=a+d*r.uniform(.046,.115);u=a.lerp(tip,.46)
            p.add([a,u-v,tip,u+v,u+Vector((0,0,.008))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice(leaves))
    savepart(b,p,BEDS)

def build():
    foreground()
    b=bpy.data.objects['外壳 · 机械楼']
    if b.get(TAG):return
    assert b['arch_id']=='mechanical_bldg' and b.data.users==1
    first=list(boxes(b.data,'烤漆白铝'))
    second=list(boxes(b.data,'深咖氟碳漆'))
    glass=list(boxes(b.data,'阅览室玻璃'))
    material()
    r=random.Random(238214)
    n=refit(b,first,second,r)
    upper(b,first,glass,r)
    podium(b,r);hedge(b,r)
    b.data.update();b[TAG]='门窗及腰墙 · 外机重装 · 南廊花坛'
    print('MECH SOUTH',n,'condenser retrofits',flush=True)

# A single foreground specimen. Its root, trunk rings, major forks, materials
# and relative branch order come from the linked campus ginkgo. The crown gets
# explicit tapered shoots, smaller whorls with a divided apex, and two wind modes.
NEAR='银杏远.342'

def finer_tree(v,loops,starts,n,m,wood,branch,lamina):
    import numpy as np
    R=np.random.default_rng(41126)
    woody=~lamina
    solid=np.repeat(woody,n)
    ids=np.unique(loops[solid]);map0=np.zeros(len(v),'i');map0[ids]=np.arange(len(ids))
    vv=[v[ids]];ii=[map0[loops[solid]]];nn=[n[woody]];mm=[m[woody]]
    num=len(ids)
    def caps(slot,k):
        ix=starts[(m==slot)&(n==k)]
        return v[loops[ix[:,None]+np.arange(k)]].mean(1).reshape(21,2,3)
    big,small=caps(wood,7),caps(branch,5)
    assert np.allclose(big[:,1],small[:,0],atol=.00003)
    # Preserve the silhouette of the previous clusters and fork sequence.
    ix=starts[lamina]
    assert len(ix)==2*2520*17 and (n[lamina]==3).all()
    ids=loops[ix[:2520*17]].reshape(2520,17)
    original=v[ids].mean(1).reshape(21,5,2,12,3)
    whorls=original.mean(3)
    base=whorls.mean(2)
    shoots=.895*original+.105*whorls[:,:,:,None,:]
    stems=[]
    for j in range(5):
        t=.2+.8*(j+1)/5
        q=big if t<.5 else small
        f=t*2 if t<.5 else t*2-1
        stems.append(q[:,0]*(1-f)+q[:,1]*f)
    stems=np.stack(stems,axis=1)
    def unit(x):
        return x/np.maximum(1.e-6,np.linalg.norm(x,axis=-1,keepdims=True))
    def rods(a,b,ra,rb,k):
        nonlocal num
        a,b=np.broadcast_arrays(a,b)
        a=a.reshape(-1,3);b=b.reshape(-1,3);count=len(b)
        t=unit(b-a)
        axis=unit(np.cross(t,np.where(abs(t[:,:1])<.92,np.array([1.,0.,0.]),np.array([0.,1.,0.]))))
        nextaxis=np.cross(t,axis)
        ang=(np.arange(k)*tau/k)[None,:,None]+R.uniform(0,1,(count,1,1))
        d=axis[:,None,:]*np.cos(ang)+nextaxis[:,None,:]*np.sin(ang)
        pts=np.concatenate([a[:,None]+d*ra,b[:,None]+d*rb],axis=1).reshape(-1,3)
        row=np.arange(k);other=(row+1)%k
        ix=np.stack([row,other,other+k,row+k],axis=1).reshape(-1)
        ii.append((num+np.arange(count)[:,None]*(2*k)+ix[None,:]).reshape(-1))
        nn.append(np.full(count*k,4,'i'));mm.append(np.full(count*k,branch,'i'))
        vv.append(pts);num+=len(pts)
    joint=stems*.51+base*.49+R.uniform(-.043,.043,base.shape)
    rods(stems,joint,.019,.012,5);rods(joint,base,.012,.0067,5)
    rods(base[:,:,None],whorls,.0087,.0051,4)
    rods(whorls[:,:,:,None],shoots,.0041,.0018,3)
    # Alternate spurs along the final twig. Fans arch out, then down toward
    # the blade tip. The raised central rib stops at the notch.
    w=6
    a=shoots.reshape(2520,3)
    b=np.repeat(whorls.reshape(-1,3),12,axis=0)
    outward=unit(a-b)
    row=np.arange(w)[None,:]
    branchpos=R.uniform(.59,.98,(len(a),w))
    branchpos[:,0]=1.
    roots=(b[:,None]+branchpos[:,:,None]*(a-b)[:,None]).reshape(-1,3)
    ang=R.uniform(0,tau,(len(a),1))+row*2.399963+R.uniform(-.17,.17,(len(a),w))
    fall=R.uniform(-.69,1.109,(len(a),w))-.11
    length=np.clip(R.normal(.124,.017,(len(roots),1)),.078,.159)
    fw=unit(np.stack([np.cos(ang)*np.cos(fall),np.sin(ang)*np.cos(fall),np.sin(fall)],axis=2).reshape(-1,3)+.36*np.repeat(outward,w,axis=0))
    side=unit(np.cross(np.array([0.,0.,1.]),fw))
    slant=R.uniform(-.82,.82,(len(roots),1))
    side=side*np.cos(slant)+np.cross(fw,side)*np.sin(slant)
    normal=np.cross(fw,side)
    scale=R.uniform(.311,.475,(len(roots),1))
    curl=R.uniform(-.13,.07,(len(roots),1))
    crease=R.uniform(.046,.154,(len(roots),1))
    seq=[(.0,0),(.238,-.031),(.592,-.896),(.728,-.986),(.914,-.703),(.983,-.335),(.956,-.096),(.775,0),(.972,.103),(.994,.441),(.862,.829),(.73,.984),(.536,.804),(.232,.024)]
    layers=[]
    for z,h in seq+[(.574,0)]:
        depth=z
        if z==.775:depth=R.uniform(.73,.925,(len(roots),1))
        layers.append(roots+(fw*depth+side*h*scale+normal*(curl*depth**2+crease*(1.-abs(h))*np.sin(pi*depth)))*length)
    leaves=np.stack(layers,axis=1).reshape(-1,3)
    k=len(seq);a=np.arange(k)
    tris=np.stack([a,(a+1)%k,np.full(k,k)],axis=1).reshape(-1)
    ii.append((num+np.arange(len(roots))[:,None]*(k+1)+tris[None,:]).ravel())
    nn.append(np.full(len(roots)*k,3,'i'))
    colours=m[lamina][:2520*17:17]
    palette=np.unique(colours)
    old=np.repeat(colours,w)
    colours=np.where(R.random(len(roots))<.185,R.choice(palette,len(roots)),old)
    mm.append(np.repeat(colours,k))
    vv.append(leaves)
    V=np.ascontiguousarray(np.vstack(vv),'f');I=np.ascontiguousarray(np.concatenate(ii),'i')
    N=np.ascontiguousarray(np.concatenate(nn),'i');M=np.ascontiguousarray(np.concatenate(mm),'i')
    assert N.sum()==len(I) and I.max()<len(V)
    S=np.zeros(len(N),'i');np.cumsum(N[:-1],out=S[1:])
    return V,I,N,S,M,len(roots)

def foreground():
    import numpy as np
    from leafdetail import array
    o=bpy.data.objects[NEAR]
    assert (o.matrix_world.translation-Vector((253.848,-104.464,0))).length<.02
    src=o.data
    if src.get(TAG):return
    v=array(src.vertices,'co','f',3)
    loops=array(src.loops,'vertex_index')
    starts=array(src.polygons,'loop_start')
    n=array(src.polygons,'loop_total')
    m=array(src.polygons,'material_index')
    isleaf=np.array([a.name.startswith('叶 | ')for a in src.materials])
    wood=src.materials.find('林 | 糙皮')
    twig=src.materials.find('林 | 枝')
    v,I,N,S,q,count=finer_tree(v,loops,starts,n,m,wood,twig,isleaf[m])
    # Bend only the crown away from the building's raised characters. The
    # root, main stem and branches below the eaves retain their original location.
    h=bpy.data.objects['外壳 · 机械楼'].matrix_world.inverted()@o.matrix_world
    L=np.asarray(h.to_3x3());P=v@L.T+np.asarray(h.translation)
    t=np.clip((10.38-P[:,0])/2.36,0.,1.)*np.clip((P[:,2]-4.35)/4.95,0.,1.)
    v+=np.outer(.72*t*t*(3.-2.*t),np.linalg.inv(L)[:,0]).astype('f')
    mesh=bpy.data.meshes.new('机械楼 · 银杏扇叶、短枝与细梢')
    for a in src.materials:mesh.materials.append(a)
    mesh.vertices.add(len(v));mesh.loops.add(len(I));mesh.polygons.add(len(N))
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.foreach_set('vertex_index',I);mesh.polygons.foreach_set('loop_start',S)
    mesh.polygons.foreach_set('material_index',q)
    mesh.polygons.foreach_set('use_smooth',isleaf[q])
    mesh.update(calc_edges=True)
    mesh[TAG]=True;mesh['扇叶数']=count;mesh['原网格']=src.name
    o.data=mesh
    # Motion ramps up above the untouched trunk, stronger toward the free
    # shoot tips. Use local point phases so every connected root stays joined.
    o.shape_key_add(name='枝叶 · 静风')
    x,y,z=v.T
    amp=np.clip((z-2.7)/9.9,0.,1.)**1.72
    radial=np.clip(np.hypot(x,y)/3.8,0.,1.)
    for j in (0,1):
        P=z*.539-x*.35+y*.426+j*pi*.5
        flutter=.013*np.sin(y*2.54+z*2.67+x*2.49+pi*j*.5)
        a=amp*(.062*np.sin(P)+.033*np.cos(P*1.765)+flutter)+radial*flutter
        d=np.stack([a,.47*a+.032*amp*np.cos(P),.28*a*radial],axis=1)
        d[z<2.68]=0
        key=o.shape_key_add(name='末梢迎风 '+str(j+1))
        key.data.foreach_set('co',np.ascontiguousarray(v+d,'f').ravel())
        key.slider_min=-1.0;key.slider_max=1.
        for f in range(1127,1227,3):
            key.value=.751*sin((f-1127)*.119-j*pi/2)+.206*sin((f-1127)*.241-j*pi/2)
            key.keyframe_insert('value',frame=f,group='十月 · 树梢')
        for f in (1107,1248):
            key.value=0.;key.keyframe_insert('value',frame=f,group='十月 · 树梢')
    print('GINKGO',o.name,count,'fans',len(mesh.polygons),'polygons',flush=True)

