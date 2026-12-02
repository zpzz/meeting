import json
import queue
import shutil
import subprocess
import threading
from pathlib import Path

OUT=Path(__file__).resolve().parent
connection='cea5fbff-8591-45b5-83d8-c5b85042094b'
queries={
 'views': "SELECT TABLE_NAME,VIEW_DEFINITION,IS_UPDATABLE,SECURITY_TYPE FROM information_schema.VIEWS WHERE TABLE_SCHEMA='auction' ORDER BY TABLE_NAME",
 'rules': "SELECT TABLE_NAME,CONSTRAINT_NAME,REFERENCED_TABLE_NAME,UPDATE_RULE,DELETE_RULE FROM information_schema.REFERENTIAL_CONSTRAINTS WHERE CONSTRAINT_SCHEMA='auction' ORDER BY TABLE_NAME,CONSTRAINT_NAME",
 'generated': "SELECT TABLE_NAME,COLUMN_NAME,GENERATION_EXPRESSION FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='auction' AND EXTRA LIKE '%GENERATED%' AND GENERATION_EXPRESSION <> '' ORDER BY TABLE_NAME,COLUMN_NAME",
 'triggers': "SELECT TRIGGER_NAME,EVENT_OBJECT_TABLE,EVENT_MANIPULATION,ACTION_TIMING,ACTION_STATEMENT FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA='auction' ORDER BY EVENT_OBJECT_TABLE,TRIGGER_NAME"
}
p=subprocess.Popen([shutil.which('npx.cmd'),'-y','@dbx-app/mcp-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace')
events=queue.Queue()
def read():
    for line in p.stdout:
        try:events.put(json.loads(line))
        except ValueError:pass
threading.Thread(target=read,daemon=True).start()
threading.Thread(target=lambda:[None for _ in p.stderr],daemon=True).start()
def send(message):
    p.stdin.write(json.dumps(message)+'\n')
    p.stdin.flush()
try:
    send({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'codex-auction-schema','version':'1'}}})
    while events.get(timeout=40).get('id')!=1:pass
    send({'jsonrpc':'2.0','method':'notifications/initialized'})
    pending={}
    for identifier,(name,sql) in enumerate(queries.items(),10):
        pending[identifier]=name
        send({'jsonrpc':'2.0','id':identifier,'method':'tools/call','params':{'name':'dbx_execute_query','arguments':{'connection_id':connection,'database':'auction','sql':sql,'max_rows':1000,'cell_char_limit':4000}}})
    while pending:
        message=events.get(timeout=60)
        if message.get('id') not in pending:continue
        name=pending.pop(message['id'])
        result=message.get('result',message)
        (OUT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(name,'error',result.get('isError',False),'structured keys',list((result.get('structuredContent') or {}).keys()))
        if name in ('generated','triggers','rules','views'):
            for block in result.get('content',[]):
                if block.get('type')=='text':print(block['text'][:14000])
finally:
    p.stdin.close()
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.terminate()
