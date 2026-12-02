import json,glob,gzip,re,sys,collections
R='/workspaces/kprog-raw/verify-fix-20261202-otel'  # raw dirs: gen-*/ (B objects), verd-*/ (verdicts), inner/
variants=[('pre-0364: packet-bounds of c4c0275fa3 (difference pass + jiffies pass), header/generator of the time','verd-c4n'),
 ('pre-0364: packet-bounds of b74cb46908 (difference pass removed)','verd-b74n'),
 ('HEAD 13fc4267d6 working tree','verd-H14'),
 ('HEAD 13fc4267d6 committed sources only','verd-C'),
 ('diagnostic, not committed: HEAD sources + scalar-tag kernel loads through bpf_probe_read_kernel','verd-D2')]
req={}
for l in open(R+'/req-otel.tsv'):
    f=l.rstrip('\n').split('\t'); req[f[2]]=f[3]
out=open(sys.argv[1],'w'); out.write('variant\tpost\tentry\tstatus\terror\n')
tally=collections.OrderedDict()
for name,d in variants:
    acc=0
    for post,entry in sorted(req.items(), key=lambda x:x[1]):
        fs=glob.glob(f'{R}/{d}/*-{post}.json')
        if not fs: out.write(f'{name}\t{post}\t{entry}\tnot generated\t\n'); continue
        j=json.load(open(fs[0])); log=gzip.open(fs[0][:-5]+'.log.gz','rt').read()
        lines=[l for l in log.split('--- stderr\n')[-1].splitlines() if l.strip()]
        err=[l for l in lines if not re.match(r'^(\d+: |verification time|stack depth|processed|Looks|cur state|old state|libbpf|from )',l)]
        ok=j.get('rc')==0; acc+=ok
        out.write(f'{name}\t{post}\t{entry}\t{"accepted" if ok else "refused"}\t{"" if ok else (err[-1] if err else "")}\n')
    tally[name]=acc
for k,v in tally.items(): print(v,'/14',k)
