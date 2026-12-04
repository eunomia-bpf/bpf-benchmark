from pathlib import Path
import json,csv,shutil,subprocess,datetime,hashlib
raw=Path('/workspaces/kprog-raw/xframe35');frames=json.loads((raw/'frames.json').read_text());assert len(frames)==2
assert all(not x['fits'] for x in frames)
assert all(x['reduction_bytes']<64 for x in frames)
assert (raw/'generate.exit').read_text().strip()=='0'
saved=(raw/'drop.log').read_text().split('saved ',1)[1].splitlines()[0]
dst=Path('/workspaces/repository/kprog/results/verify-tasks/xframe35');dst.mkdir(parents=True,exist_ok=True)
for name in ['frames.json','inventory.py','liveness.py','measure.py','generate.sh']:
 shutil.copy2(raw/name,dst/name)
rows=list(csv.DictReader(Path('/workspaces/repository/kprog/results/verify-tasks/xframe34/programs.tsv').open(),delimiter='\t'))
byreq={x['request']:x for x in frames};candidate=subprocess.run(['git','rev-parse','e034cf78df'],capture_output=True,text=True,check=True).stdout.strip()
for row in rows:
 x=byreq.get(row['post']);row.update(candidate_source=candidate if x else '',candidate_frame_bytes=x['frame_bytes'] if x else '',candidate_status='not-loaded-frame-limit' if x else 'not-generated',candidate_mode='offline-frame-gate' if x else 'outside-pilots',candidate_B=x['B'] if x else '',candidate_log='',after=row['before'])
with (dst/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
with (dst/'application-counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['application','named_requests','before_accepted','after_accepted','first_loads'])
 for app in sorted({r['app'] for r in rows}):
  cohort=[r for r in rows if r['app']==app];w.writerow([app,len(cohort),sum(r['before']=='accepted' for r in cohort),sum(r['after']=='accepted' for r in cohort),0])
summaries=[]
with (dst/'representative-lifetimes.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','slot','bytes','reads','stores','live_in_blocks','live_out_blocks','read_site_conditions_crossed','first_block','last_block'])
 for req in byreq:
  inv=json.loads((raw/(req+'-representatives.json')).read_text());summary=json.loads((raw/(req+'-liveness-summary.json')).read_text());summaries.append(summary)
  counts={x['slot']:x['conditions_crossed'] for x in summary['representatives']}
  for r in inv['representatives']:w.writerow([req,r['slot'],r['bytes'],r['reads'],r['stores'],r['live_in_blocks'],r['live_out_blocks'],counts[r['slot']],r['first_block'],r['last_block']])
  shutil.copy2(raw/(req+'-liveness-summary.json'),dst/(req+'-liveness-summary.json'))
proofs=[]
for p in (raw/'gen').glob('*/trusted_x86.bpf.o'):
 proofs.append({'request':'post-'+p.parent.name.rsplit('-post-',1)[1],'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_commit':candidate,'verification_tool_commit':'508fd438b146880fc4b7de0b44b8087745cb7257','loads':0,'candidate_verdict':None})
(dst/'objects.json').write_text(json.dumps(proofs,indent=2)+'\n')
text='''xframe35: private representative lifetimes

Source base f37d1120d0. Saved candidate SOURCE. The candidate changes three production lines and removes one line in kprog/verifier_range_shaping.h: private representative locals use ordinary scalar storage so compiler SSA optimization can shorten or eliminate their slots. Matching tag guards and zero invalidation retain the represented values. The design sentence followed is: "用 eBPF C 写一个目标 ISA 的忠实解释器。针对某个具体目标程序特化,把解释器坍缩成 straight-line eBPF,交给 stock eBPF verifier 做它平常那套安全分析。"

Two named pilots generated with that task worktree's generator. Preprocessed declaration inspection recorded 45 and 57 ordinary private pointer locals and zero volatile private pointer declarations. Generation completed with status 0. frames.json records the executable frame offsets and the comparison to each retained B; both comparisons report different. Both candidate frames exceed 512 B, so there were zero checker loads and zero shared verdict claims. Earlier B retain their recorded refusals; candidate B have offline measurements and no checker verdict.

FRAME_ROWS

Named cohort counts: Tracee 0/19 -> 0/19; Tetragon 0/36 -> 0/36. Production landing: none. Candidate patch saved at SAVED.

The baseline inventory associates each representative slot with bytes, reads, writes, its CFG live-in/live-out count, and source-associated conditions crossed. These are conservative whole-cell CFG lifetimes. The condition table includes all branches sharing a representative-read source position, including tag tests and their surrounding address/width conditions; it does not classify every condition as a tag test or prove path feasibility. The complete per-condition live slot lists and per-read predecessor branch contexts remain in RAW. representative-lifetimes.tsv and the two liveness summary files retain the compact evidence in this receipt.

SUMMARY_ROWS

The source-bound raw inventory inputs and SHA-256 values are in RAW/post-MtIuQx-representatives.json and RAW/post-6yvtCV-representatives.json. Each private representative occupies 8 B. The pointer-cell inventory is the baseline supplied by xframe30, and candidate object identities are listed separately in objects.json.
'''
fr='\n'.join(f"{x['request']}: {x['baseline_frame_bytes']} B -> {x['frame_bytes']} B; reduction {x['reduction_bytes']} B; fits 512 B: {x['fits']}." for x in frames)
sr='\n'.join(f"{x['request']}: {len(x['representatives'])} cells, {x['representative_bytes']} B; {x['read_site_conditions']} source-associated conditions, {x['live_bytes_histogram'].get(str(x['representative_bytes']),0)} with the full representative set live." for x in summaries)
text=text.replace('SOURCE',candidate).replace('SAVED',saved).replace('RAW',str(raw)).replace('FRAME_ROWS',fr).replace('SUMMARY_ROWS',sr)
(dst/'README.md').write_text(text)
result=f'''Completed {datetime.datetime.now(datetime.timezone.utc).isoformat()}.

Tracee 0/19 -> 0/19; Tetragon 0/36 -> 0/36. Candidate {candidate} saved, unlanded; production +3/-1 lines. Zero loads. {fr}

Both reductions are below the session's 64 B threshold. The coordinator's stop condition is met. Exact next step: pause the x86 frame line under the task rule and review this per-representative evidence before commissioning another frame strategy. Start from kprog/results/verify-tasks/xframe35/representative-lifetimes.tsv, frames.json, both liveness-summary.json files, and {raw}/post-*-tag-site-liveness.tsv. The saved candidate bundle is {saved}. Retained verdicts remain attached to their retained B; candidate B have no checker verdict.

No active background processes; generation completed with status 0. No expected finish time. Scratch cleanup is recorded in {raw}/cleanup.json. Blocker: both new frames remain above 512 B and neither decreases by 64 B.
'''
(dst/'result.md').write_text(result)
print('receipt',len(rows),'named requests',len(proofs),'candidate objects',len(list(dst.iterdir())),'files')
