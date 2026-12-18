"""Private socket pair for Blender MCP in Blender background mode. No listening port."""
import os,sys,socket,json,contextlib,io,traceback,bpy
sys.path.insert(0,os.getcwd())
sock=socket.socket(fileno=int(sys.argv[-1]))
env={'bpy':bpy,'__name__':'__main__'}
while True:
    raw=sock.recv(65536)
    if not raw:break
    try:
        cmd=json.loads(raw);k=cmd['type'];s=bpy.context.scene;out={}
        if k=='get_scene_info':out=dict(name=s.name,objects=len(s.objects),engine=s.render.engine,version=bpy.app.version_string)
        elif k=='execute_code':
            with contextlib.redirect_stdout(io.StringIO()) as log:
                exec(cmd['params']['code'],env)
            out=dict(result=log.getvalue()[-2000:])
        elif k.endswith('_status'):out={'enabled':False}
        else:raise ValueError(k)
        reply={'status':'success','result':out}
    except Exception:reply={'status':'error','message':traceback.format_exc()}
    sock.sendall(json.dumps(reply).encode())
