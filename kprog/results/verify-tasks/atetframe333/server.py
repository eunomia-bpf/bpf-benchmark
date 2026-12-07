from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
R = Path('/workspaces/kprog-raw/atetframe333')

class H(BaseHTTPRequestHandler):

    def do_GET(self):
        n = self.path[1:]
        p = Path('/workspaces/repository/kprog/results/verify-tasks/agenerr21/state_log.c') if n == 'state_log.c' else R / n
        if '/' in n or not p.is_file() or (not (n.endswith('-input.tar.gz') or n in ('diagnose.py', 'state_log.c'))):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Length', str(p.stat().st_size))
        self.end_headers()
        with p.open('rb') as f:
            while (b := f.read(1048576)):
                self.wfile.write(b)

    def do_POST(self):
        n = self.path[1:]
        if '/' in n or not n.startswith('atetframe333-') or (not n.endswith('-result.tar.gz')):
            self.send_error(400)
            return
        if (R / n).exists():
            self.send_error(409)
            return
        left = int(self.headers['Content-Length'])
        with (R / (n + '.tmp')).open('wb') as f:
            while left:
                b = self.rfile.read(min(left, 1048576))
                if not b:
                    raise EOFError()
                f.write(b)
                left -= len(b)
        (R / (n + '.tmp')).rename(R / n)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'ok')

    def log_message(self, *a):
        pass
ThreadingHTTPServer(('0.0.0.0', 57333), H).serve_forever()
