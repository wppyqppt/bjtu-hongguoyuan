"""《风从上园来》  original cue, 149 seconds. Concert pitch, 48 kHz.
Small cells recur with varied orchestration and metre. Time in seconds (two beats/s).
"""
import math,random,json,re
from pathlib import Path
from collections import defaultdict
from edit import shots
rng=random.Random(1896)
def midi(s):
    if isinstance(s,(int,float)):return s
    k=re.fullmatch(r'([A-G])([b#]?)([0-8])',s)
    return 12*(int(k[3])+1)+'C D EF G A B'.index(k[1])+{'':0,'b':-1,'#':1}[k[2]]
events=[]
def put(inst,t,p,d,v,**tags):
    if not 0<=t<148.7 or d<.045 or v<.002:return
    events.append(dict(inst=inst,on=round(t,5),pitch=midi(p),len=round(d,5),power=round(v,5),**tags))
def tune(inst,t,words,vol=1,step=1,trans=0,hold=.967):
    for token in words.split():
        u=token.split('/');duration=float(u[1])*step if len(u)>1 else step
        scale=float(u[2]) if len(u)>2 else 1
        if u[0]!='-':
            for k,n in enumerate(u[0].split('+')):
                put(inst,t+.017*k,midi(n)+trans,duration*hold,vol*scale)
        t+=duration
    return t
def arp(inst,t,key,notes,total,step,vel=.6,sustain=1.48,pattern=(1,.51,.74,.58),curve=None):
    tt=t;i=0;run=[int(k) for k in notes]
    while tt<t+total-.001:
        amp=vel*pattern[i%len(pattern)]*(curve((tt-t)/total) if curve else 1)
        put(inst,tt,chords[key][run[i%len(run)]],min(sustain,t+total-tt+.48),amp)
        i+=1;tt+=step
def hit(t,kind,v,shift=0):
    put('perc',t,{'soft':36,'deep':35,'chimes':54,'timp':47,'swell':49}[kind],7.41,v,kind=kind,shift=shift)
def ripple(t,notes,vel=.52,speed=.076,inst='harp'):
    for k,p in enumerate(notes.split()):
        put(inst,t+k*speed,p,1.81-.043*k,vel*(.69+.32*math.sin((k+.1)/len(notes.split())*math.pi)))
# voicings from the bass up. Raised seconds and sixths avoid an unbroken wall of thirds.
chords={k:list(map(midi,v.split())) for k,v in {
'D':'D2 A2 D3 F#3 A3 D4 E4 F#4 A4 D5 E5 F#5 A5',
'D6':'D2 A2 B2 F#3 A3 B3 D4 E4 F#4 A4 B4 D5 F#5',
'DF':'F#2 A2 D3 A3 D4 E4 F#4 A4 D5 E5 F#5 A5 B5',
'G':'G2 D3 G3 B3 D4 F#4 G4 A4 B4 D5 F#5 A5 B5',
'GD':'D2 G2 D3 G3 B3 D4 E4 G4 A4 B4 D5 E5 G5',
'Em':'E2 B2 E3 G3 B3 D4 E4 F#4 G4 B4 D5 E5 G5',
'A':'A2 E3 A3 C#4 E4 F#4 A4 B4 C#5 E5 F#5 A5 B5',
'AC':'C#2 A2 E3 A3 C#4 E4 F#4 A4 B4 C#5 E5 F#5 A5',
'AS':'A2 E3 A3 B3 D4 E4 A4 B4 D5 E5 A5 B5 D6',
'Bm':'B1 F#2 B2 D3 F#3 A3 B3 D4 F#4 A4 B4 D5 F#5',
'BA':'A2 D3 F#3 A3 B3 D4 F#4 A4 B4 D5 F#5 A5 B5',
'F#m':'F#2 C#3 F#3 A3 C#4 E4 F#4 A4 C#5 E5 F#5 A5 C#6',
'BmF':'F#2 B2 F#3 A3 B3 D4 F#4 A4 B4 D5 F#5 A5 B5',
'C':'C2 G2 C3 E3 G3 B3 D4 E4 G4 B4 C5 D5 E5',
'GE':'E2 B2 E3 G3 B3 D4 F#4 G4 B4 D5 E5 G5 B5',
}.items()}
# time, harmony, bow weight, pianoforte dynamics
sections=[
(0,'D',0,.32),(4,'GD',.28,.39),(6,'D',.26,.35),(8,'Bm',.33,.42),(9.5,'AS',.36,.34),
(11,'G',.47,.37),(13,'AS',.55,.39),(14,'A',.59,.37),(15,'D',.76,.50),(17,'AC',.59,.37),(19,'Bm',.61,.43),(21,'BA',.55,.31),
(22,'G',.67,.49),(23.5,'AS',.68,.5),(24.5,'A',.59,.36),(25,'D',.70,.45),(27,'DF',.45,.24),
(29,'G',.17,.34),(31,'D',0,.26),(33,'Em',.19,.21),
(35,'Bm',.42,.38),(37,'AS',.42,.31),(38,'G',.52,.48),(40,'DF',.44,.36),(42,'Em',.19,.3),
(44,'G',.53,.37),(45.5,'A',.51,.35),(47,'Bm',.62,.47),(49,'F#m',.47,.37),
(51,'Bm',.38,.35),(53,'BmF',.4,.29),(55,'Bm',.68,.44),(57,'GD',.51,.38),(59,'Em',.49,.28),
(60.5,'AS',.52,.42),(62,'G',.69,.44),(64,'D',.6,.46),(66,'AS',.34,.24),(67,'A',.25,.22),
(68,'D6',.48,.3),(70,'G',.48,.25),(72,'D',.65,.42),(74,'AS',.48,.3),(76,'G',.38,.35),
(78,'D',0,.25),(80,'Bm',.25,.29),(82,'A',.33,.27),
(84,'GD',.43,.27),(86,'D',.39,.23),(88,'Em',.24,.19),(89.5,'G',.23,.16),
(91,'D6',.31,.23),(93,'DF',.35,.26),(95,'G',.48,.29),(97,'AS',.48,.29),
(99,'Bm',.48,.34),(101,'A',.39,.3),(103,'G',.56,.35),(105,'DF',.46,.29),
(107,'Em',.5,.42),(109,'AS',.66,.45),(110,'A',.55,.32),(111,'G',.43,.4),
(113,'D',.9,.57),(115,'AC',.75,.5),(117,'Bm',.8,.49),(118.5,'A',.6,.42),
(120,'G',.81,.52),(122,'D',.72,.46),(124,'Em',.73,.5),(126,'AS',.65,.39),(127,'A',.51,.34),
(128,'G',.26,.26),(130,'D',.33,.25),(132,'AS',.35,.23),(134,'G',.17,.16),(135.5,'A',.27,.25),
(137,'D',.79,.49),(139,'Bm',.63,.44),(141,'G',.68,.39),(143,'AS',.6,.35),(144,'A',.58,.3),(145,'D',.52,.47),(149,'D',0,0)]
for i,(t,k,weight,velocity) in enumerate(sections[:-1]):
    notes=chords[k];d=sections[i+1][0]-t
    def nth(lo):
        return min(n for n in notes if n>=lo)
    # Bass, open fifths and broken resonance under each harmonic change.
    put('piano',t+.025,notes[0],min(d*1.05,3.4),velocity)
    if d>=1.4:put('piano',t+.109,notes[1],min(d,2.8),velocity*.62)
    if weight:
        # A cello and divided desks; carry common tones from one harmony to the next.
        bass=notes[0] if notes[0]>=36 else notes[0]+12
        put('cello',t+.06,bass,d*.985,weight*.76)
        if weight>=.47 and d>1:put('cello',t+.21,nth(49),d*.96,weight*.32)
        chord={'D':(57,66,76),'D6':(59,66,74),'DF':(57,64,74),'GD':(55,62,71),'G':(59,62,69),
          'A':(57,61,76),'AS':(57,64,74),'AC':(57,64,73),'Em':(55,64,71),'Bm':(59,62,69),
          'BmF':(59,66,74),'BA':(57,62,71),'F#m':(57,64,73),'C':(55,64,71),'GE':(55,62,71)}[k]
        for j,n in enumerate(chord):
            if weight<.38 and j!=1:continue
            if weight<.56 and j==2:continue
            put('strings',max(.001,t-.13+j*.051),n,d+.09,weight*(.445,.51,.245)[j],part=j,shape='pad')
        if weight>=.65:
            put('horn',t+.11,nth(46),max(.5,d*.9),.32*weight)
    if 11<=t<28 or 35<=t<51 or 72<=t<78 or 99<=t<107 or 137<=t<145:
        arp('harp',t,k,'23547465',d,.25,.46 if weight>.6 else .33,1.44)
    if 35<=t<42 or 44<=t<51:
        arp('pizz',t,k,'1323',d,.5,.45,.46,(1,.49,.68,.44))
    if 51<=t<62:
        arp('pizz',t,k,'23234353',d,.25,.48,.37,(1,.42,.67,.51,.81,.38,.82,.49))
        arp('spicc',t+.125,k,'56457575',d-.125,.25,.32,.3,(.66,.53,1,.46))
    if 107<=t<128:
        arp('spicc',t,k,'46546765',d,.25,.42,.29,(.93,.51,.73,.41,.89,.57,.79,.49))
        arp('pizz',t,k,'2313',d,.5,.52,.38)
        arp('piano',t+.24,k,'2345',d-.24,.5,.37,.71,(.53,.9,.62,1))
    if 84<=t<103 or 128<=t<134:
        arp('harp',t+.3,k,'2674',d-.28,.48,.305,1.69,(.57,.95,.75,.42))
# Opening. A fourth rises from A to D; a neighbour tone folds back to the fifth.
tune('piano',.31,'A4/.69/.78 D5/1.06 E5/.44/.71 F#5/.88/.91 E5/.37/.63 D5/.25/.73 B4/1.03/.85 A4/.97 F#4/.74/.71 E4/.26/.57 D4/1.5/.82',.66,hold=1.81)
tune('harp',.19,'D3/.44 A3/.37 E4/.29 F#4/1.2 A4/.7/.48 D4/1.25/.54',.46,hold=2.45)
tune('glock',.994,'D6/2.66 E6/.76/.34 B5/1.62/.66',.235)
tune('piano',7.495,'F#4/.5/.6 B4/.68 A4/.32/.71 F#4/.5/.8 E4/.49/.66 A4/.86 D5/.62/.89',.63,hold=1.65)
tune('cello',4.17,'D3/1.29 E3/.55 F#3/1.46 A3/.61 B3/1.1/.95 A3/.56 F#3/.63 E3/.57',.38)
ripple(10.61,'A3 B3 D4 E4 A4 B4',.365,.075)
# Gate to library. The flute answers, the violins open as the building appears.
tune('flute',10.93,'B4/.88 A4/.44/.73 F#4/.42/.63 G4/.26/.58 A4/1.28 D5/.47/.75 E5/.22/.67 F#5/1.01 E5/.52/.79 D5/.49/.85 C#5/.95 E5/.51/.64 A4/.48/.69 B4/1.47 D5/.53/.71 A4/.84/.69',.52)
tune('strings',14.84,'D5/1.57 E5/.5 F#5/1.33 E5/.61 D5/1.32 B4/.71 A4/.92 G4/1.02 A4/.58 B4/1.07 A4/.5 D5/1.46 E5/.49 F#5/.79 E5/.61 D5/.73',.385)
tune('piano',14.96,'D4+A4+F#5/1.45 E5/.51 C#5/.57 E5/.42 A4/.53 F#4/.49 B4/1.06 A4/.5/.75 F#4/.49/.73 D4/1.1',.51,hold=1.44)
ripple(21.72,'D3 G3 B3 D4 F#4 G4 A4 B4 D5 G5',.49,.077)
ripple(23.78,'A3 D4 E4 A4 B4 D5 E5 A5',.46,.107)
tune('glock',22.3,'B5/1.15 A5/.86/.64 E6/.66/.71 D6/2.5',.197)
tune('piano',25.02,'D5/.89 A4/.51 D5/.32/.72 E5/.27/.49 F#5/.89 E5/.51 D5/.63',.52,hold=1.48)
# Paper and light, 29–35. Pedal is released before the turn into the corridor.
tune('piano',29.18,'G3+B3/1.1/.59 D5/.44/.68 A4/.25/.55 F#4+A4/1.07 E4/.51/.67 A3/.38/.54 B3+E4/.9/.81 G4/.38/.69 B4/.47/.83 D5/.26/.54',.57,hold=1.79)
tune('harp',32.55,'A3/.53 E4/.73 B4/.96/.47',.285,hold=1.62)
# A learning motif in short, uneven phrases.
tune('flute',34.92,'F#4/.67 B4/.37/.73 D5/.53 E5/.44/.67 A4/.58 B4/.39/.8 D5/.98 B4/.41/.76 A4/.25/.56 G4/.42/.74 F#4/.68 A4/.82/.89 D5/.43/.62',.46)
tune('piano',35.06,'F#4+B4/.72 D5/.54/.72 B4/.68/.8 E5/.79 D5/.38/.7 B4/.63 A4/.42/.63 G4/.56 B4/.51/.73 A4/1.08 F#4/.52 D4/.57',.49,hold=1.32)
tune('piano',42.04,'B3+G4/1.02 A4/.51 B4/.47/.74 D5/1.01 B4/.46/.74 C#5/.95 A4/.6 D5/.75 E5/.25/.65 F#5/1.01 A4/.51/.71 F#4/.47/.7 C#5/.94',.52,hold=1.38)
tune('horn',43.87,'G3/1.55 A3/1.52 B3/1.49 D4/.5 C#4/.95 A3/.77',.478)
# In the laboratory. The clockwork rhythm is built from a rail joint and an offbeat bow.
tune('cello',50.88,'B2/.8 F#3/.65 D3/.55 B2/.75 F#3/.65 A3/.55 B3/1.28 A3/.75 G3/.69 D3/.47 G3/.89 E3/.77 G3/.68 A3/1.45',.58)
tune('horn',54.9,'B3/1.43 F#3/.67 G3/1.03 B3/.84 E4/.94 D4/.56/.75 A3/.79 E4/.47/.73 D4/1.46 B3/.59 A3/1.56 F#3/.56 E3/.72',.55)
tune('piano',55.06,'F#4+B4/1.05 D5/.51/.69 B4/.45 G4+B4/.84 D5/.53/.62 B4/.62 A4/.63 G4/.57 E4/.41 D4/.92 E4/.53 B4+D5/1.04 D5/.51/.71 B4/.54/.64 F#4+A4/1.26',.48,hold=1.47)
tune('strings',61.92,'B4/1.34 A4/.69 F#4/.94 A4/.98 D5/1.02 C#5/.94',.43)
tune('harp',65.93,'D4/.35 A4/.27 B4/.32 A4/.25 E4/.37 C#4/.49',.32,hold=1.64)
# Century clock. The first strike is built separately with inharmonic partials in foley.py.
tune('piano',68.24,'D4+A4/1.4 B4/.45 G4+B4/1.15 A4/.62/.68 F#4/.3/.54 D4+F#4+A4/1.42 D5/.56 E5/.96 A4/.52/.74 D5/.51/.69',.51,hold=1.46)
tune('flute',71.94,'F#5/1.13 E5/.42/.74 D5/.51 A4/1.32 B4/.61 G4/1.22',.4)
tune('piano',76.04,'D5/.67 B4/.48/.81 G4/.33/.63 A4/.46/.79 F#4+A4+D5/.71 E5/.28/.68 D5/.43/.8 A4/.31/.72 F#4/.35/.65 B3+D4+F#4/1.34 A4/.56 E4+A4+C#5/1.1 B4/.51/.72 A4/.47/.66',.68,hold=1.64)
tune('cello',79.91,'B2/1.53 D3/.46 E3/.8 A3/1.07',.41)
# Slow turns on the water; an open interval is left for the geese at 88 seconds.
tune('flute',83.87,'D5/1.23 B4/.34/.65 A4/.48/.73 F#4/.97 A4/.62/.71 E4/1.18/.62',.43)
tune('piano',84.38,'G4+B4/1.21 A4/.47/.75 D4+F#4/1.07 E4/.63/.63 B3+E4/.91/.68',.42,hold=1.7)
tune('harp',88.52,'E4/.48 G4/.53 B4/.51 D5/.51/.76 B4/.5/.61 A4/.47/.59',.39,hold=1.89)
tune('piano',91.03,'D4+A4/.88 B4/.47/.68 D5/.53/.75 F#5/1.01 E5/.52/.66 D5/.43/.62 B4/1.02 G4/.58/.72 D5/.49/.81 E5/.89 D5/.59/.78 A4/.52/.64',.5,hold=1.48)
tune('cello',90.98,'D3/1.59 E3/.53 F#3/.97 A3/.95 B3/1.29 A3/.62 G3/.65 E3/.81 D3/.75',.44)
tune('flute',94.79,'G4/.73 B4/.58/.81 D5/.88 E5/1.02 D5/.51/.81 A4/.62/.69 B4/.98 F#4/.47/.72 A4/.5/.76 E5/1.37 C#5/.48/.75 B4/1.02 A4/.51 G4/.44 F#4/.62 A4/1.24',.464)
tune('piano',99.03,'B3+F#4+B4/1.22 D5/.71 E4+A4/1.03 B4/.51 C#5/.49/.66 D5/.92 B4/.54/.65 A4/.46/.72 F#4+A4/1.22 E4/.65',.53,hold=1.65)
# Athletics. A 3+3+2 pulse crosses the runners' downbeats.
tune('horn',106.9,'E3/.73 G3/.72 B3/.53 A3/1.32 E4/.71 D4/.92 B3/.6 A3/.49 D4/1.56 A3/.46 E4/1.13 C#4/.84 B3/1.06 D4/.56 E4/.64 A3/.76 G3/1.29 B3/.63 A3/.96 F#3/1.07 G3/.71 B3/.66 E4/.57 D4/1.03 C#4/.75',.574)
tune('strings',106.94,'G4/.81 B4/.68 E5/.54 D5/.94 C#5/.96 B4/1.24 D5/.61 E5/.25 F#5/1.11 E5/.44/.77 D5/.53 C#5/.99 E5/.91 D5/1.08 B4/.48 C#5/.51 A4/.94 B4/.95 D5/.97 F#5/.98 A5/.45/.68 F#5/.58 E5/.6 D5/.58 B4/.78 A4/.49 D5/.66 C#5/.97',.508)
tune('piano',112.99,'D4+A4+F#5/.93 E5/.51/.78 D5/.54 A4+C#5/.92 E5/.57/.8 A4/.52/.63 B4+D5/1.04 B4/.48 E5/1.49 G4+B4/1.24 D5/.72 A4+F#5/.84 E5/.55/.76 D5/.62 B4/.97 G4/.53 E4/.51 A4+D5/1.02 C#5/.89',.58,hold=1.58)
ripple(112.3,'D3 G3 B3 D4 E4 G4 B4 D5 E5',.421,.079)
ripple(119.51,'A3 E4 A4 B4 E5 A5',.368,.082)
tune('flute',119.85,'B4/.48 D5/.51 E5/.49/.72 D5/.58 A4/1.28 D5/.72 B4/.97 G4/.54/.73 E4/.49 A4/.94 C#5/1.01',.49)
# Reprise. A single key and the rustle of ginkgo before the last return.
tune('piano',128.19,'G4+B4/.81 A4/.58/.71 G4/.37/.53 F#4+A4/1.09 D5/.5/.69 E5/.41 D5/.97 A4/.47/.68 E4/.54 G4/.91 B4/.65/.69 A4/1.14',.57,hold=1.79)
tune('harp',134.07,'D4/.6 G4/.37 B4/.64/.72 E5/.52/.64 A4/.66/.61',.34,hold=2.1)
ripple(136.35,'A2 A3 C#4 E4 A4 B4 C#5 E5',.42,.081)
tune('horn',136.92,'D4/1.41 A3/.6 B3/1.53 D4/.48 G3/.68 B3/.66 D4/.72 E4/.94 C#4/1.04 D4/1.79',.485)
tune('strings',136.8,'F#4/.38 A4/.74 D5/.6 E5/.47 F#5/1.28 E5/.42/.68 D5/.37/.78 B4/.83 D5/1.02 E5/.99 C#5/1.11 D5/2.04',.44)
tune('piano',137.04,'D4+A4+D5/1.12 E5/.89 F#5/.89 E5/.51/.83 D5/.57/.79 B4/.86 D5/.57/.73 G4/.59/.79 A4/1.1 C#5/.57/.77 E5/.33/.66',.598,hold=1.48)
tune('flute',140.99,'B4/.7 D5/.55/.83 B4/.79 A4/1.11 E5/.75 D5/1.63',.39)
ripple(144.98,'D2 A2 D3 A3 D4 E4 F#4 A4 D5',.635,.052,'piano')
tune('glock',145.401,'D6/2.8',.187)
# Percussion accent map.
for t,v in [(4,.21),(11,.26),(15,.48),(22,.3),(25,.34),(35,.27),(38,.28),(44,.33),(47,.34),(51,.25),(54.99,.44),(57,.23),(59,.26),(62,.38),(68,.24),(72,.32),(84,.22),(99,.22),(107,.37),(109,.29),(111,.22),(113,.62),(115,.43),(117,.41),(118.5,.32),(120,.58),(122,.37),(124,.41),(126,.4),(137,.49),(141,.26),(145,.32)]:
    hit(t,'deep' if v>.35 else 'soft',v)
for t in [11,15,22,38,55,62,72,99,107,113,120,137]:
    hit(t-.04,'timp',.236 if t not in (15,55,113,137) else .4)
for t,value,detune in [(14.31,.092,1.1),(21.15,.057,-3.5),(54.13,.083,-4.1),(71.31,.04,.73),(112.22,.091,-.9),(119.34,.048,2.1),(136.19,.083,-2.)]:hit(t,'swell',value,detune)
for t,value,detune in [(.165,.071,-.8),(21.92,.063,.6),(83.87,.038,-3.1),(136.9,.042,-1.6)]:hit(t,'chimes',value,detune)
for t in (107,109,113,115,117,120,122,124,126):
    for dt,w in [(.74,.126),(1.49,.17)]:hit(t+dt,'soft',w,1.5)
events.sort(key=lambda x:x['on'])
def score_files(events=events,shots=shots,base=Path('audio'),duration=149):
    import mido
    from mido import Message,MetaMessage,MidiFile,MidiTrack
    base.mkdir(exist_ok=True,parents=True)
    (base/'score.json').write_text(json.dumps(events,ensure_ascii=False,indent=1))
    mf=MidiFile(type=1,ticks_per_beat=960);fps=1920
    t=MidiTrack();mf.tracks.append(t)
    t.append(MetaMessage('track_name',name='Wind Over Shangyuan | GPT 6.3 astra'))
    t.append(MetaMessage('set_tempo',tempo=500000))
    t.append(MetaMessage('key_signature',key='D'))
    t.append(MetaMessage('time_signature',numerator=4,denominator=4))
    last=0
    for idx,v in shots.items():
        at=(v['start']-1)*80
        t.append(MetaMessage('marker',text='SHOT %02d'%idx,time=at-last));last=at
    t.append(MetaMessage('end_of_track',time=duration*fps-last))
    for ch,(inst,gm) in enumerate([('piano',0),('harp',46),('flute',73),('strings',48),('cello',42),('horn',60),('glock',9),('pizz',45),('spicc',48),('perc',0)]):
        track=MidiTrack();mf.tracks.append(track);track.name=inst
        track.append(Message('program_change',channel=ch,program=gm,time=0))
        msg=[];ends={}
        for row in reversed(events):
            if row['inst']!=inst:continue
            n=row['pitch'];start=round(row['on']*fps);end=min(duration*fps,round((row['on']+row['len'])*fps),ends.get(n,duration*fps)-1)
            if end<=start:continue
            msg.extend([(start,1,n,round(min(119,18+row['power']*104))),(end,0,n,0)])
            ends[n]=start
        prev=0
        for tick,on,n,vel in sorted(msg):
            track.append(Message('note_on' if on else 'note_off',channel=ch,note=n,velocity=vel,time=tick-prev))
            prev=tick
    mf.save(base/'风从上园来.mid')
if __name__=='__main__':
    score_files()
    from collections import Counter
    print('score events',len(events),Counter(e['inst'] for e in events))
