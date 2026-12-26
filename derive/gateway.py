# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# gateway.py <socket> <log folder>: the container's only way out. Passes model calls to api.anthropic.com and keeps each one.
# The token stays on this side: whatever the container sends as its own is dropped, and the one in $TOKEN_FILE is used.
# That is a file with the token of claude setup-token, or Claude Code's own .credentials.json: only its access token is read, again for every call, because it is renewed.
# Web search and fetch run on Anthropic's servers, so a network block can't stop them: calls that ask for them are refused here.
import gzip,http.client,http.server,itertools,json,os,socketserver,sys,threading,time
HOST='api.anthropic.com'; PATHS={'/v1/messages','/v1/messages/count_tokens'}
KEEP={'content-type','accept','user-agent','x-app'}; KEEP_STARTS=('anthropic-','x-stainless-','x-claude-code-')
FIELDS={'model','messages','system','tools','tool_choice','metadata','max_tokens','thinking','context_management','output_config','stream','temperature','stop_sequences','cache_control','diagnostics','service_tier','speed'}
def once(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs): raise ValueError('a key is there twice')      # another parser could read the other one
    return d
def parse(body): return json.loads(body,object_pairs_hook=once)
def token(text):
    text=text.strip()
    return json.loads(text)['claudeAiOauth']['accessToken'] if text.startswith('{') else text
def headers(sent,token):
    h={k:v for k,v in sent if k.lower() in KEEP or k.lower().startswith(KEEP_STARTS)}
    if token: h['authorization']=f'Bearer {token}'
    return h
def refuse(path,body):
    """why a call isn't allowed, or None"""
    if path.split('?')[0] not in PATHS: return 'path'
    try: q=parse(body)
    except ValueError: return 'not JSON'
    if not isinstance(q,dict): return 'not JSON'
    if q.keys()-FIELDS: return 'field '+min(q.keys()-FIELDS)
    for t in q.get('tools') or []:
        if not isinstance(t,dict) or t.get('type','custom')!='custom': return f'server tool {t["type"] if isinstance(t,dict) else t}'
    todo=[q.get('messages'),q.get('system')]
    while todo:                                  # a picture or document given by link would be fetched by the server
        x=todo.pop()
        if isinstance(x,list): todo+=x
        elif isinstance(x,dict):
            s=x.get('source')
            if isinstance(s,dict) and s.get('type') not in (None,'base64','text','content'): return f'source {s.get("type")}'
            if x.get('type')!='tool_use': todo+=x.values()      # a tool's input is the model's own text
    return None
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def address_string(self): return 'container'
    def log_message(self,*a): pass
    def note(self,**k):
        with LOCK:
            with open(f'{LOG}/calls.jsonl','a') as f: f.write(json.dumps({'time':time.strftime('%FT%TZ',time.gmtime()),**k})+'\n')
    def no(self,why):
        self.note(refused=why,method=self.command,path=self.path); b=json.dumps({'type':'error','error':{'type':'permission_error','message':f'gateway: not allowed: {why}'}}).encode()
        self.send_response(403); self.send_header('content-type','application/json'); self.send_header('content-length',str(len(b))); self.send_header('connection','close'); self.end_headers()
        if self.command!='HEAD': self.wfile.write(b)
        self.close_connection=True
    def do_GET(self): self.no('method')
    do_HEAD=do_PUT=do_DELETE=do_CONNECT=do_OPTIONS=do_PATCH=do_GET
    def do_POST(self):
        if 'content-length' not in self.headers: return self.no('no length')
        body=self.rfile.read(int(self.headers['content-length'])); why=refuse(self.path,body)
        if why: return self.no(why)
        q=parse(body); body=json.dumps(q).encode()         # what was checked is what is sent
        n=next(COUNT); name=f'{LOG}/{n:05}'
        with gzip.open(f'{name}-request.json.gz','wb') as f: f.write(body)          # headers aren't kept: they hold the token
        c=http.client.HTTPSConnection(HOST,timeout=900); c.request('POST',self.path,body,headers(self.headers.items(),token(open(TOKEN_FILE).read()) if TOKEN_FILE else None)); r=c.getresponse()
        self.send_response(r.status)
        for k,v in r.getheaders():
            if k.lower() not in ('connection','transfer-encoding','content-length','set-cookie'): self.send_header(k,v)
        self.send_header('connection','close'); self.end_headers(); self.close_connection=True
        with gzip.open(f'{name}-response.gz','wb') as f:
            while b:=r.read1(65536): f.write(b); self.wfile.write(b); self.wfile.flush()
        c.close(); self.note(call=n,path=self.path,model=q.get('model'),status=r.status)
class Server(socketserver.ThreadingMixIn,socketserver.UnixStreamServer):
    daemon_threads=True
    def get_request(self): s,_=super().get_request(); return s,('container',0)
if __name__=='__main__':
    os.umask(0o077); SOCK,LOG=sys.argv[1:]; os.makedirs(LOG,exist_ok=True); LOCK=threading.Lock()
    COUNT=itertools.count(1+max([int(f[:5]) for f in os.listdir(LOG) if f[:5].isdigit()],default=0))
    TOKEN_FILE=os.environ.get('TOKEN_FILE')
    if os.path.exists(SOCK): os.unlink(SOCK)
    Server(SOCK,H).serve_forever()
