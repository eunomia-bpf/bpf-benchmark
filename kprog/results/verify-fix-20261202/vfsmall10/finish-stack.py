from pathlib import Path
import csv,json,shutil,subprocess,hashlib
p=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10/ordinary-stack')
out=Path('kprog/results/verify-fix-20261202/vfsmall10-stack');out.mkdir(parents=True,exist_ok=True)
before=json.loads((p/'before.json').read_text())
after={r['run']+'-'+r['post']:r for r in csv.DictReader((p/'summary/verdicts.tsv').open(),delimiter='\t') if r['entry']}
counts=['app\tbefore_accepted\tafter_accepted\tprograms']
for app in dict.fromkeys(r['app'] for r in before.values()):
 keys=[k for k,r in before.items() if r['app']==app]
 counts.append('\t'.join(map(str,[app,sum(before[k]['status']=='accepted' for k in keys),sum(after[k]['status']=='accepted' for k in keys),len(keys)])))
(out/'counts.tsv').write_text('\n'.join(counts)+'\n')
for f in (p/'summary').iterdir():shutil.copyfile(f,out/f.name)
for name in ['applied.patch','source.txt','frame.json','all-lost.json']:shutil.copyfile(p/name,out/name)
objects=['key\tsource_parent\tpacket_bounds_sha256\tB_sha256']
for d in sorted((p/'gen').iterdir()):
 j=json.loads((d/'provenance.json').read_text())
 objects.append('\t'.join([d.name,j['source_parent'],j['packet_bounds_sha256'],hashlib.sha256((d/'trusted_x86.bpf.o').read_bytes()).hexdigest()]))
(out/'objects.tsv').write_text('\n'.join(objects)+'\n')
subprocess.run(['tar','-cf',str(out/'verifier-logs.tar'),'-C',str(p/'verdicts'),'.'],check=True,stdin=subprocess.DEVNULL)
(out/'README.md').write_text('''# Stack tag word representation, 2026-12-02

The named stack pointer representatives and tag words use ordinary local
values through matching instruction bindings. This changes the representation of metadata without
changing architectural bytes, pointer tags, native P, or the stock checker.
The affected kernel_write_magic_return program, its application, and all recorded programs
were checked in that order on newly generated B. counts.tsv records the retained
before and after counts. The full checker logs are in verifier-logs.tar.
source.txt and objects.tsv identify the source parent and generation binary.
The complete raw records and scripts are under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10/.
''')
message=p/'message.txt'
message.write_text('x86 B: scalarize auxiliary stack representatives and tags\n\nDesign: compilation pipeline step 2 in kprog/docs/design.md specializes the faithful interpreter to P and compiles B for the stock verifier. Pointer cells and tag words retain their values through ordinary local storage and matching instruction bindings. Per-program checks cover kernel_write_magic_return, its complete application, and all 388 recorded programs.\n')
subprocess.run(['git','status','--short','--branch','-uno'],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
files=['kprog/x86/x86_sim_local_bpf.h','kprog/x86/x86_sim_inline.h']+[str(f) for f in sorted(out.iterdir()) if f.is_file()]
subprocess.run(['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','vfsmall10-stack',str(message),*files],check=True,stdin=subprocess.DEVNULL)
print('\n'.join(counts),flush=True)
