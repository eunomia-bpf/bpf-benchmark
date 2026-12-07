from pathlib import Path
import json, gzip, shutil, subprocess, sys
R=Path('/workspaces/kprog-raw/atetframe256')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe256')
terminal=len(sys.argv)>1 and sys.argv[1]=='terminal'
e=json.loads((R/'instruction-evidence.json').read_text()) if terminal else None
server=(R/'server.pid').read_text().strip()
collector=(R/'collector.pid').read_text().strip() if (R/'collector.pid').exists() else 'not started'
port=(R/'port').read_text().strip()
text='''atetframe256: whole-run capture of post-BZEDvA at 4778e5856e

The predecessor complete.json was read once: saved-and-dropped, accepted false. Candidate source 4778e5856e60d204b7dc10378210895057f62e27 remains unlanded. Its B is different from the prior retained B, and its one indexed ordinary load refused at B88054 after 16,777,217 processed instructions, with a 472-byte frame. The previous frame was 584 bytes. The verification source is c65d03ba6587a59916d4e33853e8757c12664b10; B sha256 is 05b1fb017e521d607d8d101447f6eb1c7ffae01247a69c0a03c540ae7628558e. No ordinary load, claim, generation or production change was made by this continuation. Prior verdicts stay recorded with their B.

The assigned processing-limit branch uses one diagnostic on the retained B, in a 16 GiB Spark KVM guest, with direct do_check+0xa4 instruction counters and a rotating 1 GiB state log. Instruction counts and incoming states have separate coverage descriptions. The kernel, checker and B identities are checked before capture. The transfer server first encountered an occupied port; the first relay request ended at HTTP 404 before any diagnostic. The corrected request uses a verified free port.

Local checks: both observer C files compiled; diagnostic and analysis Python compiled; guest shell syntax and HTTP downloads passed. Source mapping renders candidate dependencies in the task worktree, then compares BTF row text: 8,400 nonzero rows match; two differing rows retain their BTF text and have no assigned native operation; 139 line-zero records have no native operation. The map covers 245,045 instruction slots. Terminal B88054 maps to P0x1844, str w22, [sp, #12]. The task worktree was saved and dropped after mapping; no production commit was selected.

Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.
'''
if e:
    text+='\nDiagnostic collected. Visits: %s; sequence coverage validated: %s; incoming state records in the rotating log: %s.\n'%(e['total_visits'],e['full_run_coverage_validated'],e['tail_incoming_state_records'])
    for g in e['top_regions']:
        text+='P%s: %s visits; '%(g['P'],g['visits'])+'; '.join('B%s=%s visits, %s distinct tail states'%(s['B'],s['visits'],s['tail_unique_states']) for s in g['sites'])+'.\n'
    text+='\nExact next step: Read instruction-evidence.json top_regions and terminal_sites, including tail_state_differences. Select the next differing live value from this B only. Restore candidate 4778e5856e dependencies in a fresh wt.sh task worktree, implement the measured source-faithful lowering change with the frame at most 512 bytes, record freeze evidence, generate only post-BZEDvA under the 6 GiB generation limit, compare against this retained B using bsame.py, claim/load/add a changed reserved B once in a 16 GiB guest, and land a named gain. This diagnostic and ordinary retained B need no repeated load.\n'
else:
    text+='\nDiagnostic capture requested; acknowledgment and output paths are recorded in handoff-state.json. Transfer server PID '+server+' on 10.42.1.20:'+port+'; finite collector PID '+collector+'. Remote worker PID 2109579 is recorded in spark-relay/res/atetframe256-2.out and /home/yunwei37/kprog-verify/atetframe256/worker.pid. Remote guest.pid and worker.log are in that directory. Expected archive /workspaces/kprog-raw/atetframe256/atetframe256-diagnostic-result.tar.gz, about 5-15 minutes after launch. The collector analyzes one completed archive, commits the terminal receipt and stops its own server.\n\nExact next step: Read collector.done and instruction-evidence.json once the diagnostic archive exists. Recover that archive only if upload failed. Analyze top_regions and terminal_sites to select the next differing live value; preserve the indexed refusal and do not repeat either ordinary load or diagnostic. When outputs remain incomplete, continue only the missing collection/analysis step.\n'
text+='\nBlocker: named request remains refused at the processing limit; no landed acceptance. No timing or paper work.\n'
if (R/'collector-error.txt').exists():text+='Collection error: '+(R/'collector-error.txt').read_text()+'\n'
for p in [D/'README.md',D/'result.md',R/'result.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/atetframe256/result.md')]:p.write_text(text)
for n in ['instruction-evidence.json','complete-instruction-counts.json.gz','handoff-state.json']:
    if (R/n).exists():shutil.copyfile(R/n,D/n)
if terminal:
    for n in ['identity.json','trace-stats.txt','counter.log','event-format.txt']:
        if (R/'diagnostic'/n).exists():shutil.copyfile(R/'diagnostic'/n,D/n)
    if (R/'source-map.json').exists():
        with (R/'source-map.json').open('rb') as a,gzip.open(D/'source-map.json.gz','wb') as b:shutil.copyfileobj(a,b)
print('Receipt written:', 'terminal' if terminal else 'handoff')
