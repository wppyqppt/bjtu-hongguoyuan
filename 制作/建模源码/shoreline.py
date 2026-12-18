"""Cross-registration against OSM 12497593994 and the NW pavilion visible on Esri imagery.
Leave the older placement table untouched. All distances are in the site's local metres.
"""
import sys,os
sys.path.insert(0,os.getcwd())
from pathlib import Path
from math import atan2,tau,sin,cos,pi,sqrt
import bpy,math,random,json
from mathutils import Vector
from surface import *
from assets import age
from edit import shots
from lakefinish import _traj
S=bpy.context.scene
O=bpy.data.objects
P=(-60.96,26.06)
SOURCE='https://www.openstreetmap.org/node/12497593994'
AIR='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/99289/215785'
R=random.Random(1976)
def remove_bridge():
    # One combined set of old spans. Preserve the old version in the location stage backup.
    old=O['水上步道 · 石梁']
    assert old.type=='MESH' and old.parent is None
    bpy.data.objects.remove(old,do_unlink=True)
def plot():
    p=O['爱知亭 | 六角重檐']
    p['原先位置']=list(p.location);p['定位']=SOURCE;p['影像核验']=AIR
    p.location.x=P[0];p.location.y=P[1]
    bpy.context.view_layer.update()
    # Stone and inscription remain a single local pair at the west end of the sill.
    d=Vector((-66.17,6.903,.919))-O['题石'].location
    for k in ('题石','明湖石'):O[k].location+=d
    O['明湖石'].rotation_euler.z=.108
    # A gilt name tablet between the open bays. The font is a reconstruction.
    navy=mat('爱知亭 · 蓝地匾额','#133636',.54,.083,.169,25,.01,.028)
    gold=mat('爱知亭 · 匾额旧箔','#f2c777',.45,.563,.164,12,.016,.133)
    umber=mat('爱知亭 · 乌木包边','#391f13',.397,.064,.13,22,.05)
    a=4*pi/3+pi/6;u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
    def board(n,x,y,z,w,d,h,m):
        b=box(n,u*y+v*x+Vector((0,0,z)),(w,d,h),m,(0,0,a+pi/2),.004)
        b.parent=p;return b
    board('爱知亭 · 匾额',0,2.197,3.77,1.356,.105,.49,umber)
    board('爱知亭 · 匾芯',0,2.255,3.77,1.295,.019,.434,navy)
    for sign in (-1,1):
        board('爱知亭 · 贴金',sign*.637,2.267,3.77,.016,.012,.432,gold)
        board('爱知亭 · 贴金',0,2.267,3.77+sign*.207,1.274,.012,.016,gold)
        board('爱知亭 · 挂件',sign*.454,2.177,4.015,.052,.047,.327,umber)
    l=label('爱知亭 · 题字','爱知亭',u*2.274+Vector((0,0,3.785)),.362,gold,(pi/2,0,a+pi/2),.006);l.parent=p
    l.data.space_character=1.15
def causeway():
    remove_bridge()
    cut=scan('明湖 · 亲水砌石','concrete_floor_02',1.27,(1.13,1.25,1.18),.62,grain=.426)
    wet=age('明湖 · 潮痕青苔',['#344040','#506054','#7b8276','#8d8675'],.468,.04,15,.008,87,2.55)
    m=[mat('明湖 · 石灰岩'+str(i),v,.716,.023,.23,17,.034) for i,v in enumerate(('#b9b9ad','#b3afa8','#bfbcb1','#aca99d'))]
    p=Parts()
    deck=Vector((-70.794,24.043,0));bearing=.204
    u=Vector((cos(bearing),sin(bearing),0));v=Vector((-sin(bearing),cos(bearing),0));z=Vector((0,0,1))
    def point(x,y,h):return deck+u*x+v*y+z*h
    def stone(x,y,h,l,w,d,ma):p.b(*point(x,y,h),l,w,d,ma,bearing)
    span=4.99
    for k in range(12):
        x=span*(k+.5)/12;h=.184+.084*x/span+.0855*sin(pi*x/span)
        stone(x,0,h-.137,span/12-.003,2.13,.273,cut)
        for side in (-1,1):
            stone(x,side*1.084,h+.034,span/12-.003,.178,.165,R.choice(m))
    for k in range(4):
        x=.12+(span-.24)*k/3;h=.184+.084*x/span+.0855*sin(pi*x/span)
        stone(x,0,h-.288,.18,2.16,.169,m[3])
        for side in (-1,1):
            y=side*1.053
            stone(x,y,h-.61,.241,.224,.72,wet)
            stone(x,y,h+.410,.146,.138,.781,cut)
            stone(x,y,h+.11,.221,.217,.116,m[1])
            stone(x,y,h+.781,.201,.19,.056,m[2])
            stone(x,y,h+.852,.179,.182,.091,cut)
            if k<3:
                x1=x+(span-.24)/3;h1=.184+.084*x1/span+.0855*sin(pi*x1/span)
                for dh in (.217,.658):
                    p.r(point(x,y,h+dh),point(x1,y,h1+dh),.054,cut,10)
                for j in range(5):
                    t=(j+.5)/5;xx=x+(x1-x)*t;hh=h+(h1-h)*t
                    stone(xx,y,hh+.433,.058,.078,.441,m[(j+k)%4])
    b=p.end('明湖 · 西岸至爱知亭石拱栏桥',.004)
    b['走向依据']=AIR
    # A shallow check sill visible across the southern basin in the reference.
    a=Vector((-68.25,5.97,0));b=Vector((-21.86,10.64,0));u=b-a
    dist=u.length;u.normalize();v=Vector((-u.y,u.x,0));bearing=atan2(u.y,u.x)
    for j in range(77):
        x=(j+.5)*dist/77.;t=dist/77
        p.b(*(a+u*x-z*.482),t-.003,.258,.539,wet,bearing)
        p.b(*(a+u*x-z*.232),t-.005,.284,.031,R.choice([wet,wet,m[3]]),bearing)
        if j%6==0:p.b(*(a+u*x-z*.435),.132,.382,.465,wet,bearing)
        for q in range(R.randint(2,6)):
            r1=R.uniform(.003,.012);x1=x+R.uniform(-.28,.28)
            p.b(*(a+u*x1-v*R.uniform(.148,.269)-z*.249),r1*R.uniform(1,4),r1,.0024,m[2],bearing+.1*R.random())
    p.end('明湖 · 溢流石堰',.001)
    # Broad shallow island at the water stone, not a boulder hanging in space.
    p.b(-66.33,6.751,-.185,3.04,1.861,.577,wet,bearing)
    for j in range(6):
        p.b(-67.58+.48*j,6.626+.0483*j,.142,.475,1.872,.099,cut,bearing)
    p.end('明湖 · 题石台阶',.009)
    # An iron fixing and short run of timber sleepers at the water's edge.
    for k in range(8):
        x=-45.9+k*2.14
        for y in (-13.9,-17.51,-21.15):
            for dx in (-.047,.047):
                p.r((x+dx,y,.226),(x+dx,y,.229),.008,bpy.data.materials['铸铁 | 窨井'],8)
    p.end('明湖 · 沉头销钉')
def birds():
    # Cubic arcs through a southern turn. Travel is capped by the new sill.
    O['明湖 | 松木鹅舍与下水踏板'].location=(-47.12,26.56,-.25)
    mid=[(-42.06,15.55),(-42.59,16.76),(-41.36,14.38),(-32.04,23.65),(-30.41,24.)]
    mt=[(-.261,.023),(-.283,.036),(-.318,.031),(.024,.387),(.023,.351)]
    tgt=[(-45.24,19.61),(-45.43,21.35),(-45.11,17.92),(-34.81,30.5),(-33.16,30.42)]
    vel=[(.15,.171),(.125,.182),(.14,.177),(-.235,.172),(-.218,.18)]
    S.frame_set(2460)
    for i,n in enumerate(('鹅 01','鹅 02','鹅 03','绿头鸭 01','绿头鸭 02')):
        ob=O['游迹 | '+n];h=ob.rotation_euler.z
        start=ob.location.xy.copy();v=Vector((cos(h),sin(h)))*[.178,.263,.236,.324,.324][i]
        k=Vector(mid[i]);u=Vector(mt[i]);p=Vector(tgt[i]);w=Vector(vel[i])
        # Remove superseded points so the old course cannot kink the new arc.
        A=ob.animation_data;bag=A.action.layers[0].strips[0].channelbag(A.action_slot)
        for c in bag.fcurves:
            if c.data_path not in ('location','rotation_euler'):continue
            for j in range(len(c.keyframe_points)-1,-1,-1):
                if c.keyframe_points[j].co.x>2460:c.keyframe_points.remove(c.keyframe_points[j],fast=True)
            c.update()
        for f in [*range(2472,3385,12),*range(3385,3577,6),3576]:
            if f<=2867:xy,d=_traj(start,v,k,u,407/24,(f-2460)/24)
            elif f<=3385:xy,d=_traj(k,u,p,w,518/24,(f-2867)/24)
            else:
                t=(f-3385)/24;lat=Vector((-w.y,w.x))*.124
                xy=p+w*t+lat*(sin(t*1.43+i)-sin(i));d=w+lat*1.43*cos(t*1.43+i)
            heading=atan2(d.y,d.x)+.031*sin(f*.044+i*.722)
            h+=((heading-h+pi)%tau)-pi
            ob.location=(xy.x,xy.y,-.25);ob.rotation_euler=(0,0,h)
            ob.keyframe_insert('location',frame=f,group='游迹')
            ob.keyframe_insert('rotation_euler',frame=f,group='游迹')
def compose(i,a,b,t,u,lens,aperture,shift=.0,bow=0):
    d=shots[i];mark=next(m for m in S.timeline_markers if m.frame==d['start'])
    c=mark.camera;c.data.lens=lens;c.data.shift_y=shift;c.data.dof.aperture_fstop=aperture
    a,b,t,u=map(Vector,(a,b,t,u))
    previous=c.rotation_euler.copy()
    for f in range(d['start'],d['end']+1):
        x=(f-d['start'])/(d['end']-d['start']);x=.72*x+.28*x*x*(3-2*x)
        c.location=a.lerp(b,x)+Vector((0,0,bow*4*x*(1-x)))
        v=t.lerp(u,x)-c.location
        c.rotation_euler=v.to_track_quat('-Z','Y').to_euler('XYZ',previous)
        previous=c.rotation_euler.copy();c.data.dof.focus_distance=v.length
        for name in ('location','rotation_euler'):c.keyframe_insert(name,frame=f)
        c.data.dof.keyframe_insert('focus_distance',frame=f)
    c.data['明湖构图']='亭心对齐 OSM 12497593994，实拍方位参考东南岸旧照。'
    c['拍摄起点']=list(a);c['拍摄终点']=list(b);c['起始目标']=list(t);c['结束目标']=list(u)
def cameras():
    compose(28,(-24.19,-11.48,1.484),(-32.65,-10.67,2.63),(-49.88,24.97,2.23),(-53.75,25.71,2.57),39,6.3,bow=.27)
    compose(30,(-40.08,9.44,1.402),(-45.45,9.45,2.86),(-59.93,25.34,3.428),(-60.72,25.45,3.57),42,5.6,bow=.192)
    compose(44,(-34.,18.32,.84),(-35.,14.47,.66),(-59.46,24.69,3.455),(-58.46,25.40,3.428),37.6,4.8,.006)
def build():
    if O['爱知亭 | 六角重檐'].get('定位'):return
    group('H | 明湖 · 爱知亭 · 岸线')
    plot();causeway();birds();cameras()
    S.frame_set(408);bpy.context.view_layer.update()
    print('PAVILION',list(O['爱知亭 | 六角重檐'].location),flush=True)
if __name__=='__main__':
    build()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(ROOT)/'_archive/shoreproof.blend'),compress=True)
