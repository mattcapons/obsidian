from pathlib import Path
import json,re,hashlib

vault=Path('/home/matteo/Documents/obsidian')
course=vault/'University/Advanced Algorithms and Parallel Programming'
run=vault/'outputs/aapp-second-half-notes-2026-11-14'
coverage=json.loads((run/'coverage-map.json').read_text())
omissions=[
    [([6], 'The crossed-out automatic route repeats page 3; the failure is explained with the aliasing figure on page 5.'),
     ([16], 'The restrict code is explained in prose, including the language contract, beside the pointer example; another whole-slide code image would repeat it.'),
     (list(range(20,25))+list(range(27,41)), 'Language catalogues, architecture/support tables, and technology combinations are consolidated in the chapter tables and prose; historical details are qualified.')],
    [([24,25], 'Fibonacci source code is explained with an explicit wrapper-versus-recursion qualification and a typed iterative algorithm.'),
     ([26], 'The same recursion tree is included in its more informative colored state on page 27.'),
     ([29,30], 'The final collapsed graph is included on page 28; the sequential algorithm and its invariant are written out in the same section.')],
    [([5,6,9,10], 'Small scalar conflict examples are represented by the typed RAW/WAR/WAW comparison and the combined dependency graph on page 11.'),
     ([12], 'Renaming is explained with a complete typed version trace; the retained-flow limitation is shown in page 11.'),
     ([17], 'The expanded independent-loop allocation is explained numerically beside the representative iteration-space diagram on page 16.'),
     ([19,20,21], 'Related loop variants are analyzed in prose, including purity and ten true-dependence chains, beside the distinct source schematics on pages 18 and 22.'),
     ([23,24], 'The two nested-loop arrangements are compared in a typed table with the actual recurrence and row-major locality conditions.'),
     ([43,44,45], 'Intermediate serial/parallel timeline states are consolidated in the complete comparison on page 46.'),
     ([50], 'The doubling example repeats the already included map example on page 41; array-return notation is explicitly qualified.'),
     ([61,63], 'The scalar and intermediate six-worker SAXPY states repeat the table shown with one-column and six-column groups on pages 62 and 64; arithmetic corrections apply to all repeated states.'),
     (list(range(65,70)), 'Source-code implementations are explained as domain/body organizations; typed OpenMP and corrected OpenCL examples retain readable code rather than duplicate screenshots.')],
    [([10,12], 'Empty/intermediate animation states are consolidated in completed serial and tree traces on pages 11 and 13.'),
     ([17], 'The boost-pad image is a motivational game illustration, not an additional algorithmic scheme; its directional-projection point is explained beside the dot-product formula on page 16.'),
     ([23], 'The uncompleted maximum-scan state is consolidated in the completed comparison on page 24.'),
     ([25,27], 'The final tiled scan and fusion schemes are retained on pages 26 and 28.')]
]
speech=[
    [('first.txt','previous edition',None,'Whole curated excerpt: introduction through Halide; jointly with second.txt replaces one missing current-year recording.')],
    [('second.txt','previous edition',None,'Whole curated excerpt: design and PCAM through profiling; jointly with first.txt replaces one missing current-year recording.')],
    [('third.txt','current year',[4,52],'Dependencies through unary/n-ary map; title/outline pages do not require separate speech.'),('fourth.txt','current year',[53,70],'Opening continuation: map fusion, related patterns, and SAXPY.')],
    [('fourth.txt','current year',[4,28],'After the collective-pattern introduction: core reduce/scan, numerical behavior, tiling, and fusion. Not every numeric step or application is narrated.')]
]
heading_fixes={'Compare tradeoffs and combine technologies':'Choose a programming model and infrastructure','Sources':'Overview'}
for idx,deck in enumerate(coverage):
    note=(course/'Notes'/deck['note']).read_text()
    headings=set(re.findall(r'^#{1,3} (.+)$',note,re.M))
    for entry in deck['sections']:
        if entry['section'] not in headings:
            entry['section']=heading_fixes.get(entry['section'],entry['section'])
            if idx==1 and entry['section']=='Overview': entry['section']='Overview and design roadmap'
        assert entry['section'] in headings,entry
        if entry['physical_pages']==[42] or (idx==1 and entry['physical_pages']==[33]):
            entry['role']='Reference/credit page; source provenance, no separate technical topic.'
    inventory=json.loads((run/'slide-review'/Path(deck['deck']).stem/'pages.json').read_text())
    pages=[p for s in deck['sections'] for p in s['physical_pages']]
    assert sorted(pages)==list(range(1,inventory['page_count']+1))
    deck['page_count']=inventory['page_count']
    deck['status']='source-checked: all supplied slide topics covered; speech provenance and source gaps disclosed'
    deck['transcripts']=[dict(file=f,edition=e,approximate_physical_page_range=p,scope=s,timestamps_available=False) for f,e,p,s in speech[idx]]
    deck['figure_omissions']=[dict(physical_pages=p,reason=r) for p,r in omissions[idx]]
    deck['figure_inspection']='All exported figures decoded and visually inspected on 850-pixel-wide reading proofs; whole-slide exports preserve the full page.'
    deck['note_sha256']=hashlib.sha256((course/'Notes'/deck['note']).read_bytes()).hexdigest()
coverage[3]['source_gaps']=['Sorting is outline-only; no developed sorting slides are supplied.','The application list is not developed in available speech.','Final indexed gather is a labelled transcript extension without corresponding supplied slides.']
(run/'coverage-map.json').write_text(json.dumps(coverage,indent=2)+'\n')

patterns={
 'first.txt':[('automatic parallelization',r'automatic'),('pointer aliasing',r'pointer'),('restrict',r'restrict'),('buffering',r'buffer'),('Halide (ASR: LIDE)',r'LIDE have been')],
 'second.txt':[('PCAM roadmap',r'partitioning'),('producer/consumer storage',r'buffer'),('agglomeration',r'agglomeration'),('Fibonacci',r'Fibonacci'),('profiling',r'profil')],
 'third.txt':[('independence',r'independent operations'),('dependence analysis',r'dependen'),('pure functions',r'pure function'),('map',r'map pattern')],
 'fourth.txt':[('map continuation',r'last time, we introduced the map'),('fusion',r'fusion'),('SAXPY (spoken formula)',r'y equals ax plus y'),('associativity',r'need to be associative'),('commutativity',r'commutative property'),('scan',r'inclusive scan'),('energy/work qualification',r'energy spent'),('indexed gather extension',r"Let's start with the gather")]
}
passages=[]
for fn,items in patterns.items():
    text=(course/'Transcripts'/fn).read_text()
    for topic,pattern in items:
        match=re.search(pattern,text,re.I)
        passages.append({'file':fn,'topic':topic,'character_offset':match.start() if match else None,'anchor':text[max(0,match.start()-60):match.start()+180] if match else None,'method':'content locator, not a timestamp'})
(run/'transcript-passages.json').write_text(json.dumps(passages,indent=2)+'\n')
print(json.dumps({'decks':len(coverage),'pages':sum(d['page_count'] for d in coverage),'figures':sum(len(d['figure_pages']) for d in coverage),'passage_locators':len(passages),'missing_locators':[p['topic'] for p in passages if p['character_offset'] is None]}))
