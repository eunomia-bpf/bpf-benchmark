from pathlib import Path
import hashlib,json,shutil
R=Path('/workspaces/kprog-raw/arange106');D=Path('/workspaces/repository/kprog/results/verify-tasks/arange106');D.mkdir(parents=True,exist_ok=True)
h=json.loads((R/'analysis-summary.json').read_text());ident=json.loads((R/'diagnostic/identity.json').read_text());key=ident['request']
assert h['captured_instruction_visits']==814766 and h['target_instruction_visits']==75717
assert all(x['rendered_line_matches'] for x in h['target_source_records'])
for n in ['analysis-summary.json','diagnostic-checks.json','region-counts.tsv','retained-verdicts.json','diagnose.py','analyze.py','map_btf.py','map_source.py','map_report.py','postprocess.py']:
 shutil.copyfile(R/n,D/n)
for n in ['identity.json',key+'.json',key+'.log.gz','guest.log']:
 shutil.copyfile(R/'diagnostic'/n,D/('diagnostic-'+n if n in ['identity.json','guest.log'] else n))
e=json.loads(Path('/workspaces/kprog-raw/arange105/instruction-evidence.json').read_text())
(D/'native-instruction-evidence.json').write_text(json.dumps([x for x in e if x['request']==key],indent=2)+'\n')
(D/'counts.tsv').write_text('application\tbefore_accepted\tafter_accepted\trequests\ntetragon\t0\t0\t15\ntracee\t0\t0\t6\n')
manifest=dict(archive=str(R/'arange106-diagnostic-result.tar.gz'),archive_sha256=hashlib.sha256((R/'arange106-diagnostic-result.tar.gz').read_bytes()).hexdigest(),full_state_log=str(R/'diagnostic/full-state.log.gz'),full_state_log_sha256=hashlib.sha256((R/'diagnostic/full-state.log.gz').read_bytes()).hexdigest(),full_histogram=str(R/'histogram.json'),saved_source='/workspaces/kprog-raw/worktrees-saved/kprog-arange106-20261206T024134Z',guest_memory_gib=16,relay_host='spark1',relay_worker_pid=1818168,guest_finished=True,upload_finished=True,local_server_pid=357146,local_server_stopped=True,predecessor_server_pid=349483,predecessor_server_stopped=True)
(D/'capture-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
text='''# arm64 range cohort: retained-object state capture

Request 3JT6pR received one diagnostic rotating state capture on Spark1 in a 16 GiB guest. The captured object was generated at 77d98816deb8778e3a6f41666b5448f9716484f4; its SHA-256 is f4e04faa1ff2baccbf72534f9c29e13f66971c49d2e3985cc716e1e5d5a47724. Object, Image and verify-b hashes match the retained ordinary run. Verification source is c65d03ba6587a59916d4e33853e8757c12664b10. The diagnostic status is refused. The rotating capture retains 1,073,741,823 bytes; its final bounded checker log contains no processed-count summary. The ordinary arange105 receipt continues to record refusal at B161639 after 16,777,217 processed instructions for each representative. Read-only index lookups confirm both retained refusals. No ordinary load, generation or index update occurred in this task.

## Captured visits and native mapping

The rotating capture contains 814,766 instruction visits over 2,435 distinct instructions. These are captured-log counts, rather than full-run processing totals. The named interval B161498–B161680 contains 75,717 visits. All twelve BTF source records in that interval match the reconstructed source from the saved stack.

| Location | Captured visits | Source mapping |
|---|---:|---|
| B161638 | 1,559 | Spill reload for destination offset at P0xbec |
| B161639 | 1,559 | `w8 += w1`, destination offset at P0xbec |
| B161640 | 1,558 | Destination offset mask at P0xbec |
| B161641 | 1,558 | Destination base move at P0xbec |
| B161651–B161653 | 2,234 each | Two-byte tail condition and index setup |
| Generated line 8812 | 31,605 | Four-byte source load at P0xbe8 |
| Generated line 8825 | 66,345 | Two-byte source load at P0xbf8 |
| Generated line 8838 | 179,390 | One-byte source load at P0xc08 |

At B161638 the sampled spill fp-400 and R1 have interval 0…0xffffffff with differing scalar IDs. At B161639 both R1 and R8 retain that interval. B161640 samples include the masked interval 0…4095 and zero. B161653 samples include index intervals 4…252 with low-bit mask 0xf8, 0…248, and constants. The highest 64-instruction ranges are B161728–B161791 (204,453 visits) and B161792–B161855 (137,253 visits). These ranges include the two-byte store and one-byte source-load lowering. The source-load lines and the repeated destination-offset states identify the measured region for the next lowering change. Native proof disassembly supports the source and destination width/operand mappings. The fused region's preceding label is P0xbb4; the per-operation mappings above use operands and widths.

## Scope and continuation

Application counts before → after: Tetragon 0/15 → 0/15; Tracee 0/6 → 0/6. Representatives remain 0/2. The nineteen other requests remain ungenerated. No production change landed. The diagnostic stopping condition in the task prompt is complete: state multiplicity and instruction evidence are recorded.

The saved lowering stack (5ece513489 and 77d98816de) was applied in the arange106 task worktree for source reconstruction; the three generator files checked match 77d98816de. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-arange106-20261206T024134Z. No additional production transformation was introduced. Predecessor upload server PID 349483 was checked and stopped; this task's upload server PID 357146 was stopped after capture collection. The Spark worker PID 1818168 completed the capture and upload. No job remains pending.

Exact next step: restore the saved candidate stack in a fresh task worktree. Factor the repeated tail-load source/address selection measured at P0xbe8/P0xbf8/P0xc08, preserving each native load's fault choice, X8/X10 values and tags, destination bytes, helper effects and access order. Check the change against the retained native-instruction and state evidence, then generate only 3JT6pR and 7d0EC6, compare against their arange104 objects, claim changed objects and load each newly reserved object once. Land only when the named cohort gains; then generate the nineteen remaining requests from landed source. Blockers: none.

Full compressed capture and histogram stay under /workspaces/kprog-raw/arange106; capture-manifest.json records their hashes. No timing or paper work ran.
'''
(D/'README.md').write_text(text)
result='''Completed the diagnostic stopping condition: one rotating capture of retained 3JT6pR B at 77d98816de on Spark1, 16 GiB guest. Object/Image/verify-b hashes match the retained run; indexed refusals remain unchanged. No new ordinary load or generation.

Captured 814,766 visits, 2,435 distinct instructions; B161498–B161680 has 75,717 visits. B161639 has 1,559 visits with both operand intervals 0…0xffffffff. Tail source loads P0xbe8/P0xbf8/P0xc08 have 31,605 / 66,345 / 179,390 visits. All twelve region BTF records match reconstructed source. Full evidence is in kprog/results/verify-tasks/arange106/ and /workspaces/kprog-raw/arange106/analysis-summary.json.

Counts before -> after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. Representatives 0/2. The nineteen others stay ungenerated. No production change landed. Saved stack 5ece513489 + 77d98816de is preserved at /workspaces/kprog-raw/worktrees-saved/kprog-arange106-20261206T024134Z; task worktree removed.

Exact next step: restore that stack in a fresh task worktree and factor repeated tail-load source/address selection at P0xbe8/P0xbf8/P0xc08, preserving per-load faults, register/tag writes, helpers and memory effects. Regenerate only 3JT6pR and 7d0EC6; bsame against arange104; claim then load each reserved changed B once. Land on named-request gain, then generate the nineteen others.

Predecessor server PID 349483 and new server PID 357146 stopped. Spark worker PID 1818168 completed capture/upload. No pending jobs. Blockers: none. No timing or paper work.
'''
for p in [D/'result.md',R/'result.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/arange106/result.md')]:p.write_text(result)
shutil.copyfile(Path(__file__),D/'write_receipt.py')
print('Receipt written:',len(list(D.iterdir())),'files; capture evidence retained on PVC.')
