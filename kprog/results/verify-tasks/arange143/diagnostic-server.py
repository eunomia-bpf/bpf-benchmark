from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import threading,subprocess
R=Path('/workspaces/kprog-raw/arange143')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:]
  if n not in ('diagnose.py','state_log.c'):self.send_error(404);return
  b=(R/n).read_bytes();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path!='/arange143-diagnostic-result.tar.gz':self.send_error(400);return
  p=R/'arange143-diagnostic-result.tar.gz'
  if p.exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with p.open('xb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  with (R/'analysis.log').open('xb') as f:subprocess.Popen(['setsid','nohup','python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  threading.Thread(target=self.server.shutdown).start()
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',19843),H).serve_forever()
