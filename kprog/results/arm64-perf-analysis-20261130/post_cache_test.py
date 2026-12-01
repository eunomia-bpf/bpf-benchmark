#!/usr/bin/env python3
"""Offline cache tests; fake producer files are not B/verifier acceptance evidence."""
import contextlib,copy,importlib.util,io,json,multiprocessing,os,sys,tempfile,unittest
from pathlib import Path
from unittest import mock
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'kprog'))
spec=importlib.util.spec_from_file_location('post_cache_service',ROOT/'kprog/trusted_service.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
CONTEXT=dict(version=1,prog_type=6,maps=[dict(name='map',map_type=1,key_size=4,value_size=8,max_entries=16,map_flags=0,value_offset=None)],globals={'const':'0102'})

class CacheTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(dir='/var/tmp/kprog-tmp/armperf');self.root=Path(self.tmp.name);self.cache=self.root/'cache';self.calls=self.root/'calls'
  parent=self
  class Producer:
   @staticmethod
   def specialize(native,entry,context,output,linker):
    with parent.calls.open('a') as f:f.write(native.decode()+'\n')
    assert not output.exists(),'producer contract: output directory must be absent'
    if native==b'early':raise RuntimeError('fails before creating the output directory')
    output.mkdir(mode=0o700)
    if native==b'fail':
     (output/'commands.jsonl').write_text('compiler stderr: known failure\n')
     (output/'large-partial').write_bytes(b'x'*4096)
     raise RuntimeError('known generation failure')
    (output/'B.o').write_bytes(native+b'-B');(output/'P.proof.o').write_bytes(native+b'-proof')
    artifacts=dict(simulator_object=str(output/'B.o'),native_proof_object=str(output/'P.proof.o'),simulator_program='fake_B',simulator_frontend={'path':str(output/'B.o')})
    (output/'artifacts.json').write_text(json.dumps(artifacts));return artifacts
  self.patch=mock.patch.object(service,'adapter',return_value=Producer);self.patch.start()
 def tearDown(self):self.patch.stop();self.tmp.cleanup()
 def load(self,name,native=b'P',context=None):
  output=self.root/name/'generated';output.parent.mkdir()
  result=service.cached_post(2,native,'entry',context or CONTEXT,{'generator':'v1'},output,Path('linker'),self.cache)
  return result,output
 def test_hit_miss_failure_and_private_copy(self):
  miss,out=self.load('first');hit,other=self.load('second')
  self.assertEqual((miss['cache'],hit['cache']),('miss','hit'));self.assertEqual(self.calls.read_text().splitlines(),['P'])
  artifacts=json.loads((other/'artifacts.json').read_text());self.assertEqual(artifacts['simulator_object'],str(other/'B.o'))
  self.assertEqual(artifacts['simulator_frontend']['path'],str(other/'B.o'))
  self.assertEqual((other/'P.proof.o').read_bytes(),b'P-proof');(out/'B.o').write_bytes(b'changed-private-copy')
  self.assertEqual((other/'B.o').read_bytes(),b'P-B')
  failed,_=self.load('failed',b'fail');again,_=self.load('failure-hit',b'fail')
  self.assertEqual((failed['cache'],again['cache']),('miss','hit'));self.assertEqual(failed['error'],again['error'])
  self.assertIn('compiler stderr: known failure',again['error']);self.assertEqual(self.calls.read_text().splitlines(),['P','fail'])
  self.assertEqual(list((self.cache/failed['key']/'generated').iterdir()),[])
  early,out=self.load('early',b'early');self.assertIn('fails before creating',early['error']);self.assertEqual(list(out.iterdir()),[])
 def test_symlinked_cache_directory(self):
  # The guest root reaches the cache through a symlink while the producer writes resolved paths.
  real=self.root/'real-user';real.mkdir();link=self.root/'link-user';link.symlink_to(real)
  cache=link/'post-b-cache'
  def produce(native,entry,context,output,linker):
   output.mkdir(mode=0o700);resolved=Path(os.path.realpath(output))
   (output/'B.o').write_bytes(b'B');(output/'P.proof.o').write_bytes(b'proof')
   (output/'artifacts.json').write_text(json.dumps(dict(simulator_object=str(resolved/'B.o'),native_proof_object=str(resolved/'P.proof.o'),simulator_frontend={'path':str(resolved/'B.o')})))
  with mock.patch.object(service,'adapter',return_value=mock.Mock(specialize=produce)):
   outputs=[]
   for name in ('miss','hit'):
    out=self.root/name/'generated';out.parent.mkdir();record=service.cached_post(2,b'P','entry',CONTEXT,{'generator':'v1'},out,Path('linker'),cache)
    outputs.append((record,out))
    artifacts=json.loads((out/'artifacts.json').read_text())
    for value in (artifacts['simulator_object'],artifacts['native_proof_object'],artifacts['simulator_frontend']['path']):
     self.assertTrue(value.startswith(str(out)+'/'),value);self.assertTrue(Path(value).is_file())
   self.assertEqual([r['cache'] for r,_ in outputs],['miss','hit'])
   # Entries cached before origin_real existed still relocate (symlink-form origin, resolved artifact paths).
   key=outputs[0][0]['key'];entry=cache/key/'result.json';data=json.loads(entry.read_text());del data['origin_real']
   data['origin']=data['origin'].replace(str(real),str(link));entry.write_text(json.dumps(data))
   (cache/key/'generated/artifacts.json').write_text(json.dumps(dict(simulator_object=data['origin'].replace(str(link),str(real))+'/B.o',native_proof_object=data['origin'].replace(str(link),str(real))+'/P.proof.o',simulator_frontend={'path':data['origin'].replace(str(link),str(real))+'/B.o'})))
   out=self.root/'legacy'/'generated';out.parent.mkdir();service.cached_post(2,b'P','entry',CONTEXT,{'generator':'v1'},out,Path('linker'),cache)
   for value in json.loads((out/'artifacts.json').read_text()).values():
    self.assertTrue((value['path'] if isinstance(value,dict) else value).startswith(str(out)+'/'))
 def test_generate_post_protocol_rebinds_without_live_ids_in_key(self):
  native=self.root/'native.o';native.write_bytes(b'P');metadata=self.root/'metadata.json'
  envelope=copy.deepcopy(CONTEXT);envelope['maps'].append(dict(envelope['maps'][0],name='second',map_id=1))
  with mock.patch.object(service,'source_identities',return_value={'generator':'v1'}),mock.patch.object(service,'packet_bounds_compiler',return_value=Path('bounds')):
   records=[]
   for i in range(2):
    if i:envelope['maps'].reverse();envelope['maps'][0]['map_id']=999
    metadata.write_text(json.dumps(envelope));output=self.root/('cli-'+str(i))/'generated';output.parent.mkdir()
    with contextlib.redirect_stdout(io.StringIO()):service.generate_post(['2',str(native),'entry',str(metadata),str(output),'linker',str(self.cache)])
    records.append(json.loads((output.parent/'cache.json').read_text()))
   self.assertEqual([r['cache'] for r in records],['miss','hit']);self.assertEqual(records[0]['key'],records[1]['key'])
   self.assertEqual(len(self.calls.read_text().splitlines()),1)
 def test_every_key_input_and_normalization(self):
  context=service.normalize(CONTEXT);identities={x:'v1' for x in ['generator','linker','compiler','service','target_btf']}
  key=lambda **kw:service.post_cache_key(**dict(dict(arch=2,native=b'P',entry='entry',context=context,identities=identities),**kw))
  base=key()
  for change in [dict(arch=1),dict(native=b'other P'),dict(entry='other entry')]:self.assertNotEqual(base,key(**change))
  for field in ['prog_type','kernel_kfunc_context','globals']:
   changed=copy.deepcopy(context);changed[field]={'const':'03'} if field=='globals' else (True if field=='kernel_kfunc_context' else 5)
   self.assertNotEqual(base,key(context=changed),field)
  for field in CONTEXT['maps'][0]:
   changed=copy.deepcopy(context);changed['maps'][0][field]='other' if field=='name' else (0 if field=='value_offset' else changed['maps'][0][field]+1)
   self.assertNotEqual(base,key(context=changed),field)
  for source in identities:
   changed=dict(identities);changed[source]='v2';self.assertNotEqual(base,key(identities=changed),source)
  envelope=copy.deepcopy(CONTEXT);envelope['maps'][0]['map_id']=99
  self.assertEqual(context,service.normalize(envelope))
 def test_source_identity_hashes(self):
  relative=['kprog/trusted_service.py','kprog/trusted_generation.py','kprog/arm64/trusted_specializer.py','kprog/libnativeloader/src/native_loader.cpp','kinsn/module/include/native_lab_trusted_wire.h','kprog/x86/packet_bounds_ir.cpp','kprog/stock-path/bin/clang','kprog/stock-path/include/stock_native_input.h','kprog/arm64/arm64_sim.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py','kprog/x86/micro-prog/inline_array.py','kprog/formal/generated/abi_load.h','vendor/libbpf/src/bpf_helpers.h','kinsn/module/include/native_lab_input.h','linker','loader','bounds','compiler','btf']
  for name in relative:
   p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(name)
  env=dict(CLANG=str(self.root/'compiler'),KPROG_REAL_CLANG=str(self.root/'compiler'),KPROG_KERNEL_BTF=str(self.root/'btf'),KPROG_ARM64_SYSROOT='',KPROG_TRUSTED_COMPILE_STATE='')
  with mock.patch.object(service,'ROOT',self.root),mock.patch.object(service,'__file__',str(self.root/'kprog/trusted_service.py')),mock.patch.dict(os.environ,env):
   get=lambda:service.source_identities(2,self.root/'linker',self.root/'loader',self.root/'bounds')
   baseline=get()
   for name in relative:
    p=self.root/name;old=p.read_text();p.write_text(old+' changed');self.assertNotEqual(baseline,get(),name);p.write_text(old)
   with mock.patch.dict(os.environ,{'KPROG_ARM64_SYSROOT':'other-sysroot'}):self.assertNotEqual(baseline,get())
   broker=self.root/'broker';broker.mkdir();(broker/'ready.json').write_text(json.dumps({'compiler_sha256':'broker-compiler'}))
   with mock.patch.dict(os.environ,{'KPROG_TRUSTED_COMPILE_STATE':str(broker)}):self.assertNotEqual(baseline,get())
 def test_concurrent_writers(self):
  ctx=multiprocessing.get_context('fork');start=ctx.Event()
  def child(i):
   start.wait();self.load('parallel-'+str(i))
  processes=[ctx.Process(target=child,args=(i,)) for i in range(6)]
  try:
   for p in processes:p.start()
   start.set()
   for p in processes:p.join(20);self.assertEqual(p.exitcode,0)
  finally:
   for p in processes:
    if p.is_alive():p.terminate();p.join()
  records=[json.loads((self.root/('parallel-'+str(i))/'cache.json').read_text()) for i in range(6)]
  self.assertEqual(sum(r['cache']=='miss' for r in records),1);self.assertEqual(len(self.calls.read_text().splitlines()),1)
  self.assertFalse(list(self.cache.glob('.build-*')))
  for i in range(6):self.assertEqual((self.root/('parallel-'+str(i))/'generated/B.o').read_bytes(),b'P-B')
 def test_eviction_preserves_private_copy(self):
  with mock.patch.object(service,'POST_CACHE_BYTES',1):
   first,out=self.load('old');second,_=self.load('new',b'other')
  self.assertFalse((self.cache/first['key']).exists());self.assertTrue((self.cache/second['key']).exists());self.assertEqual((out/'B.o').read_bytes(),b'P-B')

if __name__=='__main__':unittest.main(verbosity=2)
