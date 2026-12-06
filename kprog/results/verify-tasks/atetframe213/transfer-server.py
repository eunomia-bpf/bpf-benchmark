from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import os
R=Path('/workspaces/kprog-raw/atetframe213')
os.chdir(R)
class Handler(SimpleHTTPRequestHandler):
 def do_POST(self):
  if self.path!='/atetframe213-diagnostic-result.tar.gz':self.send_error(400);return
  p=R/self.path[1:]
  if p.exists():self.send_error(409);return
  left=int(self.headers['Content-Length'])
  with p.with_suffix('.partial').open('wb') as f:
   while left:
    block=self.rfile.read(min(left,1048576))
    if not block:raise EOFError()
    f.write(block);left-=len(block)
  p.with_suffix('.partial').rename(p);self.send_response(200);self.end_headers()
ThreadingHTTPServer(('0.0.0.0',47213),Handler).serve_forever()
