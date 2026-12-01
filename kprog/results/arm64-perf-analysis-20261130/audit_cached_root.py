#!/usr/bin/env python3
"""Reuse the e91 independent saved-export/root verifier without publishing old payloads."""
from pathlib import Path
base=Path('/workspaces/repository/kprog/results/post-verdict-20261130/collect-one-generation-root.py')
source=base.read_text().split(' producer_raw=Path(',1)[0]
old="markers=list(json.loads((DELIVERY/'post-loader-refresh-payloads.json').read_text())['loader']['markers'])"
new="markers=['kprog-verdict ','b_stock_passed','b_from_cache','/opt/bpf-benchmark/post-b-cache']"
assert source.count(old)==1;source=source.replace(old,new)
source+='''
 gold=json.loads((DELIVERY/'post-loader-refresh-payloads.json').read_text())['native_p']['native_after_sha256']
 assert d['native_p_hashes']==gold and d['previous_native_p_hashes']==gold
 assert d['native_p_files_replaced']==0
 from elftools.elf.elffile import ELFFile
 def binary(path):
  with path.open('rb') as f: machine=ELFFile(f)['e_machine']
  assert machine=='EM_AARCH64'
  return dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path),machine=machine)
 cache_runtime='/opt/bpf-benchmark/post-b-cache'
 assert (QROOT/'opt/bpf-benchmark').is_symlink()
 assert os.readlink(QROOT/'opt/bpf-benchmark')=='/artifacts/user'
 loader_source=(QROOT/BUNDLE/'kprog/libnativeloader/src/native_loader.cpp').read_text()
 assert 'const std::filesystem::path cache = "'+cache_runtime+'";' in loader_source
 assert 'std::filesystem::create_directories(cache);' in loader_source
 report=dict(status=0,source=d['source_commit'],image=d['image'],export=d['export'],
  saved_filesystem_records=len(actual),root_component_records=len(managed),native_p_equal_to_e91=len(gold),
  frozen_files=len(frozen),module_ko_files=ko,service_resource_count=len(service),
  committed_service_sources=len(d['committed_bundle_hashes']),
  retained_workspace_wip=d['retained_workspace_wip_hashes'],
  loader=binary(QROOT/LIBS[0]),native_link=binary(QROOT/LINKS[0]),bounds=binary(tool),
  service_hashes=d['service_files'],cache=dict(runtime=cache_runtime,
   persistent_9p_projection=str(QROOT/'artifacts/user/post-b-cache'),
   compiled_literal_present=True,create_directories_in_loader=True,
   scope='Saved-path/source check; guest loader execution is the coordinator check.'),
  scope='Independent regular-export OCI/filesystem/root readback; no guest/timing or stock-verifier load.')
 (ROOT/'kprog/results/arm64-perf-analysis-20261130/root-build-verified.json').write_text(json.dumps(report,indent=2)+'\\n')
 print(json.dumps({k:v for k,v in report.items() if k not in ['service_hashes','retained_workspace_wip']},indent=2))
'''
exec(compile(source,str(base),'exec'))
