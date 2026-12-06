from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
R=Path('/workspaces/kprog-raw/aframe212')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n not in ('diagnose.py','state_log.c'): self.send_error(404); return
  p=R/n; self.send_response(200); self.send_header('Content-Length',str(p.stat().st_size)); self.end_headers(); self.wfile.write(p.read_bytes())
 def do_POST(self):
  if self.path != '/aframe212-diagnostic-result.tar.gz': self.send_error(404); return
  p=R/self.path[1:]
  if p.exists(): self.send_error(409); return
  left=int(self.headers['Content-Length'])
  with Path(str(p)+'.tmp').open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b: raise EOFError()
    f.write(b);left-=len(b)
  Path(str(p)+'.tmp').rename(p);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
 def log_message(self,*args): pass
ThreadingHTTPServer(('0.0.0.0',20212),H).serve_forever()
