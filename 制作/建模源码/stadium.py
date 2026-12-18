from surface import *
import bmesh
def refine(o):
    # Keep the recreation courts, floodlight towers and fencing of the site model.
    # Rebuild the race track in metres and avoid coplanar markings.
    bm=bmesh.new();bm.from_mesh(o.data)
    delete=[]
    for f in bm.faces:
        c=f.calc_center_median()
        n=o.material_slots[f.material_index].material.name
        x=c.x+448;y=c.y-74
        if abs(x*.977+y*.213)<49.5 and abs(-x*.213+y*.977)<94.5:
            if (n.startswith(('track_blue','line_white','goal_white','pitch_green')) or (n=='asphalt_apron' and c.z<.24 and c.z>.09)):delete.append(f)
    bmesh.ops.delete(bm,geom=delete,context='FACES');bm.to_mesh(o.data);bm.free()
    white=mat('田径 | 标线','#e9ede1',.78,noise=.16,scale=52)
    track=mat('田径 | 透气胶粒','#397ca8',.78,noise=.24,scale=46,bump=.115)
    rim=mat('田径 | 沟盖','#cbcfbe',.69,.31,.13)
    a=42.195;r=36.5;w=1.22
    p=Parts()
    turf=[scan('田径 | 人造草'+str(i),'grass_ground',4.1,t,.71,projection='FLAT') for i,t in enumerate([(.369,1.34,.68),(.461,1.59,.79)])]
    def capsule(r,z):
        return [(r*cos(i*pi/96),a*sign+r*sin(i*pi/96),z) for sign,J in [(1,0),(-1,96)] for i in range(J,J+97)]
    def band(r1,r2,z,m):
        v=capsule(r1,z)+capsule(r2,z);n=len(v)//2
        p.add(v,[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)],m)
    band(r-.1,r+8*w+.18,.239,track)
    band(r-.24,r-.02,.244,rim)
    p.b(41.38,-63.71,.142,9.79,43.25,.191,track)
    for j in range(9):
        rad=r+w*j
        band(rad-.034,rad+.034,.246,white)
        p.b(rad,-63.72,.242,.058,42.99,.007,white)
    p.b(41.38,-42.21,.246,9.75,.067,.006,white)
    p.b(41.38,15.37,.246,9.75,.067,.006,white)
    for j in range(8):
        p.b(37.11+1.22*j,42.21-j*1.07,.246,1.21,.076,.007,white)
    v=capsule(36.41,.241);p.add(v,[tuple(range(len(v)))],turf[0])
    for j in range(16):p.b(0,(j-7.5)*6.5,.245,68.1,6.5,.007,turf[j%2])
    for side in [-1,1]:
        p.b(33*side,0,.25,.13,102,.006,white)
        p.b(0,51*side,.25,66,.13,.006,white)
        for w,d in [(40.32,16.5),(18.32,5.5)]:
            p.b(0,side*(51-d),.25,w,.11,.006,white)
            for a1 in [-1,1]:p.b(a1*w/2,side*(51-d/2),.25,.11,d,.006,white)
        y=side*51
        for x in [-3.66,3.66]:
            p.r((x,y,.25),(x,y,2.69),.064,white,12)
            p.r((x,y,2.69),(x,y+side*1.14,2.69),.04,white,8)
        p.r((-3.66,y,2.69),(3.66,y,2.69),.061,white,10)
        for j in range(48):
            x=-3.6+j*.153
            p.r((x,y+side*1.8,.25),(x,y+side*1.14,2.68),.009,white,4)
        for j in range(16):
            z=.25+j*.154;u=y+side*(1.8-j*.041)
            p.r((-3.66,u,z),(3.66,u,z),.009,white,4)
    p.b(0,0,.25,66,.13,.006,white)
    for i in range(90):
        t=pi*i/45;p.b(9.15*cos(t),9.15*sin(t),.25,.65,.124,.006,white,t+pi/2)
    o=p.end('西操场 · 400 m / 8 × 1.22 m');o.location=(-445.48,71.46,0);o.rotation_euler.z=.2146
    for i in range(8):
        n=label('分道','%d'%(i+1),(37.11+i*1.22,-43.49,.248),1.25,white,rot=(0,0,0),depth=.001);n.parent=o
