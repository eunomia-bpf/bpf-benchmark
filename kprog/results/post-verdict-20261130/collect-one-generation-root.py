"""Inspect the saved ARM export and guest root independently, then publish payloads."""
from datetime import datetime, timezone
from pathlib import Path
import fcntl, gzip, hashlib, json, os, subprocess, sys, tarfile
ROOT=Path('/workspaces/repository');HERE=ROOT/'kprog/results/post-verdict-20261130'
DELIVERY=ROOT/'kprog/results/arm64-offstack-20261130'
launch=json.loads(Path(sys.argv[1]).read_text())
RAW=Path(launch['raw'])
QROOT=ROOT/'.cache/qemu-arm64-root';BUNDLE='artifacts/user/native-bpf/arm64/kprog-service'
LIBS=['usr/local/lib/bpfrejit/libnative_loader.so','workspaces/repository/runner/build-arm64-llvmbpf/native_loader/libnative_loader.so']
LINKER_REFRESH='C1' in launch
LINKS=['usr/local/bin/native-link','workspaces/repository/kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'] if LINKER_REFRESH else []
NATIVE='artifacts/user/native-bpf/arm64/';MODULES='artifacts/lib/modules/'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gz(p):
 with gzip.open(p,'rt') as f:return json.load(f)
def scoped(n):return n in LIBS+LINKS or n==NATIVE.rstrip('/') or n.startswith(NATIVE)
def entry(m,digest):return [m.type.decode(),m.mode,m.uid,m.gid,m.linkname,m.size,digest]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_SH)
 d=json.loads((RAW/'result.json').read_text());assert d['pid']==launch['pid'] and d['status']==0
 assert (RAW/'exit-code').read_text().strip()=='0'
 proc=Path('/proc/'+str(launch['pid']))
 assert not proc.exists() or (proc/'stat').read_text().split()[2]=='Z'
 helper_commit=launch.get('helper_commit',launch['source_commit'])
 helper_sha=launch.get('helper_sha256',launch.get('worker_sha256'))
 helper='kprog/results/arm64-offstack-20261130/refresh_post_loader.py'
 assert hashlib.sha256(git('show',helper_commit+':'+helper)).hexdigest()==helper_sha
 expected=gz(RAW/'after-image-files.json.gz');before=gz(RAW/'before-image-files.json.gz')
 assert {n:v for n,v in expected.items() if not scoped(n)}=={n:v for n,v in before.items() if not scoped(n)}
 export=Path(d['export']['path']);assert export.is_file() and not export.is_symlink()
 assert export.stat().st_size==d['export']['bytes'] and sha(export)==d['export']['sha256']
 image=json.loads(subprocess.check_output(['docker','image','inspect','bpf-benchmark/runner-runtime:arm64']))[0]
 assert image['Id']==d['image'] and image['Architecture']=='arm64'
 actual={};saved_markers={};markers=list(json.loads((DELIVERY/'post-loader-refresh-payloads.json').read_text())['loader']['markers'])
 with tarfile.open(export) as outer:
  manifest=json.load(outer.extractfile('manifest.json'));assert len(manifest)==1
  config_bytes=outer.extractfile(manifest[0]['Config']).read();config=json.loads(config_bytes)
  index=json.load(outer.extractfile('index.json'));assert len(index['manifests'])==1
  descriptor=index['manifests'][0];assert descriptor['digest']==d['image']
  oci_bytes=outer.extractfile('blobs/'+d['image'].replace(':','/')).read()
  assert len(oci_bytes)==descriptor['size'] and 'sha256:'+hashlib.sha256(oci_bytes).hexdigest()==d['image']
  oci=json.loads(oci_bytes)
  assert oci['config']['digest']=='sha256:'+hashlib.sha256(config_bytes).hexdigest()
  assert oci['config']['size']==len(config_bytes)
  assert manifest[0]['Config']=='blobs/'+oci['config']['digest'].replace(':','/')
  assert manifest[0]['Layers']==['blobs/'+v['digest'].replace(':','/') for v in oci['layers']]
  for v in oci['layers']:
   f=outer.extractfile('blobs/'+v['digest'].replace(':','/'))
   assert outer.getmember('blobs/'+v['digest'].replace(':','/')).size==v['size'] and 'sha256:'+hashlib.file_digest(f,'sha256').hexdigest()==v['digest']
  assert config['rootfs']['diff_ids']==image['RootFS']['Layers']
  assert config['architecture']=='arm64' and manifest[0]['RepoTags']==['bpf-benchmark/runner-runtime:arm64']
  assert all(config['config'].get(k)==v for k,v in d['original_config'].items())
  for layer in manifest[0]['Layers']:
   with tarfile.open(fileobj=outer.extractfile(layer),mode='r|*') as stream:
    for m in stream:
     name=m.name.removeprefix('./').rstrip('/')
     leaf=name.rsplit('/',1)[-1]
     if leaf.startswith('.wh.'):
      parent=name.rsplit('/',1)[0] if '/' in name else ''
      target=parent+'/'+leaf[4:] if parent else leaf[4:]
      for n in list(actual):
       if (leaf=='.wh..wh..opq' and n.startswith(parent+'/')) or n==target or n.startswith(target+'/'):del actual[n]
      continue
     digest=None
     if m.isfile():
      f=stream.extractfile(m)
      if name in LIBS:
       data=f.read();digest=hashlib.sha256(data).hexdigest();saved_markers[name]={v:v.encode() in data for v in markers}
      else:digest=hashlib.file_digest(f,'sha256').hexdigest()
     actual[name]=entry(m,digest)
 assert actual==expected,dict(missing=list(expected.keys()-actual.keys())[:8],extra=list(actual.keys()-expected.keys())[:8],different=[n for n in actual.keys()&expected.keys() if actual[n]!=expected[n]][:8])
 print('Saved export matched all',len(actual),'recorded filesystem entries',flush=True)
 managed={n:v for n,v in actual.items() if scoped(n)}
 for n,v in managed.items():
  p=QROOT/n;st=p.lstat()
  assert (st.st_mode&0o7777)==v[1] and st.st_uid==v[2] and st.st_gid==v[3],n
  if v[0]=='0':assert p.is_file() and p.stat().st_size==v[5] and sha(p)==v[6],n
  elif v[0]=='5':assert p.is_dir(),n
  elif v[0]=='2':assert p.is_symlink() and os.readlink(p)==v[4],n
  else:raise AssertionError((n,v[0]))
 native={n:v for n,v in actual.items() if n.startswith(NATIVE) and not n.startswith(BUNDLE+'/') and v[0]=='0'}
 assert len(native)==119
 for n,v in native.items():assert sha(QROOT/n)==v[6] and d['native_p_hashes'][n[len(NATIVE):]]==v[6],n
 modules={n:v for n,v in actual.items() if n==MODULES.rstrip('/') or n.startswith(MODULES)}
 for n,v in modules.items():
  if v[0]=='0':assert sha(QROOT/n)==v[6],n
 ko=sum(n.endswith('.ko') and v[0]=='0' for n,v in modules.items());assert ko==787
 frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
 assert all(sha(ROOT/n)==h for n,h in frozen.items())
 revision=d['bundle_source_commit'];assert d['source_commit']==launch['source_commit']
 assert revision==(launch['service_source'] if LINKER_REFRESH else launch['source_commit'])
 for n,h in d['committed_bundle_hashes'].items():assert sha(QROOT/BUNDLE/n)==h==hashlib.sha256(git('show',revision+':'+n)).hexdigest(),n
 service=json.loads((QROOT/BUNDLE/'files.json').read_text());assert len(service)==297
 assert set(service)|{'files.json'}==set(d['service_files'])
 assert all(sha(QROOT/BUNDLE/n)==h for n,h in d['service_files'].items())
 for n in LIBS:assert sha(QROOT/n)==d['library']['sha256'] and all(saved_markers[n].values())
 tool=QROOT/BUNDLE/'packet-bounds'
 with tool.open('rb') as f:header=f.read(20)
 assert int.from_bytes(header[18:20],'little')==183
 boot=Path('/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image');assert sha(boot)=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
 producer_raw=Path(launch.get('native_build_raw','/workspaces/kprog-raw/perf/arm64-offstack-20261130/lse-native-20261130T222058Z'))
 producer=json.loads((producer_raw/'result.json').read_text())
 producer_launch=json.loads((producer_raw/'launch.json').read_text())
 worker='kprog/results/arm64-offstack-20261130/build_lse_native.py'
 assert hashlib.sha256(git('show',producer_launch['worker_commit']+':'+worker)).hexdigest()==producer_launch['worker_sha256']
 assert producer['pid']==producer_launch['pid'] and producer['source_before']==producer_launch['source_sha256_before']
 assert producer['status']==producer['build_status']==0 and (producer_raw/'exit-code').read_text().strip()=='0'
 assert producer['source_before']==producer['source_after']
 assert producer['native_after']==d['native_p_hashes']
 assert (producer['native_after'] if LINKER_REFRESH else producer['native_before'])==d['previous_native_p_hashes']
 assert len(producer['manifests'])==6
 linker_evidence=None
 if LINKER_REFRESH:
  assert d['native_link_build_status']==d['native_link_help_status']==0
  assert d['no_guest_or_emitted_p_execution'] and d['arm64_linker_cli_only']
  assert d['previous_image']==launch['base_image']['id']
  baseline=json.loads(RAW.with_suffix('.accepted-payload.json').read_text())
  assert d['previous_export']=={k:baseline['runtime_export'][k] for k in ['bytes','sha256']}
  assert before.keys()==expected.keys()
  differences=[n for n in before if before[n]!=expected[n]]
  assert set(differences)==set(LINKS),differences
  for n in LINKS:
   path=QROOT/n
   assert sha(path)==d['native_link']['sha256']==actual[n][6]
   assert actual[n][5]==d['native_link']['bytes']
   with path.open('rb') as stream:header=stream.read(20)
   assert header[:4]==b'\x7fELF' and int.from_bytes(header[18:20],'little')==183
   assert before[n][6]==d['native_link_before']['sha256']
  for n,h in d['native_link_sources'].items():
   assert hashlib.sha256(git('show',launch['source_commit']+':'+n)).hexdigest()==h
  for commit in [launch['C1'],launch['C4']]:
   subprocess.run(['git','merge-base','--is-ancestor',commit,launch['source_commit']],cwd=ROOT,check=True)
  linker_evidence=dict(source_commit=launch['source_commit'],source_sha256=d['native_link_sources'],
   C1=launch['C1'],C4=launch['C4'],source_checks=launch['source_checks'],before=d['native_link_before'],
   after=d['native_link'],runtime_copies=LINKS,changed_image_records=differences,build_status=0,cli_help_status=0,
   build_log_sha256=sha(RAW/'native-link-build.log'),help_log_sha256=sha(RAW/'native-link-help.log'),
   scope='Cross-built ARM executable and two saved/root copies, source-bound C1/C4 included. No emitted kernel blob, verifier acceptance or timing demonstrated.')
  # Retain the actual dependency resolution without adding a repository config.
  dependency_lock=ROOT/'kprog/x86/native_lab/native_link/Cargo.lock'
  if dependency_lock.is_file():
   import shutil
   shutil.copy2(dependency_lock,RAW/'native-link-Cargo.lock')
   linker_evidence['cargo_lock_sha256']=sha(RAW/'native-link-Cargo.lock')
  host_archive=RAW/'previous-host-native-link.tar.gz'
  with tarfile.open(host_archive) as t:
   files=[m for m in t if m.isfile()];assert len(files)==1
   assert hashlib.file_digest(t.extractfile(files[0]),'sha256').hexdigest()==d['native_link_before']['sha256']
  linker_evidence['previous_host_tool_archive']=dict(path=str(host_archive),sha256=sha(host_archive),readback_equal=True)
 previous=RAW/'previous-loader-files.tar.gz'
 with tarfile.open(previous) as t:
  previous_records={m.name.removeprefix('./').rstrip('/'):entry(m,hashlib.file_digest(t.extractfile(m),'sha256').hexdigest() if m.isfile() else None) for m in t}
 assert previous_records=={n:v for n,v in before.items() if scoped(n)}
 previous_archive=dict(path=str(previous),bytes=previous.stat().st_size,sha256=sha(previous),records_equal=len(previous_records),readback_equal=True)
 (RAW/'previous-payload-receipt.json').write_text(json.dumps(previous_archive,indent=2)+'\n')
 old_hot={(r['app'],r['object'],r['function']):r for r in producer['hot_before']}
 hot=[]
 for row in producer['hot_after']:
  old=old_hot[row['app'],row['object'],row['function']]
  hot.append(dict(app=row['app'],object=row['object'],function=row['function'],before_object_sha256=old['object_sha256'],after_object_sha256=row['object_sha256'],
   before_instructions=old['instruction_count'],after_instructions=row['instruction_count'],before_atomics=old['atomic_mnemonics'],after_atomics=row['atomic_mnemonics'],
   before_disassembly_sha256=old['disassembly_sha256'],after_disassembly_sha256=row['disassembly_sha256'],target_attributes_after=row['target_attributes']))
 native_evidence=dict(raw=str(producer_raw),worker_commit=producer_launch['worker_commit'],worker_sha256=producer_launch['worker_sha256'],build_log_sha256=sha(producer_raw/'build.log'),result_sha256=sha(producer_raw/'result.json'),lse_flags_commit='f94376e8ed7b80a23e1ef83b88a959c6015f398a',
  native_before_sha256=producer['native_before'],native_after_sha256=producer['native_after'],hot_programs=hot,headlen_check=producer['headlen_check'],
  previous_payload_archive=previous_archive,scope='Installed/root/saved-export native bytes equal the actual all-six ARM build. Hot opcode/embedded-attribute comparison is static code evidence; coordinator check5 then14 supplies runtime acceptance.')
 acceptance=dict(at=datetime.now(timezone.utc).isoformat(),controller=d,launch=launch,regular_saved_export_verified=True,saved_config_matches_image_and_prior=True,saved_filesystem_records_equal=len(actual),typed_root_component_records_equal=len(managed),native_p_files_equal=len(native),module_records_equal=len(modules),kernel_module_ko_equal=ko,frozen_files_equal=len(frozen),committed_bundle_inputs_equal=len(d['committed_bundle_hashes']),source_workspace_wip_preserved=d['retained_workspace_wip_hashes'],native_producer=native_evidence,saved_loader_markers=saved_markers,tool=dict(bytes=tool.stat().st_size,sha256=sha(tool),elf_machine='EM_AARCH64'),scope='Independent saved-tar/config/root/component/native/module/source-cut inspection; no emitted P/guest/B load or timing. Ready for coordinator check5 thenrun14 afterrun13; stock-verifier/safety/performance acceptance remains pending.')
 if LINKER_REFRESH:acceptance['native_link']=linker_evidence
 (DELIVERY/('linker-root-collected.json' if LINKER_REFRESH else 'combined-root-collected.json')).write_text(json.dumps(acceptance,indent=2)+'\n')
 paths=[RAW/n for n in ['result.json','exit-code','build.log','import.log','before-image-files.json.gz','after-image-files.json.gz','previous-payload-receipt.json']]+[Path(sys.argv[1]),Path(launch['outer_log']),Path(__file__)]+[producer_raw/n for n in ['launch.json','result.json','build.log','before-hot.json','after-hot.json','headlen-check.json']]
 if LINKER_REFRESH:
  paths += [RAW/'native-link-build.log',RAW/'native-link-help.log',RAW/'previous-host-native-link.tar.gz',RAW.with_suffix('.accepted-payload.json')]
  if (RAW/'native-link-Cargo.lock').exists():paths.append(RAW/'native-link-Cargo.lock')
 archive=DELIVERY/('linker-root-evidence.tar.gz' if LINKER_REFRESH else 'combined-root-evidence.tar.gz');expected_members={str(p).lstrip('/'):sha(p) for p in paths}
 with tarfile.open(archive,'w:gz') as t:
  for p in paths:t.add(p,arcname=str(p).lstrip('/'))
 with tarfile.open(archive) as t:assert {m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}==expected_members
 archive_info=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=sha(archive),members=len(expected_members),readback_equal=True)
 payload=json.loads((DELIVERY/'post-loader-refresh-payloads.json').read_text())
 payload.update(at=acceptance['at'],order='COORDINATOR2026-11-30T23:17Z' if LINKER_REFRESH else 'COORDINATOR2026-11-30T21:17Z',purpose='One ARM root for check5 and timing14 afterrun13: shared generation/normalization/bounds lowering, headlen guard and all-six native producers using the common f94376e8ed LSE target. Source-pinned service resources retain workspace WIP separately.',runtime_image=dict(tag='bpf-benchmark/runner-runtime:arm64',id=d['image']),runtime_export=dict(d['export'],regular=True),ready_for_coordinator_check=True)
 payload['native_p']=native_evidence
 payload['loader'].update(bytes=d['library']['bytes'],sha256=d['library']['sha256'],markers={v:True for v in markers},saved_tar_copies_markers=saved_markers)
 payload['service'].update(resource_count=297,resource_manifest_sha256=sha(QROOT/BUNDLE/'files.json'),bounds_tool=acceptance['tool'],source_commit=revision,tracked_source_files=202)
 payload['preservation'].update(native_p_stage_files=119,native_p_replaced_files=d['native_p_files_replaced'],refreshed_kernel_modules=787,module_records=len(modules),other_image_records=d['unchanged_image_records'],saved_tar_all_records_equal=len(actual),root_typed_component_records_equal=len(managed),config_unchanged=True,frozen_files_equal=len(frozen))
 for k in list(payload['preservation']):
  if k.startswith('x86_'):del payload['preservation'][k]
 payload['existing_frozen_check']['executor']='Coordinator check5 then timing14 on each Spark after its run13; one guest per machine on CPUs15-19. Existing frozen ARM entries/settings unchanged; the LSE product targets the Spark -cpu host machine.'
 payload['sources'].update(loader_build_commit=d['source_commit'],helper_commit=helper_commit,helper_sha256=helper_sha,working_source_hashes=d['working_source_hashes'],bundle_source_commit=revision,committed_bundle_hashes=d['committed_bundle_hashes'],retained_workspace_wip_hashes=d['retained_workspace_wip_hashes'])
 if LINKER_REFRESH:
  payload.pop('pending_refresh',None)
  payload['native_link']=linker_evidence
  payload['purpose']='C1/C4 ARM native-link refresh on accepted f030 C2+shared-generation+headlen base; P and service source identities preserved. For coordinator check5 then timing14 afterrun13.'
  payload['sources']['native_link_build_commit']=launch['source_commit']
 payload['logs']=dict(raw=str(RAW),committed_archive=archive_info['path'],committed_archive_sha256=archive_info['sha256'],archive_bytes=archive_info['bytes'],readback_equal=True,independent_collector_sha256=sha(Path(__file__)))
 payload['acceptance']=f'Saved export/root independently accepted:{len(actual)} entries,{len(managed)} typed native/service/loader/linker records,297service resources,{len(d["committed_bundle_hashes"])} tracked source resources,119 staged native payload files,{len(modules)} module entries/787KO and{len(frozen)} frozen files. Native hashes and static hot LSE evidence are bound to the actual build. Actual B/runtime/timing acceptance remains pending coordinatorcheck5 then14 afterrun13.'
 (DELIVERY/'post-loader-refresh-payloads.json').write_text(json.dumps(payload,indent=2)+'\n');(RAW/'independent-acceptance.json').write_text(json.dumps(dict(archive=archive_info,summary={k:v for k,v in acceptance.items() if k!='controller'}),indent=2)+'\n')
 print(json.dumps(dict(image=d['image'],export=d['export'],saved_records=len(actual),root_components=len(managed),service_files=len(service),source_cut_files=len(d['committed_bundle_hashes']),native=119,modules=len(modules),ko=ko,frozen=len(frozen),archive=archive_info,payload_ready=True)))
