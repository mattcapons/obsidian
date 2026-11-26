# Designing a readable deck note

Read this when creating a deck note or when the user requests a structural revision. Preserve the course's preferred formatting while making the explanation easy to follow from beginning to end.

## A dependable reading path

Use a compact opening with the topic's purpose, the few questions the reader will be able to answer, and a short roadmap. Identify the original deck and transcripts without burying the opening under a processing log. A local contents list is useful for a long chapter.

Then establish the prerequisites, model, vocabulary, and notation actually needed by the deck. Order the main sections so the reader encounters an idea before a later argument depends on it. Group related slide fragments, repeated examples, and spoken clarification into one discussion. Keep distinct approaches comparable by using the same terminology and explicit assumptions.

Within a substantial concept, a useful progression is:

1. The problem or question and why it matters.
2. The precise definition and intuition.
3. The supplied scheme or diagram, followed by an explanation of its labels, arrows, axes, or changing state.
4. The mechanism, algorithm, or derivation in a natural sequence.
5. A small, fully worked example, preferably the lecturer's when it illustrates the point well.
6. The guarantee, cost, tradeoff, and important limitations.

These are reasoning ingredients, not mandatory repeated subheadings. A short definition does not need six subsections. Put lengthy derivations inside their topic and use focused subheadings as needed. Explain the connection when moving to the next major idea.

End with a concise synthesis that connects the chapter's concepts. Follow the course's revision preferences: takeaways, questions with answers, and a few original exercises with collapsed solutions. Keep this material in one revision area rather than scattering quizzes through the explanation.

## Example: parallel-design deck

A logical chapter for a PCAM deck could use these major sections:

- **Overview and design roadmap:** why algorithm design precedes machine-specific tuning; show the PCAM overview figure.
- **Expose independent work:** partitioning, domain versus functional decomposition, task balance, and the relevant decomposition/pipeline schemes.
- **Organize data exchange:** communication locality, visibility, synchronization, collectives, and overlap.
- **Choose task granularity:** agglomeration, locality, redundant computation, and communication/computation tradeoffs.
- **Assign work to processors:** mapping, static/dynamic scheduling, balancing, and overhead.
- **Apply the complete method:** carry the Fibonacci example through partitioning, repeated work, aggregation, and the resulting dependency chain. Place its graph sequence here.
- **Synthesis and revision:** connect the four decisions, compare tradeoffs, and collect practice here.

Use the actual source material to choose the final headings. A different deck needs a different conceptual outline, not a renamed copy of this example.

## Formatting to preserve

Use one H1 title and meaningful H2 groups, with H3 subsections for supporting reasoning. Prefer connected explanatory prose; use tables for comparisons, numbered steps for procedures, and code blocks for algorithms. Avoid a succession of disconnected bullet summaries or a full chapter inside every callout.

Use $...$ and $$...$$ for mathematics. State the meaning and assumptions of symbols before manipulating them. Put a source link beside the relevant explanation, for example a physical PDF-page link, rather than relying only on a source list at the bottom.

For slide figures, use a real, unambiguous vault image target such as `![[course-relative-image-path.png|800]]`, adapted to the vault's actual link resolution. Beneath it, give an explanatory caption and the physical source page. The caption should tell the reader what to notice. Readability and complete labels matter more than cropping tightly.

Use callouts for specific qualifications, lecturer corrections, pitfalls, or optional supplementary detail. Use a collapsed `Worked solution` callout for answers that should stay hidden during practice. Clearly distinguish the lecturer's example from an original exercise.

Keep provenance, uncertainty, and the current/previous-edition distinction visible where they affect interpretation. Keep source fingerprints, figure-selection bookkeeping, and the full processing history in workflow records or run artifacts.

## Review criteria

- **Logical continuity:** the reader has the definitions needed for each argument; examples sit with the concepts they illustrate.
- **Coverage and accuracy:** all substantive slide topics are covered or explicitly marked incomplete; transcript additions are supported and attributed.
- **Explanatory depth:** difficult steps show why they follow; examples and equations are consistent.
- **Useful visual coverage:** distinct explanatory schemes are included or have a reasoned omission; the prose explains how to read them.
- **Source quality:** external clarifications actually support their attached claims; course-edition differences remain explicit.
- **Maintainability:** one note per deck, stable filenames, preserved personal edits, valid sources and links, and a concise update record.

For summaries, preserve this conceptual order while reducing detail to the requested length. Keep definitions, assumptions, and essential relationships; omit extensive practice or derivations unless requested. Do not edit the detailed source notes as part of a summary-only request.
