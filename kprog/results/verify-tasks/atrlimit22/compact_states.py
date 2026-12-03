import gzip,re,json,sys,collections
out=[]
for p in sys.argv[1:]:
 c=collections.Counter(); snapshots=[]; tagsets=collections.Counter(); indices=[]; bounds=set(); sources=set()
 with gzip.open(p,'rt') as f:
  for n,l in enumerate(f,1):
   if not re.match(r'^121905: \(',l):continue
   c['header_visits_in_retained_tail']+=1
   idx=re.search(r' R7=([^ ]+)',l)
   tags=tuple(re.findall(r'fp-(?:208|216|224|232|240)=([^ ]+)',l));tagsets[tags]+=1
   if idx and idx[1].isdigit(): indices.append(int(idx[1]))
   src=re.search(r' R9=(.*?) R10=',l);src=src[1] if src else ''
   bound=re.search(r'fp-424=(.*?)(?: fp-|\n)',l);bound=bound[1] if bound else ''
   src=re.sub(r'id=\d+,?','',src);bound=re.sub(r'id=\d+,?','',bound)
   sources.add(src);bounds.add(bound)
   if len(snapshots)<4:snapshots.append({'line':n,'index':idx[1] if idx else None,'source':src,'length':bound,'tags':tags})
 out.append({'log':p,'counts':dict(c),'index_min':min(indices),'index_max':max(indices),'distinct_indices':len(set(indices)),'distinct_source_ranges':len(sources),'distinct_length_ranges':len(bounds),'tag_words': [{'words':v,'count':n} for v,n in tagsets.items()],'first_four':snapshots})
print(json.dumps(out,indent=2))
