#!/usr/bin/env python3
import json
import re
from pathlib import Path
import pymupdf as fitz

vault = Path('/home/matteo/Documents/obsidian')
course = vault / 'University/Advanced Algorithms and Parallel Programming'
targets = [
    course / 'Notes/MPI - Distributed Memory and Point-to-Point Communication.md',
    course / 'Notes/MPI - Communicators and Collective Communication.md',
    course / 'Notes/OpenMP - Runtime, Tasks and SIMD.md',
    course / 'AAPP Index.md',
    course / 'Course Workflow.md',
]

all_files = [p for p in vault.rglob('*') if p.is_file() and '.git' not in p.parts and '.obsidian' not in p.parts]
by_name, by_stem, by_rel = {}, {}, {}
for p in all_files:
    rel = p.relative_to(vault).as_posix()
    by_rel[rel] = p
    if p.suffix == '.md':
        by_rel[rel[:-3]] = p
        by_stem.setdefault(p.stem, []).append(p)
    by_name.setdefault(p.name, []).append(p)

pdf_pages, md_headings = {}, {}

def get_pdf_pages(p):
    if p not in pdf_pages:
        with fitz.open(str(p)) as d:
            pdf_pages[p] = len(d)
    return pdf_pages[p]

def slug_heading(h):
    return re.sub(r'[^a-z0-9 ]+', '', h.lower()).strip()

def get_headings(p):
    if p not in md_headings:
        hs = []
        in_code = False
        for line in p.read_text().splitlines():
            if line.strip().startswith('```'):
                in_code = not in_code
            if not in_code and re.match(r'^#{1,6}\s+', line):
                hs.append(re.sub(r'^#{1,6}\s+', '', line).strip())
        md_headings[p] = hs
    return md_headings[p]

errors = []
stats = {
    'links_checked': 0,
    'embeds_checked': 0,
    'pdf_pages_checked': 0,
    'headings_checked': 0,
    'tables_checked': 0,
}

for note in targets:
    text = note.read_text()
    lines = text.splitlines()
    if not text.startswith('---\n'):
        errors.append(f'{note.name}: missing YAML frontmatter')
    fence_count = sum(1 for l in lines if l.strip().startswith('```'))
    if fence_count % 2 != 0:
        errors.append(f'{note.name}: unbalanced code fences ({fence_count})')

    in_code = False
    for idx, line in enumerate(lines):
        if line.strip().startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.strip().startswith('|') and idx > 0:
            prev = lines[idx - 1].strip()
            if not prev.startswith('|') and prev != '':
                errors.append(f'{note.name}:{idx+1}: missing blank line before table')
            if re.match(r'^\|[\s:-]+\|', line.strip()):
                stats['tables_checked'] += 1
        if line.strip().startswith('|'):
            for m in re.finditer(r'\[\[([^\]]+)\]\]', line):
                inner = m.group(1)
                if '|' in inner and r'\|' not in inner:
                    errors.append(f'{note.name}:{idx+1}: unescaped pipe in table wikilink [[{inner}]]')

        for m in re.finditer(r'(!?)\[\[([^\]]+)\]\]', line):
            is_embed = bool(m.group(1))
            raw = m.group(2)
            # Split alias on either \| or |
            target_part = re.split(r'\\?\|', raw, maxsplit=1)[0]
            if '#' in target_part:
                file_part, anchor = target_part.split('#', 1)
            else:
                file_part, anchor = target_part, None
            if file_part == '':
                resolved = note
            else:
                resolved = by_rel.get(file_part)
                if not resolved:
                    cands = by_name.get(file_part) or by_stem.get(file_part) or []
                    if cands:
                        # Prefer candidates inside the same course folder
                        same_course = [c for c in cands if course in c.parents]
                        resolved = same_course[0] if same_course else cands[0]
            if not resolved:
                errors.append(f'{note.name}:{idx+1}: unresolved link [[{raw}]]')
                continue
            if is_embed:
                stats['embeds_checked'] += 1
                if resolved.suffix.lower() == '.png':
                    with fitz.open(str(resolved)) as img:
                        if len(img) < 1:
                            errors.append(f'{note.name}:{idx+1}: unreadable png {resolved}')
            else:
                stats['links_checked'] += 1
            if anchor:
                if resolved.suffix.lower() == '.pdf' and anchor.startswith('page='):
                    stats['pdf_pages_checked'] += 1
                    pnum = int(anchor.split('=', 1)[1])
                    pmax = get_pdf_pages(resolved)
                    if not (1 <= pnum <= pmax):
                        errors.append(f'{note.name}:{idx+1}: PDF page {pnum} out of bounds 1..{pmax} for {resolved.name}')
                elif resolved.suffix.lower() == '.md':
                    stats['headings_checked'] += 1
                    hs = get_headings(resolved)
                    if anchor not in hs and slug_heading(anchor) not in [slug_heading(h) for h in hs]:
                        errors.append(f'{note.name}:{idx+1}: missing heading #{anchor} in {resolved.name}')

result = {'passed': len(errors) == 0, 'stats': stats, 'errors': errors}
out = vault / 'outputs/aapp-mpi-update-2026-12-03/verification.json'
out.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
