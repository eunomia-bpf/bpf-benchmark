from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/agenerr170')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n not in ['diagnose.py','state_log.c']:self.send_error(404);return
  b=(R/n).read_bytes();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  n=self.path[1:]
  if n!='agenerr170-diagnostic-result.tar.gz' or (R/n).exists():self.send_error(400);return
  left=int(self.headers['Content-Length'])
  with (R/(n+'.tmp')).open('wb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  (R/(n+'.tmp')).rename(R/n);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('0.0.0.0',0),H)
base='http://'+subprocess.check_output(['hostname','-I'],stdin=subprocess.DEVNULL).decode().split()[0]+':'+str(s.server_port)+'/'
p=R/'diagnose.py';p.write_text(p.read_text().replace('BASE_URL',base));(R/'base.txt').write_text(base)
s.serve_forever()
