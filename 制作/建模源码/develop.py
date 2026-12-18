"""Finite, restartable feature-film render queue. Run from the project root via launch.py.
The list of stage assignments is read again at roll boundaries. Each roll is immutable once started.
"""
import subprocess,sys,time,fcntl,json,os,datetime,shutil
from pathlib import Path
from edit import takes as shots
root=Path(__file__).resolve().parent;os.chdir(root);arc=root/'_archive'
def log(*a):print(datetime.datetime.now().isoformat(timespec='seconds'),*a,flush=True)
def exists(f):
    p=root/'renders'/f'{f:04}.png'
    if not p.is_file() or p.stat().st_size<65536:return False
    with p.open('rb') as fp:
        fp.seek(24)
        if fp.read(2)!=b'\x10\2':return False
        fp.seek(-8,2);return fp.read()==b'IEND\xaeB\x60\x82'
def complete(k):
    d=shots[k];return all(exists(f) for f in range(d['start'],d['end']+1))
def workload():
    events=json.loads((root/'schedule.json').read_text())
    hold=(arc/'avenue_unit/wardrobe_in_progress').exists()
    return [(f,b) for f,ids in events for b in ids if not (hold and b==41) and not complete(b)]
def queue():
    lock=open(arc/'camera.lock','a')
    fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
    if (arc/'frames/3576.png').exists():raise ValueError('archived already')
    failures={}
    while True:
        missing=[i for i in shots if not complete(i)]
        if not missing:log('ALL 3480 CAPTURED');return
        pending=workload()
        if not pending:log('REMAINING STAGES',missing);return
        first=pending[0][0]
        assert (arc/(first+'.blend')).is_file(),first
        if shutil.disk_usage(root).free<30e9:raise OSError('less than 30 GB free')
        batch=[]
        for stage,k in pending:
            if stage!=first or len(batch)>=3:break
            batch.append(k)
        job=['./work.sh','_archive/'+first+'.blend','--python-exit-code','2','-P','capture.py','--',*map(str,batch)]
        log('EXPOSE',len(missing),job)
        with open(arc/'capture.log','ab',buffering=0) as out:
            proc=subprocess.run(job,stdout=out,stderr=subprocess.STDOUT)
        todo=[i for i in batch if not complete(i)]
        log('CLOSED',first,batch,proc.returncode,todo)
        if todo:
            failures[todo[0]]=failures.get(todo[0],0)+1
            if failures[todo[0]]>3:raise RuntimeError('capture error '+str(todo[0]))
            time.sleep(8)
if __name__=='__main__':queue()
