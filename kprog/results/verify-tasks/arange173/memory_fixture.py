import json,resource,sys,time
from test_frame_webs_sparse import dense
from frame_webs import frame_web_interference
count=10000
blocks={0:dict(lines=['']*(count*6),successors=[])}
parents={0:set()};rewritten={}
for i in range(count*3):
 w=i%count
 rewritten[0,2*i]=(w,True,0,8)
 rewritten[0,2*i+1]=(w,False,0,8)
started=time.monotonic()
result=dense(blocks,rewritten,[8]*count) if sys.argv[1]=='dense' else frame_web_interference(blocks,parents,rewritten,count)
print(json.dumps(dict(implementation=sys.argv[1],webs=count,effects=len(rewritten),peak_bytes=result[1],edges=sum(n.bit_count() for n in result[0]),max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,seconds=round(time.monotonic()-started,3))))
