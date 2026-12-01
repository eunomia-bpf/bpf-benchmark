"""usage: tm.py LOG cmd... ; runs cmd, samples the summed RSS of its process tree every 0.5 s, prints wall, peak tree RSS, peak single-process RSS (RUSAGE_CHILDREN)"""
import os, resource, subprocess, sys, time
def tree(pid):
    kids={}
    for p in os.listdir('/proc'):
        if p.isdigit():
            try:
                st=open(f'/proc/{p}/stat').read().rsplit(')',1)[1].split()
                kids.setdefault(int(st[1]),[]).append(int(p))
            except Exception: pass
    out=[pid]; i=0
    while i<len(out): out+=kids.get(out[i],[]); i+=1
    return out
def rss(pids):
    t=0
    for p in pids:
        try: t+=int(open(f'/proc/{p}/statm').read().split()[1])*4096
        except Exception: pass
    return t
t0=time.time(); p=subprocess.Popen(sys.argv[2:]); peak=0
while p.poll() is None:
    peak=max(peak,rss(tree(p.pid))); time.sleep(0.3)
ru=resource.getrusage(resource.RUSAGE_CHILDREN)
open(sys.argv[1],'w').write(f'rc {p.returncode} wall_s {time.time()-t0:.1f} peak_tree_rss_MB {peak/2**20:.0f} peak_single_proc_rss_MB {ru.ru_maxrss/1024:.0f}\n')
