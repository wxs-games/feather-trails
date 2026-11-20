import json, subprocess, threading, queue, time, sys, os

p = subprocess.Popen(['C:/uv-mcp/uvx.exe', '--offline', '--from', 'mcpforunityserver==10.3.0', 'mcp-for-unity', '--transport', 'stdio', '--default-instance', '6401'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
messages = queue.Queue()
def reader():
    for line in p.stdout:
        try: messages.put(json.loads(line))
        except ValueError: pass
threading.Thread(target=reader, daemon=True).start()
threading.Thread(target=lambda: [None for line in p.stderr], daemon=True).start()
def call(identifier, method, params):
    p.stdin.write(json.dumps(dict(jsonrpc='2.0', id=identifier, method=method, params=params)) + '\n'); p.stdin.flush()
    deadline = time.time() + 180
    while time.time() < deadline:
        try: response = messages.get(timeout=1)
        except queue.Empty: continue
        if response.get('id') == identifier: return response
    raise TimeoutError(method)
try:
    call(1, 'initialize', dict(protocolVersion='2024-11-05', capabilities={}, clientInfo=dict(name='codex-art', version='1.0')))
    p.stdin.write(json.dumps(dict(jsonrpc='2.0', method='notifications/initialized')) + '\n'); p.stdin.flush()
    if sys.argv[1] == 'python':
        code = 'CONCEPT_OUTPUT_DIR = ' + repr(os.path.dirname(os.path.abspath(sys.argv[2]))) + '\n' + open(sys.argv[2], encoding='utf-8-sig').read()
        arguments = dict(action='run_python', code=code, timeout_seconds=120)
    else: arguments = dict(action=sys.argv[1])
    tool = 'blender_bridge'
    if sys.argv[1] == 'console':
        tool = 'read_console'; arguments = dict(action='get', types=['error'], count=10, format='json')
    print(json.dumps(call(2, 'tools/call', dict(name=tool, arguments=arguments)), ensure_ascii=False))
finally:
    p.terminate()
