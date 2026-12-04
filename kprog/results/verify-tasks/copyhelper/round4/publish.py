from pathlib import Path
import json,csv,hashlib,tarfile,subprocess,shutil,collections
R=Path('/workspaces/kprog-raw/copyhelper/round4');D=Path('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round4');D.mkdir(parents=True,exist_ok=True)
rows=json.loads((R/'programs.json').read_text());tags=json.loads((R/'tag-programs.json').read_text());outcome=json.loads((R/'completion.json').read_text())
assert len(rows)==28 and len({x['post'] for x in rows})==28
assert all(x.get('status') in {'accepted','refused','load-error'} for x in rows+tags)
fields=['app','post','before','status','B_index','checker_message','processed','stack','mode','B','log','comparison']
for name,data in [('programs.tsv',rows),('tag-programs.tsv',tags)]:
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(data)
counts=[]
for app in sorted({x['app'] for x in rows}):
 group=[x for x in rows if x['app']==app and x['post']!='post-MK9IhI']
 counts.append(dict(app=app,requests=len(group),accepted_before=sum(x['before']=='accepted' for x in group),accepted_after=sum(x['status']=='accepted' for x in group),refused_after=sum(x['status']=='refused' for x in group),load_errors=sum(x['status']=='load-error' for x in group)))
with (D/'counts.tsv').open('w') as f:
 w=csv.DictWriter(f,list(counts[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(counts)
base_files=['all-requests.tsv','programs.json','tag-programs.json','vlog.tsv','tag-vlog.tsv','source-windows.json','tag-source-windows.json','native-input-identities.json','page-fault-counterexamples.json','helper-source-evidence.txt','candidate-summary.json','source-commit.txt','tag-production-commit.txt','generate.log','extra.log','tag.log','tag-more.log','check-dynamic-tag.py','fill-check.log','completion.json','final-delta.json','tag-vs-master.json','drop.log','spark-evidence.tar.gz','tag-candidate.patch','package.py','package-tag.py','collect.py','collect-tag.py','evidence.py','evidence-tag.py','classify-copy.py','publish.py']
for name in base_files:
 if (R/name).is_file():shutil.copyfile(R/name,D/name)
generation=[json.loads(p.read_text()) for p in sorted(R.glob('gen/*/gen.json'))]+[json.loads(p.read_text()) for p in sorted(R.glob('tag-gen/*/gen.json'))]
(D/'generation-records.json').write_text(json.dumps(generation,indent=2)+'\n')
with tarfile.open(D/'checker-evidence.tar.gz','w:gz') as t:
 for folder in ['verdicts','tag-verdicts','contexts','tag-contexts','checker-windows','tag-checker-windows','native-copy-windows']:
  for p in sorted((R/folder).glob('*')):
   if p.is_file():t.add(p,arcname=folder+'/'+p.name,recursive=False)
 for name in ['final-identity.json','tag-identity.json','tag-more-identity.json','copy-loop-classification.json','handoff-before.json','handoff-vlog.tsv','classify-copy.log']:
  if (R/name).exists():t.add(R/name,arcname=name,recursive=False)
source=(R/'source-commit.txt').read_text().strip();candidate=(R/'tag-production-commit.txt').read_text().strip();verify=json.loads((R/'final-identity.json').read_text())['verify_commit'];actual=sum(x['mode']=='first-changed-B-load' for x in rows)
lines=['# Copy and fill helper continuation','',f'Master snapshot: `{source}`. Verification launcher source: `{verify}`; verify-b source `270188eed92fbcc3152e253a90ba61b86371f2b1`, binary SHA-256 `3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c`.', '',f'Generated all 27 distinct targets and the accepted control: 21 earlier analysis-limit requests plus eight aframe31 handoffs, with post-BGQq50 and post-RWetOk shared by both lists. The master round performed {actual} first loads; the shared index and matching B/context aliases supplied the other verdicts. Each actual verdict was added to the index. Counts below cover these named targets.', '', '| Application (arm64) | Requests | Accepted before | Accepted after | Refused | Load errors |','| --- | ---: | ---: | ---: | ---: | ---: |']
lines += [f"| {x['app']} | {x['requests']} | {x['accepted_before']} | {x['accepted_after']} | {x['refused_after']} | {x['load_errors']} |" for x in counts]
control=next(x for x in rows if x['post']=='post-MK9IhI');lines += ['',f"The separate accepted control post-MK9IhI remains {control['status']} through the shared index.",'',f'The inherited 16 KiB candidate `3fadc9f9850521930f85f4d0d09fcbdd8649b22d` recorded 19 refusals, two guest OOM load errors and the accepted control. Its saved worktree is named in candidate-summary.json. No checker verdict is assigned to either OOM.', '',f'Candidate `{candidate}` moves the existing map-destination tag dispatch outside the zero-fill loop, proving the zero byte and bounded length independently. The native fallback, memory-tag transfer and clobbers remain. The compiled semantic cases exercised 32,784 combinations with runtime map/non-map tags, nonzero fills, zero lengths, exact bytes and untouched suffix. tag-programs.tsv records its regenerated programs, comparisons and actual load verdicts. Candidate disposition: {outcome["candidate_disposition"]}.', '', 'Three tag-more loads duplicated the final phase for post-tOqwks, post-FALQqL and post-7M3lwH: their candidate B and contexts equal the already in-flight master loads. The comparison used older indexed objects while the master verdicts were not yet indexed. Both actual rounds remain recorded in their separate identities and logs; completion.json records this execution error.', '', 'The direct byte-copy loops in native-copy-windows have a kernel-address sign branch, a native count bound and a first-zero exit. No independent nonfaulting stack/map source proof was established for a bulk replacement. Calls already using user-read helpers remain represented as calls. The page-boundary counterexample preserves the byte copied on the readable page and the untouched suffix after the first recovered zero; a failing whole-range helper clears that prefix. String helpers also change truncation/count behavior. Copy replacements were retained as their existing operations.', '', 'programs.tsv and tag-programs.tsv record refusal instructions and processed counts. checker-evidence.tar.gz retains register/branch windows, contexts, identities and compressed logs. source-windows.json reads source text directly from BTF line records. When the checker joins its capacity message to an instruction line, programs.tsv gives that instruction and keeps the original vlog index in programs.json.', '', 'No production change landed from this session. Both candidates are saved, and the accepted post-3Uazo3 verdict comes from the master source snapshot named above.', '', 'No kernel, native P, benchmark or performance setting changed. No performance run occurred. Runtime and worktree disposition are recorded in completion.json.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
next_step=outcome['next_step'];result=f'''# Continuation\n\n{next_step}\n\nStart with round4/programs.tsv, tag-programs.tsv, source-windows.json, tag-source-windows.json and checker-evidence.tar.gz; native copy loops and exact count registers are in its native-copy-windows/ and copy-loop-classification.json. The candidate source is kprog/verifier_shaping.py: Arm64CallReturnShaping, native memset handling. Read kprog/formal/c/VerifierLoopShaping.h and the helper-source-evidence.txt fault behavior before changing copies. Preserve each first-zero exit, returned count, last byte and untouched suffix.\n\nRaw objects, contexts and load archives: /workspaces/kprog-raw/copyhelper/round4/. Source snapshot {source}; candidate {candidate}. Candidate disposition: {outcome['candidate_disposition']}. Runtime: {outcome['runtime']}.\n'''
(D/'result.md').write_text(result)
root=D.parent;marker='## Copy and fill continuation (2026-12-04, round4)'
readme=root/'README.md'
if marker not in readme.read_text():readme.write_text(readme.read_text()+'\n'+marker+'\n\nThe 27 distinct remaining targets and the accepted control were regenerated. [Round 4](round4/README.md) records the per-application counts, first verdicts, helper semantic checks and candidate disposition. Continue from [round4/result.md](round4/result.md).\n')
p=root/'result.md';latest='Latest continuation: [round4/result.md](round4/result.md).'
if latest not in p.read_text():p.write_text(latest+'\n\n'+p.read_text())
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/copyhelper4/result.md').write_text(result)
files=sorted(str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file())+[str(p.relative_to('/workspaces/repository')) for p in [readme,root/'result.md']]
(R/'receipt-files.txt').write_text(chr(10).join(files)+chr(10))
(R/'receipt-message.txt').write_text('Record copy and fill helper verdicts and semantic continuation'+chr(10))
(R/'application-counts.json').write_text(json.dumps(counts,indent=2)+chr(10))
print('receipt files',len(files));print(json.dumps(counts))
