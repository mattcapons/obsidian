from pathlib import Path
import json,re,hashlib
vault=Path('/home/matteo/Documents/obsidian');course=vault/'University/Advanced Algorithms and Parallel Programming';run=vault/'outputs/aapp-transcript-update-2026-11-27'
coverage=json.loads((run/'coverage-map.json').read_text())
omissions=[
 [([7,8,9],'Gather loop is typed and explained; the completed address/ownership scheme is included on page 10.'),
  (list(range(11,19))+[19,21,22],'Gather animation/address highlights are consolidated in the completed page-10 scheme and solved page-20 quiz.'),
  ([27,29,31],'Regular zip/unzip schemes are included with the real/imaginary examples on pages 28 and 32.'),
  ([35,36,37,38,39,41,43],'Scatter code is represented by its exact write-side formula; final ownership/collision diagram and worked quiz are retained on pages 40 and 42.'),
  ([45,46,47,50,51],'Intermediate atomic/merge animation states are consolidated in pages 48 and 52, with permutation and priority independently retained.'),
  ([54,57],'Scatter-to-gather tradeoff and index inversion are explained with the complete PageRank construction on pages 55–60; page 58 contains the histogram/scan/fill scheme.'),
  ([62,63,64,66,67],'Pack animation is consolidated in page 65, unpack in page 68. The page-66 input-label discrepancy is explained in the note.'),
  ([70,72,73,74],'Completed split and unsplit schemes are retained on pages 71 and 75; full correct destination formulas, one-scan derivation and typed trace replace repeated code panels.'),
  ([77,78],'The bin mapping is derived with explicit counts/offsets/destinations next to page 76; multiple-scan and stable-sort implementations are compared in prose.'),
  ([83,85],'Completed expand diagram on page 84 plus full numeric offsets and interval-copy explanation cover the mechanism; scalar CopyOf notation is qualified.'),
  ([88],'The same partition scheme is retained in its final annotated page-89 form.'),
  ([97,98],'Both code layouts are already shown together on page 96; their access-pattern differences and nonstandard array notation are explained beside it.')],
 [([3,6,7],'The completed unit DAG is included on page 5; composition rules and average-parallelism formulas are typed and derived.'),
  ([11,12],'Technology classification and mixed MPI/OpenMP roles are consolidated in prose and linked to the existing foundations chapter; no distinct additional execution scheme.'),
  ([19,20],'Shared-update interleavings are traced in prose; the small design-workflow cartoons duplicate decomposition/fork-join ideas already pictured in pages 14 and 46.'),
  ([25,26,28,29,30],'Lifecycle signatures and the entire exercise ordering are typed; page 27 retains the join timeline. Numerical exercise outcomes are derived from the source code, with its abstraction made explicit.'),
  ([31,32,33,36,37],'Barrier counts and deadlock/condition predicates are explained with typed protocols; page 34 supplies the condition-variable scheme. Code-only panels are not duplicated as images.'),
  ([39,43],'Monte Carlo aggregation and queue polling are explained with precise ownership/completion reasoning beside pages 38 and 42; condition-variable alternative is described.'),
  ([48,49,50,51,52,54,55],'API taxonomy and code-only control examples are consolidated in the concept sections, with page 46 fork/join and page 53 work-sharing schemes. Compiler-to-Pthreads translation remains explicitly schematic.'),
  ([56,58],'All schedule shapes are included in the combined page-59 diagram; page 57 independently preserves the balancing timeline.'),
  ([60,61,62,63,64,65,66,67,68,69],'Construct/code panels become typed syntax, scope/synchronization tables, and explanations. Work-sharing diagrams are already retained on page 53.'),
  ([72,73,74,75,76,77],'Page 70 gives the memory structure and page 71 the two-flag thought experiment; text supplies the at-most-once qualification, correct publication protocol, and flush/volatile limits instead of copying unsafe polling code.')],
 [([6,8,9,10,12,14,15],'Nested work-sharing diagram is retained on page 7 and team hierarchy on pages 5/11; runtime/environment choices and examples are typed.'),
  ([17,19,20],'The integral formula/false-sharing diagram is retained on pages 16/18; corrected loop and reduction code are typed. Generic map/reduce fusion was already pictured in the earlier reduce/scan note.'),
  (list(range(25,30)),'Cancellation animation states are consolidated in the completed page-30 timeline, with event order explained in prose.'),
  ([32,33,36],'List-array preparation and task code are explained and replaced with a readable typed list-task example. The sentence before/after synchronization states are both retained on pages 34 and 35.'),
  ([38,39,40,42],'The full dependency code panel is retained on page 41; stable tokens, data lifetimes, firstprivate captures, sibling constraints and priority hints are explained in typed code/prose beside it.'),
  ([44],'The taskloop directive in this source combines mutually exclusive clauses; the note explicitly corrects it rather than promoting the code as a valid template. Page 45 retains the merged-work timeline.'),
  ([47,49,50,52,53,54,55],'SIMD mechanism is included in page 48, dependence figure in page 51, and thread/lane hierarchy in page 56; exact clause/safety rules and loop restrictions are typed.'),
  ([59],'The vector-call transformation is retained on page 58; uniform/linear/branch clauses are explained next to it instead of duplicating a code-only panel.'),
  ([61,62,64],'Offload architecture and movement are retained on pages 60/63/65; mapping types and corrected initialized parallel-code assumptions are explained in typed tables/code.')]
]
man=json.loads((run/'transcript-manifest.json').read_text())
bydate={t['date_from_filename']:t['file'] for t in man if t['date_from_filename']}
speech=[
 [{'file':'fourth.txt','scope':'Opening gather definition and PRAM discussion; overlaps the next recording.','edition':'current year','physical_pages':list(range(6,23))},
  {'file':bydate['2026-11-17'],'scope':'Gather recap through shifts, scatter, PageRank, pack/grouping, expand, partitioning and AoS/SoA.','edition':'current year','physical_pages':list(range(6,99))}],
 [{'file':bydate['2026-11-19'],'scope':'Work/span, architectures, Pthreads lifecycle/exercise and barrier/mutex introduction.','edition':'current year','physical_pages':list(range(2,33))},
  {'file':bydate['2026-11-24'],'scope':'Mutex details, condition variables, examples, OpenMP through data scope; opening recap overlaps earlier material.','edition':'current year','physical_pages':list(range(33,70))},
  {'file':bydate['2026-11-26'],'scope':'Opening memory-model continuation; introductory recap overlaps earlier constructs.','edition':'current year','physical_pages':list(range(70,78))}],
 [{'file':bydate['2026-11-26'],'scope':'Runtime/nesting, pi/false sharing, weighted DAG, cancellation, tasks through taskwait/taskgroup. Recording ends after this topic.','edition':'current year','physical_pages':list(range(2,37))}]
]
for i,d in enumerate(coverage):
 note=course/'Notes'/d['note'];text=note.read_text()
 headings=set(re.findall(r'^## (.+)$',text,re.M))
 for section in d['sections']:assert section['section'] in headings,section
 d['transcripts']=speech[i]
 d['transcript_mapping_precision']='Content/slide-topic matches, not timestamps or exact per-page audio boundaries.'
 d['awaiting_speech_pages']=list(range(37,66)) if i==2 else []
 d['figure_omissions']=[{'physical_pages':p,'reason':reason} for p,reason in omissions[i]]
 d['figure_review']='Every exported figure inspected on 850-pixel reading proofs; dense pages and weighted DAG arrows additionally checked at full resolution.'
 d['note_sha256']=hashlib.sha256(note.read_bytes()).hexdigest()
 d['status']='source-checked; all supplied slide topics covered; remaining speech boundary disclosed'
(run/'coverage-map.json').write_text(json.dumps(coverage,indent=2)+'\n')
patterns={
 bydate['2026-11-17']:[('gather handoff',r'last time, we started to discuss getter'),('scatter random writes',r'with scatter, we have random write'),('PageRank',r'page rank'),('pack',r'pack pattern'),('split',r'first one is the split'),('AoS/SoA',r'array of structure and structure of arrays')],
 bydate['2026-11-19']:[('average parallelism',r'average parallelism is 1.8'),('process model',r'what is a process'),('thread signature',r'signature of the function'),('atomic-task exercise',r'code that does nothing'),('barrier',r'first construct'),('mutex',r'mutex is a similar concept')],
 bydate['2026-11-24']:[('deadlock',r'possibility to the locker'),('condition variable',r'construct to synchronize'),('Monte Carlo',r'Monte Carlo'),('double buffering',r'double buffering'),('queue waiting',r'this one would be inefficient'),('OpenMP introduction',r'Open MP is composed'),('scheduling',r'static schedule'),('firstprivate',r'Define as first private')],
 bydate['2026-11-26']:[('memory model',r'memory model'),('volatile',r'volatile'),('nested team count',r'three times two'),('integral',r'integral'),('false sharing',r'false sharing'),('weighted DAG',r'Task 1 is 100'),('cancellation',r'problem of cancellation'),('tasking',r'idea is called tasking'),('recording ending',r'other one is task group')]
}
passages=[]
for fn,items in patterns.items():
 text=(course/'Transcripts'/fn).read_text()
 for topic,pattern in items:
  m=re.search(pattern,text,re.I)
  passages.append({'file':fn,'topic':topic,'character_offset':m.start() if m else None,'anchor':text[max(0,m.start()-70):m.start()+180] if m else None,'timing':'character locator only; not a timestamp'})
(run/'transcript-passages.json').write_text(json.dumps(passages,indent=2)+'\n')
urls=sorted(set(u for d in coverage for u in re.findall(r'\]\((https?://[^)]+)\)',(course/'Notes'/d['note']).read_text())))
audit={'cited_accessible_primary_pages':[{'url':u,'access':'opened and read during this run'} for u in urls],
 'inaccessible_exercise_links':['https://colab.research.google.com/drive/19e-2QBftsBi2CNJCPE54Bcy5SLMfQGDL?usp=sharing','https://drive.google.com/file/d/100J_bPBEp5S_5dFJK6qvoh-hk6MPNvfp/view?usp=share_link'],
 'limits':'Linked exercise documents could not be fetched; their unseen content is not reconstructed. No notebook, benchmark or device-code execution.'}
(run/'external-source-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps({'source_pages':sum(d['page_count'] for d in coverage),'figures':sum(len(d['figure_pages']) for d in coverage),'passage_locators':len(passages),'missing_locators':[p['topic'] for p in passages if p['character_offset'] is None],'primary_pages':len(urls)},indent=2))
