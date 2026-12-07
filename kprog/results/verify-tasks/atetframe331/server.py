from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/atetframe331')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n not in ('diagnose.py','state_log.c'): self.send_error(404);return
  p=R/n;self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers();self.wfile.write(p.read_bytes())
 def do_POST(self):
  if self.path!='/atetframe331-diagnostic-result.tar.gz': self.send_error(400);return
  p=R/self.path[1:]
  if p.exists(): self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with p.with_suffix('.tmp').open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  p.with_suffix('.tmp').rename(p);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  with (R/'analysis.log').open('ab') as log:
   child=subprocess.Popen(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  (R/'analysis.pid').write_text(str(child.pid))
 def log_message(self,*args):pass
ThreadingHTTPServer(('0.0.0.0',55741),H).serve_forever()
