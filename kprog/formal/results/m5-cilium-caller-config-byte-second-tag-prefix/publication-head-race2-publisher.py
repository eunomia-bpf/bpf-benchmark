"""Publish owned formal paths while retaining the shared staged changes."""
from pathlib import Path
import difflib,fcntl,json,os,subprocess,sys
root=Path('/workspaces/repository');raw=Path(__file__).parent
phase,message=sys.argv[1:]
paths=json.loads((raw/(phase+'-paths.json')).read_text())
base=['git','-c','pack.threads=1','-c','gc.auto=0','-c','maintenance.auto=false']
shared_env=dict(os.environ);shared_env.pop('GIT_INDEX_FILE',None)
stage_env={**shared_env,'GIT_INDEX_FILE':str(raw/'formal-caller-config-byte-second-tag-prefix.index')}
def git(*args,input=None,staged=False):
 return subprocess.check_output([*base,*args],cwd=root,input=input,
  env=stage_env if staged else shared_env)
def patch(before,after,path,staged,label):
 if before==after:return
 delta=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),
  fromfile='a/'+path,tofile='b/'+path))
 (raw/(phase+'-'+label+'.patch')).write_text(delta)
 git('apply','--cached',input=delta.encode(),staged=staged)
def formal_line(text):
 lines=[line for line in text.splitlines(True) if 'formal：证明迁移 M5–M6。' in line]
 if len(lines)!=1:raise RuntimeError('expected the current owned formal worklist line')
 return lines[0]
todo='kprog/docs/todo.md';root_path='kprog/formal/KProgFormal.lean'
owned_root='import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondTagPrefix\n'
with open('/workspaces/.agent-state/kprog-lanes/locks/git','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 if git('branch','--show-current').strip()!=b'master':raise RuntimeError('formal works on master')
 if (raw/(phase+'-committed.txt')).exists():raise RuntimeError('consume the committed marker and push normally')
 (raw/(phase+'-index-status.txt')).write_bytes(git('status','--short','--branch'))
 (raw/(phase+'-shared-staged-before.patch')).write_bytes(git('diff','--cached','--binary'))
 git('read-tree','HEAD',staged=True)
 head_todo=git('show','HEAD:'+todo).decode()
 owned_line=formal_line((root/todo).read_text())
 projected=head_todo.replace(formal_line(head_todo),owned_line)
 patch(head_todo,projected,todo,True,'commit-todo')
 if phase=='cilium-caller-config-byte-second-tag-prefix-accepted':
  head_root=git('show','HEAD:'+root_path).decode()
  if owned_root not in head_root:
   patch(head_root,head_root+owned_root,root_path,True,'commit-root')
 files=[p for p in paths if p not in [todo,root_path]]
 git('add','--',*files,staged=True)
 actual=git('diff','--cached','--name-only',staged=True).decode().splitlines()
 allowed=set(paths)|({root_path} if phase=='cilium-caller-config-byte-second-tag-prefix-accepted' else set())
 if not actual or not set(actual)<=allowed:raise RuntimeError('inspect actual owned staged paths')
 git('diff','--cached','--check',staged=True)
 print(git('diff','--cached','--stat',staged=True).decode(),flush=True)
 print(git('commit','-m',message,staged=True).decode(),flush=True)
 commit=git('rev-parse','HEAD').decode().strip()
 (raw/(phase+'-committed.txt')).write_text(commit+'\n')
 committed_paths=git('diff-tree','--no-commit-id','--name-only','-r',commit).decode().splitlines()
 if set(committed_paths)!=set(actual):raise RuntimeError('inspect committed paths before publication')
 # Refresh the owned entries in the shared index; retain every peer entry.
 git('add','--',*files)
 indexed_todo=git('show',':'+todo).decode()
 patch(indexed_todo,indexed_todo.replace(formal_line(indexed_todo),owned_line),
  todo,False,'shared-owned-todo')
 if phase=='cilium-caller-config-byte-second-tag-prefix-accepted':
  indexed_root=git('show',':'+root_path).decode()
  if owned_root not in indexed_root:
   patch(indexed_root,indexed_root+owned_root,root_path,False,'shared-owned-root')
 (raw/(phase+'-shared-staged-after.patch')).write_bytes(git('diff','--cached','--binary'))
 print(git('push','origin','master').decode(),flush=True)
 git('merge-base','--is-ancestor',commit,'origin/master')
 (raw/(phase+'-published.txt')).write_text(commit+'\n')
 print('PUSHED',commit,flush=True)
