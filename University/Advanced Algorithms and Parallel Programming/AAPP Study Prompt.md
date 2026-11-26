---
tags:
  - aapp
  - study
  - prompts
aliases:
  - AAPP slides and transcripts prompt
---
# AAPP Study Prompt

The reusable `study-notes` skill now handles the method. [[Study Configuration|AAPP study configuration]] stores the course's folders, source exceptions, preferred depth, logical structure, visual coverage, and formatting. [[University/Advanced Algorithms and Parallel Programming/Course Workflow|Course Workflow]] records source coverage and unresolved issues.

## Start a note update

```text
Use the study-notes skill to create or update the second-half notes for Advanced Algorithms and Parallel Programming from the available slides and transcripts. Read the course's Study Configuration.md and active Course Workflow first. Produce one coherent English study note per slide deck, with a logical concept-based structure, useful diagrams from the slides, integrated lecture explanations, and cited authoritative external sources. Preserve my edits and keep the first-half archive outside active scans. Complete the available work and check the results against the sources.
```

The skill lives at `.agents/skills/study-notes/SKILL.md` relative to the vault root. Vault instructions route matching tasks to it; if it is not yet listed in a chat's skill catalog, the agent can read that file directly. You can also simply ask: “Update the AAPP second-half study notes using the new slides and transcripts.”

## Add material

All paths below are relative to `University/Advanced Algorithms and Parallel Programming/`.

| Material | Folder |
|---|---|
| Active slide decks | `Slides/`, outside `First Half/` |
| Buzz exports | `Transcripts/` |
| New study notes | `Notes/`, outside `First Half/` |
| Slide diagrams and figures | `Attachments/<deck topic>/` |
| Completed first-half material | `Slides/First Half/` and `Notes/First Half/` |

Keep transcript timestamps when available and use a lecture number, deck topic, or date in filenames where known. Several recordings can feed one deck note. The curated `first.txt` and `second.txt` excerpts are from the previous edition and together replace one missing current-year recording; details are recorded in the course workflow.

## Request a different output

For a concise revision aid, ask: “Use the study-notes skill to summarize these AAPP notes for revision; preserve the detailed notes.” For a specific lecture, name its deck. Detailed explained notes remain the default for new slide batches.

The generic copyable prompts remain in [[Study Note Prompts]] for other workflows.
