from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/arange155')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path!='/recover.py':self.send_error(404);return
  b=(R/'recover.py').read_bytes();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path!='/arange155-recovery-result.tar.gz':self.send_error(400);return
  p=R/self.path[1:]
  if p.exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with p.with_suffix('.tmp').open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  p.with_suffix('.tmp').rename(p);self.send_response(200);self.end_headers();self.wfile.write(b'ok');self.wfile.flush()
  with (R/'collection-analysis.log').open('ab') as log:subprocess.Popen(['python3',str(R/'collect.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 def log_message(self,*args):pass
ThreadingHTTPServer(('0.0.0.0',19855),H).serve_forever()
