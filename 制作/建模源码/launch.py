"""Noninteractive, finite job. Allow the render to finish across terminal disconnects."""
import subprocess,sys,os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
name=sys.argv[1]
with open(root/'_archive'/(name+'.log'),'ab',buffering=0) as out:
 p=subprocess.Popen(['/usr/bin/caffeinate','-i']+sys.argv[2:],cwd=root,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
print(name,p.pid)
