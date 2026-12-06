import bisect, collections, hashlib, json, re
from pathlib import Path
R = Path('/workspaces/kprog-raw/xtetlimit118/diagnostic')
mapping = json.loads((R.parent/'native-btf-map.json').read_text())
records = sorted(mapping['B_to_P'], key=lambda x: x['B'])
indices = [r['B'] for r in records]
native_records = [r for r in records if 'P' in r]
native_indices = [r['B'] for r in native_records]
pattern = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
counts = collections.Counter(); instructions = {}; states = {}
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  match = pattern.match(line)
  if not match: continue
  b = int(match[1]); counts[b] += 1
  instructions.setdefault(b, line.split(';', 1)[0].strip())
  if b not in states: states[b] = line.strip()[:2000]
by_native = collections.Counter(); direct_counts = collections.Counter(); unknown = 0; details = []
for b, count in counts.items():
 k = bisect.bisect_right(indices, b)-1
 n = bisect.bisect_right(native_indices, b)-1
 p = native_records[n]['P'] if n >= 0 else None
 if p is None: unknown += count; continue
 by_native[p] += count
 direct = k >= 0 and records[k].get('P') == p
 if direct: direct_counts[p] += count
 details.append(dict(B=b,P=p,visits=count,nearest_btf_B=records[k]['B'] if k>=0 else None,direct_native_mapping=direct,instruction=instructions[b]))
region = [(p,c) for p,c in by_native.most_common() if 0x1d00 <= int(p,16) <= 0x2400]
region_total = sum(c for p,c in region); running = 0; sites = []
for p,c in region:
 running += c
 sites.append(dict(P=p,visits=c,direct_btf_visits=direct_counts[p],region_fraction=c/region_total,cumulative_region_fraction=running/region_total,native=[x for x in mapping['native'] if x['P']==p],top_B=sorted([d for d in details if d['P']==p],key=lambda d:-d['visits'])[:6]))
total = sum(counts.values())
report = dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-13aOPX',source_commit=mapping['source_commit'],B_sha256=mapping['B_sha256'],log_bytes=(R/'full-state.log').stat().st_size,processed_in_indexed_verdict=16777217,captured_instruction_visits=total,distinct_B=len(counts),captured_fraction_of_processed=total/16777217,unknown_native_visits=unknown,region_visits=region_total,region_fraction_of_capture=region_total/total if total else 0,mapping_method='nearest preceding BTF native source record; direct_btf_visits requires the immediate BTF record to carry that native location',coverage='counts describe captured state-log instruction records, not an extrapolation to all processed instructions',sites=sites,all_native_counts=dict(by_native),all_B_counts=dict(counts),top_B_states=[dict(B=b,visits=c,state=states[b]) for b,c in counts.most_common(20)])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small={k:v for k,v in report.items() if k not in ['all_B_counts','top_B_states']}
(R/'diagnostic-summary.json').write_text(json.dumps(small,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['sites','all_native_counts','all_B_counts','top_B_states']}))
for site in sites[:10]: print(site['P'],site['visits'],'cumulative',round(site['cumulative_region_fraction'],4))

import subprocess,sys
for script in ['analyze_region.py','read_terminal.py']:
 subprocess.run([sys.executable,str(R.parent/script)],check=True)
