---
tags:
  - aapp
  - workflow
---
# Course Workflow

[[AAPP Index|Course index]] · Last second-half note review: 2026-12-14 · Last first-half collection review: 2026-11-01

## Active scope — second half

The user has completed the first-half exam. On 2026-11-14, all fifteen existing slide PDFs were moved into `Slides/First Half/`, and all fifteen lecture notes into `Notes/First Half/`. Filenames and file contents are unchanged. Review sections dated 2026-11-01 and earlier describe that archived collection; their gaps are historical context, not instructions to resume first-half study.

New second-half decks belong in `Slides/` outside `First Half/`; new notes belong in `Notes/` outside `First Half/`. Buzz exports belong in the course-level `Transcripts/` folder. The active workflow is [[AAPP Study Prompt]], which combines slides with the lecturer's explanations and records transcript sources and available timestamps. First-half material may be consulted for prerequisites; do not modify or regenerate it unless requested.

Nine active decks and ten transcript files are now supplied; the current mapping is in the 2026-12-14 section below. Earlier dated sections record the collection state at those dates. Match later sources by content as well as filenames, and enrich existing second-half notes when transcripts arrive. Preserve raw transcripts. Record missing or ambiguous material rather than inventing speech, recording dates, or timestamps.

The archive boundary follows the user's completed study period, including the existing PRAM and ISPC material; do not reclassify files based on their topics. Attachments, notebooks, old exams, the question bank, and recap retain their existing locations.

### 3 December transcript and MPI refinement — 2026-12-14

One new plain-text transcript (`Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt`, recorded **3 December 2026**, no passage timestamps) was added, closing the remaining speech gaps across both MPI decks:

- **[[MPI - Distributed Memory and Point-to-Point Communication]] (pp. 41–53 closed; now `full-deck-covered`):** integrated the live-coded Spike on Seven termination bug (isolated per-process `in_game` stack variables, 0-payload `TAG_GAME_OVER` notification, `MPI_ANY_TAG` + `MPI_Status`, and branch-hoisting tip), replaced the slide-only Farfallino sketch with the lecture's actual **pull-based 3-tag producer–consumer protocol** (`TAG_REQUEST` / `TAG_LINE` / `TAG_EXIT`, reusable grow-only worker buffer with `MPI_Probe` + `MPI_Get_count` + `'\0'`, always consuming `TAG_EXIT` with `MPI_Recv`), and added the 3 December non-blocking motivations (performance/latency hiding as primary purpose rather than deadlock avoidance, multithreading readability vs. `MPI_Cancel`, plus the MPI 4.1 clarification that a true `MPI_Test` already completes/frees `request` without needing a trailing `MPI_Wait`).
- **[[MPI - Communicators and Collective Communication]] (pp. 1–32 closed; now `full-deck-covered`):** integrated the 3 December explanations of process-level non-overtaking isolation (never hardcode `MPI_COMM_WORLD` in libraries), the Rank 5 dual-rank walkthrough (`world_rank = 5` vs. blue `new_rank = 2`), Pthreads-barrier analogy and conceptual multi-round Spike on Seven shrink loop, solid vs. striped diagram legend, why `MPI_Gather`/`MPI_Scatter` repeat both send and receive counts/types (standard P2P-equivalence formalism), and the generality-vs-overhead rule across `Gather`/`Gatherv`/`Allgather`/`Allgatherv`.
- **[[Second Part Recap]] & [[AAPP Index]]:** synchronized the MPI recap caveats and course index speech-coverage entries.

| Source deck | Pages | Note | Current speech mapping |
|---|---|---|---|
| [[01-Parallel AlgorithmsandParallelProgramming.pdf]] | 42 | [[Parallel Programming Foundations]] | [[first.txt]], previous edition |
| [[02-Parallel Design.pdf]] | 33 | [[Designing Parallel Programs]] | [[second.txt]], previous edition |
| [[03-Patterns-a.pdf]] | 70 | [[Parallel Patterns - Dependencies and Map]] | [[third.txt]] and [[fourth.txt]], current year |
| [[03-Patterns-b.pdf]] | 28 | [[Parallel Patterns - Reduce and Scan]] | [[fourth.txt]], current-year core reduce/scan |
| [[03-Patterns-c.pdf]] | 98 | [[Parallel Patterns - Data Movement and Layout]] | Closing [[fourth.txt]] gather intro + [[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt\|17 November]] |
| [[lecture 16 - OpenMP 1.pdf]] | 79 | [[OpenMP - Foundations and POSIX Threads]] | [[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt\|19 November]], [[Advanced_Algorithms_2026-11-24_transcript.txt\|24 November]], opening [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] |
| [[lecture 17 - OpenMP 2.pdf]] | 66 | [[OpenMP - Runtime, Tasks and SIMD]] | [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] (pp. 1–36) + [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt\|1 December]] (pp. 37–65) — full deck covered |
| [[lecture 18 - MPI 1.pdf]] | 53 | [[MPI - Distributed Memory and Point-to-Point Communication]] | [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt\|1 December]] (pp. 1–41) + [[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt\|3 December]] (pp. 41–53) — full deck covered |
| [[lecture 19 - MPI 2.pdf]] | 32 | [[MPI - Communicators and Collective Communication]] | [[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt\|3 December]] (pp. 1–32) — full deck covered |

New transcript SHA-256 fingerprint:

```text
01799a45c2ac92a3bfc56c6225f7ce1b2c1b6fd3ca920d1278e6d752e3eb6271  Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt
```

Note on closing announcement: the 3 December recording mentions an upcoming online wrap-up lecture putting parallel patterns together with OpenMP and MPI (no slides or transcript supplied yet). All nine currently supplied second-half decks now have full slide and speech integration; existing slide figures (130 total) and raw transcripts remain untouched.

### MPI decks and 1 December transcript — 2026-12-03

Two new slide decks (`lecture 18 - MPI 1.pdf`, 53 pages; `lecture 19 - MPI 2.pdf`, 32 pages) and one new plain-text transcript (`Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt`, recorded **1 December 2026**, no passage timestamps) were added.

Content matching establishes that the 1 December recording splits cleanly across two decks:

- **Opening half:** finishes [[lecture 17 - OpenMP 2.pdf]] physical **pages 37–65** (task `depend`/priority/implicit flush, `taskloop`, second DAG, SIMD/`safelen`/`simdlen`/`schedule(simd:static)`/`declare simd`, and `target`/`map` offloading). [[OpenMP - Runtime, Tasks and SIMD]] was refined in place, closing its speech gap.
- **Second half:** covers [[lecture 18 - MPI 1.pdf]] physical **pages 1–41** (shared vs. distributed memory, TOP500, MPI standard/implementations, cluster launcher/SLURM/hybrid pattern, `MPI_Init_thread` and thread levels, `MPI_Finalize`, communicators/ranks/`stdin` on rank 0, blocking point-to-point `MPI_Send`/`MPI_Send_c`/`MPI_Recv`/`MPI_Recv_c`, send modes, datatypes, `MPI_Status`/`MPI_Get_count`/`MPI_Probe`, message ordering, and the Spike on Seven problem + CMake/context skeleton, stopping before live coding).

**Pending speech gaps (awaiting the next lecture's transcript):**

- [[MPI - Distributed Memory and Point-to-Point Communication]] physical **pages 42–53** (Farfallino alphabet example, shortcomings of blocking operations, `MPI_Isend`/`MPI_Irecv`, `MPI_Wait`, `MPI_Test`, `MPI_Cancel`, and non-blocking vs. multithreading).
- [[MPI - Communicators and Collective Communication]] physical **pages 1–32** (entire deck: collective contract, `MPI_Comm_dup`/`split`/`group`/`create`/`free`, `MPI_Barrier`, full Spike on Seven, `MPI_Bcast`/`Gather`/`Scatter` and `v`/`All` variants, `MPI_Reduce`/`Allreduce`, `MPI_MAXLOC`/`MPI_FLOAT_INT`, and Monte Carlo light scattering).

Both new notes follow the updated causal-spine note design in `.agents/skills/study-notes/SKILL.md` and `references/note-design.md`, embedding 10 visually inspected slide figures (3 for MPI 1: pages 3, 6, 11; 7 for MPI 2: pages 7, 12, 17, 19, 22, 27, 32). The active second-half collection now stands at **9 notes, 501 physical PDF pages, and 130 figures**.

| Source deck | Pages | Note | Current speech mapping |
|---|---|---|---|
| [[01-Parallel AlgorithmsandParallelProgramming.pdf]] | 42 | [[Parallel Programming Foundations]] | [[first.txt]], previous edition |
| [[02-Parallel Design.pdf]] | 33 | [[Designing Parallel Programs]] | [[second.txt]], previous edition |
| [[03-Patterns-a.pdf]] | 70 | [[Parallel Patterns - Dependencies and Map]] | [[third.txt]] and [[fourth.txt]], current year |
| [[03-Patterns-b.pdf]] | 28 | [[Parallel Patterns - Reduce and Scan]] | [[fourth.txt]], current-year core reduce/scan |
| [[03-Patterns-c.pdf]] | 98 | [[Parallel Patterns - Data Movement and Layout]] | Closing [[fourth.txt]] gather intro + [[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt\|17 November]] |
| [[lecture 16 - OpenMP 1.pdf]] | 79 | [[OpenMP - Foundations and POSIX Threads]] | [[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt\|19 November]], [[Advanced_Algorithms_2026-11-24_transcript.txt\|24 November]], opening [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] |
| [[lecture 17 - OpenMP 2.pdf]] | 66 | [[OpenMP - Runtime, Tasks and SIMD]] | [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] (pp. 1–36) + [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt\|1 December]] (pp. 37–65) — full deck covered |
| [[lecture 18 - MPI 1.pdf]] | 53 | [[MPI - Distributed Memory and Point-to-Point Communication]] | [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt\|1 December]] (pp. 1–41); pp. 42–53 slide/spec-based pending next lecture |
| [[lecture 19 - MPI 2.pdf]] | 32 | [[MPI - Communicators and Collective Communication]] | Pending next lecture (pp. 1–32 slide/spec-based) |

Key MPI 4.1 specification clarifications integrated beside the relevant claims:

- Buffered mode (`MPI_Bsend`) copies into a user-attached buffer (`MPI_Buffer_attach`) to decouple local completion from receive posting, clarifying slide 31's "bundle messages" shorthand; standard `MPI_Send` must never be assumed eagerly buffered in portable code.
- `MPI_Cancel` on pending receive requests (`MPI_Irecv`) remains valid (with a mandatory trailing `MPI_Wait`/`MPI_Test` to reclaim resources), whereas canceling send requests is deprecated in MPI 4.1.
- `MPI_Comm_split` accepts `color = MPI_UNDEFINED` to exclude a process (`newcomm = MPI_COMM_NULL`), enabling the multi-round Spike on Seven elimination loop.
- `MPI_Gather`'s `recvcount` and `MPI_Scatter`'s `sendcount` are **per-process** element counts (not total root buffer sizes); `MPI_Reduce` reduces **element-wise across processes**, and `MPI_MAXLOC` breaks ties deterministically in favor of the lowest rank (MPI 4.1 Section 7.9.4; slide 29's "Section 6.9.2" reflects an older standard edition).

New full-file SHA-256 baseline:

```text
9e43c1186995e16d5c021b358157b8481394954b5c5bbdd631c88307b861de8c  lecture 18 - MPI 1.pdf
7dfa42ac7a4c4b3c3070f2670d7e80330a83d4810744111826bdb7c1b40a6792  lecture 19 - MPI 2.pdf
1c2760fd02cd4342a2ce04ec4755ab3d9a29220d0bb4a29122426b78d17e8104  Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt
```

Run artifacts (page inventories, contact sheets, section coverage map, and verification report) are stored in `outputs/aapp-mpi-update-2026-12-03/`. Finished figures are stored in `Attachments/MPI - Distributed Memory and Point-to-Point Communication/` and `Attachments/MPI - Communicators and Collective Communication/`.

### Transcript continuation and new decks — 2026-11-27

Four newly supplied recordings are identified by their **recording** dates: 17, 19, 24 and 26 November 2026. Three encode YYYYMMDD inside longer names; the 24 November filename uses YYYY-MM-DD. The later “transcribed on” date records export creation, not the lesson date. None of these plain-text exports contains passage timestamps. All eight transcript files retain their original names, formats and contents; no Markdown transcript copies were made.

The end of `fourth.txt` had already started indexed gather, corresponding to the opening gather material of Patterns C. The 17 November recording resumes that same discussion—output ownership and index-driven reads—then proceeds through shifts/zip/unzip, scatter and collision rules, PageRank, packing/grouping, expand and layouts. Consolidate that overlap in one gather section. The original short gather extension in [[Parallel Patterns - Reduce and Scan#Lecture extension: indexed gather]] now points into the supplied Patterns C chapter; its previously missing slide-source gap is resolved.

Three new one-deck notes were created with dependency-ordered concepts, source figures beside their explanations, worked derivations and revision practice. All 243 newly supplied physical pages are mapped to sections; 72 new slide-page figures bring the active second-half collection to **seven notes, 416 pages and 120 figures**. The four previously mapped PDFs are byte-for-byte unchanged.

| Source deck | Pages | Note | Current speech mapping |
|---|---|---|---|
| [[01-Parallel AlgorithmsandParallelProgramming.pdf]] | 42 | [[Parallel Programming Foundations]] | [[first.txt]], previous edition |
| [[02-Parallel Design.pdf]] | 33 | [[Designing Parallel Programs]] | [[second.txt]], previous edition |
| [[03-Patterns-a.pdf]] | 70 | [[Parallel Patterns - Dependencies and Map]] | [[third.txt]] and [[fourth.txt]], current year |
| [[03-Patterns-b.pdf]] | 28 | [[Parallel Patterns - Reduce and Scan]] | [[fourth.txt]], current-year core reduce/scan |
| [[03-Patterns-c.pdf]] | 98 | [[Parallel Patterns - Data Movement and Layout]] | Closing [[fourth.txt]] gather introduction, continued by [[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt\|17 November]] through the deck's core topics |
| [[lecture 16 - OpenMP 1.pdf]] | 79 | [[OpenMP - Foundations and POSIX Threads]] | [[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt\|19 November]]: work/span and threads through barrier/mutex introduction; [[Advanced_Algorithms_2026-11-24_transcript.txt\|24 November]]: synchronization examples and OpenMP through data scope; opening [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]]: memory model, pages 70–77 |
| [[lecture 17 - OpenMP 2.pdf]] | 66 | [[OpenMP - Runtime, Tasks and SIMD]] | [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] through physical page 36: runtime/nesting, integral/false sharing, weighted graph, cancellation and basic task synchronization |

The 26 November recording ends after comparing `taskwait` and `taskgroup`. It does **not** cover OpenMP 2 pages 37–65: task dependencies/priority, taskloop, the second graph, SIMD and offloading. Those sections are explicitly slide/specification-based under the established full-slide policy. Later speech should refine this note in place. Page 66 is credits, not missing lecture content. The two older previous-edition excerpts still jointly replace one missing current-year recording; none of the newly dated files changes that provenance.

Important source qualifications are integrated into the corresponding concepts:

- Patterns C's pack-code label on page 66 names the already packed input, unlike its full source diagram; the note uses the full original input for packing. Split/unsplit's unconditional last-prefix-plus-one formula works only when the final mask bit is zero. The general total and empty-input case are supplied. Expand reserves complete output intervals, rather than treating its schematic CopyOf as one scalar assignment.
- PageRank's graph has no dangling nodes. The histogram, exclusive scan, incoming-adjacency construction, first rank iteration and amortization condition are worked explicitly. Parallel preprocessing can still need atomic slot reservation; repeated iteration ownership changes from scatter to gather.
- Patterns C page 79's 2 GiB/K=6 “takeover” annotation is not supported by that row's timing inequality. Its crossover and OOM statements remain specific supplied measurements. The layout discussion distinguishes illustrative padding from ABI requirements and explains that array addressing does not inherently require division or power-of-two records.
- OpenMP 1's atomic-task exercise uses the displayed D1+=4, rather than the spoken arithmetic detour. It is analyzed under an explicit task-action abstraction; the unsynchronized code is not thereby made valid C. Work/span ratios are not hard processor-count limits. Pthreads barriers, resource lifetimes, condition predicates and joins remain distinct mechanisms.
- OpenMP guided scheduling is request-based, and OMP_SCHEDULE governs runtime-scheduled loops. Private pointers do not deep-copy data; volatile and flush do not generally prevent races. The two-flag sequential-consistency illustration permits zero calls as well as one. Correct synchronization provides the publication guarantee.
- OpenMP 2 tasks may execute immediately or later. Child-only waits are distinguished from taskgroup descendants; depend constraints require the appropriate sibling-task relationship and live matching storage. Page 44's num_tasks/grainsize combination is corrected. SIMD safety does not prove arbitrary inter-thread independence. Target placement, device parallelism and data mapping are treated separately; the SAXPY sketch needs initialized inputs.

Primary clarification uses OpenMP 5.2's actual construct/clauses and memory model, POSIX interfaces reproduced in the Programmer's Manual and Linux man-pages, GCC's volatile documentation, Intel's vectorization guide, and Blelloch's prefix-sum chapter. Citations accompany the relevant claims; these versioned references do not claim to be the latest release. The Colab example link in OpenMP 1 page 35 and Google Drive exercise link in OpenMP 2 page 13 were inaccessible through the fetch tool. Their unseen contents are not reconstructed. No notebooks, device builds or performance benchmarks were executed.

New full-file PDF SHA-256 baseline:

```text
e5177b95e567ec77f37705e66d30427342f3bcc6a6dccf5c5946ac50304b36dd  03-Patterns-c.pdf
7a888812d971e5823f00ce9c3def2487093905aff10f7df2d11ee6c8c281d51e  lecture 16 - OpenMP 1.pdf
ca9bed1f80ceef821fad420c6ad5b3d08d9dafdd5c5ca4a239c6b5243b18c94f  lecture 17 - OpenMP 2.pdf
```

The current run is `outputs/aapp-transcript-update-2026-11-27/`: pre-edit snapshots, complete slide inventories/contact sheets, the section/physical-page outline, continuation map, all transcript hashes and passage locators, figure manifests/omission reasons, reading-size image proofs, and verification results. Finished figures are in `Attachments/<new note topic>/`. Historical 2026-11-14 artifacts remain the earlier baseline; their note hashes describe that earlier state rather than the new gather-navigation update.

Verification passed for all seven active notes and three course documents: 634 internal references, including 89 heading/block targets and 158 physical-PDF-page links. All 120 embedded figures decode; the 72 new exports match their source hashes, page bounds and manifests and were visually inspected at reading size. Frontmatter, tables, code fences and math delimiters passed. Forty-two named calculation/model checks passed, including all 511 Boolean masks through length eight for stable split addressing/inversion and both weighted-DAG traces. The existing reduce/scan edit is confined to navigation and its gather handoff. All 246 protected pre-existing files outside the three intended document updates remain byte-identical, including every PDF, all eight transcript exports, the first-half archive, old figures, question bank, recap and notebooks. The first-half index and historical source-mapping sections are unchanged. These checks supplement source review; no racy C, benchmark, notebook or device code was executed.

### Transcript curation — 2026-11-14

Four active slide decks and four transcript files have now been supplied. The user reports that one current-year recording is missing and that two previous-edition recordings span the missing material. The retained excerpts below jointly substitute for that one recording; their filenames follow the supplied source sequence and do not establish two separate current-year lessons. Exact recording dates and timestamps are unavailable in these plain-text exports.

| Curated excerpt | Source edition | Corresponding current slides | Retained material |
|---|---|---|---|
| [[first.txt]] | Previous edition, supplied by the user | [[01-Parallel AlgorithmsandParallelProgramming.pdf]] | Parallel-programming introduction: automatic versus manual parallelization, aliasing, levels of parallelism, task graphs, communication, languages and infrastructures, Halide |
| [[second.txt]] | Previous edition, supplied by the user | [[02-Parallel Design.pdf]] | Design guidelines and PCAM: partitioning, communication, agglomeration, mapping, Fibonacci example, hotspots and tool support |

`First_not_correct.txt` was trimmed and renamed to `first.txt`: the MTF/competitive-analysis material at the beginning belongs to the completed first half and was removed, along with setup/closing logistics. `second_not_correct.txt` was trimmed and renamed to `second.txt`: old challenge/exam announcements were removed, and the excerpt stops after the design-guidelines discussion. Its following parallel-patterns introduction, dependency classification, renaming, and loop-dependency examples overlap with the current-year [[third.txt]] and were removed from the old source. Prefer the current-year explanation for those topics. [[third.txt]] and [[fourth.txt]] remain unchanged.

The two excerpts were checked against the supplied introduction and design decks and compared with the opening dependency material in `third.txt`. This is a scope and overlap edit, not a correction of every automatic-transcription error or a claim that last year's speech exactly reproduces this year's missing lecture. Retained wording is verbatim. Old remarks about assessment or technology remain previous-edition context; they do not establish current exam requirements. No lecture notes were generated by this cleanup.

This transcript edit was explicitly requested by the user; the usual instruction to preserve raw exports still applies to future note-generation runs. Uncut originals, exact retained character ranges, source fingerprints, and the edit manifest are in `outputs/aapp-transcript-trim-2026-11-14/` at the vault root. Backup files use `.snapshot` extensions and stay outside the active transcript scan. Use the four current files in `Transcripts/` for future study-note work, and do not reintroduce the archived duplicate passages.

### Note-production workflow — 2026-11-14

Use the reusable `study-notes` skill at `.agents/skills/study-notes/SKILL.md` relative to the vault root. [[Study Configuration|AAPP study configuration]] is the compact course-specific configuration; [[AAPP Study Prompt]] is the short launcher. The vault-root `AGENTS.md` routes matching tasks to the skill, including a direct-file fallback when the current chat's skill catalog has not refreshed.

New second-half notes should have a more logical concept-based organization than the archived notes: orientation and prerequisites, coherent main sections with their diagrams and worked examples together, then synthesis and revision. Keep the established English explanatory depth, Obsidian formatting, and useful authoritative external sources. Give distinct explanatory slide schemes systematic coverage, including vector figures, and inspect their readability. The skill and configuration define these defaults; older review passages below record historical first-half work.

Workflow setup and the pilot diagram export under `outputs/study-skill-setup-2026-11-14/` preceded lecture-note generation. The separate production run below now covers the four supplied second-half decks.

### Second-half notes and source mapping — 2026-11-14

Created one concept-ordered chapter per deck, with the supplied speech integrated into the corresponding explanations, actual slide schemes beside the concepts they teach, authoritative external clarification, and original revision exercises with collapsed solutions. All 173 physical PDF pages are assigned to note sections in the run's coverage map; title, reference, and repeated animation pages are consolidated rather than copied as separate sections. Forty-eight distinct slide-page figures are included.

| Source deck | Pages | Study note | Speech and edition | Figure pages |
|---|---|---|---|---|
| [[01-Parallel AlgorithmsandParallelProgramming.pdf]] | 42 | [[Parallel Programming Foundations]] | [[first.txt]], previous edition: introduction through Halide | 3, 5, 7, 13, 14, 26 |
| [[02-Parallel Design.pdf]] | 33 | [[Designing Parallel Programs]] | [[second.txt]], previous edition: PCAM through profiling | 5, 7, 8, 9, 10, 14, 18, 27, 28 |
| [[03-Patterns-a.pdf]] | 70 | [[Parallel Patterns - Dependencies and Map]] | [[third.txt]], current year: dependencies through unary/n-ary map; [[fourth.txt]], current year: fusion, related patterns and SAXPY | 11, 16, 18, 22, 30, 32, 33, 34, 39, 41, 46, 52, 53, 54, 55, 57, 59, 62, 64, 70 |
| [[03-Patterns-b.pdf]] | 28 | [[Parallel Patterns - Reduce and Scan]] | [[fourth.txt]], current year: core reduce/scan, numerical qualifications, tiling and fusion | 7, 8, 9, 11, 13, 14, 16, 20, 21, 22, 24, 26, 28 |

These matches are based on topics, not inferred recording dates. The two previous-edition excerpts still jointly fill one missing current-year recording. The current-year fourth export covers the core reduce/scan topics even though it also continues Patterns A. Speech does not walk through every numerical example or application; those details use the supplied slides and labelled supplementary reasoning. No timestamps exist in these exports.

Current coverage policy: explain the entire available deck now and enrich the same note when more speech arrives. Complete coverage refers to the supplied PDFs, not to an entire future lecture sequence or exam syllabus. Outstanding source limits are:

- Deck 03b lists sorting in its outline but supplies no developed sorting section. Its scan-application list is not a set of complete application algorithms, and the lecturer skips that list. The compaction trace is explicitly supplementary.
- The final part of `fourth.txt` explains indexed gather beyond the supplied slide decks. A labelled lecture extension retains its definition and access-model qualifications in the reduce/scan note. The corresponding slides remain unavailable.
- Decks 01 and 02 use previous-edition speech. Their technology tables are retained as course-era comparisons; older assessment remarks and product-support claims do not establish current rules or compatibility.
- No notebooks, device kernels, or benchmarks were executed. Implementation examples are explanatory; the SAXPY graph is the supplied slide's measurement.

The source-checking pass distinguishes actual code and figures from ideal alternatives. It flags page 5's offset-pointer notation in deck 01; the top-level Fibonacci wrapper versus a hypothetical fully recursive task tree in deck 02; the WAR loop on deck 03a page 18, different data-flow examples on page 32, SAXPY arithmetic mismatches at indices 7 and 8 on pages 61–64, and the scalar OpenCL parameter on page 68. For deck 03b, the tiled reduce/scan figures contain sequential summary chains; logarithmic summary bounds explicitly require replacing those chains with parallel trees. Reduction and maximum-scan input order was checked visually rather than copied from interleaved extracted labels.

External clarification uses Foster's original PCAM chapters, official GCC and Halide documentation, the OpenMP and OpenCL specifications, Blelloch's scan chapter, and NVIDIA's floating-point white paper. Citations accompany the supported claims. Some candidate pages were inaccessible, so only accessible replacements were cited; the detailed source-access record stays with the run artifacts.

Full-file PDF SHA-256 baseline for this production run:

```text
d84a9e22d17fed798ca98cdd219f8b75f548232a66c905d71f16015dd30b7e5c  01-Parallel AlgorithmsandParallelProgramming.pdf
fa838e010cd3c1e1609b8d293b0d19cb33c36096848df12fd2b98f37863034f3  02-Parallel Design.pdf
b85bbac0bc55466f16d01ec4177474f04d6b85477991dcb409d0a82372368f75  03-Patterns-a.pdf
57be9ecc4d1aaef62633c04e5d1cc85114963d6f87124896e3f85fd6266cfbd0  03-Patterns-b.pdf
```

Extraction inventories, contact sheets, section/page coverage, transcript hashes and passage identifiers, figure manifests and omission reasons, reading-size figure proofs, calculation checks, reference/format checks, preservation checks, and pre-edit snapshots are retained under `outputs/aapp-second-half-notes-2026-11-14/`. Finished figures live in the course's `Attachments/<deck topic>/` folders. The first-half archive and pre-existing course sources are protected by the run's 183-file fingerprint baseline.

Verification passed for the four new notes and three updated course documents: 399 internal references, including 77 heading/block targets and 73 physical-PDF-page links. All 48 figure files decode and match their export hashes and source pages; every exported figure was also visually inspected at reading size. YAML properties, table columns, code fences, and math delimiters passed. All 183 protected pre-existing files are byte-for-byte unchanged, including the original slide PDFs, four transcripts, first-half notes and figures, question bank, recap, and notebooks. The archived portions of the index and historical source mapping are unchanged. Thirty-six named arithmetic/invariant checks passed, including 1,092 short noncommutative prefix cases supporting the ordered-tree explanation; these finite checks supplement the derivations rather than replace them.

## Location and conventions

- Vault: `/home/matteo/Documents/obsidian` (lowercase). The uppercase `/home/matteo/Documents/Obsidian` path in the reusable prompt does not exist in this environment.
- Course: `University/Advanced Algorithms and Parallel Programming/`; active second-half source PDFs in `Slides/`, transcripts in `Transcripts/`, and one substantive note per deck in `Notes/`. Exclude the respective `First Half/` subfolders from active scans. Archived sources and notes are in `Slides/First Half/` and `Notes/First Half/`; selected renders remain in `Attachments/<note topic>/`.
- English, explained exam-preparation notes. Preserve filenames, frontmatter, annotations, existing images, and useful explanations. Minimal lecture properties are `tags: [aapp, lecture]`, a quoted `lecture`, and a quoted source wikilink.
- Archived first-half lecture order: 1, 2, 3, 4, 4b, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15. Establish the second-half order from its actual sources. No deck numbered 9 is currently present; do not invent one. Include index/previous/next navigation where applicable, concept cross-links, assumptions, correctness and cost arguments, worked examples, takeaways, original exam practice with collapsed worked solutions, and revision questions with answers.
- Use wikilinks for notes and PDF pages, LaTeX for mathematics, fenced pseudocode, local Obsidian image embeds with captions and page attribution, and Markdown links for external sources. Escape alias pipes in tables. PDF references use physical PDF page numbers, not inferred labels.
- Consolidate repeated animation slides without omitting their final algorithm or proof. Inspect rendered pages when extraction misses diagrams or mathematical grouping. Label supplementary explanations and apparent slide errors. Keep the lecturer's terminology while stating necessary qualifications.
- Use the `study-notes` skill and [[Study Configuration]] for active AAPP updates; [[AAPP Study Prompt]] supplies the short invocation. The generic [[Study Note Prompts#Continue when new slides arrive]] remains available for its original workflow.

## Explanation depth for future updates

The user requested a substantially more detailed treatment while keeping the established style and structure (2026-10-12). Topic coverage alone is not sufficient. Explain why each algorithmic step is valid, what each symbol represents, how an invariant is preserved, and how the intermediate calculations lead to the stated bound. Follow a short definition with intuition and a concrete example where possible. Do not leave a difficult concept as a one-sentence reference to a theorem or technique.

Preserve filenames, properties, callouts, navigation, useful images, and user annotations. For new second-half notes, use the concept-based chapter structure in [[Study Configuration]]; requested structural revisions may reorganize existing explanations while retaining their useful content. Expand within the relevant concept and avoid appending a disconnected second textbook at the end. Archived first-half notes retain their existing organization. Distinguish illustrative assumptions, exact counts, asymptotic bounds, and actual measured timings. Use examples small enough to trace fully, and add original practice to test the newly explained reasoning.

Prefer useful supplied diagrams, original exact explanatory diagrams, and selected attributed figures from authoritative external sources. Every image needs a local embed and an explanatory caption. External reproductions must identify author, work, figure/page, and source URL; original figures must be labeled as such. These notes are study aids, not a claim that new supplementary examples were assigned by the lecturer.

## Source mapping and revision baseline

*First-half archive: all source PDFs listed below now live in `Slides/First Half/`, and their notes in `Notes/First Half/`. The recorded filenames, coverage, and fingerprints remain valid. Record future second-half sources separately under the active scope above.*

At the initial 2026-10-12 review, no earlier Course Workflow or source fingerprint record was present. Lectures 6 and 7 were then new to the note collection (no corresponding notes or index entries); their filesystem arrival dates are not asserted. The six existing notes were compared with deck topics and page references, and no additional substantive coverage gap was identified in that comparison. Historical revision status before that baseline cannot be established. On 2026-10-26, all eight baseline hashes still match, and six additional decks were identified and given new notes. On 2026-11-01, those fourteen hashes still match and lecture 15 is the sole new deck. The current mapping covers fifteen PDFs and 577 physical pages.

| Source | Pages | Note | Coverage |
|---|---|---|---|
| [[lecture1-Intro-Course2026-2027.pdf]] | 12 | [[Course Introduction]] | 1–12: objectives, syllabus, prerequisites, assessment and contacts |
| [[lecture2-AlgorithmAsRecipe.pdf]] | 23 | [[Algorithm as recipes]] | 1–23: complexity, sorting, recurrences, mini-lab fragments |
| [[lecture3-DandC.pdf]] | 47 | [[Divide and Conquer]] | 1–47: recursive design, search, powering, matrices, VLSI layouts and conclusion |
| [[lecture4-PRAM.pdf]] | 36 | [[PRAM]] | 1–36: models, metrics, patterns, resource simulation, scaling and lab overview |
| [[lecture4b-ISPC.pdf]] | 45 | [[ISPC]] | 1–45: compilation, gangs, masks, reductions, tasks, matrix multiplication and Mandelbrot |
| [[lecture5-Randomization.pdf]] | 27 | [[Randomized Algorithms]] | 1–27: probability models, hiring, Las Vegas/Monte Carlo and sampling |
| [[lecture6-MinCut.pdf]] | 24 | [[Minimum Cut]] | 1–24: contraction, proof, repetition, Karger–Stein, counting corollary and references |
| [[lecture7-Sort.pdf]] | 96 | [[Sorting]] | 1–96: quicksort (4–49), lower bounds (51–59), counting (60–79), radix (80–88), historical appendix (89–96) |
| [[lecture8-Select-ith.pdf]] | 36 | [[Selection and Order Statistics]] | 1–36: ranks/extrema (3–8), randomized selection and expectation (9–24), deterministic selection (25–36) |
| [[lecture10PrimalityTest.pdf]] | 27 | [[Primality Testing and Cryptosystems]] | 1–27: primality and checked powering (2–15), security/public keys (16–23), RSA and extended Euclid (24–26), acknowledgments (27) |
| [[lecture11RandomDataStructures.pdf]] | 50 | [[Randomized Data Structures]] | 1–50: dictionaries (3–8), treaps and split/join (9–29), skip lists and probability guarantees (30–49), acknowledgments (50) |
| [[lezione12DynamicProgramming.pdf]] | 34 | [[Dynamic Programming and LCS]] | 1–34: motivation and LCS (3–12), recurrence/proof (13–19), recursion/memoization (20–29), tabulation/reconstruction/space exercise (30–33), acknowledgment (34) |
| [[lezione13Dynamic ProgrammingBDD.pdf]] | 36 | [[Binary Decision Diagrams]] | 1–36: ROBDDs and tables (3–13), ITE/caches/complements (14–24), composition (25), ordering/memory (26–31), variants/ZBDDs/combinational sets (32–36) |
| [[lezione14AmortizedAnalysis.pdf]] | 44 | [[Amortized Analysis]] | 1–44: tables/aggregate method (3–20), accounting (21–25), potential/telescoping/first insertion (26–42), conclusions/acknowledgments (43–44) |
| [[lezione15CompetitiveAnalysis.pdf]] | 40 | [[Competitive Analysis]] | 1–40: cover/roadmap (1–2), list model and online/average-case analysis (3–10), MTF and competitive models (11–15), inversion potential and proof (16–29), free moves/startup/interpretation (30–32), paging/LRU/MIN (33–37), implementation examples/takeaways/references (38–40) |

SHA-256 of the full source PDF bytes, recorded 2026-10-12:

```text
cbc5b0e85419a296ed8f541b15efdc10a4fbbf872158fb76c169500aa0d7a4db  lecture1-Intro-Course2026-2027.pdf
fdffc1b9019ed970eadda01f2fa79757105317400beb6115a3217a146747e35b  lecture2-AlgorithmAsRecipe.pdf
cd5d3c5a5355456236397fde05e0b97e49923b2d2de24482f918103c98ebff3e  lecture3-DandC.pdf
487c574dfa68dbf84b8282086c1ce2be827f9b3066ff780020d36ca99181399b  lecture4-PRAM.pdf
bb8174f6cef2edf0d9c03739cbef1b0cf210ab88223ac2cf5dbe3f701064b0b4  lecture4b-ISPC.pdf
616d6de645ad213ee44a40a0029342e760b6b9e7e852aebc043283dd1b385665  lecture5-Randomization.pdf
ca12b64251a6de0e63669432feb8d0cf05a3a1bb8eadd1fc9c3db0911f11f23a  lecture6-MinCut.pdf
c9c24973d1304f754ee850d59623fb1c0e3895908da1773938bec62f241dbc11  lecture7-Sort.pdf
```

For future updates, compare these hashes and the page mapping before editing. A changed hash signals that inspection is required; it does not by itself establish a substantive content change. Preserve user additions and document meaningful differences here rather than rewriting whole older notes. Add a row and fingerprint for each new source deck.

Additional SHA-256 baseline recorded 2026-10-26 (the eight hashes above were rechecked unchanged):

```text
05641bcccc89a040da4b30162298d292d4841902a6a72cbd96f7215e05e7fc2c  lecture8-Select-ith.pdf
c3c017fd35ec1fa597297bd3872c5905f421a9daf62a809c8492a60c050bedda  lecture10PrimalityTest.pdf
36276b6eaa48462988bf9722905b8452e8203accb6d28def208bb672f20d4fcc  lecture11RandomDataStructures.pdf
6c80e80ff8ef6372922583770866e71b9121932db3bbe373531dc37fd091f3ee  lezione12DynamicProgramming.pdf
03b96d51d49da627677172503be004657e522b44e6ebc6477e90bdaff20fbe56  lezione13Dynamic ProgrammingBDD.pdf
3303255e49ba9a6c6992d77237c233168e1acbb408e3aaabfb942f830a48283a  lezione14AmortizedAnalysis.pdf
```

## Changes in the initial review — 2026-10-12

- Created [[Minimum Cut]] and [[Sorting]], covering both new decks with explanations, derivations, traces, original practice and solutions. Added six selected local slide images with source captions.
- Added the lectures to [[AAPP Index]], reading routes and practice links. Updated [[Course Introduction]] to eight supplied decks and linked the new applications from [[Randomized Algorithms]], [[Divide and Conquer]], and [[PRAM]]. Existing properties and images were preserved.
- Minimum-cut qualifications: nontrivial cuts, connected inputs, multiplicity-weighted edge sampling, conditional survival, single-run versus amplified work, exact small-graph base case. Corrected the apparent `n < 6` stopping error for the supplied ceiling formula and the “upper bound” wording on page 13.
- Sorting qualifications: distinctness for quicksort's expectation, recursion stack versus partition storage, stable placement, integer-key model, digit ceilings and the 2000-key pass example. Verified the parentheses in page 47's proof visually: there is no sign error. Corrected the historical company chronology on page 90 with a Census Bureau citation.
- Supplementary checks used Aspnes's Yale randomized-algorithm notes, Vigoda's min-cut lecture notes hosted at UCSB, MIT 6.006 sorting notes, and US Census Bureau history. Citations appear beside the relevant additions. The Georgia Tech URL for Vigoda returned HTTP 403; the UCSB copy was accessible. No external visuals were needed because the supplied diagrams suffice.

## Outstanding gaps and scope — 2026-10-12 (historical)

The statements in this section record the earlier collection state. See [[#Current gaps and scope — 2026-11-01]] for current availability and coverage.

- No newly supplied technical deck remains without a substantive note. Lecture 7's historical appendix is summarized for its relation to stable digit sorting; it is not transcribed verbatim, and its incidental anecdotes were not all independently verified.
- The eight decks do not establish full exam coverage. No additional explicit topic exclusions were found. Assessment statements remain attributed to the uploaded 2026–2027 introduction, not independently verified against later announcements or WeBeep.
- Still awaiting dedicated material for selection/order statistics, primality testing/cryptosystems, skip lists/treaps, dynamic programming, amortized/approximation/competitive methods, and further parallel tools and patterns announced by the introduction. Do not mark randomized selection covered simply because quicksort is now covered.
- Separate Colab notebooks mentioned by the review/PRAM slides were not supplied in the course folder. Existing notes explain the visible fragments and proposed experiments; they do not verify unavailable notebook contents or reproduce benchmark measurements.
- Source labels differ: introduction and min-cut are 2026–2027, the recipe review is 2023–2024, and sorting is 2021–2022. Preserve these provenance distinctions.

## Verification

Review checks include resolving course wikilinks and heading anchors, checking PDF page bounds, opening embedded image files, checking Markdown table separators and property syntax, and recalculating the new worked examples. Source PDFs and pre-existing images are retained unchanged. A source fingerprint allows later verification of that statement and reliable revision detection.

Results for this review: 294 internal references resolved (including heading anchors and PDF page checks), 31 image references opened successfully, all 10 Markdown files had valid YAML properties, and table column checks passed. Recalculated new probability budgets, exact quicksort comparison counts, partition/counting/radix traces and digit-cost examples; checked the stated quicksort sum inequality and Karger–Stein contraction progress on representative integer ranges. These arithmetic checks supplement the derivations; finite checks are not proofs.

## Detailed explanation pass — 2026-10-12

All eight lecture notes and their corresponding PDFs were reviewed again, using extracted text and rendered pages. The source decks and source mapping remain the same; this pass expands the explanations rather than adding a new lecture. The earlier statement of substantive topic coverage should not be read as a claim that the earlier explanatory depth was sufficient.

| Note | Main expansions |
|---|---|
| [[Course Introduction]] | Meaning of design/analysis/assessment; distinctions between syllabus methods; decomposition and communication vocabulary; worked study approach; assessment-threshold reasoning |
| [[Algorithm as recipes]] | Input/cost models, explicit asymptotic constants, comparison counts, full merge trace, recursion-tree totals, Dijkstra trace, distinction between evaluating a recurrence and implementing its recursion tree |
| [[Divide and Conquer]] | Recursive proof obligations, unsuccessful binary search, power call/return trace, matrix-block reasoning, all Strassen cancellations, compounded savings, geometric interpretation of layout recurrences |
| [[PRAM]] | Synchronous semantics, address-by-address legality, EREW broadcast, CRCW OR, work/cost picture, work/depth lower bounds, row map, reduction correctness, allocation table, complete scan traces, resource simulation, scaling and serial-fraction reconciliation |
| [[ISPC]] | Scalar/SIMD distinction, interfaces, values versus addresses, mask trace, partial gangs, Taylor update derivation, local counting, exact shuffle states, task granularity, row access patterns, complex arithmetic and divergence |
| [[Randomized Algorithms]] | Sample spaces, order of quantifiers, indicator construction, all six three-applicant orders, harmonic-growth intuition, shuffle proof, error direction, stopping versus waiting, independent versus dependent sampling |
| [[Minimum Cut]] | Cut partitions, lifting and multiplicities, bridge diagram, conditional probability factors, amplification algebra, threshold intuition, independent graph copies, recursive-success interpretation, per-level work |
| [[Sorting]] | Partition-swap reasoning, recursion-tree counts, four-rank expectation, induction slack, full telescoping algebra, decision-tree leaves, output blocks, stability counterexample, digit extraction and key-range reasoning |

Added 14 local visuals: eight original explanatory diagrams, five additional slide-page images, and the diagram panel of Blelloch's Figure 1.4(a), attributed beside the embed. Existing images were retained. Added eight original practice problems across the seven technical notes (two in PRAM, one in each other technical note). Corrected a malformed PRAM title line and a newly added external anchor during verification; preserved the remaining pre-existing note text and metadata.

External checks focused on the ISPC user/performance guides, Blelloch's scan chapter, Blelloch and Maggs on work/depth, Aspnes on probability, Vigoda on min-cut, and MIT's integer-sorting notes. Added worked examples and original diagrams were independently calculated. The ISPC code remains explanatory: no compiler/benchmark run is claimed. Previously recorded gaps—unsupplied notebooks, unverified later course announcements, and broader syllabus material—remain.

Verification for the detailed explanation pass: all 338 internal references resolved, including heading anchors and PDF page bounds; all 45 image references opened successfully. YAML properties and Markdown table columns passed checks. All eight source PDF hashes match the recorded baseline (310 pages total). The pre-pass note text remains in order, with only the malformed PRAM title corrected; pre-existing frontmatter is unchanged. New worked traces were recalculated, including insertion comparison counts, scan stages, processor allocation, row products, scaling fractions, ISPC shuffle states, hiring permutations, min-cut contraction thresholds, and quicksort telescoping counts. Visuals were inspected for readable labels and correct correspondence with the prose. Arithmetic checks support the explanations and do not replace their proofs.

## Completion check — 2026-10-13

After the interrupted chat, a fresh check confirmed that all eight expanded lecture notes are present and correspond to the eight source decks (310 pages). All 345 internal references across the collection and Study Note Prompts resolved, and all 45 image embeds opened successfully. Note properties, heading targets, PDF page bounds, table columns, and code-fence balance passed validation; source hashes still match the baseline. Key new worked calculations were independently repeated successfully. This confirms completion and file integrity; it does not claim unavailable notebooks were tested or later exam announcements verified.

Added a standalone note-question tutoring prompt to Study Note Prompts, including step-by-step explanations, small worked examples, prerequisite/source checks, and optional comprehension practice. Corrected that prompt note's example course paths to the existing lowercase vault path.

## New slide batch — 2026-10-26

Compared the current Slides directory with the recorded source mapping and full-file hashes. Six decks were absent from the mapping and had no lecture notes: lectures 8, 10, 11, 12, 13 and 14, totaling 227 new PDF pages. All eight earlier source PDFs match the 2026-10-12 baseline, so no substantive PDF revision is inferred for those decks.

Created one substantive English note per new deck, with source page references, definitions and assumptions, algorithms, correctness arguments, derivations, worked traces, takeaways, revision answers, and 24 original exam-style exercises with collapsed solutions. Added 18 local slide-page images with captions. No external visual was needed: the supplied diagrams cover the new explanations. Animation sequences are consolidated, and covers/acknowledgments are recorded as provenance rather than transcribed.

| Note | Significant explanations and qualifications |
|---|---|
| [[Selection and Order Statistics]] | Exact paired-extrema counts; local rank updates; conditional linear-expectation proof with odd/even sums; full-group median-of-medians discard proof; unequal recurrence; why the simple triples proof lacks linear slack. Page 7's strict “less than” claim fails for odd sizes. Rendered pp. 22–23 and 35 have correct outer parentheses. |
| [[Primality Testing and Cryptosystems]] | Numerical versus bit-length complexity; pseudoprime/Carmichael distinction; checked-power trace for 341; explicit standard Miller–Rabin variant and independent error budget; output-conditioned probability correction; RSA gcd condition, full-domain correctness, extended-Euclid and encryption/signature examples. Page 15's base-count domain is contradicted by n=9; page 24's nondivisibility condition is insufficient. |
| [[Randomized Data Structures]] | Unique min-priority treaps; indicator/harmonic path proof; rotations and full update traces; exact expected rotation formula; split/join and discrete-key qualification; skip-list predecessor trace, promotion/space/height calculations, and distinction between height and search-path bounds. Page 24's “2 rotations” is an upper-bound shorthand, and its “depth” counts visited nodes. |
| [[Dynamic Programming and LCS]] | Both recurrence proofs; base cases; state counts versus recursive occurrences; full small and slide tables; explicit witness traceback; memoized worst-case versus visited-state work; rolling-row length computation. Page 9's masks select positions, not necessarily distinct symbol strings. Linear-space witness reconstruction is distinguished from length-only storage. |
| [[Binary Decision Diagrams]] | Shannon cofactors; reduction/canonicity proof; unique versus computed tables; full ITE trace; operand-state complexity with cache-retention assumptions; complement normalization; constant checking/composition; ordering and collection; ZDD semantics and declared universe; final combinational-set diagrams. Page 6's output-linear wording is not a general bound; page 31's final locality bullet is incomplete. |
| [[Amortized Analysis]] | Exact total-copy formula; accounting invariant; telescoping potential; full ten-operation trace; first-operation exception; allocation-per-slot alternative prompted by the bank's wording. The first-insertion issue is explicitly posed by page 42, not presented as an unnoticed error. |

Integrated all six notes into the index, supplied-lecture reading order, topic routes and practice links. Older lecture changes are focused: introduction coverage/status, sorting's next lecture and selection connection, divide-and-conquer applications and modular powering, randomized-algorithm applications, and PRAM notebook availability. Existing filenames, frontmatter, annotations and images are retained.

The question bank changed during this review to its current 552 unanswered entries from 58 distinct 2022–2026 papers. Preserve that newer content: this slide-note pass only replaces seven obsolete “no dedicated note” notices with relevant study links. It does not write answers, change question IDs, or claim to have performed the bank expansion. The index now reflects the current count.

External explanations were checked against CMU's selection, LCS and amortized-analysis lectures; Menezes–van Oorschot–Vanstone's *Handbook of Applied Cryptography*, Chapters 4 and 8; Aragon–Seidel's treap paper; Pugh's UMD-hosted *Skip List Cookbook*; Bryant's annotated BDD paper; and CUDD's user/programmer manuals. Citations are placed next to the relevant clarifications. The direct UMD original skip-list PDF and an attempted Rice-hosted BDD reference were inaccessible; the UMD Cookbook, Bryant paper and CUDD manuals were available alternatives. No later WeBeep announcement was accessed.

## Current gaps and scope — 2026-10-26

*Historical collection state; see [[#Current gaps and scope — 2026-11-01]] for the latest review.*

- All fourteen supplied slide decks have a substantive corresponding note. No revised baseline PDF was detected. The collection is not a claim of complete exam coverage.
- No lecture-9 deck is present. Further material remains needed for approximation, competitive/online algorithms including move-to-front, further string-matching topics, disjoint sets, and broader parallel tools/patterns. Historical bank questions are evidence of past questions, not new current-year syllabus rules. The introduction explicitly excludes CUDA from the current syllabus; keep its historical bank entries without treating them as current requirements.
- Lecture 12's O(min(m,n))-space exercise is explained for the LCS length. A complete linear-space witness-reconstruction algorithm is not supplied in that deck. Lecture 11 gives treap Union but no skip-list Union algorithm; the corresponding historical question is not fully covered by the supplied slides. The bank remains intentionally unanswered.
- Five local notebooks now exist in Notebooks/: [[lecture3-DandC-profiling.ipynb]], [[01_pram_reduction_prefix_sum.ipynb]], [[02_amdahl_gustafson_scaling.ipynb]], [[03_strong_weak_scaling.ipynb]], and [[04_ispc.ipynb]]. Their titles/section headings were inspected, resolving the earlier “no local notebooks” status. Their code, benchmark outputs and external downloads were not executed or independently validated in this slide-note pass; equivalence to original Colab links remains unestablished.
- Source years differ: selection/primality covers are 2026–2027; randomized-data-structure and BDD covers 2025–2026; LCS 2021–2022; amortized analysis 2023–2024. Retain these labels alongside the earlier provenance distinctions. Assessment rules remain attributed to the uploaded introduction, without verification against later announcements.
- BDD page 31 ends with an incomplete memory-locality bullet. Its missing continuation is not reconstructed. No other new slide page was unreadable; mathematical overbars, roots, superscripts, and grouping were checked on renders when extraction was ambiguous.

## Verification — 2026-10-26

Validated 18 Markdown files (17 course files and Study Note Prompts): 1915 actual internal references resolved, including 741 heading/block targets and 824 physical-PDF-page references. All 78 image embeds loaded successfully (73 distinct images). YAML properties, table columns and code-fence balance passed. Literal links inside fenced prompt examples are excluded from reference resolution. All fourteen slide hashes match the recorded mapping; the earlier eight remain unchanged. The 552 current question entries are byte-for-byte unchanged from the snapshot taken immediately before the seven study-link edits.

Recalculated the new selection trace and odd/even expected-size sums; checked deterministic discard thresholds; compared checked-power and standard strong tests on small odd integers; verified the pseudoprime/root examples and RSA recovery for every representative in both illustrative moduli; enumerated priority permutations through size seven for treap path expectations and actual insertion rotations; recalculated both small LCS tables and every cell of the slide example; checked ITE truth values/complement identities and the ordering example; and checked both dynamic-table cost models and potential identities through 10,000 appends. No discrepancy remained. These finite checks support the supplied derivations and are not substitutes for their proofs. No notebook or benchmark execution is claimed.

Intermediate source text, selected renders, source manifest, arithmetic/reference audit scripts and results, and pre-edit snapshots are in outputs/aapp-update-2026-10-26/. Snapshot filenames use a non-Markdown extension so they do not create duplicate vault-note titles.

## New slide review — 2026-11-01

Compared all fifteen PDFs with the recorded mapping and full-file SHA-256 baselines. Lecture 15, [[lezione15CompetitiveAnalysis.pdf]], is the sole new source: 40 pages, bringing the supplied collection to 577 pages. All fourteen older hashes match. No revised older source was detected, and no older note was rewritten as a source-revision update.

New source SHA-256 baseline:

```text
7a80acec8eff38796d3b498fc99efedba95b6e0c403e06113813507c2db239ee  lezione15CompetitiveAnalysis.pdf
```

Created [[Competitive Analysis]] in the established English study-note style. It covers every supplied topic: rank/swap costs, online/offline information, the tail adversary, fixed-order average costs, MTF and locality, competitive quantifiers and startup terms, the complete four-set inversion-potential proof, free-forward moves, recency/paging, LRU and MIN, the eight-versus-five-fault trace, unequal/equal-capacity guarantees, and implementation examples. Consolidated repeated proof slides without losing their final statements. Added six original exam-style exercises with collapsed solutions, revision answers, worked cost/potential traces, an original reverse-order stress test, and five locally rendered slide images with captions and physical-page links.

Significant qualifications and supplementary explanations:

- PDF page 10 labels a one-search expectation as a sequence total. The note flags the notation mismatch and derives the appropriate fixed-order sequence expectation. The average-cost exchange argument and numerical example are supplementary.
- The tail adversary is qualified for deterministic strategies; its constructed sequence may depend on the strategy. The notes do not claim one fixed sequence defeats every possible online strategy or transfer an adaptive adversary argument to randomized algorithms without a model.
- Distinguish paid MTF's exact cost $2r-1$ and factor 4 from free-forward MTF's cost $r$ and factor 2. A supplementary derivation explains the latter. Potential depends on both lists, comparator swaps contribute to its change, and initial disagreement produces an additive term rather than a per-request guarantee.
- Original reverse-order requests give paid MTF/OPT ratio $4-6/(n+1)$; the note proves the static comparator optimal for this example and illustrates failure of a pointwise factor-4 claim.
- Paging counts faults rather than list scan distance. The supplied general $k/(k-h+1)$ theorem is recorded with its startup term; a labeled supplementary phase proof explains only the equal-capacity case. MIN's five-fault slide schedule is also checked against an example-specific lower bound. No proof of the full unequal-capacity theorem is claimed to be present in the deck.
- Physical PDF pages differ from printed labels from page 23 onward (for example, PDF page 37 is labeled 39). References follow physical pages. The cover supplies no academic-year label; none is inferred.

External checks used Sleator and Tarjan's original 1985 paper (including a visual check of Theorem 6), CMU 15-451's online-algorithm notes for the supplementary equal-capacity phase proof, and official Linux Multi-Gen LRU and Redis eviction documentation for the slide's implementation examples. Citations appear beside the relevant explanations. All four sources were accessible. Supplied diagrams suffice, so no external visual was needed. Real implementations are described as variants/approximations, without transferring ideal LRU's theorem to them.

Integrated lecture 15 into [[AAPP Index]], the lecture table, study routes, and practice links. Updated [[Course Introduction]]'s coverage and outstanding-topic statements. Added next-lecture navigation and the two-state potential connection in [[Amortized Analysis]]. Replaced only the obsolete section-16 theory notices in [[Past Exam Question Bank]] and [[Exam Recap]]; question prompts, IDs, user answers, feedback, completion markers, and all other recap sections are preserved.

## Current gaps and scope — 2026-11-01

- All fifteen supplied slide decks now have corresponding substantive notes. Lecture 15 was the only new source; no previously mapped deck changed. No page of the new PDF remains unreadable or unprocessed.
- No lecture-9 deck is present. Dedicated approximation material, further string-matching topics, disjoint sets, and broader parallel tools/patterns remain outside the supplied technical decks. Competitive/online list update and LRU paging are now covered and should no longer be described as awaiting slides.
- Lecture 15 states the full unequal-capacity LRU theorem without proving it. This note explains its parameters and provides a supplementary equal-capacity proof, not a full derivation of the resource-augmentation theorem. Insertion/deletion extensions for list update and randomized paging are not developed by this deck and are not added as exam requirements.
- Earlier gaps remain: lecture 12 supplies a linear-space LCS-length exercise rather than complete linear-space witness reconstruction; lecture 11 does not supply skip-list Union; BDD PDF page 31 has an incomplete memory-locality bullet whose continuation is not reconstructed.
- The five local notebooks recorded in the 2026-10-26 review remain available but were not executed or revalidated in this slide-note update. No benchmark measurements or equivalence to external Colab versions are asserted.
- The bank and recap contain ongoing user work. This update adds study links without answering or reviewing pending entries. Historical questions are not current-year syllabus rules. Keep historical CUDA entries, while preserving the introduction's explicit CUDA exclusion.
- Administration and exam scope remain attributed to the uploaded 2026–2027 introduction. No later WeBeep announcement was accessed. Earlier source-year differences remain; lecture 15 has no academic-year label on its cover.

## Verification — 2026-11-01

Source extraction, contact sheets covering all 40 slides, the external theorem check, pre-edit snapshots, the source manifest, and calculation/reference audit scripts and results are retained in outputs/aapp-update-2026-11-01/. Snapshot and draft extensions avoid duplicate Markdown note titles. Temporary local PDF/image/YAML libraries were used because system PDF utilities were unavailable; their versions are recorded with the audit artifacts.

The recap acquired its completed PRAM-algorithms section during this review, and the index's recap summary was also updated concurrently to three completed sections and 86 reviewed questions. That content and its properties are preserved; this slide update only changes the recap's section-16 theory notice. The initial snapshot, a documented reconstruction of the later pre-link recap content, and their diff are retained for audit. A new user answer in AAPP-04-001 also appeared during verification and was retained. Reference checks compare all 552 protected question prompts, source references and IDs, while logging concurrent answer/feedback changes rather than treating them as edits made by this slide update.

Validation passed for 20 Markdown files: 2254 internal references, 905 heading/block targets, 954 physical-PDF-page references, and 83 image embeds (78 distinct images). All image files decoded, and YAML properties, table columns, code fences, source mapping, and page bounds passed. All fourteen earlier PDF hashes remain unchanged. Existing image embeds and note properties were retained, including the concurrent recap update. All 552 question prompts, sources and IDs are unchanged; ongoing answer/feedback changes are recorded separately.

Recomputed every new worked trace and numerical example. Exhaustively checked 74,421 local list-access cases through five items, including every adjacent comparator swap and permitted free promotion; independently optimized reverse-order paid sequences through five items to verify the original stress test. For 5,461 sequences over four pages through length six, compared MIN with an independent optimal-cache dynamic program and checked the stated LRU bounds for all capacities one through four and permitted benchmark capacities. No discrepancy remained. Finite arithmetic checks support the written proofs; no benchmark or notebook execution is claimed.
