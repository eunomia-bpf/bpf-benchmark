exec(open('/workspaces/kprog-raw/arange166/probe.py').read().split('row=')[0])
fr.compile_partitioned=__import__('importlib').reload(fr).compile_partitioned
fr.measured=stop
source=Path('/var/tmp/kprog-tmp/arange166/source/post-fSeJSO/trusted_arm64.bpf.c')
def run(cmd):
 subprocess=__import__('subprocess');subprocess.run([str(x) for x in cmd],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
try:fr.compile_partitioned(source,[str(W/'kprog/stock-path/bin/clang'),*s.b_flags()],run)
except Stop:print('regional sources emitted')
