"""红果园航拍细部。平屋面设备按机电功能设计，并非实测设备清单。
Each site is specified in the corresponding source building's local plan.
All prefabricated equipment is in real metres. The support surface is found
on the assembled shell using an array of vertical rays before instancing.
"""
from surface import Parts, mat, group
from mathutils.bvhtree import BVHTree
import bpy, math, random, zlib
from math import pi,cos,sin,ceil
from types import SimpleNamespace

def palette():
    global M
    M=SimpleNamespace(
        metal=mat('屋面 · 锌钝化钢板','#9da6a7',.43,.52,.20,3,.025),
        silver=mat('屋面 · 风管咬边','#c0c6c5',.32,.66,.127,6,.03),
        foot=mat('屋面 · 砂浆与压顶','#958d7e',.81,0,.202,2,.09),
        rubber=mat('屋面 · 防震垫、沥青接缝','#3d3e3b',.71,.08,.152,4,.06),
        white=mat('屋面 · 空调烤漆板','#dad7c9',.49,.17,.10,1.63,.056),
        worn=mat('屋面 · 风化烤漆板','#afa99a',.59,.13,.24,2.11,.041),
        lintel=mat('屋面 · 金属百叶背光','#344047',.65,.28,.16,6,.022),
        dark=mat('屋面 · 碳钢与风机空腔','#1b2124',.68,.15,.078,7,.023),
        fins=mat('屋面 · 空气翅片','#636f76',.53,.34,.165,8,.03),
        drain=mat('屋面 · 氧化铸铁','#766956',.67,.31,.31,5,.05),
        stone=mat('屋面 · 洗石子白浆墙','#c0b5a0',.78,0,.22,.96,.06),
        damp=mat('屋面 · 雨痕和旧水印','#918774',.75,.02,.35,4.3,.028),
        tar=mat('屋面 · 卷材接缝','#665f58',.83,.03,.14,2,.041),
        sheet=mat('屋面 · 灰蓝折板瓦','#637a84',.53,.38,.21,3,.021),
        glass=mat('屋面 · 烟蓝夹丝天窗','#475e6b',.21,.53,.125,2,.009),
        blue=mat('屋面 · 设备蓝牌','#475f7a',.37,.19,.11,6,.018),
        brass=mat('屋面 · 褪色铜接头','#9a7752',.56,.41,.18,6,.035),
    )

def skirt(p,x,y,w,d):
    # Re-sealed service curbs sit 8 mm into the host surface.
    p.b(x,y,.009,w+.17,d+.17,.034,M.rubber)
    p.b(x,y,.094,w,d,.16,M.foot)
    p.b(x,y,.188,w-.068,d-.068,.028,M.rubber)

def fan_lip(p,x,y):
    # Drawn metal sleeve. The fan screen seats into the sleeve along both sides.
    n=16
    xyz=[(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),h)
         for r,h in [(.399,1.74),(.399,1.815),(.355,1.815),(.355,1.74)] for i in range(n)]
    fs=[]
    for j in range(4):
        for i in range(n):
            a=j*n;b=((j+1)%4)*n
            k=(i+1)%n
            fs.append((i+a,k+a,k+b,i+b))
    p.add(xyz,fs,M.metal)

def ac(p,rng,n):
    """Outdoor chiller bank with a pair of common pipes, cable tray and side returns."""
    pitch=1.51; half=pitch*(n-1)*.5
    b,r=p.b,p.r
    colour=rng.choice([M.white,M.white,M.worn])
    for i in range(n):
        x=i*pitch-half
        skirt(p,x,.32,1.21,1.03)
        b(x,.32,.938,1.105,.927,1.48,colour)
        # Inset louver screens and reinforcement
        for s in (-1,1):
            b(x,.32+s*.465,.978,1.00,.018,1.196,M.lintel)
            for j in range(9):
                b(x,.32+s*.479,.478+.122*j,.988,.024,.031,M.fins)
            b(x+.004,.32+s*.497,.97,.032,.045,1.208,colour)
        b(x+.334,-.15,1.618,.243,.017,.041,M.blue)
        b(x,.32,1.688,1.126,.96,.048,colour)
        r((x,.32,1.704),(x,.32,1.754),.408,M.lintel,20)
        r((x,.32,1.75),(x,.32,1.773),.353,M.dark,20)
        r((x,.32,1.767),(x,.32,1.821),.068,M.metal,8)
        fan_lip(p,x,.32)
        for j in range(6):
            a=pi*j/3+.16
            b(x+.189*cos(a),.32+.189*sin(a),1.783,.216,.076,.022,M.fins,a+.21)
        for j in (-2,-1,0,1,2):
            dy=j*.117
            b(x,.32+dy,1.807,2*math.sqrt(.381**2-dy*dy),.013,.014,M.silver)
        for k in range(2):
            z=.36+k*.188
            r((x+.339,-.127,z),(x+.339,-.66,z),.052,M.metal,8)
            r((x+.339,-.399,z),(x+.339,-.452,z),.071,M.brass,8)
        b(x-.31,-.656,.115,.22,.57,.23,M.foot)
        b(x-.31,-.656,.258,.168,.53,.079,M.drain)
        b(x-.31,-.656,.417,.041,.042,.363,M.drain)
    for k in range(2):
        z=.36+k*.188
        r((-half-.418,-.656,z),(half+.969,-.656,z),.073,M.silver,10)
        if k:r((half+.955,-.656,z),(half+.955,-.656-k*.29,z),.073,M.silver,10)
        r((half+.955,-.656-k*.29,.107),(half+.955,-.656-k*.29,z+.028),.073,M.silver,10)
    b(half+.955,-.79,.058,.39,.647,.132,M.rubber)
    b(half+.955,-.79,.158,.345,.609,.094,M.foot)

def supply(p,rng,n):
    """Low rectangular supply duct. One end terminates in an air handler."""
    b,r=p.b,p.r
    x0=-n/2
    end=n/2
    skirt(p,x0+1.27,0,2.35,1.72)
    b(x0+1.27,0,.93,2.25,1.56,1.47,M.white)
    b(x0+1.27,0,1.68,2.40,1.66,.066,M.metal)
    for side in (-1,1):
        b(x0+1.05,side*.791,.963,1.48,.027,1.157,M.lintel)
        for i in range(8):
            b(x0+1.05,side*.824,.429+i*.146,1.515,.051,.042,M.fins)
        b(x0+2,side*.788,1.02,.081,.039,1.289,M.worn)
        b(x0+2.17,side*.792,1.467,.264,.044,.098,M.blue)
    # Flexible collar, raised section, seams, sleepers and gasketed descent
    b(x0+2.455,0,.711,.15,.931,.749,M.rubber)
    l=n-2.536
    b(x0+2.52+l*.5,0,.711,l,.88,.68,M.metal)
    for i in range(math.ceil(l/1.23)):
        x=x0+2.567+i*1.23
        if x<end-.73:b(x,0,.711,.049,.924,.738,M.silver)
    for j in range(ceil((l-.75)/2.39)):
        x=x0+2.76+j*2.39
        if x>=end-.93:continue
        b(x,0,.064,.25,1.08,.136,M.foot)
        for s in (-1,1): b(x,s*.395,.223,.051,.052,.22,M.drain)
        b(x,0,.352,.096,1.03,.049,M.drain)
    skirt(p,end-.364,0,.848,1.009)
    b(end-.364,0,.296,.726,.883,.239,M.metal)
    b(end-.364,0,.249,.78,.96,.05,M.silver)
    b(end-.734,0,.71,.048,.954,.735,M.silver)
    b(end-.028,0,.71,.055,.93,.718,M.silver)

def cap(p,rng,n):
    """Stack vents with weather caps and raised collars."""
    b,r=p.b,p.r
    h=rng.uniform(.71,1.23)
    for i in range(n):
        x=(i-(n-1)/2)*1.195
        skirt(p,x,0,.745,.745)
        r((x,0,.18),(x,0,h),.236,M.metal,12)
        r((x,0,h-.157),(x,0,h-.104),.255,M.silver,12)
        r((x,0,h),(x,0,h+.179),.287,M.lintel,12)
        for z in (h,h+.09):
            r((x,0,z),(x,0,z+.028),.332,M.metal,12)
        r((x,0,h+.169),(x,0,h+.286),.394,M.silver,16,.129)

def rail(p,rng,n):
    b=p.b
    num=ceil(n/1.85)
    for i in range(num+1):
        x=n*(i/num-.5)
        b(x,0,.043,.196,.217,.099,M.foot)
        b(x,0,.557,.047,.046,1.029,M.metal)
    for z in (.491,1.069):b(0,0,z,n+.047,.054,.045,M.silver)

def lantern(p,rng,n):
    """Ridge-glazed roof light on a waterproofed curb."""
    b,r=p.b,p.r
    w=n*1.24
    skirt(p,0,0,w,2.27)
    b(0,0,.323,w-.095,2.16,.312,M.metal)
    for side in (-1,1):
        for i in range(n):
            x=-w/2+i*1.24
            verts=[(x,0,.95),(x+1.24,0,.95),(x+1.24,side*1.112,.457),(x,side*1.112,.457)]
            p.add(verts,[(0,1,2,3) if side==1 else (3,2,1,0)],M.glass)
        b(0,side*1.112,.455,w+.08,.074,.079,M.silver)
        b(0,side*.556,.704,w+.024,.051,.043,M.fins)
        for i in range(n+1):
            x=-w/2+i*1.24
            r((x,0,.95),(x,side*1.121,.466),.035,M.silver,6)
        x=side*w/2
        p.add([(x,-1.11,.452),(x,1.11,.452),(x,0,.95)],[(0,1,2) if side==1 else (0,2,1)],M.fins)
    b(0,0,.963,w+.095,.108,.085,M.silver)

def room(p,rng,n):
    """Ventilated plant room, ribbed coping, side drain, run-off marks."""
    b,r=p.b,p.r
    skirt(p,0,0,n,3.56)
    b(0,0,1.427,n-.16,3.36,2.56,M.stone)
    b(0,0,2.723,n+.174,3.669,.098,M.foot)
    b(0,0,2.797,n+.218,3.71,.081,M.sheet)
    for i in range(ceil(n/.45)):
        b(-n*.5+.176+i*.45,0,2.852,.047,3.708,.045,M.metal)
    x=-n*.5+.975
    b(x,-1.714,1.22,1.24,.089,2.232,M.lintel)
    b(x,-1.769,1.192,1.079,.043,2.108,M.fins)
    b(x+.411,-1.816,1.14,.048,.066,.36,M.silver)
    b(x,-1.799,1.769,.34,.018,.197,M.blue)
    b(x,-2.01,.084,1.53,.55,.19,M.foot)
    b(x,-1.944,2.385,1.69,.57,.053,M.metal)
    for s in (1,-1):
        b(.839,s*1.697,1.529,n-2.572,.057,1.545,M.lintel)
        for j in range(11):b(.839,s*1.736,.832+j*.137,n-2.50,.074,.041,M.fins)
        for xx in (0,.33,.67,1):
            b(.839+(xx-.5)*(n-2.553),s*1.776,1.524,.042,.056,1.553,M.metal)
        for j in range(12):
            xx=rng.uniform(-n/2+.14,n/2-.14)
            h=rng.uniform(.085,.32);w=rng.uniform(.021,.089)
            p.add([(xx-w,s*1.682,2.689),(xx+w,s*1.682,2.689),(xx+.02,s*1.682,2.681-h)],[(0,1,2)],M.damp)
    xx=n*.5-.317
    r((xx,1.804,.08),(xx,1.804,2.80),.060,M.metal,8)
    for z in (.415,1.43,2.413):b(xx,1.763,z,.165,.222,.063,M.drain)
    r((xx,1.804,.072),(xx,2.116,.072),.064,M.metal,8)
    b(xx,2.173,.006,.46,.377,.023,M.rubber)

def line(p,rng,n):
    """Cover strip over a longitudinal joint with a few weathered segments."""
    p.b(0,0,.006,n,.056,.016,M.tar)
    for i in range(int(n//3.72)):
        x=-n/2+(i+.5)*3.72
        p.b(x,.06,.005,rng.uniform(.35,1.64),.069,.014,M.damp)

# footprint, including margins for incidental details and all supports
DIMS={
 'ac':(ac,lambda n:(1.51*n+1.02,2.42)),
 'supply':(supply,lambda n:(n+.34,2.08)),
 'cap':(cap,lambda n:(1.195*n,1.11)),
 'rail':(rail,lambda n:(n+.28,.34)),
 'lantern':(lantern,lambda n:(n*1.24+.39,2.62)),
 'room':(room,lambda n:(n+.50,4.83)),
 'line':(line,lambda n:(n+.05,.23))
}

# centre, orientation in quarter turns, bay count or length in metres.
# Coordinates are deliberately chosen per roof, leaving the hero facades unobstructed.
SITES={
 'siyuan_main': [ # Centre lantern, front billboard and towerlets already modeled.
    ('room',-1,10.7,0,6.3),('supply',8.1,11.2,2,10.1),
    ('ac',-11.5,8.3,0,4),('ac',-11.5,11.9,0,4),
    ('cap',15.5,11.7,1,3),('cap',-13.5,-1.3,0,3),
    ('supply',12.65,1.13,1,11.6),
    ('rail',.7,17,0,33),('rail',-18.4,8.37,1,15),
    ('rail',18.4,8.37,1,15),
    ('ac',-29,10.7,1,3),('ac',29.2,9.8,3,4),
    ('cap',-26.5,-7.6,1,3),('cap',26.5,-7.6,1,3),
    ('supply',-29.1,-.12,1,9.4),('supply',29.46,-.16,1,9.3),
    ('rail',-35.5,0,1,26),('rail',35.5,0,1,26)],
 'siyuan_east':[
    ('ac',-3.5,3.7,2,5),('ac',-3.5,7.1,2,5),
    ('supply',4.7,4.87,0,6.6),('cap',6.09,-1.15,0,3),
    ('cap',24.32,7,0,3),('cap',-24.32,7,2,3),
    ('rail',-.2,10,0,27)],
 'siyuan_west':[
    ('ac',-16.1,3.5,0,3),('supply',-23.3,3.3,2,7.5),
    ('ac',17.6,3.6,2,5),('cap',25.7,3.77,1,4),
    ('cap',-16,-2.86,0,2),('rail',18.98,7.53,0,17)],
 'bjtu_library':[ # Flat decks at the back of the petal-shaped stacks only.
    ('ac',-14.32,18.5,2,4),('supply',-14.5,15.17,0,8.5),
    ('cap',-29.78,2.49,0,3),('cap',-29.78,.24,0,3),
    ('ac',13.92,16.7,0,4),('supply',14.46,13.7,2,7.23),
    ('cap',28.71,-.17,2,3),('cap',28.71,-2.3,2,3)],
 'ninth_teaching':[
    ('ac',-34,-22.2,0,6),('ac',-34,-25.45,0,5),
    ('supply',-20.7,-23.6,0,12.4),
    ('cap',-47.5,-21.9,0,4),('cap',-47.5,-25.9,0,4),
    ('rail',-30,-18.88,0,22.7),
    ('supply',-45.2,10.1,1,16.4),('cap',-42.08,13.37,1,4),
    ('cap',-48.27,6.5,1,3),('rail',-40.34,10.8,1,17),
    ('room',-31.5,31.34,0,6.72),('supply',-20.54,32.7,2,11.15),
    ('cap',-21.42,28.63,0,4),
    ('ac',11.1,31.75,0,6),('ac',11.1,35.11,0,6),
    ('supply',-.75,32.87,2,11.3),('supply',21.1,31.9,0,8.15),
    ('rail',9.12,27.19,0,29.4),
    ('cap',45.8,30.22,0,3),('cap',45.8,32.48,0,3),
    ('lantern',45.8,5.22,1,10),('supply',45.9,-8.6,3,9.78),
    ('rail',40.66,1.88,1,26.34),
    ('ac',24.5,-22.1,2,5),('supply',26.68,-25.5,0,16.4),
    ('cap',35.6,-20.2,0,3),
    ('lantern',1.4,-22.85,0,7),('cap',-5.99,-22.88,1,3),
    ('lantern',-2.56,5.84,1,13),('lantern',6.17,5.84,1,13),
    ('cap',2.26,-7.8,0,4),('supply',2.2,17.21,2,12.2),
    ('rail',-8.31,4.41,1,24),('rail',11.24,4.41,1,24),
    ('cap',-45.47,-8.88,0,3)],
 'hongguoyuan_hotel':[
    ('ac',15.2,3.96,0,4),('ac',15.2,.42,0,4),
    ('supply',18.5,-3.05,2,12.21),
    ('cap',24.8,2.4,1,3),('rail',19.35,6.96,0,17.61),
    ('cap',-16.2,4.4,0,2)],
 'mechanical_bldg':[
    ('ac',-19.9,-4.83,2,6),('supply',-4.1,-4.88,2,18.6),
    ('cap',10.2,-4.84,0,4),
    ('supply',26.7,-16.65,2,8.1),('cap',26.7,-19.59,0,4),
    ('lantern',-1.4,13.6,0,8),('cap',-11.8,9.4,0,3)],
 'yifu_building':[
    ('ac',-40.1,4.7,2,4),('supply',-34.14,-4.26,0,15.63),
    ('cap',-46.84,1.35,1,3),('rail',-36.45,8.93,0,25.11),
    ('ac',40.1,4.7,2,4),('supply',37.21,-4.26,2,16.53),
    ('cap',46.84,1.35,1,3),('rail',36.45,8.93,0,25.11)],
 'tianyou_hall':[
    ('ac',-26.92,6.23,3,5),('ac',-26.81,-6.1,3,5),
    ('supply',-6.6,5,1,17.6),('supply',-2.55,5,3,17.6),
    ('cap',6.35,12.15,0,4),('cap',6.35,-12.15,0,4),
    ('rail',-30.92,.22,1,24.13)],
 'science_hall':[
    ('ac',-13.01,.8,1,4),('supply',-7.28,.84,1,11.24),('cap',1.19,6,0,3)],
 'siyuan_shiguang':[('ac',4.9,-2.41,0,3),('cap',-6.1,-.22,1,3)],
 'east_lecture':[('supply',-3.41,2.1,0,9.08),('cap',6.54,2.32,0,2)],
 'arch_art_bldg':[
    ('ac',-14.7,1.93,0,4),('supply',-2.6,2.04,2,12.6),
    ('cap',-21.33,1.92,1,3),('rail',-7.74,4.75,0,27)],
 'civil_bldg':[
    ('ac',-14.2,3.13,0,5),('ac',-14.2,-.72,0,5),
    ('supply',-3.12,1.23,2,11.4),('cap',15.3,-6.54,0,4),
    ('lantern',32.7,4.93,0,5),('rail',-6.85,8.61,0,19.66)],
 'activity_center':[
    ('ac',12.22,21.63,0,4),('ac',12.22,25.43,0,4),
    ('supply',14.2,29.55,0,19.4),('cap',35.61,23.3,1,3),
    ('cap',-30.9,-1.35,0,4),('supply',-26.22,-6.61,0,14.3)],
 'electrical_bldg':[
    ('supply',-20.63,-13.74,3,17.8),('cap',-24.64,-18,1,3),
    ('ac',-5.47,14.22,0,6),('ac',-5.47,17.95,0,6),
    ('supply',11.89,16.44,2,17.25),('rail',-.15,22.1,0,28.8)],
 'info_center':[
    ('ac',-17.71,4.5,2,5),('supply',-6.64,4.34,2,9.02),
    ('cap',10.48,5.9,1,3),('ac',19.26,5.76,0,3)],
 'teaching_8':[
    ('ac',-15.5,1.52,2,3),('cap',-21.61,1.55,0,2)],
}
# Narrow strips between roof fields. Keep the seams out of service equipment.
SEAMS={
 'ninth_teaching':[
    (-51.1,-12.0,-28.65,-28.65),(-51.1,-12.,-17.95,-17.95),
    (16.3,50.4,-29.09,-29.09),(-37.6,-12.9,36.32,36.32),
    (41.5,41.5,-13.92,21.22),(49.47,49.47,-14.88,21.4),
    (-6.61,-6.61,-12.59,20.14),(9.9,9.9,-12.59,20.14),
    (16.3,38.9,-18.45,-18.45),(-7.33,24.39,37.41,37.41)],
 'siyuan_east':[(-25.55,26.23,-4.47,-4.47)],
 'siyuan_west':[(-28.6,-10.3,-4.95,-4.95),(10.6,28.3,-4.95,-4.95)],
 'siyuan_main':[(-16.63,16.63,15.75,15.75),(-16.63,9.42,3.66,3.66),
     (-32.5,-32.5,-14.79,15.4),(32.5,32.5,-14.79,15.4)],
 'yifu_building':[(-53.4,-17.91,-8.55,-8.55),(17.9,52.31,-8.55,-8.55)],
 'tianyou_hall':[(14.7,14.7,-15.31,15.31),(2.2,2.2,-15.31,15.31)],
 'hongguoyuan_hotel':[(7.53,28.35,-6.32,-6.32)],
}

def axis_samples(c,span,max_step=.416):
    k=math.ceil(span/max_step)
    for i in range(k+1):
        yield c+span*(i/k-.5)

def prepare(shell,graph,debug,seam_mm=0):
    name=shell['arch_id'];sc=shell.scale.x
    rng=random.Random(zlib.crc32(name.encode()))
    tree=BVHTree.FromObject(shell,graph)
    fresh=Parts();chosen=[];quiet=0;triangles=0
    def deploy(kind,x,y,direction,n):
        nonlocal quiet
        func,dim=DIMS[kind];w,d=dim(n)
        if direction%2:w,d=d,w
        w/=sc;d/=sc
        for _,xx,yy,ww,dd,zz in chosen:
            if abs(x-xx)<.5*(w+ww)+.095 and abs(y-yy)<.5*(d+dd)+.095:
                quiet+=1
                if debug:print('CLEARANCE',name,kind,x,y,'near',xx,yy)
                return
        zmin=1e6;zmax=-1e6
        for xx in axis_samples(x,w):
            for yy in axis_samples(y,d):
                hit,norm,idx,dist=tree.ray_cast((xx,yy,117),(0.,0.,-1.))
                if not hit or hit.z<8.5 or norm.z<.999:
                    quiet+=1
                    if debug:print('OCCLUDED',name,kind,x,y,'at',round(xx,2),round(yy,2))
                    return
                zmin=min(hit.z,zmin);zmax=max(hit.z,zmax)
                if zmax-zmin>max(.004,seam_mm*.001):
                    quiet+=1
                    if debug:print('LEVELS',name,kind,x,y,'at',round(xx,3),round(yy,3),round(zmin,3),round(zmax,3))
                    return
        # The cabinet generator uses metres independent of the survey transform.
        z=zmin if seam_mm else .5*(zmin+zmax);u=cos(direction*pi*.5)/sc;v=sin(direction*pi*.5)/sc
        start=len(fresh.v);func(fresh,rng,n)
        for i in range(start,len(fresh.v)):
            a,b,h=fresh.v[i]
            xx=x+u*a-v*b;yy=y+v*a+u*b
            if abs(xx-x)>w/2+.002 or abs(yy-y)>d/2+.002:
                raise ValueError((name,kind,'extent',xx,yy,x,y,w,d))
            fresh.v[i]=(xx,yy,z+h/sc)
        chosen.append((kind,x,y,w,d,z))
    for row in SITES[name]:deploy(*row)
    for x1,x2,y1,y2 in SEAMS.get(name,[]):
        deploy('line',(x1+x2)*.5,(y1+y2)*.5,int(y2!=y1),max(x2-x1,y2-y1)*sc)
    if not fresh.v:return 0,0,quiet
    triangles=sum(len(f)-2 for f in fresh.f)
    thing=fresh.end('屋面 · '+shell.get('建筑名称',name))
    thing.parent=shell
    thing['关联建筑']=name
    thing['依据']='可见平屋面射线取样，机电布置为功能性推定。'
    thing['构件组数']=len(chosen)
    if debug:
        print('BUILT',name,len(chosen),'clear,',quiet,'skipped,',triangles,'triangles at',sorted(set(round(z,2) for _,_,_,_,_,z in chosen)),flush=True)
    return len(chosen),triangles,quiet

def build(debug=False):
    group('A6 | 屋面 · 机电设备与检修构件')
    shells=[o for o in bpy.context.scene.objects if o.get('arch_id') in SITES and o.name.startswith('外壳 · ')]
    palette()
    graph=bpy.context.evaluated_depsgraph_get()
    counts=[prepare(o,graph,debug) for o in shells]
    print('ROOF',len(shells),'buildings,',sum(c[0] for c in counts),'assemblies,',sum(c[1] for c in counts),'triangles',flush=True)
