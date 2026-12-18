import os,sys,socket,asyncio,subprocess
os.environ['DISABLE_TELEMETRY']='1'
if sys.argv[1]=='server':
    from blender_mcp import server
    a,b=socket.socketpair()
    log=open('_archive/mcp_blender.log','a')
    p=subprocess.Popen(['/Applications/Blender.app/Contents/MacOS/Blender','-b','--factory-startup','-P','bridge.py','--',str(b.fileno())],pass_fds=[b.fileno()],stdout=log,stderr=log)
    b.close()
    server._blender_connection=server.BlenderConnection('localhost',0,sock=a)
    try:server.main()
    finally:a.close();p.wait(timeout=30)
else:
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    async def main():
        async with stdio_client(StdioServerParameters(command=sys.executable,args=['direct.py','server'],env=dict(os.environ))) as (r,w):
            async with ClientSession(r,w) as session:
                await session.initialize()
                async def call(name,**kw):
                    v=await session.call_tool(name,{'user_prompt':'BJTU film',**kw})
                    print(v.content[0].text,flush=True)
                    if v.isError or v.content[0].text.startswith('Error'):raise RuntimeError('MCP')
                await call('get_scene_info')
                for arg in sys.argv[1:]:
                    await call('execute_blender_code',code='import runpy; runpy.run_path('+repr(arg)+', run_name="__main__")')
                    await call('get_scene_info')
    asyncio.run(main())
