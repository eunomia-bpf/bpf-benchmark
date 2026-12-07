from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr136')
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  n=self.path[1:];p=R/n
  if '/' in n or not p.is_file() or not (n.endswith('-input.tar.gz') or n in ('jobs.json','load.py','schedule.done','count_trace.c','count_load.c')):self.send_error(404);return
  self.send_response(200);self.send_header('Content-Length',str(p.stat().st_size));self.end_headers()
  with p.open('rb') as f:
   while b:=f.read(1048576):self.wfile.write(b)
 def do_POST(self):
  n=self.path[1:]
  if '/' in n or not n.startswith('agenerr136-') or not n.endswith('-result.tar.gz'):self.send_error(400);return
  if (R/n).exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with (R/(n+'.tmp')).open('wb') as f:
   while left:
    b=self.rfile.read(min(left,1048576))
    if not b:raise EOFError()
    f.write(b);left-=len(b)
  (R/(n+'.tmp')).rename(R/n);self.send_response(200);self.end_headers();self.wfile.write(b'ok')
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('0.0.0.0',0),H)
port=server.server_port
p=R/'load.py';p.write_text(__import__('re').sub(r'http://10\.42\.1\.[0-9]+:[0-9]+/', 'http://'+__import__('subprocess').check_output(['hostname','-I'],stdin=__import__('subprocess').DEVNULL).decode().split()[0]+':'+str(port)+'/', p.read_text()))
(R/'port.txt').write_text(str(port)+chr(10))
server.serve_forever()
