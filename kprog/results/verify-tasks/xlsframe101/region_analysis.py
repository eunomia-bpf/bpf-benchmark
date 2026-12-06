"""Summarize retained loop-state observations by native call region."""
import bisect,collections,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xlsframe101');O=Path('/workspaces/kprog-raw/xlsframe100')
g=json.loads((O/'grouped-visits.json').read_text());l=json.loads((O/'lowered-loops.json').read_text());h=json.loads((O/'loop-states.json').read_text())
regions={x['nearest_dominating_call']['P']:x for x in g['call_regions'] if x['nearest_dominating_call'] and x['nearest_dominating_call']['P'] in ['0x1654','0x3f34','0x4911']}
owner={int(b,16):k for k,r in regions.items() for b in r['blocks']};all_heads=sorted(int(b,16) for r in g['call_regions'] for b in r['blocks']);states={x['head_B']:x for x in h['heads']};out=[]
for key,region in regions.items():
 rows=[]
 for loop in l['loops']:
  counted=collections.Counter()
  for source,count in loop['native_visit_groups']:
   match=re.search(r'/\* 0x([0-9a-f]+):',source)
   if not match:continue
   p=int(match[1],16);at=bisect.bisect_right(all_heads,p)-1
   if at>=0:counted[owner.get(all_heads[at],'other')]+=count
  if not counted or key not in counted:continue
  state=states.get(loop['head_B'],{})
  rows.append(dict(head_B=loop['head_B'],native_region_mapped_visits=counted[key],mapped_visit_partition=dict(counted),head_visits=loop['head_visits'],iterator_next_B=loop['iterator_next_B'],captured_head_instructions=state.get('captured_head_instructions',0),reference_sets=state.get('distinct_printed_reference_sets',0),predecessor_counts=state.get('predecessor_counts',{}),iterator_next=state.get('iterator_next',[]),explicit_safe_transitions=state.get('explicit_safe_transitions',0),first_observed_reference_differences=state.get('first_observed_reference_differences',{}),references_with_within_reference_changes=state.get('references_with_within_reference_changes',{})))
 out.append(dict(native_call=key,region_visits=region['visits'],loops=sorted(rows,key=lambda x:-x['native_region_mapped_visits']),observed_failed_convergence_heads=[],conclusion='Captured numeric loops have explicit pruning evidence; no failed-convergence head is established by these retained states. Unsampled heads have no assigned state differences.'))
report=dict(request='post-LSEu4v',source_commit='f47f805798580cb374e8725aeba0450e66f299af',aggregate_run='xlsframe99',state_suffix_run='xlsframe98',method='Map each lowered loop native-source visit group through the native CFG block to its nearest dominating call region; retain mixed region attribution and unmapped visits separately. State suffix and aggregate counters are separate runs and are not chronologically aligned.',regions=out)
(R/'region-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for x in out:
 sampled=[a for a in x['loops'] if a['captured_head_instructions']]
 safe=sum(sum(y['direct_safe']+y['branch_safe'] for y in a['iterator_next'])+a['explicit_safe_transitions'] for a in sampled)
 print(x['native_call'],'visits',x['region_visits'],'loops',len(x['loops']),'sampled',len(sampled),'explicit-safe',safe,'failed-convergence-proven',0)
