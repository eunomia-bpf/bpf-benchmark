"""Check the path solver on small independent IR inputs."""
import argparse,json,runpy,sys,tempfile
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--bits-source',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
with tempfile.TemporaryDirectory(prefix='xlsframe51-tests-') as td:
 p=Path(td);(p/'source.json').write_text(json.dumps(dict(defs={},blocks={'60811':[]})));(p/'candidates.json').write_text('{"candidates":[]}')
 sys.argv=['solve-paths.py','--source',str(p/'source.json'),'--bits-source',a.bits_source,'--candidates',str(p/'candidates.json'),'--output',str(p/'unused.json')]
 ns=runpy.run_path(str(Path(__file__).with_name('solve-paths.py')))
 solve=ns['solve'];g=solve.__globals__;results=[]
 def check(name,defs,blocks,path,expected):
  g['D']={v:dict(block=n,operation=s) for v,n,s in defs};g['B']=blocks
  r=solve(path);assert r['status']==expected,(name,r)
  results.append(dict(name=name,status=r['status'],core_edges=r.get('excluded_edge_conjunction')))
 def unary(name,defs,expected='unsat'):
  check(name,defs,{10:['br label %11'],11:['br i1 %cmp, label %12, label %13'],12:[],13:[]},[10,11,12],expected)
 unary('constant phi edge', [('%x',11,'phi i8 [ 6, %10 ], [ 0, %20 ]'),('%cmp',11,'icmp eq i8 %x, 0')])
 assert results[-1]['core_edges']==[(10,11),(11,12)]
 unary('modular i8 add', [('%x',11,'add i8 255, 1'),('%cmp',11,'icmp ne i8 %x, 0')])
 unary('signed comparison', [('%cmp',11,'icmp sgt i8 -1, 0')])
 unary('logical shift', [('%x',11,'lshr i8 128, 7'),('%cmp',11,'icmp ne i8 %x, 1')])
 unary('arithmetic shift', [('%x',11,'ashr i8 -128, 7'),('%cmp',11,'icmp ne i8 %x, -1')])
 unary('zero extension', [('%x',11,'zext i8 -1 to i64'),('%cmp',11,'icmp ne i64 %x, 255')])
 unary('sign extension', [('%x',11,'sext i8 -1 to i64'),('%cmp',11,'icmp ne i64 %x, -1')])
 unary('truncation', [('%x',11,'trunc i64 256 to i8'),('%cmp',11,'icmp ne i8 %x, 0')])
 unary('select and freeze', [('%x',11,'select i1 true, i64 8, i64 9'),('%y',11,'freeze i64 %x'),('%cmp',11,'icmp ne i64 %y, 8')])
 unary('pointer round trip', [('%x',11,'inttoptr i64 8 to ptr'),('%y',11,'ptrtoint ptr %x to i64'),('%cmp',11,'icmp ne i64 %y, 8')])
 unary('missing predecessor overapproximation', [('%x',11,'phi i8 [ 6, %20 ]'),('%cmp',11,'icmp eq i8 %x, 0')], 'sat')
 blocks={10:['br i1 %c1, label %11, label %20'],11:['br i1 %c2, label %12, label %20'],12:[],20:[]}
 defs=[('%x',10,'load volatile i64, ptr %p, align 8'),('%c1',10,'icmp eq i64 %x, 0'),('%c2',11,'icmp ne i64 %x, 0')]
 check('shared scalar correlation',defs,blocks,[10,11,12],'unsat')
 defs.append(('%y',11,'load volatile i64, ptr %p, align 8'));defs[2]=('%c2',11,'icmp ne i64 %y, 0')
 check('independent volatile reads',defs,blocks,[10,11,12],'sat')
 check('repeated blocks remain open',defs,blocks,[10,11,10],'open repeated-block path')
 a.output.write_text(json.dumps(dict(passed=len(results),cases=results),indent=2)+'\n');print('passed',len(results))
