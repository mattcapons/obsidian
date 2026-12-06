---
name: study-notes
description: Create, update, or summarize Obsidian course notes from lecture slide decks and transcripts. Use for one-note-per-deck study collections and source-grounded revision summaries.
metadata:
  copilot-enabled-agents: opencode, claude, codex
---
# Study Notes

Produce a coherent study chapter for each supplied slide deck, combining the deck with associated lecture speech and useful, cited external explanations. Preserve the user's corrections and preferred Obsidian presentation.

## Scope and context

- Read `Study Configuration.md` in the target course when present. Use its paths, scope, depth, and source priorities. Read the active source mapping and relevant unresolved issues in `Course Workflow.md`, and the course index; older review history is needed only when resolving a specific issue.
- Default to one substantive Markdown note per PDF deck, including separately supplied parts such as Patterns A and Patterns B. Transcripts can span decks or supply only part of one; they do not determine the note count. Maintain a source-to-note mapping.
- For new notes, use the concept-based design in [references/note-design.md](references/note-design.md). When updating notes, preserve filenames, properties, user annotations, and useful explanations. Reorganize existing content only within the requested scope. Exclude archived folders and generated `outputs/` from new-source scans.
- For an explicitly requested summary, summarize the requested notes or sources at the requested depth. Keep their conceptual relationships, assumptions, and source distinctions; a summary request does not authorize rewriting the detailed originals or rebuilding the course.

## Assemble the evidence

Identify new or revised inputs using actual contents and any recorded source fingerprints. Match transcripts by topics as well as filenames; record partial or ambiguous matches. Read the complete target deck and associated transcript passages. Use extraction to navigate, then inspect slide visuals so diagrams, code, and mathematical grouping are not lost.

Use the slides for formal structure and the transcript for reasoning, worked examples, qualifications, and useful questions. Integrate spoken explanations within their concept sections. Prefer a verified current-edition passage where it overlaps an older recording, while retaining useful older material that fills a documented gap. Record the edition of borrowed speech; do not infer current assessment rules from it. Preserve raw transcript files during note generation.

Automated transcripts can misrecognize formulas, negation, identifiers, and technical names. Resolve discrepancies from the slides and surrounding context when supported; mark remaining ambiguity. Cite transcript files and available timestamps, or identifiable passages when timing is absent. Never invent dates, timing, speech, or missing content. Proceed with available evidence and state coverage gaps when a source is unavailable.

## Organize and explain

Before drafting, build a short **dependency- and causality-ordered outline** and map slide page ranges and relevant transcript passages to its sections. Put that working map in the run's `outputs/` directory. Define the chapter's logical spine explicitly: what central question the lecture solves, and how the outcome or limitation of each section motivates the next. Repeated animation pages may map to the same concept. The outline is a connected reading path, not a heading for every slide or a flat checklist of tips.

Keep each definition, motivating intuition, explanatory figure, mechanism, worked example, and limitations together in its concept section. Introduce notation and assumptions before using them, and lead into every figure, table, or equation with a brief framing sentence rather than opening a section cold. Explain correctness, derivations, and cost models when relevant, with intermediate steps where they matter. Carry threads forward—when a later section refines or resolves a cost, constraint, or example introduced earlier, connect them explicitly instead of resetting to isolated vignettes. Add detail in place rather than appending a second explanation later, and bridge major sections with explicit causal transitions. State scope limits and source caveats cleanly once where they matter (for example, in the overview or a targeted callout) instead of interrupting every paragraph with repetitive defensive disclaimers. Use cross-links for substantial prerequisites.

Consult relevant primary or authoritative external sources for substantive technical decks: original papers, university teaching material, textbooks, and official documentation. Open and read the actual source; cite the supported clarification beside the claim and label supplementary examples or corrections. Match software/version claims to the course context. Use external material to improve the supplied explanation without expanding the syllabus indiscriminately. Report inaccessible sources and unverified claims honestly.

## Use the slides' explanatory images

Review every slide for meaningful schemes: architecture diagrams, task/dependency graphs, execution timelines, algorithm traces, recursion trees, data layouts, and illustrated derivations. Include each distinct scheme that materially helps explain a concept, or record a reason to omit it in the working coverage map (for example, duplicate animation or an unreadable source). There is no fixed image quota.

Prefer actual slide content. A complete embedded raster may be extracted directly; vector diagrams and text-labelled schemes are often better rendered from the page, with an optional crop that preserves arrows, legends, labels, and relevant context. Keep a final or representative animation state; include several states when the transition itself teaches the mechanism. Introduce the figure, embed it beside the explanation, and explain how to read it. Avoid collecting figures in a detached gallery.

The optional [scripts/slide_assets.py](scripts/slide_assets.py) helper inventories page text and graphics, makes contact sheets, and renders selected pages or crops as PNGs. Read its `--help` and the subcommand help when using it. It requires PyMuPDF; probe the interpreter rather than assuming an old temporary environment still exists. Use a temporary dependency environment if needed. Save contact sheets and extraction intermediates under the run's `outputs/` directory; save finished figures under the course's `Attachments/<deck topic>/` with stable, unambiguous names. If rendering is unavailable, use precise PDF-page embeds and report the limitation.

Use local Obsidian embeds with readable labels and a caption identifying the physical PDF page and what the scheme explains. Visually inspect the actual image at reading size. Do not claim image extraction, cropping, or visual inspection unless it happened. Keep original explanatory diagrams distinct from figures taken from slides or external sources.

## Verify and maintain

Perform a source-checking pass after drafting. Use the source-to-section map to check coverage and ordering, then check equations, examples, attributed remarks, and unresolved discrepancies against the original material. A fluent note is not evidence of correctness.

Verify image files and readability, PDF page bounds, wikilinks and heading targets, source citations, tables, and frontmatter. Preserve existing properties. Use LaTeX math, fenced code, focused callouts, and collapsed worked solutions where useful. Escape wikilink alias pipes inside Markdown tables.

Update the course index and compact current source mapping: deck to note, transcript coverage and edition, source fingerprints, figure pages, and outstanding gaps. Keep inventories and detailed run artifacts in `outputs/`, not in the student-facing reading flow. For revised sources or later transcripts, enrich the existing note and revise its mapping rather than creating a duplicate. Briefly report notes completed, sources used, figures included, and any limitations; do not mark a deck complete with undisclosed gaps.
