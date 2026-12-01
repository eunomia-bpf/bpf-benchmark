"""Read-only: render the audit tables (markdown) from collect.tsv (collect.py output) and the dashboard runs.tsv (counted/recorded programs)."""
import csv, statistics, collections
APPS=[('otelcol-ebpf-profiler/profiling','OTel'),('bcc/set','BCC'),('cilium/agent','Cilium'),('tetragon/observer','Tetragon'),('tracee/monitor','Tracee'),('katran','Katran')]
RUNS=['5','6','7','8','9','10','11','13','14']
c={}
for r in csv.DictReader(open('collect.tsv'),delimiter='\t'):
    c[(r['run'],r['app'],r['stats'])]=r
progs={}
for r in csv.DictReader(open('/workspaces/.agent-state/kprog-lanes/dashboard/runs.tsv'),delimiter='\t'):
    if r['arch']=='arm64' and r['stats']=='on':
        run=r['batch'][3:]; progs[(run,{'OTel':'otelcol-ebpf-profiler/profiling','BCC':'bcc/set','Cilium':'cilium/agent','Tetragon':'tetragon/observer','Tracee':'tracee/monitor','Katran':'katran'}[r['app']])]=(r['ebpf_programs'],r['native_programs'])
def tbl(title,cell):
    print('\n'+title+'\n'); print('| App | '+' | '.join('run '+n for n in RUNS)+' |'); print('|---|'+'---|'*len(RUNS))
    for a,nm in APPS: print('| '+nm+' | '+' | '.join(cell(n,a) for n in RUNS)+' |')
def pc(n,a):
    r=c.get((n,a,'on'))
    if not r: return '-'
    if r['status']!='ok': return 'error, eBPF %s ns, no native'%r['ebpf_ns'] if r['ebpf_ns'] else 'error'
    return '%s (%s / %s)'%(r['per_call'],r['ebpf_ns'],r['native_ns'])
tbl('Per call, stats on: ratio eBPF ns / native ns (eBPF ns / native ns)',pc)
tbl('Counted programs / recorded programs, stats on: eBPF arm vs native arm',lambda n,a:('%s vs %s'%progs[(n,a)]) if (n,a) in progs else '-')
def thr(st):
    def f(n,a):
        r=c.get((n,a,st))
        if not r: return '-'
        if r['status']!='ok': return 'error'
        return '%s (%s)'%(r['thr_median'],r['thr_samples'])
    return f
tbl('Throughput native/eBPF, stats off: median (three samples)',thr('off'))
tbl('Throughput native/eBPF, stats on: median (three samples)',thr('on'))
print('\nSpread across runs (runs with a per-call number; run 13 included where it has one)\n')
print('| App | per-call n | mean | sd | min | max | thr-off n | mean | sd | min | max |'); print('|---|---|---|---|---|---|---|---|---|---|---|')
for a,nm in APPS:
    p=[float(c[(n,a,'on')]['per_call']) for n in RUNS if (n,a,'on') in c and c[(n,a,'on')]['per_call'] not in ('','nan')]
    t=[float(c[(n,a,'off')]['thr_median']) for n in RUNS if (n,a,'off') in c and c[(n,a,'off')]['thr_median']]
    f=lambda v:'%d | %.3f | %.3f | %.3f | %.3f'%(len(v),statistics.mean(v),statistics.stdev(v),min(v),max(v))
    print('| %s | %s | %s |'%(nm,f(p),f(t)))

print('\nDeepSeek paused (runs 5-8) vs serving (runs 9-11): mean eBPF ns, native ns, ratio per app\n')
print('| App | paused: eBPF / native / ratio | serving: eBPF / native / ratio |'); print('|---|---|---|')
for a,nm in APPS:
    out=[]
    for grp in (['5','6','7','8'],['9','10','11']):
        v=[(float(c[(n,a,'on')]['ebpf_ns']),float(c[(n,a,'on')]['native_ns'])) for n in grp if (n,a,'on') in c and c[(n,a,'on')]['native_ns'] not in ('','nan')]
        e=statistics.mean(x[0] for x in v); m=statistics.mean(x[1] for x in v)
        out.append('%.1f / %.1f / %.3f (n=%d)'%(e,m,e/m,len(v)))
    print('| %s | %s |'%(nm,' | '.join(out)))
