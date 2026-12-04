from pathlib import Path
import json,csv,hashlib,shutil,datetime
raw=Path('/workspaces/kprog-raw/xframe35');dst=Path('/workspaces/repository/kprog/results/verify-tasks/xframe35');frames=json.loads((raw/'frames.json').read_text());assert len(frames)==2 and (raw/'generate.exit').read_text().strip()=='0'
assert all(not x['fits'] for x in frames)
source='e034cf78dfc09879c8fe06e90751f0dfa33991a1';byreq={x['request']:x for x in frames}
shutil.copy2(raw/'frames.json',dst/'frames.json');shutil.copy2(raw/'build-receipt.py',dst/'build-receipt.py')
rows=list(csv.DictReader((dst/'programs.tsv').open(),delimiter='\t'))
for row in rows:
 if row['post'] in byreq:
  x=byreq[row['post']];row.update(candidate_source=source,candidate_frame_bytes=str(x['frame_bytes']),candidate_status='not-loaded-frame-limit',candidate_B=x['B'],candidate_log='',after=row['before'])
with (dst/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
objects=[]
for x in frames:objects.append({'request':x['request'],'path':x['B'],'sha256':hashlib.sha256(Path(x['B']).read_bytes()).hexdigest(),'source_commit':source,'verification_tool_commit':'508fd438b146880fc4b7de0b44b8087745cb7257','loads':0,'candidate_verdict':None})
(dst/'objects.json').write_text(json.dumps(objects,indent=2)+'\n')
(dst/'active-processes.json').write_text(json.dumps({'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'generation_exit':0,'active_processes':[],'expected_finish':None},indent=2)+'\n')
cleanup={'policy':'kprog/verify/gen.py removes compiler intermediates per request','remaining_scratch_entries':[str(p) for p in Path('/var/tmp/kprog-tmp/xframe35').iterdir()],'candidate_mir_retained':False,'candidate_objects_retained':[x['B'] for x in frames]}
(raw/'cleanup.json').write_text(json.dumps(cleanup,indent=2)+'\n')
readme=(dst/'README.md').read_text()
readme=readme.replace('No production landing or worktree drop has occurred because its generation is still running.','Generation completed with status 0 for both pilots. The committed candidate remains in its task worktree for continuation; it has not landed.')
start=readme.index('post-MtIuQx generated from this candidate:');end=readme.index('\n\nTracee ',start)
readme=readme[:start]+'''post-MtIuQx: 648 B -> 640 B, reduction 8 B. post-6yvtCV: 1,016 B -> 720 B, reduction 296 B. Both comparisons to retained B report different. Both final candidate frames exceed 512 B, so there were zero checker loads and zero candidate checker verdicts. The second pilot exceeds the session's 64 B reduction threshold, so the coordinator's conditional pause rule is not triggered. No production landing has occurred because neither pilot fits the frame gate.

The historical in-progress snapshot is receipt 8d22101098. pending-frame-choices.json retains its two observed internal trials (1,016 B each); final frame measurements and candidate object identities are in frames.json and objects.json. Generation finished immediately after that snapshot was committed. gen.py automatically removed its per-request scratch, so the final candidate MIR is not retained; the objects, provenance, comparisons, inventories and source worktree remain. A subsequent candidate's generation should preserve its MIR before the wrapper's cleanup.''' +readme[end:]
(dst/'README.md').write_text(readme)
result=f'''Completed {datetime.datetime.now(datetime.timezone.utc).isoformat()} at the session boundary.

Tracee 0/19 -> 0/19; Tetragon 0/36 -> 0/36. Candidate {source} is committed, unlanded, in /var/tmp/kprog-worktrees/kprog-xframe35 (production +3/-1 lines). post-MtIuQx: 648 -> 640 B, reduction 8 B. post-6yvtCV: 1,016 -> 720 B, reduction 296 B. Both changed B have zero loads because their frames exceed 512 B. Both generations completed with exit 0. The inventory is complete. The conditional 64 B pause rule is not triggered.

Exact next step: continue xframe35 from the existing e034cf78df worktree, preserving the 296 B reduction. Inspect kprog/verifier_range_shaping.h::X86_SIM_L_SV_DECLARE and kprog/verifier_shaping.py::reuse_frame_storage alongside representative-lifetimes.tsv, both liveness summaries, frames.json and the two generated B paths in objects.json. Shorten or share the remaining frame storage to reach 512 B, and measure the two pilots for that next candidate. For subsequent generation retain the final MIR before kprog/verify/gen.py's automatic per-request scratch removal, or use the underlying generation command with a retained scratch directory. The final e034cf78df MIR was automatically removed; baseline MIR paths and hashes remain in /workspaces/kprog-raw/xframe35/post-*-representatives.json. Keep the completed candidate's frame measurements and B identities with their source commit. A fitting changed B proceeds to the documented shared verdict context/claim, one checker load and add; a gain then proceeds to the remaining named refusals and landing. Do not recreate or drop this continuation worktree before the next step.

No active background processes and no expected finish time. The generation root PID 4101899 finished. Cleanup is recorded in /workspaces/kprog-raw/xframe35/cleanup.json. Blocker: the pilots remain 128 B and 208 B above the 512 B frame bound; continuation is required. The earlier pending snapshot is receipt 8d22101098.
'''
(dst/'result.md').write_text(result)
print('finished receipt',len(rows),'requests',len(objects),'objects; remaining scratch',len(cleanup['remaining_scratch_entries']))
