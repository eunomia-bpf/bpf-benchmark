from pathlib import Path
import json,subprocess,sys,datetime
R=Path('/workspaces/kprog-raw/aframe190');D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe190');D.mkdir(parents=True,exist_ok=True)
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe190')
source=(R/'source-commit.txt').read_text().strip()
rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
x=next(iter(rec.values()),{});status=x.get('status','generation-running');accepted=int(status=='accepted' and (R/'landed.txt').exists())
finished=(R/'pipeline.done').exists();removed=(R/'worktree-removed.txt').exists()
nextstep=('Use the recorded instruction evidence for the next compiler-correctness task; retain this B and its verdict without another load.' if finished else 'Read /workspaces/kprog-raw/aframe190/pipeline.log, pipeline.done or pipeline-error.txt, generate.rc, records.json, jobs.json and results/. The detached pipeline compares B with bsame, claims only a new B, packages its one stock-checker load in a 16 GiB Spark guest, collects and indexes the verdict, lands on named gain and otherwise saves/drops the candidate, then commits the completed receipt. Resume only the unfinished step if interrupted; never re-claim or reload an existing reserved or retained B.')
blocker=(R/'pipeline-error.txt').read_text()[-1800:] if (R/'pipeline-error.txt').exists() else ('No operational blocker.' if finished else 'Generation or the already dispatched first load is running.')
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
text=f'''Counted arm64 copy coordinate lowering

Production candidate {source} moves invariant-coordinate byte copying before the existing proved-interval per-operation loop. This follows kprog/docs/design.md's faithful ISA interpreter sentence. P0x381c/P0x3828 imply w13 in 1..4095 and the P0x3840 subtraction gives 0..4094. The copied bytes, both native exits, native flags and full live x25 value are retained. No application source, kernel, checker, loader, timing or paper change.

The emitted P0x3844-P0x3860 replacement passed 57330 differential cases using the existing copy helper and generated exit writeback. Bounds cover every integer 0..4094, both coordinate paths, first/middle/last zero, a zero beyond the count, read-fault outcomes, full-length nonzero copy, complete destination bytes including sentinels, counter and next register, flags, x25 preservation and incoming x17/w18 on zero count. Tests use a deterministic numeric-iterator model and byte-read fault fixture. They establish byte/exit contracts, rather than a complete model of every address tag.

Tracee post-HZ4h1r accepted 0/1 -> {accepted}/1. Current state: {status}. Full-application counts remain with the coordinator census. Prior B at aa16b20cc8 stays refused at B22095 after 16777217 processed instructions. New B generation and verification-tool source: {source}. Comparison: {x.get('comparison','pending')}. Load mode: {x.get('mode','pending')}. New log: {x.get('log','pending')}. Landing: {(R/'landed.txt').read_text().strip() if (R/'landed.txt').exists() else 'not landed'}. Worktree removed: {removed}.

Exact next step: {nextstep}
Blockers: {blocker}
Background process records: {json.dumps(pids,sort_keys=True)}. Expected generation output is gen/*/gen.json; expected returned load is aframe190-000-result.tar.gz, extracted to results/aframe190-000/. Generation and the one guest load normally finish within 15 minutes of startup; the pipeline stops its polling after 20 minutes and records unfinished paths. Spark worker PID is in spark-relay/res/aframe190-1.out and /home/yunwei37/kprog-verify/aframe190/worker.pid. Snapshot UTC {datetime.datetime.now(datetime.timezone.utc).isoformat()}.
'''
(D/'README.md').write_text(text)
summary=f'''aframe190: production candidate {source} — Resolve invariant copy coordinates before native counted iteration.
Counts: Tracee post-HZ4h1r accepted 0/1 -> {accepted}/1; current state {status}; full-application counts remain with the census.
Focused proof: 57330 emitted-lowering byte/exit/flag/register cases passed, bounds 0..4094; full live x25 retained.
Generation/verification source {source}. Comparison {x.get('comparison','pending')}. Load mode {x.get('mode','pending')}.
Landing {(R/'landed.txt').read_text().strip() if (R/'landed.txt').exists() else 'not landed'}; worktree removed {removed}.
Exact next step: {nextstep}
Blockers: {blocker}
Background PIDs {json.dumps(pids,sort_keys=True)}. Expected output /workspaces/kprog-raw/aframe190/gen/*/gen.json and results/aframe190-000/; expected completion within 15 minutes of startup, pipeline polling limit 20 minutes.
'''
for p in [D/'result.md',R/'result.md',C/'result.md']:p.write_text(summary)
(D/'counts.tsv').write_text(f'application\tbefore_accepted\tafter_accepted\ttotal\ntracee\t0\t{accepted}\t1\n')
for n in ['source-commit.txt','verify-commit.txt','requests.tsv','generate.sh','generate.log','generate.rc','check.py','check.log','harness.c','compile-check.log','matched.json','lowering.c.txt','stage.py','load.py','server.py','pipeline.py','report.py','pipeline.log','pipeline.done','pipeline-error.txt','records.json','jobs.json','landed.txt','worktree-removal.log']:
 if (R/n).is_file():(D/n).write_bytes((R/n).read_bytes())
for p in (R/'results').glob('*/*'):
 if p.is_file():q=D/'loads'/p.parent.name/p.name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
if '--commit' in sys.argv:
 msg=R/'receipt-message.txt';msg.write_text('Record native counted-copy lowering and per-program verification state\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.rglob('*')) if p.is_file()]
 args=['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe190',str(msg),*paths]
 p=subprocess.run(args,cwd='/workspaces/repository',stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'receipt-commit.log').write_text(p.stdout+p.stderr);p.check_returncode()
 h=subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository').decode().strip();(R/'receipt-commit.txt').write_text(h+'\n')
 with (C/'result.md').open('a') as f:f.write('Receipt commit: '+h+' — Record native counted-copy lowering and per-program verification state.\n')
print('receipt state',status,'accepted',accepted,'finished',finished)
