from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/arange122')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n=='arange120-001-input.tar.gz':p=Path('/workspaces/kprog-raw/arange120')/n
  elif n in ['diagnose.py','state_log.c']:p=R/n
  else:self.send_error(404);return
  self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers()
  with p.open('rb') as f:
   while b:=f.read(1048576):self.wfile.write(b)
 def do_POST(self):
  n=self.path[1:]
  if n not in ['arange122-metadata.tar.gz','full-state.log.gz']:self.send_error(400);return
  if (R/n).exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with (R/(n+'.partial')).open('wb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  (R/(n+'.partial')).rename(R/n);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  if n=='full-state.log.gz':
   with (R/'analysis.log').open('xb') as log:
    job=subprocess.Popen(['setsid','nohup','python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    (R/'analysis.pid').write_text(str(job.pid)+'\n')
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',19822),H).serve_forever()
