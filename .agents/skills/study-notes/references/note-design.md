# Designing a readable deck note

Read this when creating a deck note or when the user requests a structural revision. Preserve the course's preferred formatting while making the explanation easy to follow from beginning to end.

## A dependable reading path

Use a compact opening with the topic's purpose, the few questions the reader will be able to answer, and a short roadmap. Identify the original deck and transcripts without burying the opening under a processing log. A local contents list is useful for a long chapter.

Then establish the prerequisites, model, vocabulary, and notation actually needed by the deck. Order the main sections so they form **one continuous logical chain** across the lecture, not a series of detached topic cards:

- **Make the causal spine explicit:** each major section should open by naming the tension, limitation, or question left open by the previous section, and show how the new concept responds to it.
- **Carry models and examples forward:** when an earlier section introduces a cost model, constraint, or mental model (for example, message latency/bandwidth or a scheduling limit), explicitly reuse it in later sections that depend on it rather than starting from scratch under every heading.
- **Consolidate fragments into one argument:** group related slide fragments, repeated examples, and spoken clarification into a single coherent discussion. Keep distinct approaches comparable by using the same terminology and explicit assumptions.
- **Never open a section cold with a bare artifact:** before placing an image, table, code block, or formula, write a short framing sentence stating what question it answers or what the reader should notice.
- **Keep qualifications clean, not repetitive:** remain rigorous about assumptions, slide ambiguities, and source edition, but state general scope/provenance caveats once in the overview or in focused callouts instead of appending a defensive disclaimer ("this does not prove...", "no benchmark is claimed...") to the end of every paragraph.

Within a substantial concept, a useful progression is:

1. The problem or question (linked to what came before) and why it matters.
2. The precise definition and intuition.
3. The supplied scheme or diagram, followed by an explanation of its labels, arrows, axes, or changing state.
4. The mechanism, algorithm, or derivation in a natural sequence.
5. A small, fully worked example, preferably the lecturer's when it illustrates the point well.
6. The guarantee, cost, tradeoff, and the limitation that motivates the next section.

These are reasoning ingredients, not mandatory repeated subheadings. A short definition does not need six subsections. Put lengthy derivations inside their topic and use focused subheadings as needed. Prefer conceptual headings that signal each step in the argument over imperative advice-card slogans.

End with a concise synthesis that connects the chapter's concepts back to the opening question. Follow the course's revision preferences: takeaways, questions with answers, and a few original exercises with collapsed solutions. Keep this material in one revision area rather than scattering quizzes through the explanation.

## Example: parallel-design deck

A logical chapter for a PCAM deck should read as one unfolding design argument rather than four separate checklists:

- **Overview and design roadmap:** why parallel design starts machine-agnostic and only gradually introduces hardware constraints; show the PCAM figure as an iterative four-step funnel.
- **1. Partitioning — expose maximum concurrency:** start by ignoring the hardware to uncover fine-grained work via domain or functional decomposition, and show how dependencies (ecosystems, pipelines/double buffering) still allow overlap. *Bridge out:* fine-grained decomposition maximizes concurrency, but creates many small tasks that now need data from one another.
- **2. Communication — price the data exchange:** inherit those fine tasks and analyze what moves, how (local/global, structured/unstructured, static/dynamic, implicit/explicit, sync/async), and at what cost ($T = \alpha + \beta m$ and collectives). *Bridge out:* when startup latency $\alpha$ and boundary traffic dominate useful work, the initial partition is too fine for a real machine.
- **3. Agglomeration — trade excess concurrency for locality:** deliberately pull back granularity to turn inter-task communication into local accesses; tie the surface-to-volume ratio ($4/s$) directly back to reducing $\alpha$ and $\beta m$, while checking that enough tasks survive for scaling. *Bridge out:* once task granularity fits the machine's communication costs, we still must decide where and when each task runs.
- **4. Mapping — place and schedule on real hardware:** turn the coalesced task graph into an execution plan (static vs. dynamic, centralized vs. decentralized), balancing utilization against locality. *Bridge out:* does following PCAM always yield a good parallel program?
- **5. Stress-testing the full method on Fibonacci:** run a deceptive recursive problem through all four steps—partitioning looks rich, communication reveals duplicated subproblems, agglomeration collapses them into a serial chain—proving why PCAM can tell you to redesign the algorithm rather than parallelize naive code.
- **6. Closing the loop with profiling and hotspots:** place PCAM inside a real engineering workflow—profile first to find where time is actually spent, apply PCAM there, and measure whether the tradeoff paid off.
- **Synthesis and revision:** reconnect all four stages and collect takeaways, Q&A, and practice in one place.

Use the actual source material to choose the final headings. A different deck needs a different conceptual spine, not a renamed copy of this example.

## Formatting to preserve

Use one H1 title and meaningful H2 groups, with H3 subsections for supporting reasoning. Prefer connected explanatory prose; use tables for comparisons, numbered steps for procedures, and code blocks for algorithms. Avoid a succession of disconnected bullet summaries or a full chapter inside every callout.

Use $...$ and $$...$$ for mathematics. State the meaning and assumptions of symbols before manipulating them. Put a source link beside the relevant explanation, for example a physical PDF-page link, rather than relying only on a source list at the bottom.

For slide figures, use a real, unambiguous vault image target such as `![[course-relative-image-path.png|800]]`, adapted to the vault's actual link resolution. Beneath it, give an explanatory caption and the physical source page. The caption should tell the reader what to notice. Readability and complete labels matter more than cropping tightly.

Use callouts for specific qualifications, lecturer corrections, pitfalls, or optional supplementary detail. Use a collapsed `Worked solution` callout for answers that should stay hidden during practice. Clearly distinguish the lecturer's example from an original exercise.

Keep provenance, uncertainty, and the current/previous-edition distinction visible where they affect interpretation. Keep source fingerprints, figure-selection bookkeeping, and the full processing history in workflow records or run artifacts.

## Review criteria

- **Logical continuity and narrative spine:** the chapter reads as one connected argument where each section responds to a question or limitation raised by the previous one; earlier cost models and examples are carried forward; sections do not open cold with bare tables/images or devolve into isolated advice cards.
- **Coverage and accuracy:** all substantive slide topics are covered or explicitly marked incomplete; transcript additions are supported and attributed.
- **Explanatory depth and tone:** difficult steps show why they follow; examples and equations are consistent; caveats and provenance are clear without interrupting every paragraph with repetitive disclaimers.
- **Useful visual coverage:** distinct explanatory schemes are included or have a reasoned omission; the prose explains how to read them.
- **Source quality:** external clarifications actually support their attached claims; course-edition differences remain explicit.
- **Maintainability:** one note per deck, stable filenames, preserved personal edits, valid sources and links, and a concise update record.

For summaries, preserve this conceptual order while reducing detail to the requested length. Keep definitions, assumptions, and essential relationships; omit extensive practice or derivations unless requested. Do not edit the detailed source notes as part of a summary-only request.
