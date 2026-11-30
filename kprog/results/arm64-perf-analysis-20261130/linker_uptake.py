#!/usr/bin/env python3
"""Join published linker receipts and committed uptake sources; execute no tools/P."""
from pathlib import Path
import csv, hashlib, json, subprocess
OUT = Path(__file__).resolve().parent
BASE = 'kprog/results/arm64-offstack-20261130/'
def get(ref,path):
    return subprocess.check_output(['git','show',ref + ':' + path],stdin=subprocess.DEVNULL)
def sha(data): return hashlib.sha256(data).hexdigest()
ref = subprocess.check_output(['git','rev-parse','f07e66a717^{commit}'],stdin=subprocess.DEVNULL,text=True).strip()
previous = json.loads(get('016104dc8ab42951b9dd84db29dfd009d1a11773',BASE+'post-loader-refresh-payloads.json'))
payload_bytes = get(ref,BASE+'post-loader-refresh-payloads.json'); payload = json.loads(payload_bytes)
collected_bytes = get(ref,BASE+'linker-root-collected.json'); collected = json.loads(collected_bytes)
link = payload['native_link']; source = link['source_commit']; service = payload['service']['source_commit']
if link != collected['native_link']: raise ValueError('published payload and collector linker records differ')
if payload['native_p']['native_after_sha256'] != previous['native_p']['native_after_sha256']:
    raise ValueError('C1/C4 refresh changed producer P identities')
if set(link['runtime_copies']) != set(link['changed_image_records']):
    raise ValueError('reported refresh changes include other image paths')
for path,digest in link['source_sha256'].items():
    if sha(get(source,path)) != digest: raise ValueError('build-source hash differs from committed source: '+path)
main = 'kprog/x86/native_lab/native_link/src/main.rs'
if get(source,main) != get(link['C1'],main): raise ValueError('compiled main differs from reviewed C1 source')
rows=[]
def add(name,commit,path,evidence,boundary,first='',last='',data=None):
    data = get(commit,path) if data is None else data
    rows.append(dict(record=name,git_commit=commit,path=path,file_sha256=sha(data),line_start=first,line_end=last,evidence=evidence,boundary=boundary))
add('packaged_linker',ref,BASE+'post-loader-refresh-payloads.json',
    json.dumps(dict(image=payload['runtime_image']['id'],source=source,before=link['before'],after=link['after'],runtime_copies=link['runtime_copies'],build_status=link['build_status'],help_status=link['cli_help_status']),sort_keys=True),
    'PERF published build/saved-artifact receipt; no image/tool/root inspection or executable validation by this reader',data=payload_bytes)
add('collector',ref,BASE+'linker-root-collected.json',
    json.dumps({k:collected[k] for k in ('native_p_files_equal','saved_filesystem_records_equal','typed_root_component_records_equal','module_records_equal','kernel_module_ko_equal','frozen_files_equal','committed_bundle_inputs_equal')},sort_keys=True),
    'Collector report only; no emitted kernel P, B verdict or timing evidence',data=collected_bytes)
add('C1_compiled_source',source,main,'Published main hash equals reviewed aa078 source; ARM is_entry&&!proof_mode gate at2337, higher-save planner at1990',
    'Compiled tool inclusion does not establish four/67 candidate NOP positions in final P',1988,2065)
add('C4_compiled_source',source,main,'Final MOV remains proof-only; kernel return target is blob end',
    'Compiled tool inclusion does not establish per-program emitted return bytes',2858,2864)
blocks=[
 ('fresh_service_request','kprog/trusted_service.py',183,227,'New TemporaryDirectory per request; source-identities.json SHA256-hashes args.native_link; specialize uses that same argument','Future request archive needed to identify actual tool and inputs'),
 ('service_loader_argument','kprog/trusted_service.py',158,180,'Service passes args.native_link with candidate native/proof/simulator paths to loader','Source argument flow, not observed run argv'),
 ('ARM_proof_stage','kprog/arm64/trusted_specializer.py',46,69,'Fresh request.native.o; native-link --mode proof --preserve-entry-abi','C1 extra trimming not enabled in proof mode; final kernel-mode stage must be examined'),
 ('tool_resolution','kprog/libnativeloader/src/native_loader_trusted.cpp',1078,1098,'CLI override, then BPFREJIT_NATIVE_LINK_BINARY, then /usr/local/bin/native-link','Overrides are supported; actual runtime selection remains a receipt question'),
 ('shared_identity_helper','kprog/libnativeloader/src/native_loader.cpp',1012,1029,'Cache identity uses label/path/file_size/mtime, not executable SHA256','Current refresh changes size2761312->2759728; arbitrary same-size/same-mtime replacement is not ruled out'),
 ('trusted_identity_import','kprog/libnativeloader/src/native_loader_trusted.cpp',432,445,'Trusted loader imports internal::hash_file_identity','Connects trusted cache calls to shared helper definition'),
 ('kernel_cache_key','kprog/libnativeloader/src/native_loader_trusted.cpp',2128,2146,'Key includes native ELF contents and linker file identity','Key input changes for this packaged replacement; no observed lookup/cache miss asserted'),
 ('entry_proof_cache','kprog/libnativeloader/src/native_loader_entry_data.hpp',60,81,'Entry-proof key also includes linker file identity and native ELF contents','No blanket flush needed from this source evidence; no warm-cache execution performed'),
 ('trusted_kernel_invocation','kprog/libnativeloader/src/native_loader_trusted.cpp',2206,2251,'Prepared trusted/entry proof copied, then native-link --input proof --mode kernel with link plan','This is the C1/C4 activation stage; actual proof and blob bytes remain absent'),
 ('request_kernel_cache','kprog/libnativeloader/src/native_loader_trusted.cpp',2301,2336,'Trusted proof uses its parent/kernel-link cache; miss invokes current selected linker','Fresh request directory scopes service cache; no runtime branch or emitted artifact observed'),
]
for name,path,first,last,evidence,boundary in blocks: add(name,service,path,evidence,boundary,first,last)
with (OUT/'linker-uptake-sources.tsv').open('w') as f:
    writer=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(rows)
print('PUBLISHED',ref,'tool',link['after']['sha256'],'source main matches reviewed C1; all',len(link['source_sha256']),'recorded linker source hashes match')
print('PRESERVED',len(payload['native_p']['native_after_sha256']),'P identities; changed paths',len(link['changed_image_records']))
print('TABLE',len(rows),'receipt/source records; no tool, P, cache or image executed')
