from pathlib import Path
import fcntl,subprocess,os,json,hashlib,datetime
root=Path('/workspaces/repository');r=Path(__file__).parent;phase='provider-initializers-flags-operands-repair-20261130'
idx=Path('/workspaces/.agent-state/kprog-lanes/formal/private-initializers-flags-operands-repair-20261130.index');receipt=r/(phase+'-publication.json')
assert not idx.exists() and not receipt.exists()
paths=json.loads((r/(phase+'-paths.json')).read_text());env=dict(os.environ);env.pop('GIT_INDEX_FILE',None);priv={**env,'GIT_INDEX_FILE':str(idx)}
def git(*args,p=False):return subprocess.check_output(['git','-c','pack.threads=1','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=root,env=priv if p else env)
with open('/workspaces/.agent-state/kprog-lanes/locks/git','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX);assert git('branch','--show-current').strip()==b'master'
 (r/(phase+'-status.txt')).write_bytes(git('status','--short','--branch','--untracked-files=no'))
 before=git('diff','--cached','--binary');(r/(phase+'-shared-before.patch')).write_bytes(before)
 git('read-tree','HEAD',p=True);git('add','--',*paths,p=True);actual=git('diff','--cached','--name-only',p=True).decode().splitlines();assert set(actual)==set(paths)
 git('diff','--cached','--check',p=True);print(git('diff','--cached','--stat',p=True).decode(),flush=True)
 print(git('commit','-m','Bind initializer and flag operand proofs to current export',p=True).decode(),flush=True)
 commit=git('rev-parse','HEAD').decode().strip();(r/(phase+'-committed.txt')).write_text(commit+'\n')
 git('add','--',*paths);after=git('diff','--cached','--binary');(r/(phase+'-shared-after.patch')).write_bytes(after);assert before==after
 print(git('push','origin','master').decode(),flush=True);git('merge-base','--is-ancestor',commit,'origin/master')
 for p in paths:assert git('show',commit+':'+p)==git('show',':'+p)==(root/p).read_bytes()
 assert git('diff','--cached',commit,p=True)==b''
 shared=hashlib.sha256((root/'.git/index').read_bytes()).hexdigest();idx.unlink();assert hashlib.sha256((root/'.git/index').read_bytes()).hexdigest()==shared
 receipt.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':commit,'paths':actual,'pushed_ancestor':True,'owned_HEAD_index_work_equal':True,'shared_staged_equal':True,'private_index_removed':True,'shared_index_unchanged_during_cleanup':True},indent=2)+'\n');print(receipt.read_text(),flush=True)
