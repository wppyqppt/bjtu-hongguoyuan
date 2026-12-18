import palette,numpy as np
orig=palette.values
v5,v7,v8=[np.array(orig(i,f)) for i,f in [(5,408),(7,562),(8,601)]]
def cont(i,f):
 if f<=408 or f>=601:return orig(i,f)
 a,b,t=(v5,v7,(f-408)/106) if f<=514 else (v7,v8,(f-514)/87)
 return a+(b-a)*t*t*(3-2*t)
palette.values=cont
