import runpy,sys
sys.argv=['kprog/verify/gen.py','/workspaces/kprog-raw/arange123/requests.tsv','/workspaces/kprog-raw/arange123/gen','/var/tmp/kprog-tmp/arange123','2']
runpy.run_path('kprog/verify/gen.py',run_name='__main__')
