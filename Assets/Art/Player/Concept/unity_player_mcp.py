import subprocess, json, threading, queue, time, sys

request = json.load(sys.stdin)
if 'code_file' in request:
    with open(request['code_file'], encoding='utf-8-sig') as source:
        request['arguments']['code'] = source.read()
p = subprocess.Popen(['C:/uv-mcp/uvx.exe','--offline','--from','mcpforunityserver==10.3.0','mcp-for-unity','--transport','stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
q = queue.Queue()
def reader():
    for line in p.stdout:
        try: q.put(json.loads(line))
        except ValueError: pass
threading.Thread(target=reader,daemon=True).start()
threading.Thread(target=lambda:[None for _ in p.stderr],daemon=True).start()
def call(i,method,params):
    p.stdin.write(json.dumps({'jsonrpc':'2.0','id':i,'method':method,'params':params})+'\n');p.stdin.flush()
    end=time.time()+80
    while time.time()<end:
        try: result=q.get(timeout=1)
        except queue.Empty: continue
        if result.get('id')==i:return result
    raise TimeoutError(method)
try:
    call(1,'initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'weixin-player-integration','version':'1'}})
    p.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n');p.stdin.flush()
    selected=call(2,'tools/call',{'name':'set_active_instance','arguments':{'instance':'Weixin@6e422031'}})
    print('SELECT',json.dumps(selected.get('result',{}).get('structuredContent',{}),ensure_ascii=False),file=sys.stderr)
    info=call(3,'resources/read',{'uri':'mcpforunity://project/info'})
    payload=json.loads(info['result']['contents'][0]['text'])
    root=payload.get('data',{}).get('projectRoot','').replace('\\','/').lower()
    if not root.endswith('/unityxiangmu/weixin'): raise RuntimeError('Wrong Unity project: '+root)
    print('PROJECT',root,file=sys.stderr)
    result=call(4,'tools/call',{'name':request['name'],'arguments':request['arguments']})
    print(json.dumps(result,ensure_ascii=False))
finally: p.terminate()
