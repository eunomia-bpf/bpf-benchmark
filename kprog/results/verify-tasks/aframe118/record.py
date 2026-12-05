from pathlib import Path
from datetime import datetime,timezone
import json, shutil,hashlib
r=Path('/workspaces/kprog-raw/aframe118')
receipt=Path('/workspaces/repository/kprog/results/verify-tasks/aframe118');receipt.mkdir(parents=True,exist_ok=True)
control=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
source='e3f39d7258eb8a534257b24b4e265e8c038a41f0'
obj=Path('/workspaces/kprog-raw/aframe116/gen-combined/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
identity=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/aframe117/instruction-evidence.json').read_text())
assert hashlib.sha256(obj.read_bytes()).hexdigest()==identity['B_sha256']
for n in ['aframe118-1.rc','aframe118-1.out','aframe118-2.rc','aframe118-2.out']:
 shutil.copy2(control/'spark-relay/res'/n,r/n)
assert (r/'aframe118-1.rc').read_text().strip()=='0'
assert (r/'aframe118-2.rc').read_text().strip()=='0'
state={'task':'aframe118','recorded_at':datetime.now(timezone.utc).isoformat(),'request':identity['request'],'source_commit':source,'verification_tool_commit':source,'B_sha256':identity['B_sha256'],'indexed_verdict':'refused','indexed_key':identity['indexed_key'],'ordinary_processed':16777217,'ordinary_stopping_B':10871,'native_region':'P0x3318 halfword store','new_generations':0,'new_ordinary_loads':0,'diagnostic_jobs_started':1,'diagnostic_status':'running at last Spark status','spark_host':'spark1','spark_directory':'/home/yunwei37/kprog-verify/aframe118-diagnostic','spark_driver_pid':1779731,'spark_guest_pid':1779738,'local_server_pid':int((r/'server.pid').read_text()),'local_server_port':19618,'expected_finish_UTC':'2026-12-05T23:30:00Z (estimate)','expected_archive':str(r/'aframe118-diagnostic-result.tar.gz'),'expected_analysis':str(r/'histogram.json'),'analysis_rc':str(r/'analysis.rc'),'production_landed':False,'task_worktree_created':False}
(r/'job-state.json').write_text(json.dumps(state,indent=2)+'\n')
text=f'''aframe118: arm64 state diagnostic for post-TNNfTY

Tracee post-TNNfTY: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generations and zero loads; their counts remain with the coordinator census.

B at {source} retains aframe117's indexed refusal: 16,777,217 processed instructions, 440-byte frame, stopping at B10871 in the P0x3318 halfword-store lowering. The exact object SHA256 is {identity['B_sha256']}. The diagnostic input reuses aframe116's batch-116.tar.gz, preserving executable modes. The object hash is asserted on Spark before the diagnostic. Source and verification-tool commits are both {source}. No ordinary load was repeated, and this session made no generation, claim or index addition.

One agenerr21 state diagnostic is running on Spark1 in /home/yunwei37/kprog-verify/aframe118-diagnostic. Driver PID 1779731 and guest PID 1779738 were reported by relay aframe118-2 (exit 0). Relay aframe118-1 also exited 0. The last status showed the guest booted, with the diagnostic command submitted; full-state.log and the uploaded archive were pending. The unchanged agenerr21 state_log.c requests level 6 and a 1,073,741,823-byte rotating log. The driver preserves the ordinary indexed verdict and uploads the compressed capture and identities.

Local transfer server PID {state['local_server_pid']} listens on port 19618. Expected finish: 2026-12-05 23:30 UTC (estimate). Expected upload: {state['expected_archive']}. On upload, the server starts analyze-once.sh, records analysis.pid, and shuts itself down. Analysis writes analysis.log, analysis.rc, histogram.json, analysis-summary.json and instruction-counts.tsv under /workspaces/kprog-raw/aframe118. The analyzer follows agenerr21's two-pass method and adds BTF mappings, per-instruction counts, the B10871 region and up to 256 distinct values per sampled register dimension, with capped dimensions explicitly marked. Python compilation passed for the driver, server and analyzer; the transfer endpoint returned HTTP 200. The initial server was stopped and replaced to attach automatic analysis. A local endpoint probe closed an archive download early and recorded a BrokenPipeError; the Spark input transfer completed and the guest booted.

static-region-map.json retains 23 BTF records around B10300-B11200, including the copy-tail branches and the store operation. The measured state dimension remains pending the capture. No production code was changed or landed, and no task worktree was created. The session ends because the remaining source decision depends on this running diagnostic.

Exact next step: read analysis.rc and analysis-summary.json after upload. If the archive exists but analysis failed, repair and rerun only the local analyzer against that capture. If upload is missing, inspect Spark driver.log and recover the existing capture; do not repeat the diagnostic or the ordinary load. Use histogram.json and instruction-counts.tsv to identify visits and register dimensions near B10871/P0x3318, bounded-copy iterators and expanded fill tails. Record the measured instruction evidence, then restore the saved candidate e3f39d7258 (aframe116 saved tree) through wt.sh in a fresh task worktree, make the measured semantics-preserving lowering change, generate post-TNNfTY, compare with bsame.py, and claim/load only changed unindexed B once. Land when the named request gains; otherwise save and drop the candidate and retain its verdict. If Spark leaves an uncompressed full-state.log, compress it after analysis while retaining the captured data.
'''
(r/'README.md').write_text(text);(r/'result.md').write_text(text)
(r/'counts.tsv').write_text('application\trequest\tbefore_accepted\tbefore_refused\tafter_accepted\tafter_refused\ntracee\tpost-TNNfTY\t0\t1\t0\t1\n')
for n in ['README.md','result.md','job-state.json','counts.tsv','diagnose.py','state_log.c','server.py','analyze.py','analyze-once.sh','static-region-map.json','aframe118-1.rc','aframe118-1.out','aframe118-2.rc','aframe118-2.out','record.py']:
 shutil.copy2(r/n,receipt/n)
(control/'cx/aframe118/result.md').write_text(text)
print('receipt prepared:',len(list(receipt.iterdir())),'files; diagnostic in flight, no production change')
