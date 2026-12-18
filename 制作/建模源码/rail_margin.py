"""Far edge of the east-campus aerial. Coordinates from edge_plan.py (OSM)."""
import math,bpy,json,random
from math import hypot,sin,cos,tau,atan2
from pathlib import Path
from surface import mat,Parts,obj,group
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parent
def build():
    O=bpy.data.objects
    if O.get('北站 · 站场与地表'):return
    group('BG | 转河 · 北京北站周边')
    data=json.loads((ROOT/'sources/geo/east_corridor.json').read_text())
    rng=random.Random(1383);r=rng.uniform
    def pigment(n,shade,w=.74,m=.018,grain=.06,scale=2.,bump=.004):
        return mat('转河 · '+n,shade,w,m,grain,scale,bump)
    river=pigment('水光','#315453',.155,.235,.08,1.6,.039)
    compact=pigment('路基','#7c766e',.857,.019,.308,.925,.021)
    stone=pigment('护坡','#a4a094',.73,.12,.255)
    deck=pigment('桥墩','#9c9c90',.74,.026,.155)
    path=pigment('慢行步道','#a39180',.679,.013,.157)
    grit=pigment('道碴','#615c54',.85,.02,.41,7,.036)
    rail=pigment('轨顶','#8b8381',.432,.73,.017)
    sleeper=pigment('轨枕','#999590',.75,.082,.28)
    shade=pigment('梁间','#49484a',.8,.088,.158)
    p=Parts()
    for field,z,m in [('water',.0215,river),('bank',.0869,stone),('walk',.0417,path),('yard',.015,compact),('railbed',.068,grit)]:
        for q in data[field]:
            a,b,c=q
            if (b[0]-a[0])*(c[1]-a[1])<(c[0]-a[0])*(b[1]-a[1]):a,b=b,a
            p.add([(x,y,z)for x,y in (a,b,c)],[(0,1,2)],m)
    area=p.end('北站 · 站场与地表')
    area['资料']=data['credit']+' · sources/geo/east_corridor.json'
    area['说明']='东校航拍背景，河槽裁切、种植及桥面高度是空间推估。'
    for x,y,a in data['piers']:
        p.b(x,y,3.24,2.34,1.416,6.58,deck,a)
        p.b(x,y,6.457,6.674,2.131,.888,deck,a)
        p.b(x,y,6.95,7.251,2.171,.325,shade,a)
    for h0,lines in enumerate([data['lines'],data['overhead']]):
        for k,pts in enumerate(lines):
            # Carry phase over segment boundaries, so sleeper spacing stays uniform.
            run=.121
            for j,((x,y),(u,v))in enumerate(zip(pts,pts[1:])):
                d=hypot(u-x,v-y)
                if d<.05:continue
                a=atan2(v-y,u-x);cx=(x+u)/2;cy=(y+v)/2
                dx=(u-x)/d;dy=(v-y)/d
                z=8.235 if h0 else .0681
                if h0:
                    p.b(cx,cy,7.597,d+.102,4.06,1.186,deck,a)
                    p.b(cx,cy,8.044,d+.116,4.63,.325,deck,a)
                    p.b(cx,cy,8.202,d+.098,3.884,.066,shade,a)
                    # Each alignment is digitised in its own direction. Both outward walls lie to the right.
                    p.b(cx+2.102*dy,cy-2.102*dx,8.813,d+.163,.185,1.248,deck,a)
                    p.b(cx+2.11*dy,cy-2.11*dx,9.424,d+.183,.243,.084,stone,a)
                for side in (-.749,.749):p.b(cx-side*dy,cy+side*dx,z+.141,d+.047,.063,.117,rail,a)
                while run<d:
                    p.b(x+dx*run,y+dy*run,z+.046,.192,2.424,.092,sleeper,a)
                    run+=.637
                run-=d
        o=p.end(['京包 · 站场轮廓','13 号线 · 高架区间'][h0])
        o['米制轨距']=1.435
    metal=pigment('列车 · 旧白','#dedbd2',.429,.252,.061,4)
    glass=pigment('列车 · 侧窗','#2c4250',.208,.594,.013,2)
    roof=pigment('列车 · 屋面','#a9aba9',.391,.398,.077,8)
    warm=pigment('列车 · 橙黄','#e3a734',.393,.32,.045,5)
    for k,car in enumerate(data['cars']):
        # In this mesh local +X is tangent to the northbound line.
        for x in (-6.604,6.604):
            p.b(x,0,.589,3.213,2.276,.61,shade)
            for s in (-1,1):
                for dx in (-.978,.978):
                    p.r((x+dx,s*.68,.356),(x+dx,s*.855,.356),.356,shade,14)
        p.b(0,0,.769,13.421,2.172,.582,shade)
        p.b(0,0,1.141,18.522,2.762,.413,roof)
        p.b(0,0,2.31,18.727,2.797,2.514,metal)
        p.b(0,0,3.592,18.51,2.595,.198,roof)
        p.b(0,0,3.691,17.53,2.288,.146,metal)
        p.b(0,0,3.789,13.565,.813,.078,roof)
        for side in (-1,1):
            p.b(0,side*1.404,2.357,18.534,.03,1.291,glass)
            p.b(0,side*1.403,1.611,18.561,.037,.217,warm)
            for a in range(4):
                x=(a-1.5)*4.462
                p.b(x,side*1.427,2.19,1.352,.023,2.161,roof)
                for u in (-1,1):p.b(x+.326*u,side*1.451,2.436,.488,.027,.867,glass)
                if a<3:p.b(x+2.231,side*1.421,2.424,.104,.018,1.307,metal)
            p.b(side*5.831,0,3.852,3.441,1.93,.293,roof)
            for j in (-1,1):
                xx=side*5.831+.799*j
                p.r((xx,0,3.996),(xx,0,4.013),.522,shade,16)
                for u in range(4):p.b(xx,0,4.022,.966,.047,.018,roof,tau*u/8)
            if (side==1 and k==0)or(side==-1 and k==5):
                p.b(side*9.37,0,2.637,.091,2.53,1.522,glass)
                p.b(side*9.341,0,1.638,.19,2.64,.443,warm)
            else:p.b(side*9.44,0,2.306,.271,2.253,2.27,shade)
        o=p.end('13 号线 · 车厢 %02d'%(k+1),.017)
        # Limit fillets to the edges of the car body. Keep all roof vents intact.
        for b in o.modifiers:b.use_clamp_overlap=True
        for n,(x,y,a) in enumerate(car):
            o.location=(x,y,8.4345);o.rotation_euler.z=a
            o.keyframe_insert('location',frame=2880+n)
            o.keyframe_insert('rotation_euler',index=2,frame=2880+n)
        ad=o.animation_data
        for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
            for kf in fc.keyframe_points:kf.interpolation='LINEAR'
        o['说明']='近景以外的城市情境。沿上行轮廓编排，列车外观、运行方向与时间为艺术推演。'
        o['时速 km/h']=38.88
    trees=0
    for x,y,k,s in data['trees']:
        pool=[g for name in [k+' | 08',k+' | 09']if (g:=bpy.data.meshes.get(name))]
        if not pool:continue
        t=obj('转河 · '+k,rng.choice(pool),(x,y,-.019),(r(-.035,.035),r(-.018,.018),r(-math.pi,math.pi)))
        t.scale=(s*r(.855,1.115),s*r(.916,1.15),s*r(.876,1.13))
        trees+=1
    print('RIVER',len(data['lines']),'RAIL PATHS',trees,'TREES',len(data['piers']),'PIERS',flush=True)
