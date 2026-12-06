from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
R=Path('/workspaces/kprog-raw/atetframe187')
class H(BaseHTTPRequestHandler):
 def do_POST(self):
  if self.path!='/atetframe186-diagnostic-result.tar.gz':self.send_error(400);return
  p=R/self.path[1:]
  if p.exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with p.with_suffix('.partial').open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  p.with_suffix('.partial').rename(p);self.send_response(200);self.end_headers()
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',48601),H).serve_forever()
