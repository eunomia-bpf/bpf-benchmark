"""Check setup-edge obligations without assuming saved-slot disjointness."""
import runpy,sys,json,hashlib
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2])
sys.argv=['disjoint_proof.py',str(root),str(out)]
f=runpy.run_path(str(Path(__file__).with_name('disjoint_proof.py')),run_name='extent_input')
g=f['g'];by=f['by'];parents=f['parents'];equal=f['equality']
# The predecessor report is retained separately; this report checks each setup edge.
assert parents[0x1f1]=={0x1eb,0x29f},parents[0x1f1]
for pc,args in [(0x334,['QWORD PTR [rsp+0x28]','r12']),(0x1207,['r12','QWORD PTR [rsp+0x28]'])]:
 f['expect'](pc,'mov',args)
save=equal(0x3f,0x334,{'X86_R12':1,'A':-1},{'X86_RAX':1})
assert save['proved']
# Restrict the theorem to paths taking the primary setup edge.
parents[0x1f1].remove(0x29f)
try:
 primary=equal(0x3f,0x15c3,{'X86_R15':1,'A':-1,'#':-144},{'X86_RAX':1})
 assert primary['proved'],primary
finally:parents[0x1f1].add(0x29f)
# Restoring the second setup edge must recover the open proof obligations.
complete=equal(0x3f,0x15c3,{'X86_R15':1,'A':-1,'#':-144},{'X86_RAX':1})
assert not complete['proved']
# A syntactic save definition does not imply preservation across other writes.
restore=equal(0x334,0x1207,{'m-256':1,'A':-1},{'X86_R12':1})
assert not restore['proved']
# Decode the actual fixed frame, rather than assuming an offset convention.
for pc,op,args in [(0x0,'push',['rbp']),(0x1,'push',['r15']),(0x3,'push',['r14']),(0x5,'push',['r13']),(0x7,'push',['r12']),(0x9,'push',['rbx']),(0xa,'sub',['rsp','0xf8'])]:f['expect'](pc,op,args)
frame=6*8+0xf8
assert frame==296
assert f['g']['location'](0x1309,'QWORD PTR [rsp+0x20]')==-264
assert f['g']['location'](0x1207,'QWORD PTR [rsp+0x28]')==-256
for pc,args in [(0x1316,['edi','0x3fff']),(0x15b8,['esi','r10d'])]:f['expect'](pc,'and' if pc==0x1316 else 'mov',args)
# A write stays in its map allocation under the proved primary map-root relation.
end=144+0x3fff+0xffe
assert end==20621 and end<=f['shape']['value_size']==25632
result=dict(native_sha256=f['report']['native_sha256'],frame_bytes=frame,private_slot=[-264,-256],map_save=save,primary_setup_base=primary,all_setup_base=complete,restore_from_save=restore,primary_extent=dict(offset_min=144,offset_max=16527,length_max=4094,end_exclusive_max=end,map_value_size=25632,disjoint=True),all_paths_disjoint=False,reason='Secondary setup restores slot -256 across writes whose disjointness is not established.',mutations=['Reintroducing secondary setup restores open obligations.'],production_transformation=False)
(out/'path-extent.json').write_text(json.dumps(result,indent=2)+'\n')
print('map save',save['proved'],'primary setup',primary['proved'],'all setup',complete['proved'],'restore',restore['proved'],'open restore writes',len(restore['errors']),flush=True)
