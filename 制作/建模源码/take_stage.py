"""Publish an approved stage and roll this project's active Cycles worker at a cut.
Original renders and the location .blend are retained. Never operates on the interactive app.
"""
import os,sys,signal,datetime,time,subprocess,shutil,fcntl
from pathlib import Path
from edit import shots
root=Path(__file__).resolve().parent
os.chdir(root)
path=root/'_archive';base=path/'hero.blend'
def note(*a):print(datetime.datetime.now().isoformat(timespec='seconds'),*a,flush=True)
def cmd(what,key='command'):
    return subprocess.check_output(['ps','-p',str(what),'-o',key+'='],text=True).strip()
def active():
    ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True).splitlines()[1:]
    targets=[]
    for row in ps:
        p,r,c=row.strip().split(None,2)
        if c!='/Applications/Blender.app/Contents/MacOS/Blender -b _archive/hero.blend --python-exit-code 2 -P production.py':continue
        if cmd(r)!='.venv/bin/python pipeline.py':continue
        bl=subprocess.check_output(['/usr/sbin/lsof','-Fn','-a','-p',str(p),'-d','cwd'],text=True).splitlines()
        if 'n'+str(root) in bl:targets.append((int(r),int(p)))
    if len(targets)!=1:raise RuntimeError('Expected one owned location worker, found '+str(targets))
    return targets[0]
def complete(p):
    if not p.exists() or p.stat().st_size<100000:return False
    with p.open('rb') as f:
        f.seek(-12,2);return f.read()==b'\0\0\0\0IEND\xaeB\x60\x82'
def frame(f):return root/'renders'/f'{f:04}.png'
def transfer(stem,retakes):
    lock=open(path/'roll.lock','a')
    fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
    new=path/(stem+'.blend')
    old=path/('previous_'+stem+'.blend')
    before=path/('previous_'+stem)
    assert not old.exists() and not before.exists()
    assert all(x.exists() and x.stat().st_size>100000000 for x in (base,new))
    assert all(complete(frame(f)) for k in retakes for f in range(shots[k]['start'],shots[k]['end']+1))
    parent,pid=active()
    last=int((path/'times.tsv').read_text().splitlines()[-1].split()[0])
    boundary=shots[last]['end']
    assert not shots[last]['indoor'] and last not in retakes
    note('WAIT CUT',last,boundary,parent,pid)
    until=time.monotonic()+3600
    while not complete(frame(boundary)):
        if time.monotonic()>until:raise TimeoutError('cut')
        os.kill(pid,0);time.sleep(.34)
    assert active()==(parent,pid)
    nextf=next(j['start'] for i,j in shots.items() if i>last and not j['indoor'])
    assert not complete(frame(nextf))
    os.link(base,old)
    os.replace(new,base)
    before.mkdir()
    for k in retakes:
        out=before/f'{k:02}';out.mkdir()
        for i in range(shots[k]['start'],shots[k]['end']+1):
            p=frame(i);p.rename(out/p.name)
        mov=root/'post/picture'/f'{k:02}.mov'
        if mov.exists():os.link(mov,out/mov.name)
    note('STAGE READY',base.stat().st_size,'first take preserved',retakes)
    assert active()==(parent,pid) and not complete(frame(nextf))
    os.kill(pid,signal.SIGTERM)
    note('WORKER HANDOFF',parent,pid)
    for k in retakes:
        deadline=time.monotonic()+2400
        while not complete(frame(shots[k]['end'])):
            if time.monotonic()>deadline:raise TimeoutError('take')
            os.kill(parent,0);time.sleep(5)
        subprocess.run(['/usr/bin/nice','-n','15','.venv/bin/python','-c',f'import picture;picture.render({k},override=True)'],check=True)
        note('CUT REGRADED',k)
    note('DONE',stem)
if __name__=='__main__':transfer(sys.argv[1],list(map(int,sys.argv[2:])))
