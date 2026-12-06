---
tags:
  - aapp
  - lecture
part: second-half
lecture: "17"
source: "[[lecture 17 - OpenMP 2.pdf]]"
transcripts:
  - "[[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt]]"
  - "[[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt]]"
transcript_status: full-deck-covered
---
# OpenMP - Runtime, Tasks and SIMD

[[AAPP Index|Course index]] · Previous: [[OpenMP - Foundations and POSIX Threads]] · Next: [[MPI - Distributed Memory and Point-to-Point Communication]]

## Overview

In [[OpenMP - Foundations and POSIX Threads]], we built the foundation of shared-memory OpenMP: forking a single team, dividing regular loops or fixed sections, and protecting shared variables under a relaxed memory model. Real HPC workloads quickly push past those basics—what if you need **nested teams**, run into **hardware cache-line bottlenecks**, must **cancel** a parallel search early, traverse **irregular structures** (linked lists, DAGs, I/O pipelines) whose work is discovered at runtime, or unlock **CPU vector units (SIMD)** and **GPU accelerators**?

This chapter climbs that exact ladder of OpenMP capability step by step:

1. **Runtime control and nested teams ($\S1$):** query/configure teams programmatically and understand how nested teams number and reuse threads.
2. **Midpoint $\pi$ and false sharing ($\S2$):** see how manual loop partitioning walks straight into cache-coherence serialization—and why delegating to `reduction` fixes it cleanly.
3. **Weighted DAGs and cooperative cancellation ($\S3$):** map static task graphs onto nested `sections`, spot when serializing a non-critical branch saves resources, and exit parallel searches early with `cancel`.
4. **Dynamic tasks, dependencies, and `taskloop` ($\S4$):** break free from static loops/sections to parallelize linked lists, I/O–compute pipelines (`depend`), and arbitrary DAGs dynamically.
5. **Intra-core SIMD vectorization ($\S5$):** exploit vector registers inside every core (`simd`, `safelen`, `parallel for simd`, `declare simd`) without losing correctness on bounded dependencies.
6. **Heterogeneous GPU offloading ($\S6$):** ship compute kernels across separate host/device memory spaces with `target` and `map`—bridging directly to multi-node scaling in [[MPI - Distributed Memory and Point-to-Point Communication]].

Sources: [[lecture 17 - OpenMP 2.pdf|66-page deck]], [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt|26 November lecture]] (pages 1–36), and the opening half of [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt|1 December lecture]] (pages 37–65; no passage timestamps). Technical details are verified against the OpenMP 5.2 specification; page 13's external exercise link was inaccessible.

## 1. Runtime control, environment knobs, and nested teams

### Querying the runtime and controlling threads externally

So far we expressed OpenMP purely through `#pragma` directives. OpenMP also provides a **C runtime API** (`<omp.h>`) and **environment variables** so programs can inspect their actual team and adapt without recompiling ([[lecture 17 - OpenMP 2.pdf#page=2|PDF pages 2–4]]):

| Runtime function | Purpose |
|---|---|
| `omp_get_num_threads()` | Returns the **actual** thread count in the current team (`1` outside a parallel region) |
| `omp_get_thread_num()` | Returns the calling thread's local ID in `[0, num_threads - 1]` (`0` = primary/master thread) |
| `omp_set_num_threads(p)` | Sets the requested team size for subsequent parallel regions |
| `omp_get_wtime()` / `omp_get_wtick()` | Wall-clock elapsed time (seconds) and timer resolution for profiling |

Before launching an executable, environment variables tune execution externally—most commonly `OMP_NUM_THREADS`, `OMP_SCHEDULE` (for `schedule(runtime)` loops), `OMP_STACKSIZE`, `OMP_WAIT_POLICY`, and `OMP_PROC_BIND` (pinning threads to cores).

Always distinguish **software threads** from **physical CPU cores**: as noted in the 26 November lecture, requesting more threads than cores (**oversubscription**) does not create extra ALUs or memory bandwidth—throughput plateaus once hardware resources saturate, then slightly drops as scheduling contention grows.

### Nested parallel regions: how teams multiply and IDs reset

Placing a `#pragma omp parallel` *inside* an already active `parallel` region creates **nested parallelism**. Look closely at the thread count in the diagram below—this was a live student question in the 26 November class:

![[aapp-h2-omp2-slide-005.png|850]]

*An outer team of 3 threads enters an inner `parallel num_threads(2)` region. Each outer thread becomes the primary thread of its own 2-thread inner team, yielding $3 \times 2 = 6$ active threads—not $3 + 6 = 9$.* [[lecture 17 - OpenMP 2.pdf#page=5|PDF pages 5–10]].

Two structural rules follow immediately from how OpenMP nests regions:

1. **Work-sharing needs an active team at its own level:** placing a bare `#pragma omp for` inside one branch of `#pragma omp parallel sections` runs on only that single section thread; to parallelize that inner loop across multiple threads, it must open its own inner `#pragma omp parallel for`:

![[aapp-h2-omp2-slide-007.png|950]]

*The middle section opens a nested `parallel for` to spawn an inner team for the loop, while the outer sections run concurrently.* [[lecture 17 - OpenMP 2.pdf#page=7|PDF pages 6–7]].

2. **Thread IDs restart at `0` inside every new team:** an outer thread with ID `2` becomes inner thread `0` inside its nested team, so several threads can simultaneously report `omp_get_thread_num() == 0`! To disambiguate them when debugging, OpenMP supplies `omp_get_level()`, `omp_get_active_level()`, `omp_get_ancestor_thread_num(level)`, and `omp_get_team_size(level)`:

![[aapp-h2-omp2-slide-011.png|850]]

*Each nested team numbers its own members starting from `0`; outer ID `1` or `2` becomes inner ID `0`.* [[lecture 17 - OpenMP 2.pdf#page=11|PDF pages 11–12]].

> [!note] Modern nesting controls vs. deprecated `OMP_NESTED`
> The slides show `OMP_NESTED` and `omp_set_nested`, which are **deprecated** in [OpenMP 5.2](https://www.openmp.org/spec-html/5.2/openmpsu145.html). Modern code controls nesting depth via `OMP_MAX_ACTIVE_LEVELS` / `omp_set_max_active_levels`, supplies per-level team sizes with comma-separated `OMP_NUM_THREADS=3,2`, caps total threads with `OMP_THREAD_LIMIT`, and inspects active settings with `OMP_DISPLAY_ENV`.

### Incremental parallelism and thread IDs vs. loop indices

Comparing the two introductory examples on [[lecture 17 - OpenMP 2.pdf#page=14|PDF pages 14–15]] highlights OpenMP's **incremental parallelism** philosophy:

- **Hello World (`omp_get_thread_num()`):** prints once per thread in nondeterministic order, requiring `<omp.h>` and `-fopenmp`.
- **Directive-only `parallel for` (`schedule(static, 4)` on 10 iterations, 4 threads):** because it uses only `#pragma` directives, compiling *without* `-fopenmp` silently ignores the pragmas and builds a clean serial program! Notice also a small reading quirk: `print_message(i)` receives the **loop index** `i`, not the executor's thread ID, and with chunk size 4 across 10 iterations, threads `0, 1, 2` receive `0–3`, `4–7`, and `8–9` while thread `3` receives no chunk.

> **Bridge to false sharing:** Now that we can query `omp_get_thread_num()` and `omp_get_num_threads()`, it is tempting to parallelize a numerical loop manually instead of trusting OpenMP's built-in work-sharing and reduction clauses. Let's try that on computing $\pi$—and watch a subtle hardware bug destroy our speedup!

## 2. Case study: midpoint $\pi$, false sharing, and delegating to `reduction`

### Manual cyclic partitioning—and why it *looks* completely parallel

We approximate $\pi$ via the midpoint Riemann sum of the positive curve $f(x) = \frac{4}{1 + x^2}$ over $[0, 1]$ using $N$ rectangles of width $h = 1/N$:

$$
\pi = \int_0^1 \frac{4}{1 + x^2}\,dx \;\approx\; \pi_N = h \sum_{i=0}^{N-1} \frac{4}{1 + \bigl((i + \tfrac{1}{2})h\bigr)^2}.
$$

The diagram below shows how each rectangle's height is independent, turning the integral into a classic `map` followed by a `reduce`:

![[aapp-h2-omp2-slide-016.png|850]]

*Each rectangle evaluates $4 / (1 + x_i^2)$ independently at its midpoint; multiplying the summed heights by width $h$ yields $\pi_N$.* [[lecture 17 - OpenMP 2.pdf#page=16|PDF pages 16–17]].

Instead of using `#pragma omp parallel for`, the first version (p. 17) distributes iterations manually using cyclic strides: thread `id` walks `for (i = id; i < num_steps; i += nthreads)` (e.g., for $p = 2$, thread `0` sums even indices and thread `1` sums odd indices—disjoint residue classes modulo $p$), accumulating into its own cell `sum[id]`. Once the parallel region's closing barrier finishes, `main` sums `sum[0 .. nthreads-1]` serially and multiplies by `step`.

*(Implementation check: the slide fixes `double sum[4]`, so requesting more than 4 threads overflows the array; also combine only entries up to the actual `nthreads` returned inside the team. For a fixed thread count $p \le 4$, the cyclic grouping is completely deterministic.)*

### The hidden hardware bug: false sharing

Looking purely at the C code, this manual version seems ideal: every thread writes exclusively to its own `sum[id]` (zero data races!), and the serial summation at the end is tiny. Yet on a multicore CPU, it **scales terribly** because of **false sharing**:

![[aapp-h2-omp2-slide-018.png|850]]

*Distinct elements `sum[0]`, `sum[1]`, `sum[2]`, `sum[3]` sit contiguously inside one 64-byte cache line. Every core write invalidates the other cores' L1 copies, serializing updates in hardware.* [[lecture 17 - OpenMP 2.pdf#page=18|PDF pages 18–19]].

Because cache coherence operates on whole **64-byte cache lines** (holding up to eight 8-byte `double`s!), four threads updating adjacent cells `sum[0..3]` repeatedly fight over ownership of the *same* cache line—even though they never touch the same logical variable.

### Fixing false sharing cleanly with `reduction`

You can eliminate false sharing by padding each slot to separate cache lines, or by accumulating in a thread-local register variable and combining once at the end. Best of all, **delegate the entire pattern to OpenMP's `reduction` clause** ([[lecture 17 - OpenMP 2.pdf#page=20|PDF page 20]]):

```c
double step = 1.0 / num_steps;        /* num_steps > 0 */
double sum = 0.0;
#pragma omp parallel for reduction(+:sum)
for (long i = 0; i < num_steps; ++i) {
    double x = (i + 0.5) * step;      /* local to loop body -> automatically private */
    sum += 4.0 / (1.0 + x * x);
}
double pi = step * sum;
```

*(Note: the slide declares `x` outside the loop and lists `private(x)`; declaring `x` inside is equivalent and cleaner.)* OpenMP keeps each thread's partial `sum` in a private register/stack variable—zero false sharing—and performs an optimized final reduction at loop exit. Checking the formula on $N = 2$ ($h = 0.5$, midpoints $0.25$ and $0.75$) yields heights $64/17$ and $64/25$, so $\pi_2 = 0.5(64/17 + 64/25) = 1344/425 \approx 3.16235$. Remember from [[Parallel Patterns - Reduce and Scan#Floating-point addition is not exactly associative]] that changing thread count or reduction tree shape can shift the last floating-point bits slightly.

> **Bridge to DAGs and cancellation:** Counted loops like midpoint $\pi$ map effortlessly to `parallel for`. What if our computation is not a uniform loop, but an asymmetric **weighted task graph** (like the DAGs we analyzed in Lecture 16)—or a parallel search that should stop early the instant one thread finds the target?

## 3. Weighted DAGs with nested sections and cooperative cancellation

### Mapping a weighted DAG onto nested `sections`—and optimizing it

Let's apply Work/Span analysis from [[OpenMP - Foundations and POSIX Threads]] to implement and optimize a concrete 6-task weighted DAG (the lecturer explicitly flags this as an exam-style exercise):

![[aapp-h2-omp2-slide-021.png|950]]

*Weighted task DAG with durations `[100, 90, 50, 250, 70, 300]`: `T1` fans out to `T2`, `T3`, and `T4`; `T2` and `T3` feed `T5`; `T4` and `T5` feed `T6`.* [[lecture 17 - OpenMP 2.pdf#page=21|PDF page 21]].

1. **Compute Work, Span, and Average Parallelism:**
   - **Work:** $W = 100 + 90 + 50 + 250 + 70 + 300 = 860$.
   - **Paths from `T1` to `T6`:**
     - `T1 → T2 → T5 → T6`: $100 + 90 + 70 + 300 = 560$
     - `T1 → T3 → T5 → T6`: $100 + 50 + 70 + 300 = 520$
     - `T1 → T4 → T6`: $100 + 250 + 300 = 650$ (**critical path!**)
   - **Span:** $S = 650$, and **average parallelism:** $\mathcal{P} = 860 / 650 \approx 1.323$ (low because serial `T1 + T6 = 400` already accounts for nearly half the total work; note that the spoken walkthrough briefly misstated one weight, while the slide weights above give the exact figures).

2. **Direct OpenMP implementation using nested `parallel sections`:**
   Because the tasks are distinct functions (not loop iterations), `sections` is the right static construct. Notice why the inner `T2`/`T3` block must be **`#pragma omp parallel sections`** (using nested parallelism from $\S1$) rather than bare `sections`, so an inner barrier completes both `T2` and `T3` before `T5` starts:

```c
T1();
#pragma omp parallel sections num_threads(2)
{
    #pragma omp section
    { T4(); }
    #pragma omp section
    {
        #pragma omp parallel sections num_threads(2)
        {
            #pragma omp section
            { T2(); }
            #pragma omp section
            { T3(); }
        }
        T5();
    }
}
T6();
```

In an earliest-start schedule, `T4` runs during `[100, 350]` while `T5` runs during `[190, 260]`—so **2 useful tasks** (`T4` and `T5`) overlap while `T5` executes.

3. **Resource optimization (exam insight!):**
   Look at the entire non-critical branch `T2 → T3 → T5`: running all three **serially** takes $90 + 50 + 70 = 210$, which is *still strictly less* than `T4`'s duration of `250`! Removing the inner nested `parallel sections` and executing `T2(); T3(); T5();` sequentially inside the second outer section achieves the **exact same critical-path time ($100 + \max(210, 250) + 300 = 650$)** using only **2 threads** instead of spawning a nested team!

### Stopping early: cooperative cancellation

What if a parallel `for` loop or `sections` block searches a large graph for a single target element, and thread 3 finds it halfway through? Without early exit, every other thread wastes time scanning the remaining space. OpenMP supports **cooperative cancellation** ([[lecture 17 - OpenMP 2.pdf#page=22|PDF pages 22–30]]; [OpenMP 5.2 `cancel` specification](https://www.openmp.org/spec-html/5.2/openmpse99.html)):

```c
/* Enabled at runtime via OMP_CANCELLATION=true */
#pragma omp cancel for              /* signal the enclosing `for` region to stop */
#pragma omp cancellation point for  /* check whether another thread requested cancel */
```

*(Syntax note: always include the construct keyword—`for`, `sections`, `parallel`, or `taskgroup`—on both directives.)*

Cancellation does **not** violently kill an OS thread mid-instruction (which could leak locks or corrupt memory). Instead, it is **cooperative**: one thread raises the cancel flag, and peer threads exit only when they reach an explicit `cancellation point` or an implicit/explicit barrier. The final frame of the slide animation shows all three possible thread trajectories:

![[aapp-h2-omp2-slide-030.png|950]]

*Thread 1 raises `cancel`; Threads 0, 2, and 3 later hit `cancellation point` and abort early; the last thread never passes a cancellation point and therefore runs to normal completion.* [[lecture 17 - OpenMP 2.pdf#page=30|PDF pages 22–30]].

Choose cancellation-point frequency to balance responsiveness against check overhead, publish any found answer safely via proper synchronization, and remember that `reduction` and `lastprivate` values are **undefined** if a construct is canceled.

> **Bridge to dynamic tasks:** Notice the shared ceiling of `parallel for` and `sections`: **both require static structure**—a counted loop range or a fixed set of code blocks known at compile time. What if you must process a **linked list** (where you don't know the length ahead of time), a dynamic search tree, or an **I/O $\to$ compute $\to$ post-process pipeline**? That requires **OpenMP tasks**.

## 4. Dynamic work and pipelines: tasks, dependencies, and `taskloop`

### Separating work discovery from execution (`#pragma omp task`)

Imagine parallelizing work over a **singly linked list**. With `parallel for`, you would have to traverse the entire list serially first to count nodes, allocate a pointer array, copy every node address into it, and only then launch a parallel loop ([[lecture 17 - OpenMP 2.pdf#page=31|PDF pages 31–33]]).

**OpenMP tasks** eliminate that pre-pass by letting a thread dynamically generate units of work into a conceptual runtime task pool (note: this queue is a mental model; under [OpenMP 5.2 task semantics](https://www.openmp.org/spec-html/5.2/openmpse73.html), the runtime may either defer a new task for another thread *or* execute it immediately on the encountering thread):

```c
#pragma omp parallel
{
    #pragma omp single
    {
        for (struct node *p = head; p != NULL; p = p->next) {
            #pragma omp task firstprivate(p)
            { processwork(p); }
        }
    } /* waiting threads at this barrier actively execute queued tasks! */
}
```

Trace how every clause here works together:
- **`single`:** ensures *one* thread walks the `next` pointers so each node is enqueued once. Crucially, unlike a Pthreads barrier where waiting threads sit idle, OpenMP threads waiting at the implicit end barrier of `single` **actively pull and execute ready tasks** from the pool while the single thread keeps walking the list!
- **`firstprivate(p)`:** captures the **value of pointer `p` at task-creation time**. If `p` remained `shared`, a deferred task would read whatever later node—or `NULL`—the generator thread had moved `p` to! (Remember from Lecture 16: `firstprivate(p)` copies only the pointer address, not the node itself, so nodes must stay alive until all tasks finish.)

### Controlling task completion: `taskwait` vs. `taskgroup`

Because tasks execute asynchronously in any order the scheduler picks, **generation order does not guarantee execution order**. The classic `"A race car is fun to watch."` example makes this concrete:

![[aapp-h2-omp2-slide-034.png|950]]

*The `single` thread prints `"A "`, spawns tasks printing `"race "` and `"car "`, then immediately prints `"is fun to watch."`. `"A "` is always first, while the remaining three actions can interleave in all $3! = 6$ orders.* [[lecture 17 - OpenMP 2.pdf#page=34|PDF page 34]].

Adding `#pragma omp taskwait` right before `"is fun to watch."` pauses the generator task until all previously spawned **child tasks** finish—leaving only two valid sentences (`"A race car is fun to watch."` or `"A car race is fun to watch."`):

![[aapp-h2-omp2-slide-035.png|950]]

*`#pragma omp taskwait` forces both `"race "` and `"car "` tasks to complete before printing the suffix.* [[lecture 17 - OpenMP 2.pdf#page=35|PDF page 35]].

What if a child task spawns its *own* child tasks (grandchildren)? Here `taskwait` and `taskgroup` differ sharply ([[lecture 17 - OpenMP 2.pdf#page=36|PDF page 36]]; [OpenMP 5.2 `taskwait`](https://www.openmp.org/spec-html/5.2/openmpse93.html) & [`taskgroup`](https://www.openmp.org/spec-html/5.2/openmpse92.html)):

- **`#pragma omp taskwait`:** waits only for the current task's **direct children** generated prior to the directive.
- **`#pragma omp taskgroup { ... }`:** wraps the task-generation block and waits for **all tasks generated inside it AND all of their descendants** before leaving the block.

### Expressing pipelines and arbitrary DAGs with `depend`

Now ask the next question from the 1 December lecture: suppose a scientific application processes huge files in a three-stage pipeline—**I/O read $\to$ compute $\to$ post-processing**. Running all three stages serially on the whole dataset fails if the file exceeds RAM, and alternates between pure I/O starvation and pure CPU utilization. We want to overlap I/O for chunk $i+1$ with computation on chunk $i$ and post-processing on chunk $i-1$:

![[aapp-h2-omp2-slide-037.png|850]]

*Within each chunk, read $\to$ compute $\to$ post-process must stay ordered; across chunks, all three stages can overlap concurrently.* [[lecture 17 - OpenMP 2.pdf#page=37|PDF pages 37–38]].

Plain `taskwait` is too coarse (it would stall the whole pipeline between chunks). Instead, OpenMP's **`depend` clause** declares exact data-flow edges between **sibling tasks** using memory addresses (or array elements/ranges) as dependency tokens ([OpenMP 5.2 `depend` clause](https://www.openmp.org/spec-html/5.2/openmpsu132.html)):

![[aapp-h2-omp2-slide-041.png|950]]

*An `out` token produced by `read(i)` matches an `in` token on `compute(i)`, which produces another `out` token consumed by `postprocess(i)`.* [[lecture 17 - OpenMP 2.pdf#page=41|PDF pages 39–42]].

```c
#pragma omp parallel default(none) shared(nchunks, read_done, computed, /* disjoint data */)
{
    #pragma omp single nowait
    {
        for (int i = 0; i < nchunks; ++i) {
            #pragma omp task firstprivate(i) depend(out: read_done[i])
            { read_chunk(i); }

            #pragma omp task firstprivate(i) depend(in: read_done[i]) depend(out: computed[i])
            { compute_chunk(i); }

            #pragma omp task firstprivate(i) depend(in: computed[i])
            { postprocess_chunk(i); }
        }
    }
}
```

Three subtleties from the 1 December lecture make this pattern shine:
1. **`single nowait`:** lets worker threads immediately jump into executing ready tasks while the generator thread is still looping through `i`.
2. **Implicit flush around tasks:** under OpenMP's relaxed memory model (Lecture 16), task boundaries imply memory synchronization along dependency edges, so you do not need manual `flush` directives between producer and consumer tasks (provided each chunk uses disjoint buffers/I/O state).
3. **`priority(p)` is only a hint:** if the generator fills a long queue of ready tasks, `priority` (capped by `OMP_MAX_TASK_PRIORITY`, default `0`) hints to the scheduler which *eligible* tasks to prefer—it **never** enforces correctness order (only `depend` does!).

The resulting dynamic schedule keeps every worker busy across mixed stages as soon as prerequisites clear:

![[aapp-h2-omp2-slide-043.png|850]]

*Three workers dynamically interleave read, compute, and post-process tasks across chunks while respecting every per-chunk dependency chain.* [[lecture 17 - OpenMP 2.pdf#page=43|PDF page 43]].

### Coarsening task overhead with `taskloop`

Every individual task carries creation and dependency-tracking overhead. When profiling reveals that fine-grained per-stage task scheduling eats too much runtime, the 1 December lecture introduces **`#pragma omp taskloop`** as a pragmatic middle ground:

![[aapp-h2-omp2-slide-045.png|850]]

*Fusing a chunk's read, compute, and post-process into one `taskloop` iteration removes inter-stage dependency tracking in exchange for coarser dynamic scheduling.* [[lecture 17 - OpenMP 2.pdf#page=45|PDF pages 44–45]].

`taskloop` partitions loop iterations across dynamically generated tasks (with an implicit `taskgroup` unless `nogroup` is added) controlled by either `grainsize(g)` or `num_tasks(k)`.

> [!warning] Slide 44 clause conflict
> PDF page 44 writes `num_tasks` and `grainsize` together on the same directive, but those two clauses are **mutually exclusive** in [OpenMP 5.2 `taskloop`](https://www.openmp.org/spec-html/5.2/openmpse74.html) (and non-strict `grainsize` allows a range of chunk sizes). Choose *one* granularity control per `taskloop`.

### Revisiting DAGs cleanly: the 8-task graph with `depend`

Compare how much cleaner arbitrary DAGs become with `depend` than with Section 3's nested `sections`! Consider the 8-task weighted DAG below:

![[aapp-h2-omp2-slide-046.png|950]]

*Eight weighted tasks: `T1`, `T2`, `T4` start immediately; `T3` waits on `T1, T2`; `T5, T6` follow `T3`; `T7` waits on `T3, T5, T6`; `T8` waits on `T4, T7`.* [[lecture 17 - OpenMP 2.pdf#page=46|PDF page 46]].

Computing total work ($W = 700$), earliest-start schedule, span ($S = 500$), and average parallelism ($\mathcal{P} = 700 / 500 = 1.4$):

| Task | Weight | Predecessors | Earliest start | Earliest finish |
|---|---|---|---|---|
| `T1` | 50 | — | 0 | 50 |
| `T2` | 50 | — | 0 | 50 |
| `T4` | 75 | — | 0 | 75 |
| `T3` | 50 | `T1, T2` | 50 | 100 |
| `T5` | 75 | `T3` | 100 | 175 |
| `T6` | 100 | `T3` | 100 | 200 |
| `T7` | 100 | `T3, T5, T6` | 200 | 300 |
| `T8` | 200 | `T4, T7` | 300 | 500 |

*(Note: in an earliest-start schedule, `T3` overlaps `T4` during `[50, 75]` and runs alone during `[75, 100]`, while `T5` overlaps `T6`; under a delayed `T4`, `T4` could overlap `T5` instead.)*

Notice how flat and readable the OpenMP `task depend` implementation is—each arrow in the DAG translates 1-to-1 into a `depend(in/out: done[k])` token:

```c
#pragma omp parallel
{
    #pragma omp single
    {
        #pragma omp task depend(out: done[0])                     { T1(); }
        #pragma omp task depend(out: done[1])                     { T2(); }
        #pragma omp task depend(out: done[3])                     { T4(); }
        #pragma omp task depend(in: done[0], done[1]) depend(out: done[2]) { T3(); }
        #pragma omp task depend(in: done[2])          depend(out: done[4]) { T5(); }
        #pragma omp task depend(in: done[2])          depend(out: done[5]) { T6(); }
        #pragma omp task depend(in: done[2], done[4], done[5]) depend(out: done[6]) { T7(); }
        #pragma omp task depend(in: done[3], done[6]) depend(out: done[7]) { T8(); }
    }
}
```

> **Bridge to SIMD:** Threads, loops, sections, and tasks now keep every **physical CPU core** busy. Yet inside each individual core sits a wide **SIMD vector unit** (e.g., 256- or 512-bit registers) that goes completely unused unless we also exploit data-level parallelism!

## 5. Exploiting intra-core vector units: OpenMP SIMD

### Forcing vectorization when the compiler is too conservative

Just as [[ISPC]] showed in the first half of the course, executing one vector instruction across $L$ SIMD lanes multiplies throughput dramatically. The schematic below illustrates how a 4-lane vector unit collapses 16 scalar additions from 32 loads, 16 adds, and 16 stores down to 8 vector loads, 4 vector adds, and 4 vector stores:

![[aapp-h2-omp2-slide-048.png|850]]

*Four-lane SIMD packs 4 elements per instruction, cutting instruction count by $4\times$ while still transferring the same element data.* [[lecture 17 - OpenMP 2.pdf#page=48|PDF pages 47–49]].

Standard C has no native SIMD syntax, and compilers must stay conservative when pointer aliasing (`restrict` missing) or alignment is uncertain—often declining to auto-vectorize. **`#pragma omp simd`** instructs the compiler to emit vector instructions for the loop (without creating threads!), placing responsibility for safety squarely on the programmer.

### Bounded anti-dependencies: why `safelen` permits SIMD where `parallel for` fails

A classic exam question tests the subtle difference between **thread parallelism** and **SIMD vectorization** on the loop below:

![[aapp-h2-omp2-slide-051.png|950]]

*`a[i] = b[i] + a[i + 17]` reads 17 positions ahead before iteration `i + 17` overwrites that slot—a distance-17 anti-dependence (WAR).* [[lecture 17 - OpenMP 2.pdf#page=51|PDF pages 50–51]].

- **Can you run `#pragma omp parallel for`?** **No!** Arbitrary thread scheduling can execute iteration `i + 17` *before* iteration `i`, overwriting `a[i + 17]` before iteration `i` reads its old value. (Reversing loop order from `n-1` down to `0` immediately changes the result, exposing the dependence—though passing a reverse test never *proves* independence on its own.)
- **Can you vectorize with `#pragma omp simd`?** **Yes—if the SIMD chunk width is at most 16!** Because vector chunks still execute in ascending order (`[0..15]`, then `[16..31]`, ...), a chunk of length $\le 16$ finishes reading `a[17..32]` *before* any later chunk writes those indices!

OpenMP expresses this contract through two distinct clauses ([OpenMP 5.2 `safelen`](https://www.openmp.org/spec-html/5.2/openmpsu101.html)):

- **`safelen(16)` (mandatory correctness bound):** guarantees no two logical iterations more than 16 apart run concurrently in the same SIMD chunk.
- **`simdlen(L)` (optional preference):** requests a preferred vector length $L$ (must satisfy $L \le \text{safelen}$ if both appear).

*(Also note: `collapse(k)` can fuse canonical nested loops for vectorization—watching out for Cartesian-product growth—and in [OpenMP 5.2](https://www.openmp.org/spec-html/5.2/openmpse60.html) a plain `simd` construct supports `private` and `reduction`, not `firstprivate`.)*

### Combining threads and SIMD—and eliminating unaligned leftovers

When a loop *is* fully independent across iterations, combining **`#pragma omp parallel for simd`** unlocks **both levels of CPU parallelism simultaneously**: outer threads saturate all physical cores, while inner SIMD instructions saturate every core's vector lanes:

![[aapp-h2-omp2-slide-056.png|850]]

*Outer `parallel for` distributes chunks across CPU cores; inner `simd` vectorizes iterations inside each core.* [[lecture 17 - OpenMP 2.pdf#page=56|PDF pages 52–56]].

One practical snag remains: if a thread's assigned chunk size `c` is not a multiple of the SIMD width $L$, every thread gets messy scalar prologue/epilogue leftovers! Adding the **`simd` schedule modifier** (`schedule(simd:static, c)`) directs the runtime to round regular chunk sizes up to $\lceil c / L \rceil L$ (for example, $c = 5, L = 4 \implies 8$) so vector lanes stay full:

![[aapp-h2-omp2-slide-057.png|950]]

*Without the `simd` modifier, misaligned chunk cuts introduce extra scalar tails; `schedule(simd:static)` aligns thread chunk boundaries to multiples of the SIMD width.* [[lecture 17 - OpenMP 2.pdf#page=57|PDF page 57]].

### Vectorizing loops that call user functions (`declare simd`)

Real loops rarely contain only bare arithmetic—they call helper functions. If the compiler cannot vectorize a called function, the enclosing SIMD loop breaks down. **`#pragma omp declare simd`** tells the compiler to generate a vector-callable variant of a user-defined function:

![[aapp-h2-omp2-slide-058.png|850]]

*`declare simd` instructs the compiler to emit SIMD variants of the callee, decorated with `uniform` (same value across lanes), `linear` (constant step), and `inbranch`/`notinbranch` hints.* [[lecture 17 - OpenMP 2.pdf#page=58|PDF pages 58–59]].

As the lecturer noted on 1 December, `declare simd` is introduced conceptually so you recognize why function calls obstruct vectorization and know the OpenMP directive exists when you need it (referring to documentation for full clause combinations).

> **Bridge to GPU offloading:** With `parallel for simd`, we have exploited every core and every vector lane on the host CPU. Modern supercomputers also pack powerful **GPUs** onto each node—how can OpenMP offload compute kernels onto accelerators portably without locking your code to one vendor's proprietary language?

## 6. Going beyond the CPU: heterogeneous `target` offloading

### Portable offloading: separating placement from device parallelism

As motivated in the 1 December lecture, writing raw CUDA locks an application to NVIDIA GPUs; porting it to an AMD-based supercomputer like LUMI would otherwise force a full rewrite. **`#pragma omp target`** provides a vendor-agnostic directive layer so the same source code can offload to an available accelerator—or fall back gracefully to the host CPU if no device is present (or when `if(false)` evaluates to host execution; [OpenMP 5.2 `target`](https://www.openmp.org/spec-html/5.2/openmpse85.html)):

![[aapp-h2-omp2-slide-060.png|850]]

*The host CPU orchestrates execution and offloads marked `target` regions onto an accelerator with its own compute units and separate physical memory.* [[lecture 17 - OpenMP 2.pdf#page=60|PDF pages 60–62]].

Keep one fundamental rule sharp: **`target` only moves *where* code runs—it does NOT automatically parallelize a loop across GPU cores!** To saturate an accelerator, combine placement with device work-sharing such as `#pragma omp target teams distribute parallel for`.

### Managing separate physical memories with `map`

Because a discrete GPU has its own RAM disconnected from CPU RAM, pointers to host variables cannot simply be dereferenced on the device. The **`map` clause** declares which arrays move across the host–device link—and in which direction, so you never pay for pointless transfers ([OpenMP 5.2 `map`](https://www.openmp.org/spec-html/5.2/openmpsu62.html)):

![[aapp-h2-omp2-slide-063.png|950]]

*Entry maps transfer required inputs to device memory before kernel execution; exit maps copy updated results back to host RAM.* [[lecture 17 - OpenMP 2.pdf#page=63|PDF pages 63–64]].

For a fresh mapping (beyond reference-counted persistent device mappings):

| Map type | On entering `target` | On exiting `target` | Typical use |
|---|---|---|---|
| `to` | Allocate & copy host $\to$ device | Deallocate (no copy back) | Read-only inputs (e.g., `x`) |
| `from` | Allocate uninitialized on device | Copy device $\to$ host | Write-only outputs |
| `tofrom` *(default)* | Allocate & copy host $\to$ device | Copy device $\to$ host | Read-and-updated arrays (e.g., `y` in SAXPY) |
| `alloc` | Allocate uninitialized on device | Deallocate (no copy back) | Device-only temporary scratchpads |

### Case study: offloaded SAXPY and transfer amortization

Applying `target` and `map` to SAXPY ($y_i = a x_i + y_i$) makes data-direction discipline concrete:

![[aapp-h2-omp2-slide-065.png|950]]

*SAXPY reads `x` (mapped `to`) and both reads and overwrites `y` (mapped `tofrom`), while timing encloses the whole offloaded region.* [[lecture 17 - OpenMP 2.pdf#page=65|PDF page 65]].

To actually parallelize the kernel across the GPU (assuming initialized host arrays `x`, `y`, and scalar `a`), combine target placement, device parallelism, and minimal maps:

```c
#pragma omp target teams distribute parallel for \
    map(to: a, x[0:n]) map(tofrom: y[0:n])
for (int i = 0; i < n; ++i)
    y[i] = a * x[i] + y[i];
```

Notice the sharp contrast the lecturer highlighted on 1 December: if the kernel were pure scaling `y[i] = a * x[i]` (never reading the old `y[i]`), you would immediately replace `map(tofrom: y[0:n])` with **`map(from: y[0:n])`** to eliminate a full host-to-device copy of `y`!

Finally, notice the slide's timer wraps the entire `target` region. Total wall-clock time obeys:

$$
T_{\mathrm{total}} \approx T_{\mathrm{transfer\ in}} + T_{\mathrm{launch}} + T_{\mathrm{compute}} + T_{\mathrm{transfer\ out}}.
$$

For a single lightweight kernel like SAXPY, copying `x` and `y` across the host–device bus can easily cost more than computing on the CPU—just like graph inversion in [[Parallel Patterns - Data Movement and Layout]], GPU offloading pays off when heavy compute or persistent device mappings amortize data-movement overhead. And when even one fully accelerated node is no longer enough, we cross the cluster network to [[MPI - Distributed Memory and Point-to-Point Communication]].

## Synthesis and revision

### Key takeaways

- **Runtime & nesting:** query actual team sizes with `omp_get_num_threads()`, avoid oversubscribing cores, remember that nested teams include their encountering thread ($3 \times 2 = 6$, not $9$) and reset local IDs at `0`, and prefer `OMP_MAX_ACTIVE_LEVELS` over deprecated `OMP_NESTED`.
- **Beware hardware coherence:** distinct array slots `sum[id]` can still share a 64-byte cache line (**false sharing**); delegate scalar accumulation to `reduction` instead of manual shared arrays.
- **Match the construct to workload dynamism:** use `parallel for` for counted loops, `sections` for fixed coarse branches (serializing non-critical branches whose total fits under the critical path), `cancel` + `cancellation point` for cooperative early exit, `task` + `taskwait`/`taskgroup`/`depend` for dynamic graphs and pipelines, and `taskloop` when fine-grained task overhead is too high.
- **Saturate every hardware tier:** pair threads with `simd` (`parallel for simd`, `safelen` for bounded anti-dependencies, `schedule(simd:static)` to avoid tails, `declare simd` for called functions), and extend to GPUs via `target teams distribute parallel for` with tight `map(to/from/tofrom/alloc)` clauses to minimize host–device transfers.

### Questions with short answers

1. **Does an outer `num_threads(3)` containing an inner `num_threads(2)` create 9 threads?** No—each encountering outer thread becomes thread `0` of its 2-thread inner team, producing $3 \times 2 = 6$ active threads.
2. **Why does `sum[omp_get_thread_num()] += ...` run slowly even though there is no data race?** Adjacent `double` entries occupy the same 64-byte cache line, causing **false sharing** (constant L1 cache-line invalidation across cores).
3. **Must a newly spawned OpenMP `task` wait for a different thread to pick it up?** No; the runtime may either defer it for another team member or execute it immediately on the encountering thread.
4. **Why must the linked-list pointer `p` be `firstprivate(p)` on `#pragma omp task`?** So each task captures the address of its own node at creation time rather than reading the generator thread's advancing pointer.
5. **What is the difference between `taskwait` and `taskgroup`?** `taskwait` waits only for immediate child tasks spawned before it; `taskgroup` encloses a generation region and waits for all spawned tasks *and* all of their descendants.
6. **Can `priority` enforce that `compute(i)` runs after `read(i)`?** No—`priority` is only a scheduling hint among already eligible tasks; use `depend(out:...)` and `depend(in:...)` for correctness.
7. **Does `taskloop` always create one task per loop iteration?** No; `grainsize` or `num_tasks` (mutually exclusive!) partitions iterations into coarser dynamic tasks.
8. **If `#pragma omp simd safelen(16)` is safe on a loop, is `#pragma omp parallel for` also safe?** Not necessarily! A distance-17 anti-dependence is safe under ordered length-16 SIMD chunks, yet breaks under arbitrary thread scheduling.
9. **Does `#pragma omp target` automatically run an enclosed `for` loop in parallel across a GPU?** No—`target` only transfers execution placement; device parallelism requires constructs such as `teams distribute parallel for`.

### Original practice

**1. Nested thread IDs.** Two outer threads each enter an active 2-thread nested `parallel` region and print `omp_get_thread_num()`. Can all four messages print `0` or `1`?

> [!example]- Worked solution
> Yes! Each nested team numbers its own members starting from `0`, so the two inner teams independently print `{0, 1}` and `{0, 1}`. To distinguish which outer branch a thread belongs to, also query `omp_get_level()` and `omp_get_ancestor_thread_num(1)`.

**2. Optimizing a weighted DAG.** Inside a parallel fork, Branch A runs a single 180-unit task, while Branch B runs two independent tasks of 40 and 50 units followed by a 30-unit task. What happens to total fork time and thread usage if you serialize Branch B?

> [!example]- Worked solution
> With nested parallelism, Branch B takes $\max(40, 50) + 30 = 80$, and the fork finishes in $\max(180, 80) = 180$. Serializing Branch B raises its duration to $40 + 50 + 30 = 120$, which is **still less than 180**—so the fork finishes in the exact same 180 units while eliminating nested team creation overhead.

**3. Fixing task output ordering.** Inside `#pragma omp single`, a thread prints `"X"`, spawns tasks `"A"` and `"B"`, prints `"Y"`, and then calls `#pragma omp taskwait`. Is `"Y"` guaranteed to print last? Fix it.

> [!example]- Worked solution
> No—`"Y"` executes before `taskwait`, so it can print ahead of `"A"` or `"B"`. Move `#pragma omp taskwait` **before** printing `"Y"`; then `"X"` is always first, `"A"` and `"B"` finish in either order, and `"Y"` is always last.

**4. Shallow capture on `firstprivate(p)`.** A loop reuses one buffer `buf` across iterations: on each iteration it overwrites `buf` and spawns `#pragma omp task firstprivate(buf) { work(buf); }`. Is this safe?

> [!example]- Worked solution
> No! `firstprivate(buf)` copies only the **pointer address** of `buf`, not its contents. While a deferred task reads `buf`, the next iteration overwrites the same underlying memory, causing a data race. Give each task its own distinct buffer (or synchronize reuse via `depend`).

**5. Minimal GPU `map` clauses.** A device kernel reads arrays `A[0:n]` and `B[0:n]` and overwrites every element of `C[0:n]` without ever reading old values of `C`, using a device-only scratch buffer `tmp[0:n]`. Choose the optimal fresh `map` types.

> [!example]- Worked solution
> Use `map(to: A[0:n], B[0:n])`, `map(from: C[0:n])`, and `map(alloc: tmp[0:n])`. That avoids copying uninitialized `C` to the device, avoids copying read-only `A`/`B` back to the host, and never transfers `tmp` in either direction.

**6. `safelen` vs. `simdlen` on bounded anti-dependencies.** Consider `for (int i = 0; i < n; ++i) a[i] = b[i] + a[i + 17];`. Why does `#pragma omp simd safelen(16)` preserve correctness while `#pragma omp parallel for` does not, and what does `simdlen(8)` add?

> [!example]- Worked solution
> The loop carries a distance-17 anti-dependence (`a[i + 17]` must be read before iteration `i + 17` overwrites it). Bounding SIMD chunk length to at most 16 via `safelen(16)` guarantees every ascending chunk reads its `a[i + 17]` elements before any later chunk writes them, whereas `parallel for` lets distant chunks execute out of order across threads. `simdlen(8)` only suggests a preferred lane width ($\le 16$); `safelen(16)` is the mandatory correctness ceiling.
