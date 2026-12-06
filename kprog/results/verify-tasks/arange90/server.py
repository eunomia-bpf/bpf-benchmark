from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/arange90')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n not in ('diagnose.py','state_log.c','input.tar.gz'):self.send_error(404);return
  p=R/n;self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers()
  with p.open('rb') as f:
   while b:=f.read(1048576):self.wfile.write(b)
 def do_POST(self):
  if self.path!='/arange90-diagnostic-result.tar.gz':self.send_error(400);return
  p=R/'arange90-diagnostic-result.tar.gz'
  if p.exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with (R/'upload.tmp').open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  (R/'upload.tmp').rename(p);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  with (R/'analysis.log').open('xb') as f:
   subprocess.Popen(['setsid','nohup','python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',19590),H).serve_forever()
