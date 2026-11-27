from pathlib import Path
import json,hashlib,re
vault=Path('/home/matteo/Documents/obsidian')
course=vault/'University/Advanced Algorithms and Parallel Programming'
run=vault/'outputs/aapp-transcript-update-2026-11-27'
def span(a,b):return list(range(a,b+1))
specs=[
 ('03-Patterns-c.pdf','Parallel Patterns - Data Movement and Layout.md','aapp-h2-data',
  [10,20,24,28,32,40,42,48,49,52,53,55,56,58,59,60,65,68,71,75,76,79,81,84,89,90,92,93,94,96],
  [(1,5,'Overview'),(6,22,'Gather values through an index map'),(23,33,'Exploit regular gathers'),(34,54,'Scatter with an explicit collision rule'),(55,60,'Turn PageRank push into pull'),(61,68,'Pack and unpack with prefix offsets'),(69,79,'Split, unsplit and bin stably'),(80,85,'Fuse filtering and allocate variable output'),(86,90,'Partition the data domain'),(91,98,'Choose a layout for the access pattern')]),
 ('lecture 16 - OpenMP 1.pdf','OpenMP - Foundations and POSIX Threads.md','aapp-h2-omp1',
  [5,8,10,13,14,15,16,24,27,34,38,40,41,42,46,53,57,59,70,71],
  [(1,9,'Analyze work, span and useful parallelism'),(10,18,'Understand the shared process'),(19,21,'Recognize conflicting accesses'),(22,30,'Create threads and manage their lifetimes'),(31,37,'Choose the required synchronization'),(38,43,'Apply synchronization to parallel patterns'),(44,53,'Express teams and divide work with OpenMP'),(54,61,'Schedule loops and independent sections'),(62,69,'Control synchronization and data scope'),(70,77,'Establish visibility with a correct memory protocol'),(78,79,'Overview')]),
 ('lecture 17 - OpenMP 2.pdf','OpenMP - Runtime, Tasks and SIMD.md','aapp-h2-omp2',
  [5,7,11,16,18,21,30,34,35,37,41,43,45,46,48,51,56,57,58,60,63,65],
  [(1,15,'Control teams and nested execution'),(16,20,'Compute an integral without false sharing'),(21,21,'Implement and improve the weighted task graph'),(22,30,'Cancel work cooperatively'),(31,36,'Create tasks and wait for the right completion'),(37,46,'Express pipelines through task dependencies'),(47,59,'Combine thread parallelism and SIMD'),(60,65,'Offload computation and account for transfers'),(66,66,'Overview')])
]
plans=[]
for filename,note,prefix,figures,sections in specs:
    inventory=json.loads((run/'slide-review'/Path(filename).stem/'pages.json').read_text())
    plans.append(dict(deck=filename,note=note,page_count=inventory['page_count'],source_sha256=inventory['source_sha256'],figure_prefix=prefix,figure_folder=Path(note).stem,figure_pages=figures,sections=[dict(physical_pages=span(a,b),section=s) for a,b,s in sections],status='dependency-ordered outline recorded before drafting'))
    assert sorted(p for sec in plans[-1]['sections'] for p in sec['physical_pages'])==span(1,inventory['page_count'])
(run/'coverage-map.json').write_text(json.dumps(plans,indent=2)+'\n')
old=json.loads((vault/'outputs/aapp-second-half-notes-2026-11-14/coverage-map.json').read_text())
print('Old slide hashes:',{d['deck']:hashlib.sha256((course/'Slides'/d['deck']).read_bytes()).hexdigest()==d['source_sha256'] for d in old})
transcripts=[]
for p in sorted((course/'Transcripts').glob('*.txt')):
    t=p.read_text();date=re.search(r'2026(?:-?11-?)(17|19|24|26)',p.name)
    transcripts.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),characters=len(t),date_from_filename=('2026-11-'+date[1]) if date else None,timestamps_in_text=False))
(run/'transcript-manifest.json').write_text(json.dumps(transcripts,indent=2)+'\n')
boundary={'prior_file':'fourth.txt','prior_ending_topic':'Indexed gather definition and ideal PRAM complexity, Patterns C pp.6–22, with overlap in the next recording.','continuation_file':next(t['file'] for t in transcripts if t['date_from_filename']=='2026-11-17'),'continuation_start':'Gather recap, sequential output ownership, and index-driven reads; then shifts, zip/unzip, scatter and subsequent Patterns C topics.','openmp_part_1':{'2026-11-19':'pp.2–32: work/span, architectures, threads, lifecycle, the atomic-task exercise, barrier and mutex introduction','2026-11-24':'pp.33–69: mutex details, condition variables, examples, OpenMP teams/work sharing/data scope','2026-11-26':'pp.70–77: memory model; brief recap overlaps earlier fundamentals'},'openmp_part_2':{'2026-11-26':'pp.2–36: runtime/nesting, integration/false sharing, weighted DAG, cancellation, tasks through taskwait/taskgroup'},'not_yet_narrated':'OpenMP Part 2 pp.37–65: depend/priority, taskloop, second DAG exercise, SIMD and target offloading; cover from slides plus primary specifications and mark as awaiting speech.'}
(run/'continuation-map.json').write_text(json.dumps(boundary,indent=2)+'\n')
print(json.dumps({'new_decks':len(plans),'new_pages':sum(d['page_count'] for d in plans),'planned_figures':sum(len(d['figure_pages']) for d in plans),'transcripts':len(transcripts)},indent=2))
