from pathlib import Path
from collections import defaultdict
from urllib.parse import unquote,urlsplit
import hashlib,json,re,sys
import pymupdf as fitz
import yaml

vault=Path('/home/matteo/Documents/obsidian')
course=vault/'University/Advanced Algorithms and Parallel Programming'
run=vault/'outputs/aapp-transcript-update-2026-11-27'
coverage=json.loads((run/'coverage-map.json').read_text())
targets=sorted((course/'Notes').glob('*.md'))+[course/n for n in ['AAPP Index.md','Course Workflow.md','Study Configuration.md']]
files=[p for p in vault.rglob('*') if p.is_file() and not any(x in p.relative_to(vault).parts for x in ['.git','.obsidian','outputs','.agents','.codex'])]
byname=defaultdict(list)
for p in files:
    byname[p.name].append(p)
    if p.suffix=='.md': byname[p.stem].append(p)
errors=[]
counts=defaultdict(int)
refs=[]
cache={}
def body(text):
    return re.sub(r'^([`~]{3,}).*?^\1\s*$', '',text,flags=re.S|re.M)
def headings(p):
    if p not in cache:
        text=body(p.read_text())
        cache[p]=(set(re.findall(r'^#{1,6}\s+(.+?)\s*#*$',text,re.M)),set(re.findall(r'\^([\w-]+)\s*$',text,re.M)))
    return cache[p]
def resolve(t,source):
    if not t:return source
    for base in [source.parent,vault]:
        for name in [t,t+'.md']:
            p=base/name
            if p.is_file():return p
    candidates=list(set(byname.get(t,[])+byname.get(Path(t).name,[])))
    if '/' in t:
        candidates=[p for p in candidates if p.relative_to(vault).as_posix().endswith(t) or p.relative_to(vault).as_posix().endswith(t+'.md')]
    def score(p):
        a,b=p.parts,source.parts
        n=0
        for x,y in zip(a,b):
            if x!=y:break
            n+=1
        return n
    candidates.sort(key=score,reverse=True)
    if not candidates:return None
    if len(candidates)>1 and score(candidates[0])==score(candidates[1]):
        errors.append(f'Ambiguous link {t} from {source.name}')
    return candidates[0]
def norm(h):
    return re.sub(r'[*_`]', '', unquote(h)).strip().casefold()

for note in targets:
    text=note.read_text()
    counts['markdown_files']+=1
    front=re.match(r'\A---\n(.*?)\n---\n',text,re.S)
    if not front:
        errors.append(f'No YAML: {note.name}');continue
    properties=yaml.safe_load(front[1])
    if not isinstance(properties,dict):errors.append(f'YAML mapping: {note.name}')
    counts['yaml_files']+=1
    if len(re.findall(r'^# ',text,re.M))!=1:errors.append(f'H1 count: {note.name}')
    fence=None
    outside=[]
    for line in text.splitlines():
        f=re.match(r'^\s*(`{3,}|~{3,})',line)
        if f:
            if fence is None:fence=f[1]
            elif f[1][0]==fence[0] and len(f[1])>=len(fence):fence=None
            continue
        if fence is None:outside.append(line)
    if fence:errors.append(f'Unclosed fence: {note.name}')
    clean='\n'.join(outside)
    previous_columns=None
    for line in outside:
        if line.startswith('|'):
            columns=len(re.split(r'(?<!\\)\|',line))-2
            if previous_columns is not None and columns!=previous_columns:errors.append(f'Table columns: {note.name}: {line[:90]}')
            previous_columns=columns
            counts['table_rows']+=1
        else:previous_columns=None
    # Notes use dollar-delimited math; fenced source code is excluded.
    if len(re.findall(r'(?<!\\)\$',clean))%2:errors.append(f'Unpaired math delimiter: {note.name}')
    if note.parent.name=='Notes' and re.search(r'\\\\[A-Za-z]+',clean):errors.append(f'Doubled LaTeX escape: {note.name}')
    for m in re.finditer(r'(!?)\[\[([^\]]+)\]\]',clean):
        embedded=bool(m[1]); raw=m[2]
        target=raw.replace('\\|','|').split('|',1)[0]
        path,sep,anchor=target.partition('#')
        resolved=resolve(path,note)
        counts['wikilinks']+=1
        if resolved is None:
            errors.append(f'Missing link: {note.name}: {raw}');continue
        refs.append({'from':str(note.relative_to(vault)),'target':str(resolved.relative_to(vault)),'anchor':anchor,'embed':embedded})
        if sep:
            if resolved.suffix.lower()=='.pdf':
                pm=re.fullmatch(r'page=(\d+)',anchor)
                if not pm:errors.append(f'Unexpected PDF anchor: {raw}')
                else:
                    with fitz.open(resolved) as pdf:
                        if not 1<=int(pm[1])<=pdf.page_count:errors.append(f'PDF page out of bounds: {raw}')
                    counts['pdf_page_links']+=1
            elif resolved.suffix=='.md':
                hs,bs=headings(resolved)
                okay=anchor[1:] in bs if anchor.startswith('^') else norm(anchor) in {norm(h) for h in hs}
                if not okay:errors.append(f'Missing heading/block: {note.name}: {raw}')
                counts['heading_or_block_links']+=1
        if embedded and resolved.suffix.lower() in ['.png','.jpg','.jpeg']:
            pix=fitz.Pixmap(str(resolved))
            if pix.width<100 or pix.height<100:errors.append(f'Unexpected image size: {resolved.name}')
            counts['image_embeds_decoded']+=1
    for url in re.findall(r'\]\((https?://[^)]+)\)',clean):
        if not urlsplit(url).netloc:errors.append(f'Invalid external URL: {url}')
        counts['external_citations']+=1

for d in coverage:
    pdf=course/'Slides'/d['deck']
    if hashlib.sha256(pdf.read_bytes()).hexdigest()!=d['source_sha256']:errors.append(f'Source hash mismatch {pdf.name}')
    with fitz.open(pdf) as doc:
        pages=[p for s in d['sections'] for p in s['physical_pages']]
        if sorted(pages)!=list(range(1,doc.page_count+1)):errors.append(f'Page coverage {pdf.name}')
        counts['source_pages_mapped']+=doc.page_count
    folder=course/'Attachments'/d['figure_folder']
    assets=json.loads((folder/(d['figure_prefix']+'-assets.json')).read_text())
    if assets['source_sha256']!=d['source_sha256']:errors.append(f'Figure source hash {pdf.name}')
    if [a['physical_page'] for a in assets['assets']]!=d['figure_pages']:errors.append(f'Figure page list {pdf.name}')
    for asset in assets['assets']:
        path=folder/asset['file']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=asset['sha256']:errors.append(f'Figure hash {path.name}')
        if sum(r['embed'] and r['target']==str(path.relative_to(vault)) for r in refs)!=1:errors.append(f'Figure reference count {path.name}')
        counts['verified_figure_assets']+=1
    if hashlib.sha256((course/'Notes'/d['note']).read_bytes()).hexdigest()!=d['note_sha256']:errors.append(f'Coverage note hash {d["note"]}')

protected=json.loads((run/'initial-course-files.json').read_text())
for name,sha in protected.items():
    if name in {'AAPP Index.md','Course Workflow.md','Notes/Parallel Patterns - Reduce and Scan.md'}:continue
    p=course/name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:errors.append(f'Protected file changed: {name}')
    else:counts['existing_files_unchanged']+=1
for name,boundary in [('AAPP Index.md','## First half — archive'),('Course Workflow.md','## Source mapping and revision baseline')]:
    old=(run/'before'/(name+'.snapshot')).read_text()
    new=(course/name).read_text()
    if old[old.index(boundary):]!=new[new.index(boundary):]:errors.append(f'Historical section changed: {name}')
for t in json.loads((run/'transcript-manifest.json').read_text()):
    if hashlib.sha256((course/'Transcripts'/t['file']).read_bytes()).hexdigest()!=t['sha256']:errors.append(f'Transcript changed: {t["file"]}')
report={'status':'passed' if not errors else 'failed','counts':dict(counts),'errors':errors,'limits':['This verifies references, syntax, source fingerprints, page coverage and asset integrity; technical accuracy also received a manual source review.','All 72 new finished figures were visually inspected at 850-pixel reading width.','Explanatory C/OpenCL code and supplied benchmark/notebook outputs were not executed.']}
(run/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
(run/'resolved-references.json').write_text(json.dumps(refs,indent=2)+'\n')
print(json.dumps(report,indent=2))
sys.exit(bool(errors))
