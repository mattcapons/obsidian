---
tags:
  - aapp
  - study
  - workflow
---
# AAPP Study Configuration

Reusable method: `.agents/skills/study-notes/SKILL.md` at the vault root. Start with [[AAPP Study Prompt]]; the course index is [[AAPP Index]].

## Scope and sources

Course folder: `University/Advanced Algorithms and Parallel Programming/`.

- Active slides: `Slides/`, excluding `First Half/`.
- Active transcripts: `Transcripts/`.
- Output notes: `Notes/`, excluding `First Half/`.
- Finished slide figures: `Attachments/<deck topic>/`, with filenames prefixed `aapp-h2-` and stable physical page numbers.
- Extraction text, contact sheets, coverage maps, and source fingerprints: a named run folder under the vault-root `outputs/` directory.

The first-half exam is complete. Its fifteen decks and fifteen notes remain archived in `Slides/First Half/` and `Notes/First Half/`. Use archived notes for needed prerequisites or formatting examples; do not restructure or regenerate them during second-half work. Preserve the question bank, recap, notebooks, and personal exam answers unless separately requested.

`first.txt` and `second.txt` are curated excerpts from the previous course edition. Together they substitute for **one** missing current-year recording. They correspond respectively to the introduction and parallel-design decks. Prefer the current-year `third.txt` for the overlapping dependency material. Exact recording dates and timestamps are unavailable. See [[University/Advanced Algorithms and Parallel Programming/Course Workflow#Transcript curation — 2026-11-14|transcript provenance and editing record]]. Determine later transcript-to-deck relationships from their contents; do not assume a one-to-one relationship or that every supplied deck has speech coverage.

## Note design and depth

Create **one substantive English study note for every active slide deck**, including separate notes for `03-Patterns-a.pdf` and `03-Patterns-b.pdf`. Filenames should name the topic; preserve established filenames once created. A new transcript enriches the matching note rather than creating another note for the recording.

Cover the complete supplied deck with the available evidence rather than waiting for speech for every slide. Explain topics supported only by slides and cited supplementary sources, and identify material without matching speech instead of inventing a lecturer's explanation. When a later transcript arrives, refine those sections in place and update the coverage record. Complete slide coverage does not imply complete lecture or syllabus coverage.

Improve on the first-half organization by planning a coherent chapter before drafting: brief orientation, necessary foundations, main concepts in dependency order, then synthesis and revision. Keep each concept's intuition, scheme, mechanism, example, proof/cost discussion, and qualifications together. Group related points under meaningful sections and avoid repeated expansions appended at the end. Follow the skill's note-design reference rather than copying the old heading sequence.

Keep the first-half presentation conventions: clear explanatory paragraphs, LaTeX, useful comparison tables, pseudocode, cross-links, focused clarification/pitfall callouts, and collapsed worked solutions. Preserve the detailed level of reasoning and fully trace useful small examples. Retain minimal `aapp` and `lecture` tags, a source-deck wikilink, and transcript links; record lecture numbers only when established by the actual source. Finish with concise takeaways and a focused revision area containing answered questions and original practice.

## Images and outside sources

Use more actual slide images than in the earlier notes wherever a scheme teaches a mechanism. Review every page for distinct task/dependency graphs, architecture and pipeline diagrams, data layouts, execution timelines, algorithm traces, and illustrated derivations. Include these beside their explanations, consolidate repeated animation states sensibly, and record any meaningful omission in the run's coverage map. Preserve labels, arrows, and legends; inspect vector diagrams as well as embedded raster images. Explain how each image supports the concept and cite its physical PDF page.

Consult and cite useful external material for technical explanations, as in the first-half notes. Prefer original papers, university materials, textbooks, and official language/library documentation. Integrate supported clarification where it helps; distinguish it from the lecturer's speech and from original practice. External sources do not create new exam requirements.

## Continuity and completion

Maintain the second-half source mapping in [[University/Advanced Algorithms and Parallel Programming/Course Workflow|Course Workflow]] and the reading order in [[AAPP Index]]. Track source fingerprints, transcript edition/coverage, note paths, chosen figure pages, and unresolved issues. Check substantive coverage and logical flow as well as links and formatting before marking a deck complete.

This configuration sets the defaults for future note-generation requests. Setup and image-helper validation alone do not count as completed lecture notes.
