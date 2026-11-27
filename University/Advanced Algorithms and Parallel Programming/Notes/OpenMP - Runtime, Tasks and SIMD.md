---
tags:
  - aapp
  - lecture
part: second-half
lecture: "17"
source: "[[lecture 17 - OpenMP 2.pdf]]"
transcripts:
  - "[[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt]]"
transcript_status: partial-through-page-36
---
# OpenMP - Runtime, Tasks and SIMD

[[AAPP Index|Course index]] · Previous: [[OpenMP - Foundations and POSIX Threads]]

## Overview

OpenMP separates several decisions: how many threads belong to a team, how work is assigned, which values a task captures, when results become usable, and whether execution also uses vector lanes or another device. This chapter connects those decisions through examples, moving from nested regions and reduction to irregular tasks, dependencies, SIMD, and offloading.

Sources: [[lecture 17 - OpenMP 2.pdf|66-page deck]] and [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt|26 November lecture]]. The recording first finishes Part 1's memory model, then covers this deck through basic tasks and `taskwait`/`taskgroup`, ending at **physical page 36**. There are no passage timestamps.

> [!info] Speech coverage
> Pages 37–65—task dependencies, taskloop, the second task-graph exercise, SIMD, and offloading—are explained from the supplied slides and cited primary documentation. These sections await a matching transcript and can be refined in this same note. They are not attributed to the available recording. Page 13's linked exercise file was not accessible through the source-fetch tool; no external exercise contents or notebook execution are claimed.

Prerequisite: [[OpenMP - Foundations and POSIX Threads]], especially its distinction between creating a team and sharing work, and its memory-ordering qualifications.

## Control teams and nested execution

### Query the current team rather than assuming its size

| Interface | Meaning |
|---|---|
| `omp_get_num_threads()` | Current team's actual number of threads; outside an active team context this can be 1 |
| `omp_get_thread_num()` | Calling thread's ID within the current team, from 0 to team size−1 |
| `omp_set_num_threads(p)` | Changes the relevant requested team-size setting for subsequent parallel regions |
| `omp_get_wtime()` | Wall-clock time in seconds for timing intervals |
| `omp_get_wtick()` | Timer tick resolution in seconds |

Sources: [[lecture 17 - OpenMP 2.pdf#page=2|PDF pages 2–4]]. Measure a duration using a suitable start/end interval on the same timing context; this chapter does not supply measured runtimes.

Useful environment settings include `OMP_NUM_THREADS`, `OMP_SCHEDULE` for runtime-scheduled loops, `OMP_STACKSIZE`, `OMP_WAIT_POLICY` and `OMP_PROC_BIND`. Requested threads, CPU cores and hardware execution contexts are different quantities. Oversubscription creates more software work contexts; it does not create more arithmetic units or memory bandwidth.

### A nested region creates a new team, including its encountering thread

![[aapp-h2-omp2-slide-005.png|850]]

*Three outer team members can each enter a two-member inner team. If those regions are active concurrently as requested, the inner bodies execute across six team members, not three plus six extra members.* [[lecture 17 - OpenMP 2.pdf#page=5|PDF pages 5–10]].

Each encountering thread becomes the primary thread of its nested team. Actual active nesting depends on runtime support and limits; a serialized inner region has one member. Do not infer a fixed number of simultaneously running cores from the multiplication alone.

![[aapp-h2-omp2-slide-007.png|1000]]

*One outer section can create another parallel work-sharing region. A bare work-sharing for inside one section would not itself create the desired inner team.* [[lecture 17 - OpenMP 2.pdf#page=7|PDF pages 6–7]].

The deck uses `OMP_NESTED` and `omp_set_nested`. Keep that vocabulary when reading its code, but the [OpenMP 5.2 reference marks omp_set_nested deprecated](https://www.openmp.org/spec-html/5.2/openmpsu145.html). Active-level controls, such as `OMP_MAX_ACTIVE_LEVELS` and `omp_set_max_active_levels`, express the intended limit more directly. `OMP_THREAD_LIMIT` limits the relevant total threads; `OMP_NUM_THREADS=3,2` supplies per-level requested sizes. `OMP_DISPLAY_ENV` can show settings rather than leaving configuration to guesswork.

![[aapp-h2-omp2-slide-011.png|850]]

*IDs restart within each team. An outer thread numbered 2 can become inner primary thread 0; several different nested teams can simultaneously contain a thread numbered 0.* [[lecture 17 - OpenMP 2.pdf#page=11|PDF pages 11–12]].

For nested debugging, record team ancestry/levels as well as a local ID. The deck lists `omp_get_level`, `omp_get_active_level`, `omp_get_ancestor_thread_num` and `omp_get_team_size` for this purpose. A level can exist without being active when its team is serialized.

### Distinguish an iteration label from a thread ID

The Hello World example prints one message per actual team member, in unspecified order. The incremental example instead passes the **loop index** to `print_message`. Its text “Thread number” therefore prints iteration numbers, not necessarily the ID of the executor.

For ten iterations under `schedule(static,4)` with four threads, chunks 0–3, 4–7, and 8–9 are assigned to threads 0,1,2; thread 3 receives no chunk. A directive-only program can retain a useful serial version when OpenMP pragmas are ignored, while unguarded calls to `omp_*` still require the relevant runtime when used. Sources: [[lecture 17 - OpenMP 2.pdf#page=14|PDF pages 14–15]] and the lecture's comparison with Pthreads boilerplate.

## Compute an integral without false sharing

### Map rectangle heights, then reduce

The identity

$$
\pi=\int_0^1\frac{4}{1+x^2}\,dx
$$

motivates midpoint integration. With $N>0$ rectangles and $h=1/N$,

$$
\pi_N=h\sum_{i=0}^{N-1}\frac{4}{1+((i+\tfrac12)h)^2}.
$$

![[aapp-h2-omp2-slide-016.png|850]]

*Each rectangle supplies an independently computed height. The final multiplication by h converts the sum of heights into an area approximation.* [[lecture 17 - OpenMP 2.pdf#page=16|PDF pages 16–17]].

In page 17's manual distribution, thread $t$ visits indices $t,t+p,t+2p,\ldots$. For $p=2$, thread 0 takes even positions and thread 1 odd positions. Every index belongs to exactly one residue class modulo $p$, proving coverage without overlap.

Each thread accumulates a separate `sum[id]`. After the parallel region ends, one serial pass combines partial sums. The boundary establishes completion, but the fixed `sum[4]` requires valid bounds and combining only initialized entries from the actual team. Increasing the team beyond the array size is a correctness error, not merely a performance experiment. The slide also leaves an outside-loop index undeclared in its compact fragment; read it as a sketch.

For a fixed partition, fixed arithmetic behavior and fixed final combination order, the manual algorithm has a defined computation order. Changing the actual team size changes grouping, and an OpenMP reduction need not use that same order. Numerical agreement should use the requirements in [[Parallel Patterns - Reduce and Scan#Floating-point addition is not exactly associative]].

### Distinct accumulator cells can share one coherence unit

![[aapp-h2-omp2-slide-018.png|850]]

*Different cores write different cells on a shared cache line. Coherence works at that line's granularity, so independent logical ownership can still cause performance interference.* [[lecture 17 - OpenMP 2.pdf#page=18|PDF pages 18–19]].

As an illustration, four 8-byte doubles can fit in one 64-byte cache line if placed appropriately. Frequent updates by different cores can move ownership of that line between caches: false sharing. The cells are different, so this is not inherently a data race.

A private register/local accumulator, published only at the end, reduces shared writes. A properly separated/padded layout is another possible remedy when such arrays are necessary. Actual behavior depends on layout, compiler optimization and hardware; a compiler that retains values in registers may already reduce the traffic. Serializing every update under a lock is not a general route to faster execution.

### Let a reduction own the accumulation pattern

An explanatory, complete loop body is:

```c
double step = 1.0 / num_steps;       /* num_steps > 0 */
double sum = 0.0;
#pragma omp parallel for reduction(+:sum)
for (long i = 0; i < num_steps; ++i) {
    double x = (i + 0.5) * step;
    sum += 4.0 / (1.0 + x*x);
}
double pi = step * sum;
```

Here `x` is declared inside the loop and is private by the applicable automatic-variable rules. The reduction creates private accumulation and combines it correctly. The source's version instead declares `x` outside and explicitly lists `private(x)`. Source: [[lecture 17 - OpenMP 2.pdf#page=20|PDF page 20]].

For $N=2$, the midpoint heights are $64/17$ and $64/25$, giving $\pi_2=1344/425\approx3.16235$. This small original trace verifies the formula; it is not a claim that two rectangles give a good high-precision estimate or a measured speedup.

## Implement and improve the weighted task graph

![[aapp-h2-omp2-slide-021.png|1000]]

*T1 precedes three branches; T2 and T3 feed T5; T4 and T5 feed T6. Weights are [100,90,50,250,70,300].* [[lecture 17 - OpenMP 2.pdf#page=21|PDF page 21]].

Assume each vertex is a serial task with duration equal to its displayed weight, and omit scheduling overhead. Work is

$$
W=100+90+50+250+70+300=860.
$$

The source-to-sink path costs are $100+90+70+300=560$, $100+50+70+300=520$, and $100+250+300=650$. Thus span is 650 and average parallelism is $860/650\approx1.323$.

The lecture suggests nested sections to preserve the graph:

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

The inner completion boundary orders T5 after both inputs; the outer one orders T6 after T4 and T5. In an earliest-start unlimited-resource schedule, T5 runs from time 190 to 260 while T4 runs from 100 to 350, so two useful tasks overlap during T5. Created team members that are waiting are not additional useful active tasks.

Now notice that serializing T2→T3→T5 costs $90+50+70=210$, still less than T4's 250. Remove the inner parallel region and run those three in one outer section. Two workers can still finish in $100+\max(210,250)+300=650$, with less team-management demand. This is a graph-specific optimization; it does not establish that nested parallelism is always wasteful.

The transcript's arithmetic sometimes changes a weight while speaking. The figures above use the actual slide: T1+T6 is 400, and the critical path is the T4 branch. Distinguish the mathematical schedule from real timings and startup costs.

## Cancel work cooperatively

Cancellation means ending the relevant OpenMP region's remaining work, not arbitrarily destroying an operating-system thread. It is useful when finding one acceptable solution makes further search unnecessary.

```c
#pragma omp cancel for
/* Elsewhere in the same relevant loop region: */
#pragma omp cancellation point for
```

Use the appropriate construct type; the slide's abbreviated `cancellation point` line omits that necessary context. Cancellation must be enabled through its control setting, such as `OMP_CANCELLATION=true`. It is cooperative: other tasks/threads notice requests at specified cancellation points rather than being interrupted at any arbitrary instruction.

![[aapp-h2-omp2-slide-030.png|1000]]

*The final animation state shows a request, later checks by other threads, and one thread that runs to normal completion without an intervening check. Earlier animation pages highlight those events one at a time.* [[lecture 17 - OpenMP 2.pdf#page=30|PDF pages 22–30]].

The request does not prove that no more work executes immediately afterward. Choose cancellation points to balance responsiveness and overhead, and keep resource cleanup and synchronization valid. A search result written to shared storage needs its own correct publication; cancellation is not an atomic write of the answer. The [OpenMP cancel specification](https://www.openmp.org/spec-html/5.2/openmpse99.html) defines the affected enclosing region, detection points and limitations, including undefined final reduction/lastprivate results in canceled constructs.

## Create tasks and wait for the right completion

### Tasks separate discovering work from executing it

Sections name fixed blocks and work-sharing loops distribute an available iteration domain. A task lets a running computation generate a new unit of work dynamically, useful for linked structures and irregular traversal.

The runtime queue is a mental model, not a required one-queue implementation. In particular, encountering `task` can lead to **immediate execution by the encountering thread or deferred execution by a team member**. Page 36's “not immediately executed” and the sentence example's suggestion that workers start only at the final barrier should not be read as guarantees. [OpenMP task semantics](https://www.openmp.org/spec-html/5.2/openmpse73.html).

For a linked list:

```c
#pragma omp parallel
{
    #pragma omp single
    {
        for (struct node *p = head; p != NULL; p = p->next) {
            #pragma omp task firstprivate(p)
            { processwork(p); }
        }
    }
}
```

One thread walks the links and generates tasks; available team members execute tasks. Copying `p` as firstprivate captures the current node address for that task. A shared moving pointer could otherwise refer to a later node or NULL when a deferred task runs. The copy is of the pointer value, not a deep copy of the node.

Nodes and any data they reference must remain alive until their tasks finish. `processwork` must also have safe effects across nodes; two distinct nodes can point to the same external state. Tasking avoids the source page 32's preliminary conversion into an indexed pointer array, but does not eliminate serial list discovery or task-creation overhead. Tiny per-node tasks may need coarsening. Sources: [[lecture 17 - OpenMP 2.pdf#page=31|PDF pages 31–33]].

### Generation order does not guarantee print order

![[aapp-h2-omp2-slide-034.png|1000]]

*The single executor first prints A, creates tasks printing “race ” and “car ”, then prints “is fun to watch.” Task completion can interleave with that final direct print.* [[lecture 17 - OpenMP 2.pdf#page=34|PDF page 34]].

Assuming each print is considered one output action, A is always first because it precedes task creation. The two task outputs and the final direct output can otherwise appear in any of six relative orders. The end-of-single barrier ensures eventual completion for this example; it comes too late to force the suffix after the task outputs.

![[aapp-h2-omp2-slide-035.png|1000]]

*Adding taskwait before the suffix forces both previously generated child tasks to complete first. “race car” versus “car race” remains unordered.* [[lecture 17 - OpenMP 2.pdf#page=35|PDF page 35]].

```c
#pragma omp task
{ printf("race "); }
#pragma omp task
{ printf("car "); }
#pragma omp taskwait
printf("is fun to watch.");
```

This fragment belongs inside the task-generating single region. It yields A race car is fun to watch, or A car race is fun to watch, under the stated action model. Real output formatting should also respect the interface's own thread-safety and buffering behavior.

### Child tasks and descendant tasks are different sets

A plain `taskwait` waits for the current task's children generated before that point. It does not automatically wait for every grandchild if a child can complete without waiting for that grandchild. A `taskgroup` encloses a region whose relevant generated tasks and descendants must complete before leaving the group.

Use a group around the generation:

```c
#pragma omp taskgroup
{
    /* Generate tasks here; they may generate descendants. */
}
/* The group's completion condition holds here. */
```

Do not treat taskgroup as a standalone retrospective wait after arbitrary earlier task creation. References: [taskwait](https://www.openmp.org/spec-html/5.2/openmpse93.html), [taskgroup](https://www.openmp.org/spec-html/5.2/openmpse92.html), and [[lecture 17 - OpenMP 2.pdf#page=36|PDF page 36]]. A waiting thread may help execute eligible tasks; waiting for a code position does not always mean doing no useful runtime work.

**The available 26 November recording stops here.** The following material is slide- and specification-based.

## Express pipelines through task dependencies

### Keep readiness separate from task priority

![[aapp-h2-omp2-slide-037.png|850]]

*Read, compute and post-process are sequential for one chunk, while different chunks can occupy different stages concurrently.* [[lecture 17 - OpenMP 2.pdf#page=37|PDF pages 37–38]].

Creating three kinds of tasks is insufficient: compute must wait for its chunk's input and post-processing must wait for its computed output. A `depend` clause identifies those scheduling edges through storage locations:

![[aapp-h2-omp2-slide-041.png|1000]]

*An out token from a read matches an in token on its computation; another token connects computation to post-processing. Different token indices describe different chunks.* [[lecture 17 - OpenMP 2.pdf#page=41|PDF pages 39–42]].

For stable arrays of dependency tokens and disjoint per-chunk data, an explanatory form is:

```c
#pragma omp parallel
{
    #pragma omp single
    {
        for (int i = 0; i < nchunks; ++i) {
            #pragma omp task firstprivate(i) depend(out:read_done[i])
            { read_chunk(i); }
            #pragma omp task firstprivate(i) depend(in:read_done[i]) depend(out:computed[i])
            { compute_chunk(i); }
            #pragma omp task firstprivate(i) depend(in:computed[i])
            { postprocess_chunk(i); }
        }
    }
}
```

The tokens designate addresses; the program need not poll their stored values. All these tasks are siblings generated by the same current task. The [depend specification](https://www.openmp.org/spec-html/5.2/openmpsu132.html) defines matches against previously generated sibling tasks; matching spellings in unrelated task families do not automatically build the intended graph. Dependencies also synchronize predecessor/dependent accesses, while accesses outside that protocol still need protection.

The functions above must implement independently addressed chunk operations. Concurrent calls using one sequential file position, reusing one buffer, or updating one output stream require additional ordering or ownership. The source passes file/data objects through its tasks; that alone does not prove safe I/O or safe buffer reuse.

`priority` is a scheduling hint for eligible tasks, potentially capped by `OMP_MAX_TASK_PRIORITY`, whose course example default is 0. It is not a correctness edge or a promise that one priority always executes first. Keep correctness in the dependency graph.

![[aapp-h2-omp2-slide-043.png|850]]

*Three workers can run different stage/chunk combinations as long as each chunk's prerequisites hold. The schedule shown is one possibility, not a mandated execution order.* [[lecture 17 - OpenMP 2.pdf#page=43|PDF page 43]].

### Taskloop chooses coarser task units

![[aapp-h2-omp2-slide-045.png|850]]

*Combining a chunk's read, compute and post-process into one task removes that task's internal stage-dependency management, while also reducing stage-level scheduling freedom.* [[lecture 17 - OpenMP 2.pdf#page=45|PDF pages 44–45]].

`taskloop` partitions a loop's iterations among generated tasks. It does not require one task per iteration. For independent chunks, one can write a taskloop with `grainsize(64)`, or choose `num_tasks(8)` instead; it normally has an implicit taskgroup unless `nogroup` removes it.

> [!warning] Correct the page 44 directive before using it
> The slide combines `num_tasks` and `grainsize`, but those are mutually exclusive in the [OpenMP 5.2 taskloop specification](https://www.openmp.org/spec-html/5.2/openmpse74.html). Its claim that each task gets exactly the minimum of grainsize and the iteration count is also incomplete: non-strict grain-size rules permit a range of chunk sizes. Use one granularity control and check its actual contract.

Putting the three stages inside one loop iteration makes their local order straightforward, but does not remove real dependencies **between** iterations. Independently addressable chunks permit that organization; shared stream positions or reused storage may not. Balance task overhead against the flexibility to overlap unequal stages.

### Solve the second DAG from the actual arrows

![[aapp-h2-omp2-slide-046.png|1000]]

*T1, T2 and T4 start independently. T3 waits for T1 and T2; T5 and T6 follow T3; T7 waits for their branch; T8 also waits for T4.* [[lecture 17 - OpenMP 2.pdf#page=46|PDF page 46]].

With serial task weights as shown, $W=50+50+50+75+75+100+100+200=700$. Earliest completion times follow the longest predecessor:

| Task | Predecessors | Earliest start | Finish |
|---|---|---|---|
| T1 | none | 0 | 50 |
| T2 | none | 0 | 50 |
| T4 | none | 0 | 75 |
| T3 | T1,T2 | 50 | 100 |
| T5 | T3 | 100 | 175 |
| T6 | T3 | 100 | 200 |
| T7 | T3,T5,T6 | 200 | 300 |
| T8 | T4,T7 | 300 | 500 |

Span is 500 and average parallelism is 1.4. The direct T3→T7 edge is also satisfied by waiting for T5/T6, but is retained below for fidelity to the picture.

One task-based implementation, with a live shared token array `done[8]` and safe task functions, is:

```c
#pragma omp parallel
{
    #pragma omp single
    {
        #pragma omp task depend(out:done[0])
        { T1(); }
        #pragma omp task depend(out:done[1])
        { T2(); }
        #pragma omp task depend(out:done[3])
        { T4(); }
        #pragma omp task depend(in:done[0],done[1]) depend(out:done[2])
        { T3(); }
        #pragma omp task depend(in:done[2]) depend(out:done[4])
        { T5(); }
        #pragma omp task depend(in:done[2]) depend(out:done[5])
        { T6(); }
        #pragma omp task depend(in:done[2],done[4],done[5]) depend(out:done[6])
        { T7(); }
        #pragma omp task depend(in:done[3],done[6]) depend(out:done[7])
        { T8(); }
    }
}
```

For the earliest-start schedule, T3 overlaps T4 from 50 to 75 and then runs alone until 100. T5 overlaps T6. These are counts of useful executing tasks, not the total number of team threads. A delayed T4 could overlap T5 as well, so the DAG alone does not prescribe one constant active-thread count throughout either task. State the schedule and resource assumptions when answering that exercise.

## Combine thread parallelism and SIMD

### SIMD reduces instruction overhead across lanes

![[aapp-h2-omp2-slide-048.png|850]]

*For sixteen additions, four-lane vector instructions reduce the illustrated counts from 32 scalar loads, 16 adds and 16 stores to 8 vector loads, 4 adds and 4 stores. They still move the corresponding element data.* [[lecture 17 - OpenMP 2.pdf#page=48|PDF pages 47–49]].

`#pragma omp simd` allows iterations to execute in SIMD lanes; it does not create a new OpenMP thread team. Actual lane count, supported instructions, memory bandwidth, alignment, aliases and scalar tails determine the benefit. Similar instruction latency does not imply a universal vector-width speedup.

### A dependence can permit bounded SIMD without arbitrary threading

![[aapp-h2-omp2-slide-051.png|1000]]

*The assignment writes a[i] while reading a[i+17]. Earlier iterations must read an old higher-index value before a later iteration overwrites it.* [[lecture 17 - OpenMP 2.pdf#page=51|PDF pages 50–51]].

Under noninterfering `b` accesses, this is a distance-17 **anti-dependence**, not a produced-value forward recurrence. For the literal $n$ iterations, `a` needs elements through index $n+16$—at least $n+17$ elements—unless bounds are reformulated.

A normal ascending sequence of small contiguous vector chunks can read a chunk's required values before advancing to conflicting later writes. Arbitrary thread scheduling of distant chunks can violate that order. A snapshot or separate-output reformulation can remove the name conflict under suitable semantics.

The reverse-loop test can expose the dependence by changing the answer, but agreement for one reversed run is not a general proof of parallel safety.

`safelen(L)` constrains which iteration distances can occur concurrently within a SIMD chunk. `simdlen(L)` expresses a preferred SIMD length, subject to the construct's rules; if both appear, simdlen must not exceed safelen. For this distance-17 example, a conservative contiguous width 16 avoids pairing conflicting iterations. The precise [safelen rule](https://www.openmp.org/spec-html/5.2/openmpsu101.html) is about distances between concurrent logical iterations, rather than the slide's broad strict-width shorthand.

This does not make `parallel for` over the original in-place loop safe: the SIMD constraint does not order different threads' chunks. Any additional alias between `a` and `b` also needs analysis.

### Combine the two distribution levels deliberately

![[aapp-h2-omp2-slide-056.png|850]]

*The outer division assigns iterations to threads; the inner groups assign each thread's iterations to SIMD lanes.* [[lecture 17 - OpenMP 2.pdf#page=56|PDF pages 52–56]].

`#pragma omp for simd` combines work-sharing over a team with SIMD within each member; `parallel for simd` also creates the parallel region. A valid independent kernel may benefit, while too-small thread chunks leave little vector work.

The deck also mentions `collapse` for canonical nested loops: it combines their iteration spaces for distribution, without reducing the mathematical count of iterations. Scalar tails, alignment and hidden dependence constraints remain.

Do not transfer every clause from another construct: the [plain simd construct's 5.2 clause list](https://www.openmp.org/spec-html/5.2/openmpse60.html) includes private and reduction, but not the slide's suggested firstprivate. Combined constructs have their own applicable rules.

![[aapp-h2-omp2-slide-057.png|1000]]

*A requested chunk boundary can create extra short/vector-tail regions. A SIMD scheduling modifier adjusts eligible chunk sizes toward a multiple of the implementation's SIMD width.* [[lecture 17 - OpenMP 2.pdf#page=57|PDF page 57]].

The displayed model is $\lceil c/L\rceil L$ for requested size $c$ and SIMD width $L$, with boundary exceptions. For $c=5,L=4$, the adjusted regular chunk size is 8. It is a granularity choice, not a guarantee that the hardware's vector width equals a number chosen by the programmer.

### Make called functions compatible with vector execution

![[aapp-h2-omp2-slide-058.png|850]]

*declare simd enables suitable function variants for calls from vector loops. It concerns the callee as well as the loop around the call.* [[lecture 17 - OpenMP 2.pdf#page=58|PDF pages 58–59]].

The course examples use `uniform` for an argument with the same value across lanes and `linear` for one that changes by a specified step. `inbranch` and `notinbranch` describe whether a variant is called from a conditional context. Multiple directives can describe multiple variants. Side effects, valid arguments and the actual construct restrictions must still permit SIMD execution; adding the annotation does not prove those facts.

## Offload computation and account for transfers

### Target placement and device parallelism are separate

![[aapp-h2-omp2-slide-060.png|850]]

*The host CPU coordinates an accelerator with its own execution resources. An OpenMP program may have both host work and device work.* [[lecture 17 - OpenMP 2.pdf#page=60|PDF pages 60–62]].

`target` creates a target region, whose work normally completes before the encountering host thread continues unless asynchronous behavior such as `nowait` is requested. A false target `if` selects host/initial-device execution rather than skipping the code. Available devices, runtime configuration and toolchain support determine actual offloading; a successful host execution is not proof that a GPU ran it. [OpenMP target semantics](https://www.openmp.org/spec-html/5.2/openmpse85.html).

A plain target region does not automatically distribute an ordinary loop across all accelerator resources. Device parallelism needs the relevant constructs, such as teams/distribute/parallel/for, or another supported decomposition. Asynchronous target work also needs completion before its host inputs or mapped outputs are reused or destroyed.

### Describe data direction and lifetime

![[aapp-h2-omp2-slide-063.png|1000]]

*Map entry supplies device data, the region computes there, and map exit can return results. These transfers can dominate a lightweight kernel.* [[lecture 17 - OpenMP 2.pdf#page=63|PDF pages 63–64]].

For a fresh ordinary mapping, the basic intent is:

| Map type | Entry intent | Exit intent |
|---|---|---|
| `to` | Supply host input to device | No result copy requested |
| `from` | Allocate without supplying an old value | Return the device result |
| `tofrom` | Supply input | Return updated result |
| `alloc` | Allocate without copying an input value | No result copy requested |

The actual [map-clause semantics](https://www.openmp.org/spec-html/5.2/openmpsu62.html) also account for existing mappings and reference counts, so this table is not “copy every byte on every encounter.” `release` and `delete` concern ending mappings through applicable mapping constructs; they are not interchangeable choices for every target directive. Omitting the type in an explicit ordinary `map(...)` uses tofrom, but this does not describe every implicitly handled scalar or pointer.

Input-only x should not be copied back; an output y that is also read needs its old value supplied. Array sections identify actual element ranges; merely copying a host pointer does not generally copy the allocation it points to. For repeated kernels, persistent mapped regions can amortize transfer costs, provided their update/lifetime protocol remains correct.

### Read the offloaded SAXPY sketch with its assumptions

![[aapp-h2-omp2-slide-065.png|1000]]

*The figure sends x and old y to the device and returns updated y. It illustrates movement and timing boundaries rather than a complete initialized benchmark.* [[lecture 17 - OpenMP 2.pdf#page=65|PDF page 65]].

The local scalar/arrays shown in the slide must be initialized before they are read. Also, its plain target loop is not an explicit device-wide parallel decomposition. An explanatory parallel form, assuming valid initialized arrays and a supported offload toolchain, is:

```c
#pragma omp target teams distribute parallel for \
    map(to:a, x[0:n]) map(tofrom:y[0:n])
for (int i = 0; i < n; ++i)
    y[i] = a*x[i] + y[i];
```

The scalar `a` and n elements of x are inputs; y is both input and output. The independence and aliasing conditions are still those of [[Parallel Patterns - Dependencies and Map#Apply map to SAXPY]]. This fragment has not been device-compiled or benchmarked here.

The slide's timer encloses the target operation, so with fresh mappings its interval can include transfers and runtime work, not just kernel arithmetic. In a simple illustrative model,

$$
T_{\mathrm{total}}\approx T_{\mathrm{transfer\ in}}+
T_{\mathrm{launch}}+T_{\mathrm{compute}}+
T_{\mathrm{transfer\ out}}.
$$

Reducing compute time does not eliminate the other terms. Like graph inversion before repeated PageRank gathers, data placement has a setup cost that may need repeated useful work to pay off.

## Synthesis and revision

### Key takeaways

Query actual teams and preserve the distinction between software threads and hardware resources. Private accumulation avoids repeated shared writes; false sharing is a layout/coherence cost rather than a data race. Tasks capture work that may run immediately or later, and their synchronization must match the intended children, descendants and data dependencies. SIMD distributes iterations across lanes; target distributes placement across devices, whose data movement must also be designed.

### Questions with short answers

1. **Does nested num_threads(3) then num_threads(2) create nine simultaneous executors?** No. The encountering threads are included in their new teams; under the stated active-nesting assumptions the inner bodies have six team members.
2. **Does distinct sum[id] ownership exclude false sharing?** No. Those cells can occupy the same cache line.
3. **Must a newly created task wait for another thread?** No. Its creator can execute it immediately.
4. **Why capture the linked-list pointer firstprivate?** Each task needs the node address at creation, not the producer's later pointer value.
5. **Does taskwait necessarily include all grandchildren?** Not by itself. Match the needed completion set, using a taskgroup where appropriate.
6. **Do priorities enforce producer-before-consumer?** No. Use dependency edges.
7. **Does taskloop require one task per iteration?** No. Its granularity controls partition iterations among tasks.
8. **Does a safe SIMD chunk imply safe arbitrary thread chunks?** No. Inter-thread dependencies require their own proof.
9. **Does target alone imply a parallel GPU loop?** No. Target placement and device work distribution are separate.

### Original practice

**1. Thread IDs.** Two outer threads each enter an active two-thread inner region. Can four inner messages all use IDs 0 or 1?

> [!example]- Worked solution
> Yes. Each inner team has its own IDs 0 and 1, so those labels repeat across teams. Use ancestry/level information if the messages must identify their logical team path.

**2. Decide whether to retain nesting.** A fork has one 180-unit branch and another containing independent 40- and 50-unit tasks followed by 30 units. What happens to the fork's completion time if those three tasks are serialized within their branch?

> [!example]- Worked solution
> The fully parallel second branch takes $\max(40,50)+30=80$. Its serial version takes $40+50+30=120$, still below 180. The fork still takes 180 ideal units, while the simpler version can reduce resource/management demand.

**3. Task output order.** A creator prints X, creates independent tasks A and B, prints Y, then waits at a taskwait. Must Y be last? Move the wait to enforce that.

> [!example]- Worked solution
> No. The final wait ensures A/B finish before leaving it, but Y was already allowed to print. Put taskwait before printing Y. A/B remain unordered without another dependency.

**4. Capture a buffer correctly.** Each loop iteration creates a task firstprivate(p), then the creator overwrites the buffer pointed to by p. Is the deep data protected?

> [!example]- Worked solution
> No. The task captures the pointer value only. Preserve the pointed-to data until consumption completes, copy the data, or establish a safe buffer-ownership/dependency protocol.

**5. Map only the needed directions.** A device kernel reads A and B and completely writes C without reading its old contents. Which fresh mappings fit?

> [!example]- Worked solution
> Use input mappings to for A and B and output mapping from for C, with valid ranges. If the kernel actually reads old C or only writes part of the mapped result, revisit initialization and which values must remain defined.

**6. Explain the remaining source boundary.** Which parts of this chapter have no matching supplied speech?

> [!example]- Worked solution
> Material from physical page 37 onward: task dependencies/priority, taskloop, the second DAG, SIMD, and offloading. The supplied deck and primary specifications support the explanations; later recordings can refine them.
