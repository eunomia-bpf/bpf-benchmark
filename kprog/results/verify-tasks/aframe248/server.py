from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe246/diagnostic-aframe248')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n not in ('diagnose.py','state_log.c'):self.send_error(404);return
  p=R/n;self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers();self.wfile.write(p.read_bytes())
 def do_POST(self):
  if self.path!='/aframe248-diagnostic-result.tar.gz':self.send_error(400);return
  p=R/'aframe248-diagnostic-result.tar.gz'
  if p.exists():self.send_error(409);return
  left=int(self.headers['Content-Length']);tmp=p.with_suffix('.upload')
  with tmp.open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise IOError('short upload')
    f.write(b);left-=len(b)
  tmp.replace(p);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
ThreadingHTTPServer(('0.0.0.0',20248),H).serve_forever()
