---
tags:
  - aapp
  - index
---
# Advanced Algorithms and Parallel Programming

The course is organized in two halves. The first-half exam has been taken; its existing slides and notes are archived. New work now belongs to the second half.

## Second half — current work

- Put new slide decks in `Slides/` and Buzz lecture exports in `Transcripts/`.
- Create second-half study notes in `Notes/`, alongside the `First Half/` archive folder.
- Use the `study-notes` skill via [[AAPP Study Prompt]], with [[Study Configuration|AAPP study configuration]], to produce one logically organized note per deck, integrating lecture explanations, explanatory slide diagrams, and cited external sources.
- All nine supplied decks now have study notes, covering 501 physical PDF pages with 130 explanatory slide figures and complete speech integration through the 3 December MPI lecture. Use the reading order below.

| Deck | Study note | Main topics | Transcript coverage |
|---|---|---|---|
| [[01-Parallel AlgorithmsandParallelProgramming.pdf\|01 — Introduction]] | [[Parallel Programming Foundations]] | Independence, aliasing, parallelism levels, pipelines, infrastructure and Halide | [[first.txt]] — previous edition |
| [[02-Parallel Design.pdf\|02 — Design]] | [[Designing Parallel Programs]] | PCAM, decomposition, communication, granularity, mapping and Fibonacci | [[second.txt]] — previous edition |
| [[03-Patterns-a.pdf\|03a — Patterns A]] | [[Parallel Patterns - Dependencies and Map]] | Dependencies, loop transformations, structured patterns, map, fusion and SAXPY | [[third.txt]] and [[fourth.txt]] — current year |
| [[03-Patterns-b.pdf\|03b — Patterns B]] | [[Parallel Patterns - Reduce and Scan]] | Reduction, associativity, numerical behavior, prefix scans, tiling and fusion | [[fourth.txt]] — current year; core topics covered |
| [[03-Patterns-c.pdf\|03c — Patterns C]] | [[Parallel Patterns - Data Movement and Layout]] | Gather/scatter, PageRank push/pull, pack/split/bin, variable output and layouts | [[fourth.txt]] → [[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt\|17 November]] |
| [[lecture 16 - OpenMP 1.pdf\|16 — OpenMP 1]] | [[OpenMP - Foundations and POSIX Threads]] | Work/span, threads, lifecycle, synchronization, OpenMP work sharing and memory model | [[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt\|19 November]], [[Advanced_Algorithms_2026-11-24_transcript.txt\|24 November]], opening of [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] |
| [[lecture 17 - OpenMP 2.pdf\|17 — OpenMP 2]] | [[OpenMP - Runtime, Tasks and SIMD]] | Runtime/nesting, integral and false sharing, DAGs, cancellation, tasks, dependencies, SIMD and offloading | [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt\|26 November]] (pp. 1–36) and [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt\|1 December]] (pp. 37–65) |
| [[lecture 18 - MPI 1.pdf\|18 — MPI 1]] | [[MPI - Distributed Memory and Point-to-Point Communication]] | Distributed memory, cluster launch, lifecycle/thread levels, communicators, blocking P2P, `MPI_Probe`, Spike on Seven, Farfallino and non-blocking P2P | [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt\|1 December]] (pp. 1–41) and [[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt\|3 December]] (pp. 41–53) — full deck covered |
| [[lecture 19 - MPI 2.pdf\|19 — MPI 2]] | [[MPI - Communicators and Collective Communication]] | Collective contract, `MPI_Comm_dup`/`split`/`free`, `MPI_Barrier`, full Spike on Seven, `Bcast`/`Gather`/`Scatter` (+ `v`/`All`), `Reduce`/`Allreduce`, `MPI_MAXLOC` and light scattering | [[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt\|3 December]] (pp. 1–32) — full deck covered |

The curated `first.txt` and `second.txt` excerpts jointly replace **one** missing current-year recording. `fourth.txt` finishes map, covers core reduce/scan, and starts gather; the 17 November lecture resumes gather in Patterns C. The 1 December recording finishes OpenMP 2 (pages 37–65) and covers MPI 1 through physical page 41; the 3 December recording completes MPI 1 (live Spike on Seven, Farfallino, non-blocking P2P, pages 41–53) and covers all of MPI 2 (pages 1–32). See [[University/Advanced Algorithms and Parallel Programming/Course Workflow#3 December transcript and MPI refinement — 2026-12-14|current source mapping and limitations]].

## First half — archive

The fifteen existing decks (577 PDF pages) are in `Slides/First Half/`; their fifteen study notes are in `Notes/First Half/`. The lecture table, study routes, and practice links below refer to this archived collection. Consult it for prerequisites when useful; it is not a queue of second-half work. Existing note and source filenames are preserved.

Read the archived notes in lecture order and follow cross-links when a later lecture reuses an earlier idea. No deck numbered 9 was supplied, so navigation continues from lecture 8 to lecture 10.

### Lectures

| Lecture | Study note | Main topics | Slides |
|---|---|---|---|
| 1 | [[Course Introduction]] | Objectives, syllabus, prerequisites, assessment | [[lecture1-Intro-Course2026-2027.pdf\|Introduction]] |
| 2 | [[Algorithm as recipes]] | Complexity, sorting, asymptotic notation, recurrences | [[lecture2-AlgorithmAsRecipe.pdf\|Algorithms as Recipes]] |
| 3 | [[Divide and Conquer]] | Binary search, exponentiation, matrix multiplication, Strassen, tree layouts | [[lecture3-DandC.pdf\|Divide and Conquer]] |
| 4 | [[PRAM]] | Memory rules, work, cost, speedup, parallel patterns, scaling | [[lecture4-PRAM.pdf\|PRAM]] |
| 4b | [[ISPC]] | SIMD, gangs, uniform/varying data, reductions, tasks | [[lecture4b-ISPC.pdf\|ISPC]] |
| 5 | [[Randomized Algorithms]] | Indicators, hiring problem, Las Vegas, Monte Carlo | [[lecture5-Randomization.pdf\|Randomization]] |
| 6 | [[Minimum Cut]] | Contraction, survival probabilities, amplification, Karger–Stein | [[lecture6-MinCut.pdf\|Minimum cut]] |
| 7 | [[Sorting]] | Randomized quicksort, comparison lower bounds, counting and radix sort | [[lecture7-Sort.pdf\|Sorting]] |
| 8 | [[Selection and Order Statistics]] | Paired extrema, randomized selection, median of medians | [[lecture8-Select-ith.pdf\|Selection]] |
| 10 | [[Primality Testing and Cryptosystems]] | Fermat, strong primality tests, modular powering, RSA, extended Euclid | [[lecture10PrimalityTest.pdf\|Primality and cryptosystems]] |
| 11 | [[Randomized Data Structures]] | Treaps, rotations, split/join, skip lists, probability guarantees | [[lecture11RandomDataStructures.pdf\|Randomized data structures]] |
| 12 | [[Dynamic Programming and LCS]] | Optimal substructure, memoization, LCS tables and reconstruction | [[lezione12DynamicProgramming.pdf\|Dynamic programming and LCS]] |
| 13 | [[Binary Decision Diagrams]] | ROBDDs, unique/computed tables, ITE, ordering, ZBDDs | [[lezione13Dynamic ProgrammingBDD.pdf\|BDDs]] |
| 14 | [[Amortized Analysis]] | Dynamic tables, aggregate, accounting and potential methods | [[lezione14AmortizedAnalysis.pdf\|Amortized analysis]] |
| 15 | [[Competitive Analysis]] | Online/offline models, MTF and inversion potentials, LRU versus MIN paging | [[lezione15CompetitiveAnalysis.pdf\|Competitive analysis]] |

## Study routes

- **Analyze a sequential algorithm:** [[Algorithm as recipes#Asymptotic notation]] → [[Algorithm as recipes#Solving recurrences]] → [[Divide and Conquer#Comparison table]].
- **Understand parallel performance:** [[PRAM#Performance quantities]] → [[PRAM#Reduction]] → [[PRAM#Strong and weak scaling]] → [[ISPC#Two levels of parallelism]].
- **Analyze randomness:** [[Randomized Algorithms#Where randomness comes from]] → [[Randomized Algorithms#Indicator variables]] → [[Randomized Algorithms#The hiring problem]] → [[Randomized Algorithms#Las Vegas and Monte Carlo]].
- **Apply randomized analysis:** [[Randomized Algorithms#Las Vegas and Monte Carlo]] → [[Minimum Cut#Success probability]] → [[Minimum Cut#Karger–Stein]] → [[Sorting#Randomized quicksort]].
- **Understand sorting guarantees:** [[Algorithm as recipes#Sorting and correctness]] → [[Sorting#Quicksort and partitioning]] → [[Sorting#Comparison-sorting lower bound]] → [[Sorting#Counting sort]] → [[Sorting#Radix sort]].
- **Find one rank without sorting:** [[Sorting#Quicksort and partitioning]] → [[Selection and Order Statistics#Randomized selection]] → [[Selection and Order Statistics#Why expected selection time is linear]] → [[Selection and Order Statistics#Deterministic selection with median of medians]].
- **Recognize one-sided error:** [[Randomized Algorithms#One-sided and two-sided error]] → [[Primality Testing and Cryptosystems#Fermat's theorem and pseudoprimes]] → [[Primality Testing and Cryptosystems#Miller–Rabin form and one-sided error]].
- **Maintain an ordered dictionary:** [[Randomized Data Structures#Treaps: a search tree and a priority heap]] → [[Randomized Data Structures#Split and the restricted Union]] → [[Randomized Data Structures#Skip lists: fast lanes over a sorted list]].
- **Reuse overlapping states:** [[Dynamic Programming and LCS#State definition and recurrence]] → [[Dynamic Programming and LCS#Memoization: solve each requested state once]] → [[Binary Decision Diagrams#Unique table and computed table]] → [[Binary Decision Diagrams#The if-then-else operation]].
- **Separate expected and amortized costs:** [[Randomized Data Structures#Comparing guarantees]] → [[Amortized Analysis#Worst-case per operation versus worst-case sequence]] → [[Amortized Analysis#Aggregate method]] → [[Amortized Analysis#Potential method]].
- **Compare an online strategy with offline OPT:** [[Amortized Analysis#Potential method]] → [[Competitive Analysis#Competitive guarantees and the additive constant]] → [[Competitive Analysis#The inversion potential]] → [[Competitive Analysis#Proving paid-model MTF is 4-competitive]] → [[Competitive Analysis#LRU's competitive guarantee]].

## How to use these notes

Course-specific source mapping, conventions, and outstanding gaps: [[University/Advanced Algorithms and Parallel Programming/Course Workflow|Course Workflow]].

For new AAPP work, use [[AAPP Study Prompt|the second-half slides and transcripts prompt]]. Reusable workflows for other courses remain in [[Study Note Prompts]].

1. Read an explanation and reproduce its worked example without looking.
2. For each algorithm, identify the input, correctness argument, cost model, and complexity.
3. Use the revision questions to test whether you can explain the result, rather than only recall its formula.
4. Open the linked PDF pages for the original diagrams and code.

The explanations now include intermediate reasoning, round-by-round and lane-by-lane traces, and additional local diagrams. In particular, [[PRAM#Tracing the doubling scan]], [[ISPC#What the manual shuffle reduction actually changes]], and [[Sorting#Expanding the expected recurrence for four keys]] unpack steps that were previously compressed.

The notes consolidate repeated slides. Supplementary explanations and apparent slide errors are labeled explicitly. Revision questions include short answers at the end of each technical note.

## Exam practice and review

The notes have been reviewed against the supplied slides and checked with selected university materials and official documentation. Added explanations remain tied to the existing deck topics; citations appear beside the claims they support. Course administration still follows the uploaded introduction.

- [[Algorithm as recipes#Exam practice]] — sorting traces and recurrence-case selection.
- [[Divide and Conquer#Exam practice]] — recursion reuse and H-tree dimensions.
- [[PRAM#Exam practice]] — operation counts and sequential-baseline choices.
- [[ISPC#Exam practice]] — active-lane reductions and gang/task distinctions.
- [[Randomized Algorithms#Exam practice]] — expected hiring cost and sampling budgets.
- [[Minimum Cut#Exam practice]] — edge sampling, amplification budgets, recursion termination.
- [[Sorting#Exam practice]] — partition traces, expected comparisons, stability, radix cost models.
- [[Selection and Order Statistics#Exam practice]] — local ranks, exact comparison counts and two selection guarantees.
- [[Primality Testing and Cryptosystems#Exam practice]] — witnesses, error budgets, input length and modular inverses.
- [[Randomized Data Structures#Exam practice]] — treap construction, rotations, join and promotion probabilities.
- [[Dynamic Programming and LCS#Exam practice]] — tables, reconstruction, memoized states and space claims.
- [[Binary Decision Diagrams#Exam practice]] — reduction, caching, ordered composition and ZDD semantics.
- [[Amortized Analysis#Exam practice]] — exact prefix costs, potentials and allocation models.
- [[Competitive Analysis#Exam practice]] — list-update cost models, inversion accounting, startup terms, paging traces and online decisions.

The worked problems are original practice, not retrieved past-paper questions. The fifteen decks establish the current slide collection's boundaries; they do not establish that every announced exam topic has already been supplied. The introduction explicitly excludes CUDA from the current syllabus even though historical CUDA questions remain in the bank.

## Topics announced but not yet supplied

*This section records gaps in the first-half slide collection at its 2026-11-01 review. It does not establish the second-half syllabus or add requirements after the completed exam.*

Selection, primality/cryptosystems, treaps/skip lists, LCS, BDDs, dynamic-table amortization, and competitive/online methods now have dedicated notes. [[Competitive Analysis]] covers move-to-front and LRU versus offline MIN, including the paid/free list models and the distinct paging guarantee. Still awaiting lecture-specific decks for approximation, further string-matching topics, and the broader parallel tools and patterns announced by the introduction. The bank also contains disjoint-set and other questions beyond the currently supplied slide topics. A related note link does not certify complete coverage of every historical question.

## Local notebooks

Five notebook files are present: [[lecture3-DandC-profiling.ipynb]], [[01_pram_reduction_prefix_sum.ipynb]], [[02_amdahl_gustafson_scaling.ipynb]], [[03_strong_weak_scaling.ipynb]], and [[04_ispc.ipynb]]. They have not been executed in this slide-note update; see [[Course Workflow#Current gaps and scope — 2026-11-01|current verification limits]].

## Past exams

[[Past Exam Question Bank]] — 552 questions from 58 distinct 2022–2026 exam papers, grouped by topic, with original exam references, code, and diagrams. The bank's current entries and IDs are preserved; new lecture links provide study context.

[[Exam Recap]] — concise reminders for all 25 topic sections and 552 bank questions, emphasizing repeated topics, recent exams and important corrections. Sections 6–25 include supplied model answers for questions not yet attempted; recap coverage does not record study completion.
