---
tags:
  - an2dl/workflow
---
# AN2DL Study Configuration

## Active scope

The current collection concerns practical implementation, not a rewrite of the theoretical notes. Sources are in `Practical lessons/Lectures/`. Create one integrated chapter per numbered practical session in `Practical lessons/Notes/`, grouping all notebooks taught in that session. The user's one-note-per-session instruction takes precedence over the reusable skill's one-note-per-deck default.

Use [[AN2DL Practical Index]] for the reading order and [[University/Artificial Neural Networks & Deep Learning/Course Workflow|Course Workflow]] for source coverage. Supplementary crash-course notes belong in `Practical lessons/Supplementary/`. Preserve the original notebooks, transcripts, PDF and DOCX. Exclude generated `outputs/` from source discovery.

## Explanation and evidence

Write in English for an MSc student who knows neural-network theory but needs practical engineering guidance. Each session should explain its objective, implementation stages, important code with shapes and API contracts, design decisions, reusable patterns and takeaways. Notebook implementation provides the structure; associated speech supplies reasoning within the relevant sections. Avoid copying whole notebooks or creating a separate transcript summary.

Keep source-derived explanations, attributed lecture advice and supplementary clarifications distinguishable. Use zero-based notebook cell indices in source records. Plain-text transcripts lack timestamps: cite the actual file and an identifiable topic or passage, without inventing timing. Training outcomes are not verified measurements unless actually executed or preserved in a source output.

The workflow note must distinguish initial project setup from the repeated experiment cycle. The challenge note must distinguish the user-supplied requirements from local course advice and from requirements awaiting the official brief. Do not implement or select a challenge solution.

## Current exceptions

- Session 6 combines the CNN notebook and both linear template-matching notebooks.
- Session 7 combines augmentation/retrieval and transfer learning/fine-tuning: its supplied transcript explicitly covers both.
- Neither a Session 8 notebook nor its transcript is present. Keep a stable pending note; enrich it when sources arrive.
- The supplied challenge rules and dataset counts come from the user's 2026-11-26 request. `Logbook.docx` contains advice, not the official competition specification. Do not invent deadlines, label names, submission schemas or detailed permissions.
- Crash courses have notebook sources but no dedicated transcripts. The Session 3 PDF is supplementary to that practical's notebook and speech.
