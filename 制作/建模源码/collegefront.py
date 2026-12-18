"""Photographic refinement of the entrance court. No live modifiers or references outside this project.
Main references in the photo log: Bjtu_siyuan_building.JPG, news.bjtu.edu.cn/info/1038/23901.htm
and the November facade study on xinli.univs.cn. The lower podium and roof are left in place.
"""
import os,sys,random,math
from math import pi,sin,cos
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
from surface import *
from assets import age
from arch_data import Asset
from arch import cleanup
O=bpy.data.objects
S=bpy.context.scene
M=bpy.data.materials
R=random.Random(11021)
A='外壳 · 思源楼'
def finish(p,o,name,bevel=0):
    q=p.end(name,bevel);q.matrix_world=o.matrix_world.copy()
    q['arch_id']=o.get('arch_id','siyuan_main')
    return q
def retract(o):
    # Relocate the inner reveals in the ceramic tile return, retain the corner shafts.
    # Remove the old 3+3 windows, sills and curtain wall. Nothing is masked by a decal.
    m=o.data;a=Asset('siyuan_main')
    xyz=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
    mask=np.zeros(len(m.vertices),bool)
    first=0;bins={}
    for name,points,faces,_,mat0 in a.parts:
        if cleanup(a,name,points,faces) is None:continue
        count=len(points)
        block=xyz[first:first+count]
        assert np.max(np.abs(block-points))<.001,(name,first)
        if name=='siyuan_tile':
            inside=(np.abs(np.abs(block[:,0])-6.8)<.001)&(block[:,1]<-14)
            block[inside,0]*=4.493/6.8
        if name=='slate_frame':
            bad=(np.abs(block[:,0])<17.42)&(block[:,1]<-16.73)&(block[:,1]>-17.26)&(block[:,2]>6.14)&(block[:,2]<40.01)
            mask[first:first+count]=bad;bins[name]=int(bad.sum())
        if name in ('dark_steel','glass_siyuan','granite_smooth'):
            assert len(block)%24==0
            for j,b in enumerate(block.reshape(-1,24,3)):
                x,y,z=(b.min(0)+b.max(0))*.5
                old=(name=='dark_steel' and 4<=j<=34) or (name=='glass_siyuan' and abs(x)<17.2 and -17.1<y<-15.38 and 6.12<z<41.2) or (name=='granite_smooth' and abs(x)<17.0 and abs(y+16.97)<.012 and 6.24<z<40.)
                if old:
                    assert y<-15.38 and abs(x)<17.66 and z>6.02,(name,j,x,y,z)
                    mask[first+j*24:first+j*24+24]=True
                    bins[name]=bins.get(name,0)+1
        first+=count
    assert first==len(m.vertices)
    m.vertices.foreach_set('co',xyz.ravel())
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.delete(bm,geom=[x for x in bm.verts if mask[x.index]],context='VERTS')
    bm.to_mesh(m);bm.free();m.update()
    q=O['思源楼 · 顶冠、天线、幕墙与门厅构造']
    bm=bmesh.new();bm.from_mesh(q.data)
    sel=[v for v in bm.verts if -16.04<v.co.y<-15.48 and abs(v.co.x)<7.2 and 6.01<v.co.z<41.6]
    bmesh.ops.delete(bm,geom=sel,context='VERTS')
    bm.to_mesh(q.data);bm.free();q.data.update()
    print('REVEALS',bins,len(sel),flush=True)
def palette():
    global silver,liner,dust,limestone,anod,black,lead,shiny,opaque,sky,opening,ceramic
    silver=mat('思源 · 氧化铝合金','#928f86',.327,.69,.171,26,.037)
    liner=mat('思源 · 氧化铝压条','#493d32',.325,.671,.176,16,.043)
    dust=mat('思源 · 积尘压缝','#928b7f',.728,.061,.184,10,.054)
    limestone=age('思源 · 白麻花岗岩窗台',['#9d998e','#c2bfb5','#dcdcd4','#cec8bf'],.691,.038,13,.00118,149,1.36)
    anod=age('思源 · 阳极氧化边框',['#2a2825','#3f3a36','#4e4b46','#35353b'],.326,.732,14,.00113,92,4.61)
    black=mat('思源 · 密封条','#292728',.706,.0,.1,36,.006)
    lead=mat('思源 · 铅灰蓝釉砖','#8c999c',.48,.18,.14,14,.018)
    shiny=mat('思源 · 亮铝倒角','#dad4c7',.211,.83,.103,24,.025)
    opaque=mat('思源 · 铝衬透镜','#556463',.202,.306,.16,8,.007)
    ceramic=M['A · 饰面 · siyuan_tile']
    sky=[];opening=[]
    for k,col in enumerate(['#8299a3','#738b9a','#768f9b','#6b828e','#84929a','#77858f','#65757d']):
        ma=mat('思源 · 中庭银蓝镀膜 '+str(k),col,.109,.428,.079,5,.004)
        p=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Coat Weight'].default_value=.395
        p.inputs['IOR'].default_value=1.515
        p.inputs['Coat Roughness'].default_value=.084
        p.inputs['Specular IOR Level'].default_value=.63
        sky.append(ma)
    for k,shade in enumerate([(1.,1.23,1.386),(1.42,1.59,1.74),(.87,1.042,1.17),(1.88,1.934,2.067)]):
        m=M['A · 蓝灰玻璃'].copy();m.name='思源 · 隔窗透光 '+str(k)
        for n in m.node_tree.nodes:
            if n.type=='VECT_MATH' and '玻璃后方' in n.label:n.inputs[1].default_value=shade
            if n.type=='BSDF_PRINCIPLED':
                n.inputs['Coat Weight'].default_value=.254
                n.inputs['Specular IOR Level'].default_value=.551
                n.inputs['Metallic'].default_value=.274
        opening.append(m)
def curtain(o):
    p=Parts()
    # Twelve slab lines. The sealed glass is attached just behind a shallow metal pressure plate.
    x0=-4.50;z0=6.222;ww=9./11.;hh=34.585/22.
    for j in range(11):
        x=x0+ww*(j+.5)
        p.b(x,-15.736,23.523,ww,.128,34.565,opaque)
        for k in range(22):
            z=z0+(k+.5)*hh
            s=R.choices(range(7),weights=(1,4,5,4,2,2,1))[0]
            if k%2==1 and k>5:s=max(0,s-1)
            p.b(x,-15.816,z,ww-.012,.039,hh-.014,sky[s])
            if k%2==0 and j in [1,3,7,9]:
                w=ww-.104;h=.645;yc=-15.896
                b=z+.35
                open_=(j,k) in {(3,4),(7,12),(9,18),(1,14)}
                if open_:
                    # A top-hung ventilator. The shallow lower edge tips outward.
                    dy=.266
                    X=x-w*.5;Y=x+w*.5;Z=b+h*.5
                    a=[(X,yc-dy,b-h*.5),(Y,yc-dy,b-h*.5),(Y,yc,Z),(X,yc,Z)]
                    p.add(a,[(0,1,2,3)],sky[5])
                    for u,v in zip(a,a[1:]+a[:1]):p.r(u,v,.019,anod,7)
                    for jj in [0,1]:p.r(a[jj],(a[jj][0],yc+.044,a[jj][2]+.169),.012,silver,6)
                for sign in [-1,1]:
                    p.b(x+sign*w*.5,yc,b,.036,.065,h,anod)
                    p.b(x,yc,b+sign*h*.5,w+.038,.065,.036,anod)
    for j in range(12):
        x=x0+j*ww
        p.b(x,-15.884,23.516,.053,.124,34.61,anod)
        p.b(x,-15.953,23.517,.016,.024,34.60,liner)
    for k in range(23):
        z=z0+hh*k
        p.b(0,-15.861,z,9.,.085,.052,anod)
    for sign in (-1,1):
        p.b(sign*4.503,-16.283,23.541,.117,1.042,34.61,ceramic)
        p.b(sign*4.456,-15.969,23.521,.054,.068,34.605,black)
        p.b(sign*4.485,-16.839,23.49,.141,.124,34.547,lead)
    q=finish(p,o,'思源楼 · 明框幕墙与上悬窗',.002)
    q['依据']='南立面校方照片。开启扇组合按照片推演。'
def ribbon(o):
    p=Parts();g=Parts()
    # Each glass face has its own crop of the archive blinds. All rows are at the old floor levels.
    cuts=[]
    for sign in [-1,1]:
        for j in range(4):
            x=sign*(6.041+3.201*j)
            p.b(x,-16.955,42.157,1.76,.131,.432,anod)
            for n in range(5):p.b(x,-17.031,41.991+n*.084,1.72,.038,.022,lead)
            for k in range(11):
                z=7.575+3.08*k
                w=2.266;h=1.852
                pal=R.choices(opening,weights=(37,23,26,14))[0];a=R.randrange(8);b=R.randrange(8)
                g.add([(x+xx,-16.852,z+zz)for xx,zz in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]],[(0,1,2,3)],pal)
                cuts.extend([((a+i)/8,(b+j0)/8) for i,j0 in [(.036,.039),(.964,.039),(.964,.962),(.036,.962)]])
                # 14 cm deep external returns cast a true shadow on both jambs.
                p.b(x,-16.926,z-h/2-.051,2.668,.457,.111,limestone)
                p.b(x,-17.136,z-h/2-.117,2.496,.027,.036,dust)
                p.b(x,-16.944,z+h/2+.079,2.56,.37,.179,ceramic)
                p.b(x,-17.142,z+h/2+.046,2.528,.044,.021,silver)
                for side in [-1,1]:
                    p.b(x+side*1.191,-16.925,z,.121,.277,h+.041,limestone)
                    p.b(x+side*1.133,-16.921,z,.032,.224,h,lead)
                    p.b(x+side*1.086,-16.898,z,.064,.078,h,anod)
                    p.b(x+side*1.06,-16.937,z,.014,.017,h,black)
                    p.b(x+side*.541,-16.897,z+.711,.04,.069,.359,anod)
                    p.b(x+side*.036,-16.972,z-.24,.018,.054,.154,silver)
                for dh in [-.909,.477,.897]:
                    p.b(x,-16.904,z+dh,2.236,.099,.068,anod)
                p.b(x,-16.928,z-.183,.058,.104,1.401,anod)
                if (j+k)%4==0:
                    p.b(x,-16.967,z+.492,2.177,.04,.017,shiny)
                if R.random()<.28:
                    shade=R.choice([anod,liner,silver]);a0=x+R.choice([-1,1])*.529
                    p.b(a0,-16.891,z+.741,1.016,.013,.018,shade)
            for i in range(10):
                p.b(x,-16.813,9.15+3.08*i,3.183,.024,.016,dust)
    q=finish(g,o,'思源楼 · 侧翼八列分窗与帘幕')
    attr=q.data.uv_layers.new(name='帘幕裁切',do_init=False)
    attr.data.foreach_set('uv',np.array(cuts,'f').ravel());q.data.update()
    q=finish(p,o,'思源楼 · 回折窗楣、窗台与压缝',.0026)
    q['立面参照']='sources/references/photos/commons/Bjtu_siyuan_building.JPG'
    q['核定']='依据正面照片按每侧四列窗重作，十二层体量延用。'
def porch(o):
    # The real entrance has a cyan glazed crown, and returns of pale, tiled granite.
    ma=o.data.materials[9].copy();ma.name='思源 · 孔雀蓝夹胶玻璃'
    o.data.materials[9]=ma
    p=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    col=linear('#169fc8')
    p.inputs['Base Color'].default_value=col
    p.inputs['Roughness'].default_value=.119;p.inputs['Transmission Weight'].default_value=.398
    p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=.517
    q=Parts();bead=mat('思源 · 门楣冷光灯带','#fff0ca',.31,.113,.021,22,.015,.58)
    for side in (-1,1):
        for j in range(4):
            x=side*(.955+1.456*j);z=10.481-.578*abs(x)
            q.b(x,-18.69,z-.046,.032,4.206,.088,liner)
        q.b(side*7.20,-20.60,.626,1.479,1.494,1.273,limestone)
        q.b(side*7.20,-20.60,1.262,1.512,1.520,.036,lead)
        q.b(side*7.20,-17.44,.62,1.361,1.53,1.281,limestone)
        for h in [1.98,3.88,5.138]:
            q.b(side*7.20,-21.337,h,1.422,.025,.011,dust)
        for i in range(6):
            x=side*(.54+1.039*i)
            for z in (4.993,6.459):
                q.r((x,-17.636,z),(x,-17.691,z),.021,shiny,10)
        for j in range(6):
            x=side*(1.211+.853*j)
            q.r((x,-17.29,4.918),(x,-17.29,4.961),.085,anod,16)
            q.r((x,-17.29,4.909),(x,-17.29,4.919),.066,bead,16)
    for z in (4.966,6.479):q.b(0,-17.631,z,12.786,.021,.041,silver)
    finish(q,o,'思源楼 · 门楣铆钉与筒灯',.0022)
    for ch in '思源楼':
        text=O['题字 · 思源楼 · '+ch]
        old=text.data.materials[0]
        text.data.materials[0]=age('思源楼 · 暖金题字',['#966323','#c18a44','#ecc679','#ffc86f'],.316,.724,8,.0014,251,2.55)
def build():
    o=O[A]
    if o.get('重制主立面'):return
    group('A1 | 思源楼 · 南立面')
    palette();retract(o);curtain(o);ribbon(o);porch(o)
    o['重制主立面']='八列分窗、蓝灰明框幕墙、门楣与窗套'
    return o
