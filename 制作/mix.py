"""Build 48 kHz discrete stems and a 24-bit stereo film master."""
from soundstage import *
import json
def open_wav(name,base=Path("audio"),seconds=DUR):
    x,s=sf.read(base/(name+'.wav'),dtype='float32',always_2d=True)
    assert x.shape==(seconds*SR,2) and s==SR
    return x
def automate(y,nodes):
    t=[round(q*SR) for q,v in nodes]
    g=[db(v) for q,v in nodes]
    return y*np.interp(np.arange(len(y)),t,g).astype('float32')[:,None]
def limit(y,ceiling=-2.):
    p=np.max(abs(y),axis=1);width=round(.002*SR)
    L=len(y)//width;g=maximum_filter1d(p[:L*width].reshape(L,width).max(axis=1),7)
    q=db(ceiling)/np.maximum(db(ceiling),g)
    for i in range(1,L):q[i]=min(q[i],q[i-1]+.021*(1-q[i-1]))
    for i in range(L-2,-1,-1):q[i]=min(q[i],q[i+1]+.32*(1-q[i+1]))
    out=y*np.interp(np.arange(len(y))/width,np.arange(L),q).astype('float32')[:,None]
    return out
def mix(base=Path('audio'),seconds=DUR,adjust=lambda nodes:nodes):
    def ride(y,nodes):return automate(y,adjust(nodes))
    music,foley,amb=[open_wav(p,base,seconds) for p in ['score','foley','campus']]
    music=ride(music,[(0,-.89),(3,0),(7,-.38),(8.4,-1.62),(10.58,-.58),(11,.1),(25,.0),(28.4,-.44),(29,-1.24),(34,-.22),(35,.36),(49.59,.25),(51,-.81),(53.8,-1.42),(55.2,-.73),(59,-.84),(61.78,-1.16),(62,-.31),(66.9,-.12),(68,-2.94),(69.8,-1.33),(71.85,-.27),(76,-.45),(78,0),(81,-.35),(83.56,-1),(84,-1.27),(87.69,-1.73),(90,-1.38),(91,-.82),(95,-.1),(98,.1),(110.73,-.22),(111.12,-1.35),(112.65,-1.27),(112.99,-.44),(116.6,-.46),(117,-1.59),(119.71,-1.45),(120,-.26),(127,-.16),(129.82,-.67),(134,-1.58),(136.48,-1.24),(137,-.15),(141,-.83),(143,-.52),(144.89,-.15),(148,-.56)])
    foley=ride(foley,[(0,-1.2),(3.51,.15),(7,-.72),(8.03,-1.89),(9.31,-.78),(15,-.19),(23,.63),(26.58,-1.4),(31.21,.47),(38,-.71),(42,-1.59),(51,.77),(54.8,.75),(56.13,-.15),(59.34,.96),(62,-.62),(67.7,-.45),(68,-1.24),(70,-.79),(75,.59),(80,-.35),(84,-.84),(88,-.56),(91,-.87),(96,-.11),(110,.08),(111,-.67),(112.86,-.57),(117,1.89),(119,1.94),(120,.35),(130.78,-1.39),(134,-.28),(140,.61),(142,-1.3),(145,-.22),(148,.24)])
    amb=ride(amb,[(0,1),(5,.96),(8,.35),(10,1.46),(13,.78),(26,-.16),(29,-2.1),(36,.69),(62,.81),(80,.37),(90,-.16),(109,.1),(118,.87),(130,1.48),(134,1.66),(137,.1),(144,.89),(149,-1.29)])
    foley=limit(foley,-13)
    amb=limit(amb,-19.4)
    y=music+foley+amb
    loud=loudness(y);gain=db(-16.45-loud)
    y=limit(y*gain,-1.82)
    res=loudness(y)
    # Recover true-peak estimate with 4x oversampling in short overlapping windows.
    peak=0
    for i in range(0,len(y),SR*10):
        block=soxr.resample(y[max(0,i-64):i+SR*10+64],SR,SR*4)
        peak=max(peak,float(np.max(abs(block))))
    if peak>db(-1.43):
        gain*=db(-1.43)/peak;y*=db(-1.43)/peak
    save('mix.wav',y,base)
    for name,x in [('MUSIC',music),('FOLEY',foley),('AMBIENCE',amb)]:
        save(name+'.flac',x*gain,base/'stems')
    report('master',y)
    log=dict(sample_rate=SR,samples=len(y),duration=len(y)/SR,lufs=round(res,3),true_peak_dbtp=round(float(todb(peak)),3),input_gain=float(todb(gain)),channels=['L','R'])
    (base/'master.json').write_text(json.dumps(log,indent=2))
    print(log,flush=True)
if __name__=='__main__':mix()
