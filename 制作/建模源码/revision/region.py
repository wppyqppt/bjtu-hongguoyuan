# screen pixels x left, right, y top, bottom
bounds={1:(380,1230,110,592),15:(866,1840,0,286),45:(0,688,144,710),7:(1320,1920,245,810),37:(0,606,230,820)}
def crop(i,f):
 if i==7 and f<566:return None
 return bounds.get(i,(0,1920,0,1080))
