from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/aframe112')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:];p=(Path('/workspaces/kprog-raw/aframe110/batch-108.tar.gz') if n=='batch-108.tar.gz' else R/n)
  if '/' in n or not p.is_file() or not (n in ('diagnose.py','state_log.c','batch-108.tar.gz')):self.send_error(404);return
  self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers()
  with p.open('rb') as f:
   while b:=f.read(1048576):self.wfile.write(b)
 def do_POST(self):
  n=self.path[1:]
  if '/' in n or not n.startswith('aframe112-') or not n.endswith('-result.tar.gz'):self.send_error(400);return
  if (R/n).exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with (R/(n+'.tmp')).open('wb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  (R/(n+'.tmp')).rename(R/n);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  with (R/'analysis.log').open('xb') as f: subprocess.Popen(['python3',str(R/'analyze.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',19612),H).serve_forever()
