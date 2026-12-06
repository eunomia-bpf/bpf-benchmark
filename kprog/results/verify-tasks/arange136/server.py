from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/arange136')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:];p=R/n
  if '/' in n or not p.is_file() or not (n.endswith('-input.tar.gz') or n in ('diagnose-1.py','diagnose-2.py','state_log.c','context-1.json','context-2.json')):self.send_error(404);return
  self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers()
  with p.open('rb') as f:
   while b:=f.read(1048576):self.wfile.write(b)
 def do_POST(self):
  n=self.path[1:]
  if '/' in n or not n.startswith('arange136-') or not n.endswith('-result.tar.gz'):self.send_error(400);return
  if (R/n).exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with (R/(n+'.tmp')).open('wb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  (R/(n+'.tmp')).rename(R/n);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  n_id=n.split('-')[1]
  with (R/('analyze-'+n_id+'.log')).open('xb') as log:
   subprocess.Popen(['setsid','nohup','python3',str(R/'analyze.py'),n_id],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',19837),H).serve_forever()
