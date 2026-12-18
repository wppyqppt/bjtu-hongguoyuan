"""Autumn leaf geometry for the dolly and foreground trees.
Replace only the low-order leaf faces. Preserve exactly the original wood and animations.
Trees outside the camera neighbourhood retain the same low-cost models.
"""
import os,sys,math,re,random
from math import tau,pi
from collections import Counter
import numpy as np
import bpy
from mathutils import Vector
from surface import *
from edit import shots
T=bpy.data
S=bpy.context.scene
O=T.objects

def array(items,name,dtype='i',n=1):
    out=np.empty(len(items)*n,dtype)
    items.foreach_get(name,out)
    return out.reshape((-1,n)) if n>1 else out
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-7)
def leafmesh(src,kind,seed):
    P=array(src.vertices,'co','f',3)
    idx=array(src.polygons,'material_index')
    starts=array(src.polygons,'loop_start')
    counts=array(src.polygons,'loop_total')
    loops=array(src.loops,'vertex_index')
    leaf=np.array([ma.name.startswith('叶 | ') for ma in src.materials],bool)[idx]
    keep=~np.repeat(leaf,counts)
    ids=loops[keep]
    used=np.unique(ids)
    solid=P[used]
    imap=np.zeros(len(P),'i')
    imap[used]=np.arange(len(used),dtype='i')
    faces=[imap[ids]];sizes=[counts[~leaf]];slots=[idx[~leaf]];verts=[solid]
    base=len(solid)
    order=starts[leaf];colors=idx[leaf]
    if not len(order):return src
    poly=int(counts[leaf][0])
    assert np.all(counts[leaf]==poly)
    ginkgo=kind=='银杏'
    pine=kind=='松'
    if ginkgo and poly==4:
        assert len(order)%2==0
        ids=loops[order[::2,None]+np.array([0,1,2,3,6,7])[None,:]]
        q=P[ids];colors=colors[::2]
        root=q[:,0];along=(q[:,2]+q[:,4])*.5-root;wide=(q[:,5]-q[:,1])*.5
    elif poly==3:
        ids=loops[order[:,None]+np.arange(3)]
        q=P[ids];root=q[:,0];along=(q[:,1]+q[:,2])*.5-root;wide=(q[:,2]-q[:,1])*.5
    else:
        ids=loops[order[:,None]+np.arange(4)]
        q=P[ids];root=q[:,0];along=q[:,2]-root;wide=(q[:,3]-q[:,1])*.5
    n=len(root);r=np.random.default_rng(41609+seed)
    axis=unit(np.cross(along,wide))*np.linalg.norm(wide,axis=1,keepdims=True)
    # The lamina is folded across a slightly thick midvein. A fan leaf has a
    # divided margin, maple has five deep lobes, and pine fascicles taper.
    if pine:
        seq=[(.0,.0,.0),(.63,-.8,.1),(.55,-.33,.08),(.87,-.48,-.04),
             (.783,-.141,-.06),(1.048,.04,.0),(.77,.136,.07),(.95,.56,.11),
             (.61,.302,.134),(.64,.958,.12),(.367,.481,.042)]
        mid=(.42,.0,.014)
    elif ginkgo:
        seq=[(0,0,0),(.111,-.044,.0),(.52,-.712,-.11),(.628,-.954,-.158),(.755,-.934,-.156),(.903,-.733,-.111),
             (.986,-.404,-.082),(1.01,-.192,-.04),(.97,-.046,.022),(.743,.002,.04),(.981,.078,-.007),(1.014,.33,-.081),
             (.924,.688,-.12),(.821,.902,-.164),(.648,.981,-.133),(.514,.719,-.088),(.117,.041,0)]
        mid=(.51,0,.099)
    elif kind=='槭':
        seq=[(0,0,0),(.183,-.046,.008),(.327,-.88,-.06),(.433,-.595,-.022),(.657,-1.095,-.103),
             (.624,-.622,-.111),(.754,-.668,-.101),(.641,-.251,-.052),(.892,-.265,-.07),
             (1.099,.0,.093),(.86,.247,-.024),(.619,.286,-.031),(.778,.717,-.04),
             (.602,.649,-.068),(.636,1.048,-.132),(.444,.558,-.065),(.346,.799,-.06),(.182,.053,.001)]
        mid=(.476,0,.047)
    elif kind=='柳':
        seq=[(0.,0.,0.),(.35,-.597,-.092),(.64,-.59,-.087),(1.117,.046,-.076),(.642,.484,-.118),(.377,.624,-.14)]
        mid=(.457,0,.084)
    else:
        seq=[(0.,0.,0.),(.162,-.348,-.057),(.408,-.802,-.181),(.678,-.867,-.14),(.812,-.628,-.119),(1.057,.049,.087),
             (.812,.681,-.077),(.58,.898,-.129),(.388,.79,-.147),(.16,.365,-.076)]
        mid=(.47,0,.097)
    # Add a smaller opposite leaflet on the coarsest branch tips.
    def blade(a,d,w,z,other=False):
        nonlocal base
        k=len(seq);curled=r.uniform(.28,1.4,(n,1)).astype('f')
        V=np.array([a+d*x+w*y+z*(t*curled+r.uniform(-.041,.041,(n,1)).astype('f')) for x,y,t in [*seq,mid]],dtype='f').transpose(1,0,2)
        verts.append(V.reshape(-1,3))
        F=np.array([(j,(j+1)%k,k) for j in range(k)],'i')
        faces.append((F[None,:,:]+(base+np.arange(n,dtype='i')*(k+1))[:,None,None]).ravel())
        sizes.append(np.full(n*k,3,'i'));slots.append(np.repeat(colors,k))
        base+=n*(k+1)
    if poly==3:
        blade(root,along*.901,wide*.84,axis)
        if not pine:blade(root+.198*along,along*.56-wide*.773,wide*.486+axis*.239,axis*.487,True)
    else:blade(root,along,wide,axis)
    V=np.ascontiguousarray(np.vstack(verts),dtype='f')
    L=np.ascontiguousarray(np.concatenate(faces),dtype='i')
    B=np.ascontiguousarray(np.concatenate(sizes),dtype='i')
    C=np.ascontiguousarray(np.concatenate(slots),dtype='i')
    A=np.roll(B,1);A[0]=0;np.cumsum(A,out=A)
    assert int(B.sum())==len(L) and L.max()<len(V) and len(C)==len(A)
    me=T.meshes.new('叶脉 · '+src.name)
    for ma in src.materials:me.materials.append(ma)
    me.vertices.add(len(V));me.loops.add(len(L));me.polygons.add(len(A))
    me.vertices.foreach_set('co',V.ravel());me.loops.foreach_set('vertex_index',L)
    me.polygons.foreach_set('loop_start',A);me.polygons.foreach_set('material_index',C)
    me.polygons.foreach_set('use_smooth',np.array([ma.name.startswith('叶 | ') for ma in src.materials],bool)[C])
    me.update(calc_edges=True)
    me['品种']=kind;me['原始网格']=src.name;me['细节']='立体叶面，亚厘米起伏'
    return me

def camera_lines():
    stops=[]
    for marker in S.timeline_markers:
        c=marker.camera;i=int(c.name[:2]);d=shots[i]
        ad=c.animation_data
        curves=[q for q in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves if q.data_path=='location']
        if len(curves)!=3:continue
        curves.sort(key=lambda q:q.array_index)
        for frame in range(d['start'],d['end']+1,12):
            x,y,z=[q.evaluate(frame)for q in curves]
            if z<53:stops.append((x,y,z,i))
    return np.array(stops,dtype='f')
def build():
    if S.get('冠叶批次'):return
    paths=camera_lines()
    stock={};census=Counter()
    group('F | 银杏槐荫 · 门内外')
    g=O['涵洞式拱门 · 高度校准'].parent.matrix_world
    def tree(k,idx,xy,euler,sc,name):
        t=obj(name,T.meshes[f'{k} | {idx:02}'],g@Vector((*xy,.002)),(0,0,euler))
        t.scale=sc;t['原型']=k;return t
    tree('槐',1,(8.761,15.722),.318,(1.237,1.303,1.534),'门东 · 老槐')
    tree('银杏',2,(10.457,-16.779),2.1,(1.353,1.211,1.109),'门外 · 银杏')
    tree('榆',2,(-11.695,-13.751),1.62,(1.285,1.16,1.397),'门外 · 榆')
    # Older trees on the north curb frame the view back to Siyuan Hall.
    o=O['槐远.217'];o.scale.x*=1.23;o.scale.y*=1.27;o.scale.z*=1.44
    bpy.context.view_layer.update()
    for o in list(S.objects):
        if o.type!='MESH' or o.parent or o.hide_render:continue
        found=re.fullmatch(r'(榆|银杏|槐|松|柳|槭) \| (\d\d)',o.data.name)
        if not found:continue
        c=np.array(o.matrix_world.translation,dtype='f');c[2]+=float(o.dimensions.z)*.67
        ds=np.linalg.norm(paths[:,:3]-c[None,:],axis=1)
        j=ds.argmin();d=float(ds[j]);idx=int(paths[j,3])
        k=found.group(1);v=int(found.group(2))
        # At this distance a foreground leaf subtends several pixels at 1080p.
        if d>(29.5 if v>7 or k=='松' else 20.9):continue
        if k=='柳' and d>19:continue
        if o.data not in stock:stock[o.data]=leafmesh(o.data,k,v+sum(ord(e) for e in k))
        o.data=stock[o.data];census[k]+=1
    print('CANOPY',len(stock),sum(census.values()),dict(census),sum(len(d.polygons)for d in stock.values()),flush=True)
    S['冠叶批次']='C1'
