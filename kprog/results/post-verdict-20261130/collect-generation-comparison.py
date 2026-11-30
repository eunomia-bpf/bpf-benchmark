"""Bind the completed comparison to its receipts and publish the compact table."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import gzip, hashlib, json, shutil
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
RAW=Path('/workspaces/kprog-raw/perf/post-verdict-20261130/generation-comparison-corrected-20261130')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
 with gzip.open(p,'rt') as f:return json.load(f)
controller=json.loads((RAW/'controller.json').read_text());launch=json.loads((RAW/'launch.json').read_text())
assert controller['pid']==launch['pid']==185898 and controller['status']==0
assert (RAW/'exit-code').read_text().strip()=='0' and not Path('/proc/185898').exists()
assert sha(HERE/'compare-generations.py')==launch['script_sha256']
report=read(RAW/'comparison.json.gz');identity=read(RAW/'table-identity.json.gz');table=Path(identity['path'])
assert table.stat().st_size==identity['bytes'] and sha(table)==identity['sha256']
post_path=Path(report['post_verdicts']['path']);assert sha(post_path)==report['post_verdicts']['sha256'];post=read(post_path)['rows']
assert sum(h['requests'] for h in report['historical'])==356 and sum(h['passed'] for h in report['historical'])==155
old={}
for h in report['historical']:
 assert sha(Path(h['archive']))==h['sha256']
 p=Path(h.get('cache_file',str(post_path.parent/('historical-'+h['app']+'.json.gz'))))
 if p.suffix=='.gz':data=read(p)
 else:data=json.loads(p.read_text())
 for row in data['rows']:
  if row['b_stock_passed']:old[h['app'],row['request_id']]=row
seen={}
for row in report['comparisons']:
 original=old[row['app'],row['old_request_id']]
 assert row['old_reason']=='stock verifier accepted' and original['kernel.entry']==row['old_entry']
 assert row['match_count']==len(row['matches']) and row['ambiguous']==(row['match_count']>1)
 for match in row['matches']:
  p=post[match['post_row']]
  assert p['app']==row['app'] and p['isa']==row['post_isa'] and p['name']==row['old_entry'][:15] and p['prog_type']==row['old_type']
  assert all(p[k]==match[k] for k in ['source_prog_id','native_prog_id','b_prog_id','b_stock_passed','original_bpf_tag'])
  assert hashlib.sha256(p['verification_error'].encode()).hexdigest()==match['verification_error_sha256']
  if not p['b_stock_passed']:seen[row['post_isa'],row['app'],p['source_prog_id']]=match['post_reason']
summary={isa:dict(unique_post_refusals_with_historical_name_type_pass_candidate=sum(k[0]==isa for k in seen),reason_counts=dict(Counter(v for k,v in seen.items() if k[0]==isa))) for isa in ['x86','arm64']}
for source,name in [(table,'generation-route-comparison.tsv'),(RAW/'comparison.json.gz','generation-route-comparison.json.gz')]:
 target=HERE/name;shutil.copy2(source,target);assert sha(source)==sha(target)
receipt=dict(collected_at=datetime.now(timezone.utc).isoformat(),controller=controller,launch=launch,historical=[{k:v for k,v in h.items() if k!='receipt_members'} for h in report['historical']],historical_total=dict(requests=356,passed=155),summary=summary,comparison_rows=len(report['comparisons']),ambiguous_rows=sum(r['ambiguous'] for r in report['comparisons']),missing_rows=sum(r['match_count']==0 for r in report['comparisons']),table=dict(path='kprog/results/post-verdict-20261130/generation-route-comparison.tsv',bytes=table.stat().st_size,sha256=sha(table)),compact_report=dict(path='kprog/results/post-verdict-20261130/generation-route-comparison.json.gz',bytes=(RAW/'comparison.json.gz').stat().st_size,sha256=sha(RAW/'comparison.json.gz')),full_post_errors=report['post_verdicts'],spark_snapshots=report['spark_snapshots'],all_old_acceptance_and_post_error_references_verified=True,limitations=report['limitations'])
(HERE/'generation-route-comparison-collected.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(dict(total=receipt['historical_total'],summary=summary,comparison_rows=receipt['comparison_rows'],ambiguous_rows=receipt['ambiguous_rows'],missing_rows=receipt['missing_rows'],table=receipt['table'])))
