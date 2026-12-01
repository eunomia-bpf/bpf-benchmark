import csv, json, re, sys, glob
from pathlib import Path
R=Path('/workspaces/repository'); CR=R/'corpus/results'
runs={'tetragon':'000003_665543','tracee':'000002_713901','katran':'000004_805924','cilium':'000003_297251','bcc':'000002_938509','otel':'000003_251076'}
stage=R/'vendor/build/native-bpf/arm64/stage'
rows=[]
for r in csv.DictReader(open(R/'kprog/results/arm64-check6-20261201/programs.tsv'),delimiter='\t'):
    g=r['group']
    if not (g.startswith('B generation: clang') or 'too complex' in g or 'no verifier' in g): continue
    run=CR/f"arm64_qemu_corpus_19700101_{runs[r['app']]}"/'details/shim-logs'
    d=run/'kprog-verdicts'/r['evidence_dir']
    meta=d/'metadata.json'
    if (d/'generated/request.native.o').is_file():
        native=d/'generated/request.native.o'; entry=json.loads((d/'generated/artifacts.json').read_text())['symbol']
    else:
        log=next(run.glob('*.post_rejit.log'))
        txt=''
        for l in log.read_text().splitlines():
            if r['evidence_dir'] in l and l.startswith('kprog-verdict'): txt=l;break
        entry=re.search(r'--symbol\\\\?", \\\\?"([A-Za-z0-9_.$]+)',txt.replace('\\u000a','')) if False else re.search(r'--symbol\\", \\"([^\\]+)',txt)
        entry=entry[1]
        # the stage object that holds the entry
        app={'tracee':'tracee/tracee.native.o','otel':'otelcol-ebpf-profiler/otelcol-ebpf-profiler.native.o'}[r['app']]
        native=stage/app
    rows.append((2,r['app'],entry,native,meta,g.split()[0]+'-'+r['evidence_dir']))
open('/var/tmp/kprog-tmp/complex/requests.tsv','w').write(''.join('\t'.join(map(str,x))+'\n' for x in rows))
print(len(rows))
