"""Layered campus soundtrack. Moving sources, local acoustics, historical echoes.
All environmental and spot effects are synthesized without field recordings.
"""
from soundstage import *
from edit import shots
import json
rng=np.random.default_rng(41896)
u=rng.uniform
events=[]
program_edit=None
tau=math.tau
def grain(d,low,high,order=2):
    return normalize(filterhz(rng.standard_normal(round(SR*d),dtype='float32'),low,high,order),1.)
def tone(f,t,phase=0):return np.sin(t*f*tau+phase)
def integrated(f):return np.sin(tau*np.cumsum(f,dtype=np.float64)/SR).astype('float32')
def envelope(t,pairs):return np.interp(t,*zip(*pairs)).astype('float32')
def beat(d,sweep,low=0,hi=0):
    t=timearray(d);e=envelope(t,sweep)
    return grain(d,low,hi)*e
def scatter(anchors,name,x,at,level,p=0,wet=.23,decay=.52,width=.8):
    if len(x)==0:return
    # Physical interaural time difference and a very small early facade return.
    if isinstance(p,(list,tuple)):pn=np.linspace(*p,len(x),dtype='float32')
    else:pn=p
    a=pan(x,pn,width)
    amt=float(np.mean(pn))
    if abs(amt)>.11:
        near=1 if amt>.0 else 0;far=1-near
        delay=round(SR*.00062*abs(amt))
        a[delay:,far]=a[:-delay,far]
        a[:delay,far]=0
        a[:,far]=filterhz(a[:,far],0,14100-4800*abs(amt),1)
    if wet>.01:
        dry=np.pad(a,((0,round(SR*decay*.88)),(0,0)))
        a=dry+room(dry,wet,decay,.009+rng.uniform(0,.021),int(u(10,6000)))
    if program_edit is not None:
        edit=program_edit(at,name,level,a)
        if edit is None:return
        at,level,a=edit
    mag=min(db(level)/max(1e-7,rms(a[:len(x)])),db(level+18.5)/max(1.e-7,np.max(abs(a))))
    lay(anchors,at,a,mag)
    events.append((round(at,4),name,round(len(x)/SR,3),level,tuple(p) if isinstance(p,(tuple,list)) else round(float(p),3)))
def bed():
    air=empty()
    # Gentle urban low-frequency floor, tapered at the room changes.
    t=timearray(DUR)
    v=envelope(t,[(0,.19),(3,.78),(6,.55),(15,.52),(22,.66),(31,.17),(46,.47),(57,.37),(62,.37),(77,.27),(87,.32),(107,.61),(119,.6),(124,.56),(130,.4),(135,.27),(139,.63),(142,.6),(148,.19),(149,0)])
    out=np.ones(len(t),dtype='float32')
    for v0 in shots.values():
        if v0['indoor']:
            a=v0['start']-1;b=v0['end']
            start=max(0,a*2000-12000);stop=min(N,b*2000+12000)
            tt=t[start:stop]
            out[start:stop]=np.minimum(out[start:stop],envelope(tt,[(a/24-.25,1),(a/24+.067,.05),(b/24-.067,.05),(b/24+.25,1)]))
    for ch in range(2):
        air[:,ch]+=grain(DUR,53,360,2)*v*(.0074+.004*out)
        air[:,ch]+=grain(DUR,175,1306,1)*v*out*.0051
        air[:,ch]+=grain(DUR,101,410,2)*.0023*(1-out)
        air[:,ch]+=tone(49.98,t,.2*ch)*.00045*(1-out)
    # Filtered pink rustle and individual leaf transients, no field recordings.
    for ch in range(2):
        wind=grain(DUR,460,7300)
        mod=np.interp(t,np.linspace(0,DUR,DUR*4+1),rng.uniform(.19,1.1,DUR*4+1))
        air[:,ch]+=wind*mod*v*out*.006
        for at in rng.uniform(.4,DUR-.4,1850):
            i=int(at*SR);dur=u(.015,.135);x=timearray(dur)
            air[i:i+len(x),ch]+=grain(dur,1300,8900)*np.sin(np.pi*x/dur)**3*u(.001,.011)*out[i]*v[i]
    # Distant roadway pass and tyre hiss travel across the cut, not every camera movement.
    for i,(pos,d,lev) in enumerate([(2.85,4.91,-42.5),(17,5,-46),(37,3.27,-46),(44.07,3.3,-46),(103.35,3.4,-43.2),(120.31,3.33,-43),(136.71,4.8,-45)]):
        k=timearray(d);z=k/d
        q=83+u(-3,5)+9/(1+np.exp(11*(z-.48)))
        a=.084*integrated(q)+.033*integrated(q*2)+.16*grain(d,84,540)+.025*grain(d,840,5070)
        a*=np.exp(-((z-.51)*3.42)**2)
        scatter(air,'车道 · 远处轮胎',ramp(a,.49,.59),pos,lev,(-.73,.64) if i%2 else (.63,-.81),0)
    return ramp(air,.74,1.33)
def tweet(f,kind=1):
    d=u(.078,.167) if kind==1 else u(.16,.31);t=timearray(d);x=t/d
    if kind==1:
        e=envelope(x,[(0,.76),(.18,1.024),(.36,1.13),(.69,1.034),(.86,.83),(1,.67)])
        e+=.024*np.sin(t*228)
    else:e=envelope(x,[(0,.79),(.22,.93),(.5,1.13),(.78,1.045),(1,.93)])+.038*np.sin(t*199)
    phase=tau*np.cumsum(e*f,dtype='float64')/SR
    a=(np.sin(phase)+.15*np.sin(2*phase+.061)+.038*np.sin(3*phase)+.078*grain(d,f*.85,f*1.24))
    return ramp((a*(.83+.17*np.sin(t*178))).astype('float32'),.008,d*.43)
def birds(track):
    for k,(at,f,n,loc,lev) in enumerate([(2.4,2650,3,-.54,-48),(4.5,2875,4,.61,-44),(7.86,2125,2,-.55,-45.5),(12.39,3442,3,.34,-49.4),(18.12,2211,4,-.47,-46),(20.18,3016,2,.5,-45.1),(25.41,2817,3,-.37,-47),(27.59,1966,3,.63,-44.6),(36.63,2541,2,-.56,-46.3),(40.38,2707,3,.27,-47.1),(45.19,2977,3,.57,-48),(63.21,2562,4,.56,-46.7),(70.43,2814,2,-.33,-46),(81.71,3123,3,.53,-45.1),(83.95,2382,4,.4,-47),(85.24,2710,3,-.4,-45),(92.31,3182,3,.48,-46.1),(94.7,2153,4,-.55,-47.8),(96.2,2960,3,.36,-44),(99.65,2575,3,.71,-46),(103,3277,3,-.46,-47.4),(108.6,2108,2,.46,-49),(122,2731,3,.27,-46),(129.92,2230,4,.55,-44),(133.4,3341,2,-.41,-46.7),(135.89,2612,2,.22,-45.7),(140.97,2272,3,-.46,-46.2),(144.6,2608,2,.56,-47),(147.49,2439,2,.13,-48)]):
        for j in range(n):
            voice=tweet(f*u(.936,1.084),2 if (k+j)%5==0 else 1)
            scatter(track,'树梢 · 短鸣',voice,at,lev+u(-3.6,-1.2),loc+u(-.038,.038),.44,.91)
            at+=len(voice)/SR+u(.055,.274)
def chime(f,d,partials):
    t=timearray(d);a=np.zeros_like(t)
    for ratio,g,decay in partials:
        F=f*ratio
        a+=tone(F,t,u(0,tau))*np.exp(-t/decay)*g
        a+=tone(F*1.00144,t,u(0,tau))*np.exp(-t/(decay*.83))*g*.24
    attack=grain(d,1040,7800)*np.exp(-t*175)*.24
    return ramp(a+attack,.00175,min(.39,d*.3))
def steps(track,at,n,hz,vol,lr,sport=False,inside=False):
    for j in range(n):
        offset=(j/(n-1)-.54);p=lr[0]+(lr[1]-lr[0])*(offset+.54)
        d=.286 if not sport else .228
        t=timearray(d)
        s=grain(d,61,259 if not sport else 169)
        shoe=grain(d,430,1623 if inside else 3093)
        sand=grain(d,1781,7690)
        x=(s*.87+.18*shoe+.076*sand)*np.exp(-t*(27 if not sport else 36))
        x+=.36*tone((69 if not sport else 46)+(16 if j%2 else 12),t)*np.exp(-t*24)
        x+=.21*(shoe+.43*sand)*np.exp(-((t-u(.066,.131))/.038)**2)
        scatter(track,'步伐 · '+('跑道' if sport else '阅览室' if inside else '校园'),ramp(x,.005,.09),at,vol-10*abs(offset)+u(-1,1),p,.47 if inside else .14,1.02 if inside else .53)
        at+=u(.948,1.057)/hz
def bike(track,at,pan0,sign):
    L=[(1,.86,.298),(1.004,.63,.55),(1.45,.145,.27),(2.467,.22,.186),(3.736,.042,.139)]
    for j,f in enumerate([1506,1758]):
        scatter(track,'自行车铃',chime(f,1.24,L),at+j*.132,-40.8+j*1.3,pan0-.06*sign*j,.34,.78)
    d=2.31;t=timearray(d)
    a=grain(d,300,5980)+.62*grain(d,100,740)
    a*=.127
    tt=.02
    while tt<d-.07:
        span=round(SR*.037);j=int(tt*SR)
        a[j:j+span]+=rng.uniform(.77,1.43)*grain(.037,2555,7200)*np.exp(-t[:span]*199)
        tt+=rng.uniform(.027,.038)
    a*=np.exp(-((t/d-.54)*3.73)**2)
    scatter(track,'花鼓与轮胎',ramp(a,.09,.12),at-.69,-42.75,(sign*.74,-sign*.81),.15,.6)
def water(track):
    for start,d,lev in [(83.62,11.88,-39.7),(140.57,4.87,-40.4)]:
        t=timearray(d)
        x=np.zeros((len(t),2),'float32')
        for ch in range(2):
            q=grain(d,330,1940)
            q+=.41*grain(d,2550,4930)
            swell=(.41+.19*np.sin(5.81*t+ch*.91)+.17*np.sin(3.6*t+2.11+ch*.43)+.07*np.sin(17.41*t))
            x[:,ch]=q*swell+.123*grain(d,149,720)
        for j in range(round(616*d)):
            at=u(.03,d-.18);f=rng.lognormal(7.24,.43);dur=u(.011,.071)
            b=timearray(dur);freq=f*(1+b*u(4.1,10.2))
            a=ramp(integrated(freq)*np.exp(-b/dur*6),.00078,.005)
            q=pan(a,u(-.88,.88));h=round(at*SR)
            x[h:h+len(q)]+=q*u(.033,.36)
        for j in range(round(4.9*d)):
            dur=u(.085,.27);a=grain(dur,u(210,610),u(1300,5300))*u(.09,.41);at=u(.04,d-.34);h=round(at*SR)
            x[h:h+len(a)]+=pan(ramp(a,u(.02,.089),u(.08,.173)),u(-.75,.75))
        scatter(track,'明湖 · 驳岸与水纹',ramp(x,1.1,1.05),start,lev+.7,0,.057,.48,1.21)
    for j,(at,d,h,loc) in enumerate([(87.97,.42,356,-.48),(88.56,.295,413,.11),(89.63,.37,339,.29),(89.984,.279,363,.31),(141.81,.391,354,.14)]):
        t=timearray(d);q=t/d
        freq=h*envelope(q,[(0,.654),(.08,.86),(.31,1.113),(.65,1.061),(.82,.964),(1,.69)])
        freq*=1+.009*np.sin(t*184)+.005*grain(d,30,790)
        phi=tau*np.cumsum(freq,dtype=np.float64)/SR
        s=sum(a*np.sin(n*phi+u(-.32,.32)) for n,a in enumerate([0,.64,1,.48,.33,.084,.113,.018]))
        a=filterhz(s.astype('float32'),285,3600)+.27*grain(d,599,1962)
        g=envelope(q,[(0,0),(.067,.39),(.17,1),(.49,.89),(.76,.67),(1,0)])
        scatter(track,'明湖 · 雁鹅',ramp(a*g,.022,.056),at,-38.8 if j!=4 else -44.8,loc,.39,.896)
def rail(track):
    # Short transition from real laboratory scale to an imagined historic passage.
    d=10.94;t=timearray(d);x=t/d
    q=44+10*np.sqrt(x)+1.19*tone(.42,t)
    dyn=envelope(x,[(0,0),(.18,.42),(.32,.62),(.56,.43),(.83,.88),(1,0)])
    hum=(.44*integrated(q)+.26*integrated(q*2)+.14*integrated(q*13)+.18*integrated(q*4)+.37*grain(d,108,327)+.097*grain(d,700,4096))*dyn
    scatter(track,'轮轨 · 共振',ramp(hum,.17,.42),50.966,-36.7,(-.38,.45),.233,.75)
    for at in [51.41,52.63,53.13,54.28]:
        d=.349;t=timearray(d)
        x=grain(d,330,3296)*envelope(t,[(0,0),(.052,.92),(.117,.43),(.255,.27),(.34,0)])
        x+=1.21*grain(d,67,132)*np.exp(-t*19.4)
        scatter(track,'试验台 · 气动',ramp(x,.008,.041),at,-39.8,u(-.47,.43),.49,1.02)
    bellparts=[(1,.64,.048),(1.364,.66,.058),(2.511,.34,.049),(4.305,.365,.057),(6.755,.113,.047)]
    for k in range(13):
        base=55.04+.5*k
        for j in range(2):
            dt=u(.086,.107)*j;d=.258;t=timearray(d)
            click=chime(u(298,362),d,bellparts)
            x=grain(d,54,233)*np.exp(-t*34)*1.47+click*.47+grain(d,1411,6011)*np.exp(-t*59)*.29
            scatter(track,'沿轨接头',ramp(x,.002,.072),base+dt,-38.4+(-2 if j else 0)+2.4*math.sin(.26*k),.30-.047*k,.24,.42)
    d=2.34;t=timearray(d);g=envelope(t,[(0,0),(.11,.78),(.39,1),(.89,.76),(1.52,.99),(1.86,.7),(2.27,0)])
    a=grain(d,320,2900)*.091
    for f in (294.04,367.8,440.31,582.1):
        a+=integrated(f*(.916+.088*g+.0016*tone(6.1,t)-.005*t))*.23
    scatter(track,'旧日汽笛 · 远景',ramp(a*g,.236,.24),55.478,-39.4,(-.45,-.27),.72,2.3)
    for at,d in [(54.175,.967),(58.723,1.11),(61.1,.982)]:
        x=grain(d,1178,4897)+.44*grain(d,411,987)
        scatter(track,'蒸汽想象',ramp(x,.096,.799),at,-45.3,(-.29,.15),.25,.83)
def interior(track):
    for at in [29.67,31.19,31.86,33.13]:
        d=u(.29,.56);t=timearray(d);q=t/d
        sound=grain(d,490,3634)*.67+grain(d,2641,9331)*.43+grain(d,211,710)*.54
        sound*=envelope(q,[(0,0),(.12,.53),(.34,.17),(.62,.46),(.81,.13),(.88,1),(1,0)])
        scatter(track,'书页 · 翻阅',ramp(sound,.033,.047),at,-37.9 if 31<at<32 else -41.2,(.401,-.331),.285,.61)
    for at in (42.47,42.753,42.968,43.18,43.726,128.3,128.592,129.183):
        d=u(.076,.193);q=timearray(d);freq=u(1608,2190)
        sound=.5*grain(d,1110,7356)+.9*grain(d,527,3110)+.084*integrated(freq+77*np.sin(q*12.1))
        scatter(track,'笔尖与粉笔',ramp(sound,.022,.044),at,-38.74,.38 if at<44 else -.251,.361,.6)
    for at in [76.04,76.71,77.19,78.01,78.75,79.04,79.47,79.76]:
        d=.163;t=timearray(d)
        iso=grain(d,231,701)*np.exp(-t*47)+.3*grain(d,66,378)*np.exp(-t*38)
        scatter(track,'琴键 · 木槌',ramp(iso,.002,.106),at,-41.6 if at<78 else -38.5,.11,.6,1.46)
    for k,at in enumerate((111.084,111.61,112.18,112.73)):
        d=.156;t=timearray(d)
        sound=grain(d,827,6104)*np.exp(-t*81)+tone(524+k*113,t)*np.exp(-t*61)+.6*grain(d,212,517)*np.exp(-t*69)
        scatter(track,'球拍',ramp(sound,.0015,.085),at,-33.7,.55*(-1)**k,.76,1.57)
        if not k%2:
            d=.175;t=timearray(d)
            squeak=integrated(1680+325*np.sin(17.2*t)+33*np.sin(306*t))+.22*grain(d,1250,4350)
            scatter(track,'运动鞋',ramp(squeak,.041,.087),at+.147,-46.7,-.33,.67,1.52)
def detail(samples=N):
    track=np.zeros((samples,2),dtype="float32");birds(track)
    for a,n,z,v,p in [(4.13,7,1.78,-39.8,(-.27,-.63)),(8.62,4,1.83,-42,(-.35,-.08)),(26.1,5,1.88,-42,(.62,.22)),(33.06,4,2.01,-39.3,(.32,.06)),(68.42,5,1.73,-42.5,(-.34,-.63)),(72.97,4,1.84,-42,(.41,.1)),(95.74,6,1.89,-40,(-.44,-.21)),(117.06,10,3.43,-31.6,(.56,.27)),(117.15,9,3.29,-37.5,(-.32,-.1)),(130.87,5,1.84,-39.4,(.44,-.09))]:
        steps(track,a,n,z,v,p,sport=(117<a<118),inside=(33<a<34))
    for a,p,sign in [(8.45,.486,1),(26.65,-.34,-1),(130.78,.39,1)]:bike(track,a,p,sign)
    clock=[(.501,.81,1.16),(.997,.55,1.51),(1.001,.56,1.44),(1.201,.44,1.41),(1.48,.12,.64),(2.002,.71,.91),(2.704,.39,.82),(3.144,.53,.47),(4.29,.18,.32),(6.503,.13,.19)]
    scatter(track,'世纪钟 · 主音',chime(293.664,5.6,clock),68.103,-33.8,-.054,.56,2.44)
    scatter(track,'世纪钟 · 远处泛音',chime(293.664,4.4,clock),145.04,-42.1,.302,.49,1.98)
    rail(track);water(track);interior(track)
    # The moving brush has a short, dry, close sound with irregular nib pressure.
    for at,d,vol in [(.451,.46,-42.3),(1.06,.312,-42.3),(1.416,.218,-43.2),(1.739,.24,-43.1),(141.24,.53,-44),(141.91,.42,-43.5),(142.54,.42,-43.8)]:
        t=timearray(d);q=t/d
        x=grain(d,720,3591)*.7+grain(d,4104,8902)*.17+grain(d,128,648)*.43
        x*=envelope(q,[(0,0),(.11,.88),(.33,.71),(.48,.18),(.55,.23),(.8,1),(1,0)])
        scatter(track,'题签 · 运笔',ramp(x,.027,.031),at,vol-4.7,(-.34,.26),.113,.37)
    for at in [2.225,143.13]:
        x=chime(157,.201,[(1,.77,.06),(1.118,.62,.076),(2.278,.31,.058),(4.62,.18,.038),(6.761,.16,.031)])
        scatter(track,'印章 · 落款',x,at,-36.7,.18,.315,.54)
    return ramp(track,.245,1.116)
def build():
    A=bed();report('surround',A)
    F=detail();report('cues',F)
    save('campus.wav',A);save('foley.wav',F)
    Path('audio/foley.json').write_text(json.dumps(sorted(events),ensure_ascii=False,indent=1))
    print('cue count',len(events),flush=True)
if __name__=='__main__':build()
