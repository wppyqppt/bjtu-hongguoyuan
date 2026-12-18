"""Branch-grown October foliage, defined in metres. Mesh instances share geometry."""
from surface import *
from mathutils import Vector
import json,os
rng=random.Random(1912)
R=rng.uniform
def delta(v):return Vector((R(-v,v),R(-v,v),R(-v,v)))
def radial(a,r,z):return Vector((r*cos(a),r*sin(a),z))
def autumn(name,color):
    m=mat(name,color,rough=.59,noise=0)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Emission Color'].default_value=linear(color);p.inputs['Emission Strength'].default_value=.077
    p.inputs['Specular IOR Level'].default_value=.23
    if '松' not in name:
        tree=m.node_tree;N=tree.nodes.new;L=tree.links.new
        out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        tr=N('ShaderNodeBsdfTranslucent');tr.location=(45,-305);tr.inputs[0].default_value=linear(color)
        mix=N('ShaderNodeMixShader');mix.location=(363,239);mix.inputs[0].default_value=.244
        L(p.outputs[0],mix.inputs[1]);L(tr.outputs[0],mix.inputs[2]);L(mix.outputs[0],out.inputs[0]);out.location=(619,117)
        info=N('ShaderNodeObjectInfo');info.location=(-626,330)
        ramp=N('ShaderNodeValToRGB');ramp.location=(-359,410)
        for elem,factors in zip(ramp.color_ramp.elements,((.83,.74,.8),(1.05,1.1,1.123))):
            elem.color=tuple(min(1,f*v) for f,v in zip(factors,linear(color)))+(1,)
        L(info.outputs['Random'],ramp.inputs[0])
        L(ramp.outputs[0],p.inputs[0]);L(ramp.outputs[0],tr.inputs[0])
    return m
def palette():
    global bark,twigs,white,tones
    bark=scan('林 | 糙皮','chinese_hackberry_bark',(1.4,1.4,2.7),(.69,.65,.65),.75,grain=.7)
    twigs=mat('林 | 枝','#49392b',.88,noise=.21,scale=13)
    white=mat('林 | 护白','#c7c1b5',.9,noise=.32,scale=19)
    colors={'银杏':'a58112 d5a317 eec237 fbd048 ffe06a f5ca45','榆':'40491e 626922 869039 9e9f36 737327 58601f','柳':'425823 657630 7e933e 919d39 b3a947 76812a','槭':'77311a 9e3f18 bb4d1f e57728 d97829 bf4f22','松':'16291f 1b3325 24402d 34482e 41563a 536448','槐':'27351f 455124 526328 697a29 888532 505f1d'}
    tones={k:[autumn('叶 | '+k+str(i),'#'+c) for i,c in enumerate(v.split())] for k,v in colors.items()}
def tree(k,seed,far=False):
    p=Parts();r=p.r;leaves=tones[k]
    gold=k=='银杏';pine=k=='松';willow=k=='柳'
    H=R(10,13.6) if gold else R(8.1,11.2) if not pine else R(8,13)
    W=R(2.75,3.67) if gold else R(1.8,2.55) if pine else R(3.35,4.35)
    trunk=.17 if gold or pine else .22
    def tuft(pos,sz,index,n):
        # Distinct two-sided laminae with tilted normals and comma-shaped tips
        for _ in range(n):
            a=R(0,6.283);t=R(-1,1);s=R(.1,1)**.333
            c=pos+radial(a,sz*s*math.sqrt(1-t*t),sz*t*s*(.43 if pine else .86))
            q=R(-.45,1.05);h=R(.111,.214)*(1.68 if far else 1)
            if willow:q=R(-1.47,-.41);h*=1.19
            if pine:q=R(-.32,.43);h*=1.49
            along=radial(a,h*cos(q),h*sin(q))
            width=radial(a+pi/2,h*(.12 if willow else .36 if pine else R(.27,.51)),R(-.18,.18)*h)
            m=leaves[max(0,min(5,index+rng.choice([-1,0,0,1,1])))]
            if gold and not far:
                p.add([c-along*.48,c+along*.19-width,c+along*.48-width*.58,c+along*.392+Vector((0,0,.01)),c+along*.49+width*.58,c+along*.19+width],[(0,1,2,3),(0,3,4,5)],m)
            elif willow and not far:
                p.add([c-along*.5,c-.64*width,c+along*.62,c+.64*width],[(0,1,2,3)],m)
            elif far or pine:p.add([c-along*.45,c+along*.63+width,c+along*.63-width],[(0,2,1)],m)
            else:p.add([c-along*.55,c+along*.18-width,c+along*.59+Vector((0,0,.026)),c+along*.18+width],[(0,1,2,3)],m)
    root=Vector((0,0,-.07));lean=delta(.49);lean.z=0
    def axis(t):return lean*t+Vector((.087*sin(7*t),.074*sin(10*t),H*t))
    for j in range(16):
        a=axis(j/16);b=axis((j+1)/16)
        r(a if j else root,b+Vector((0,0,.028)),trunk*(1-j/17)**.87*(1 if j else 1.43),bark,11 if j<7 else 6,trunk*(1-(j+1)/17)**.87)
    if gold:
        r(root,axis(1.09/H),trunk*1.46,white,13,trunk*.987)
    for j in range(7):
        v=radial(j*.897,R(.34,.67),.006)
        r(axis(.018),v,.094,bark,6,.022)
    N=32 if pine else 21 if gold else 15
    for j in range(N):
        t=max(0,(j+R(-.22,.22))/N)
        z=(.137 if pine else .245)+( .82 if pine else .679)*t
        a=j*2.39996+R(-.27,.27);start=axis(z)
        spread=W*(1-t*.85 if pine else (1-t**1.8)**.62)*R(.68,1.16)
        rise=(.41 if pine else min(H*(1-z),R(1.48,3.68)))*R(.61,1.03)
        end=start+radial(a,spread,rise)
        mid=start+radial(a+R(-.21,.21),spread*.53,rise*(.88 if willow else .44))+delta(.16)
        rad=(1-t*.74)*(.062 if not pine else .04)
        r(start,mid,rad,bark,7,rad*.666);r(mid,end,rad*.677,twigs,5,.018)
        count=8 if not far else 5
        for h in range(count):
            frac=.2+.8*(h+1)/count
            begin=start.lerp(mid,frac*2) if frac<.5 else mid.lerp(end,frac*2-1)
            side=(-1 if h%2 else 1)
            point=begin+radial(a+side*R(.43,1.78),R(.36,1.04)*(.63 if pine else 1),R(-.16,.19) if pine else R(.05,.94))
            if not far:r(begin,point,.024*(1-.57*t),twigs,5,.007)
            tone=rng.randint(1,4)
            if willow:
                for q in range(2 if far else 4):
                    top=point+delta(.292);L=min(top.z-.74,R(1.3,4.85))
                    prev=top
                    for u in range(7):
                        g=(u+1)/7
                        low=top+radial(a,.31*math.sqrt(g)+.09*sin(6*g),-L*g)
                        if not far:r(prev,low,.009,twigs,3,.004)
                        tuft(low,.165,tone,5 if far else 10);prev=low
            else:
                for q in range(2 if far else 4):
                    out=point+delta(.43 if not pine else .27)
                    if not far and not pine:r(point,out,.009,twigs,3,.003)
                    tuft(out,R(.29,.509) if not pine else .44,tone,12 if far else 29 if not pine else 22)
    o=p.end(f'{k} | {seed:02}');d=o.data;bpy.data.objects.remove(o,do_unlink=True);return d
def models():
    palette();group('林 | 乔木')
    global lib
    lib={}
    for k,num in [('银杏',5),('槐',3),('松',2),('柳',2),('榆',3),('槭',2)]:
        lib[k]=[tree(k,j) for j in range(num)]
        lib[k+'远']=[tree(k,j+8,True) for j in range(2)] if k!='柳' else lib[k]
def plant(k,x,y,z=0,scale=1):
    o=obj(k,rng.choice(lib[k]),(x,y,z),(R(-.037,.037),R(-.037,.037),R(-pi,pi)))
    o.scale=(scale*R(.92,1.1),scale*R(.92,1.1),scale*R(.91,1.11));return o
def build():
    models()
    for k,x,y,z,size in json.load(open(ROOT+'/sources/trees.json')):
        if k=='槭' and -82.3<x<-78 and 3<y<10:y=1.95;size*=.79
        if abs(x-52.51)<.10 and abs(y+63.32)<.12:y=-56.71
        if abs(x-38.32)<.1 and abs(y+58.68)<.1:x=36;y=-62
        plant(k,x,y,z,size)
