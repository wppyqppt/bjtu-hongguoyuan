from PIL import Image,ImageFont,ImageDraw
import glob,math
im=Image.new('RGB',(2600,1800),'#f1ead8')
d=ImageDraw.Draw(im);kai=glob.glob('/System/Library/AssetsV2/*Font*/*/AssetData/Kai.ttf')[0]
song='/System/Library/Fonts/Supplemental/Songti.ttc'
def txt(x,y,s,sz,c='#373739',font=song):d.text((x,y),s,fill=c,font=ImageFont.truetype(font,sz))
for i in range(2):
 x=i*1300+140
 txt(x,85,'铁 道 工 程      ·      线 路 设 计' if not i else '第 三 章      平 面 与 纵 断 面',28)
 txt(x+940,85,str(76+i),30)
 d.line((x,142,x+1000,142),'#3d4f54',3)
 txt(x,218,['三、曲线上的列车','四、桥梁与山谷'][i],71,'#1b3743',kai)
 for j,line in enumerate((['在平面图上，两段方向不同的直线之间，通常以圆曲线和','缓和曲线相连。列车驶入曲线时，轨道的方向沿着里程逐渐','变化。曲线半径、运行速度与外轨超高共同影响乘坐舒适度。','设计者在图纸上画出的每一条线，都要回到山水之间检验。'] if not i else ['山区铁路沿河谷展开，选线时要兼顾地形、地质与沿线城镇。','一座桥梁将两岸的线路接续起来。选择桥址时，除考察河床','与水文条件，还应从前后线路的整体关系出发，比较不同的','跨越方案，确定桥轴线方向与桥面高程。'])):
  txt(x+(72 if j==0 else 0),371+j*67,line,36)
 if i==0:
  for j in range(6):
   pts=[(x+31+t*9,890+(j-3)*9+139*math.sin((t-50)/28)) for t in range(103)]
   d.line(pts,'#15425a',4 if j%5==0 else 1)
  for t in range(0,103,2):
   Y=890+139*math.sin((t-50)/28);X=x+31+t*9
   d.line((X-6,Y+30,X+6,Y-39),'#2c3d46',3)
  for j in range(4):
   X=x+70+284*j;d.line((X,675,X,1100),'#a98a64',2);txt(X+7,686,['ZH','HY','YH','HZ'][j],26)
 else:
  for a in range(4):
   d.line([(x+24+t*9,870-50*a+math.sin(t/11+a)*64+math.cos(t/5)*18) for t in range(106)],'#8a867d',2)
  for j in range(9):
   X=x+46+j*110;d.rectangle((X,901,X+21,1090),'#395363')
   if j<8:d.arc((X+20,920,X+110,1060),180,360,'#395363',5)
  d.rectangle((x+23,889,x+978,912),'#294458')
  for j in range(8):d.rounded_rectangle((x+80+102*j,850,x+178+102*j,884),8,outline='#184762',width=4)
 txt(x+311,1130,['图 3－8    曲线平面示意图','图 3－9    山谷中的高架桥'][i],31)
 for j,line in enumerate(['沿线踏勘的记录与图上资料相互印证。测点按里程顺序','排列并标注在平面图中。实地观测遇到变化时，需要补充记','录周围的地貌和植被，结合纵断面图重新审视这段线路。','思考题   试沿着图中的线路，描绘窗外景物的变化。']):
  txt(x+(72 if j==0 else 0),1290+j*67,line,36)
im.save('textures/study.png')
