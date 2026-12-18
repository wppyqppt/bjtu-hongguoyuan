import sys,os,time
sys.path.insert(0,os.getcwd())
from photo import *
s=bpy.context.scene
lighting(s);config(s);group('test')
a=mat('clay','#bcae92',noise=.4);b=mat('glass','#456070',.17,.65)
box('floor',(0,0,-.1),(500,500,.2),a)
for i in range(40):
    box('tower',((i%10)*5-25,(i//10)*8,5),(4,6,10),a,bevel=.07)
    for j in range(3):box('glass',((i%10)*5-25,(i//10)*8-3,j*3+2),(3.5,.1,2),b)
c=optics('test',(-14,-16,3),(0,1,5),32)
for i in range(4):
    c.location.x+=.1
    s.render.filepath=ROOT+f'/previews/bench{i}.png';t=time.time()
    bpy.ops.render.render(write_still=True);print('BENCH',i,time.time()-t,flush=True)
