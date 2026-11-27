---
tags:
  - aapp
  - lecture
part: second-half
lecture: "16"
source: "[[lecture 16 - OpenMP 1.pdf]]"
transcripts:
  - "[[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt]]"
  - "[[Advanced_Algorithms_2026-11-24_transcript.txt]]"
  - "[[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt]]"
transcript_status: current-edition-core-covered
---
# OpenMP - Foundations and POSIX Threads

[[AAPP Index|Course index]] · Previous: [[Parallel Patterns - Data Movement and Layout]] · Next: [[OpenMP - Runtime, Tasks and SIMD]]

## Overview

This chapter connects an abstract task graph to a real shared-memory program. First determine how much useful parallelism the computation contains. Then understand what threads share, establish the required ordering, and express that design through explicit POSIX thread calls or OpenMP directives.

Sources: [[lecture 16 - OpenMP 1.pdf|79-page deck]], [[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt|19 November lecture]] for work/span and the Pthreads introduction, [[Advanced_Algorithms_2026-11-24_transcript.txt|24 November lecture]] for synchronization examples and OpenMP fundamentals, and the opening of [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt|26 November lecture]] for the memory-model continuation. Recording dates come from filenames; passage timestamps are unavailable.

The deck is credited to Serena Curzel and the supplied speech to Davide Gadioli's recordings. The slides contain historical standard-version labels. Primary specification links below check particular semantics against OpenMP 5.2; they do not claim that this is the latest standard or that every compiler implements every feature.

## Analyze work, span and useful parallelism

### Model the computation before choosing threads

A directed acyclic graph has one vertex per task and an edge for a required precedence, usually a value dependency. In the lecture's terminology, concurrent tasks *can* overlap; parallel tasks actually execute at the same time. Scheduling two tasks on one core can interleave them without making their instructions physically simultaneous.

![[aapp-h2-omp1-slide-005.png|850]]

*The nine unit-cost vertices have total work W=9 and a longest five-vertex path. Edges express constraints, not extra unit-cost tasks in this example.* [[lecture 16 - OpenMP 1.pdf#page=5|PDF pages 2–5]].

**Work** $W$ is the sum of task costs. **Span** $S$ is the cost along a longest dependent chain, using execution-time weights. With unit-cost vertices, count vertices along the path; for weighted vertices, add their weights. If communication itself takes time, model its contribution rather than assuming every edge is free.

For two pieces of work, composition gives

| Composition | Work | Span |
|---|---|---|
| Serial | $W_1+W_2$ | $S_1+S_2$ |
| Independent parallel branches | $W_1+W_2$ | $\max(S_1,S_2)$ |

Source: [[lecture 16 - OpenMP 1.pdf#page=6|PDF pages 6–7]]. Both branches still consume operations when run in parallel; only their elapsed critical-path contribution changes.

### Average parallelism is not a hard processor limit

The deck's average parallelism is

$$
\mathcal P=\frac{W}{S}.
$$

For the pictured graph, $\mathcal P=9/5=1.8$. Under ideal execution completed in span time, this is the average number of busy processors. It is neither an integer thread count nor the maximum number of simultaneously ready tasks.

With $p$ processors, two lower bounds are $T_p\ge W/p$ and $T_p\ge S$. Consequently, speedup relative to the same computation's work is at most $\min(p,W/S)$ in this ideal model. Efficiency additionally depends on the actual schedule: $W/(pT_p)$. A good sequential algorithm may have less work than the parallel computation, so this work-based speedup is not automatically speedup over the best serial baseline.

The graph can require three simultaneously available workers to attain its five-step span, despite average parallelism 1.8. With unit costs, one such execution has busy-worker counts 1,3,2,2,1. Two workers can instead finish in six steps, for utilization $9/(2\cdot6)=0.75$, compared with $9/(3\cdot5)=0.60$ on three. More workers can improve latency while reducing utilization; the ratio 1.8 does not prove that any processor above two is useless.

![[aapp-h2-omp1-slide-008.png|850]]

*Both graphs have W=18. The left has span 4 and average parallelism 4.5; the right has span 6 and average parallelism 3. Different dependency shapes expose different scheduling opportunities.* [[lecture 16 - OpenMP 1.pdf#page=8|PDF pages 8–9]].

The 19 November discussion weighs latency against resource use. Read its informal recommendations in that sense. The goal is low useful work and short span, with measured overhead included when moving from an ideal DAG to an implementation.

## Understand the shared process

### Shared addresses and equal access cost are different properties

![[aapp-h2-omp1-slide-010.png|850]]

*Shared memory provides a common address space, potentially with nonuniform NUMA access costs. Distributed-memory nodes communicate across a network.* [[lecture 16 - OpenMP 1.pdf#page=10|PDF pages 10–12]].

On a NUMA machine, a pointer can address memory associated more closely with another processor, but the latency may differ. On distinct distributed-memory processes, an ordinary pointer in one process does not directly name another process's allocation. MPI supplies explicit communication; OpenMP/Pthreads supply shared-memory parallel execution. Combining MPI between nodes with OpenMP inside a node follows this hierarchy.

The infrastructure table on page 11 classifies explicit/implicit parallelism and communication. These labels describe the programming interface; implicit shared-memory communication still requires ordering when accesses conflict. [[Parallel Programming Foundations#Choose a programming model and infrastructure]] gives the broader technology comparison.

![[aapp-h2-omp1-slide-013.png|850]]

*Processes can also communicate through explicitly established shared-memory regions. Independent processes do not automatically share all their ordinary variables.* [[lecture 16 - OpenMP 1.pdf#page=13|PDF page 13]].

### Threads share resources while retaining execution state

![[aapp-h2-omp1-slide-014.png|850]]

*The same process contains several instruction streams. They can call different functions while using shared process resources.* [[lecture 16 - OpenMP 1.pdf#page=14|PDF page 14]].

![[aapp-h2-omp1-slide-015.png|850]]

*A process combines executable instructions, data, dynamic allocations and execution state. The address-space sketch is conceptual; not every possible virtual address is mapped to usable memory.* [[lecture 16 - OpenMP 1.pdf#page=15|PDF page 15]].

![[aapp-h2-omp1-slide-016.png|850]]

*Additional threads have their own stacks and register state, including an instruction position and stack pointer, while sharing the process address space.* [[lecture 16 - OpenMP 1.pdf#page=16|PDF pages 16–18]].

The lecture's stack/heap explanation answers what “private” normally means here. A local automatic object usually belongs to one thread's function activation, but its memory is not protected from other threads by an address-space wall. Passing its address can expose it to another thread, so lifetime and synchronization still matter. Heap allocation is not automatically thread-private either.

Globals, suitable heap objects, and file descriptors are shared process resources. Closing a shared descriptor or changing shared state can affect other threads. Creating a thread duplicates less state than creating a new process, but thread creation, stack reservation, scheduling and synchronization still have costs. The spoken 8 MiB stack example is not a universal thread footprint.

## Recognize conflicting accesses

Suppose two threads update a shared `s`, one adding 3 and one adding 4. A source expression `s=s+value` can involve a load, computation and store. If both load the old 0 before either stores, their writes can leave 3 or 4 instead of the intended 7.

That interleaving explains a lost update; it is not a complete specification of what a real racy C/C++ program may do. A data race involves conflicting unsynchronized accesses, at least one a write. Two read-only accesses to established immutable data do not conflict. Atomic operations and synchronization change the analysis; “two threads touch the same variable” is not by itself enough to diagnose a race.

Sources: [[lecture 16 - OpenMP 1.pdf#page=19|PDF pages 19–21]] and the load/add/store discussion on 19 November. Before coding, ask whether the computation can be split into concurrent tasks and whether its shared-state operations preserve the intended outcome. This reuses [[Parallel Patterns - Dependencies and Map#Establish legal reordering]] at implementation level.

## Create threads and manage their lifetimes

### Creation specifies a starting function and one argument

Pthreads uses `<pthread.h>` and, for the Linux/GCC setup described by the slides, compilation/linking with `-pthread`. Its API covers creation, attributes, joining/detaching, mutexes and condition variables.

![[aapp-h2-omp1-slide-024.png|850]]

*Any thread may create others. The branching drawing records creation events; it does not create an automatic parent-waits-for-child hierarchy.* [[lecture 16 - OpenMP 1.pdf#page=24|PDF pages 22–25]].

The central signature is:

```c
int pthread_create(pthread_t *thread,
                   const pthread_attr_t *attr,
                   void *(*start_routine)(void *),
                   void *arg);
```

`thread` receives an opaque handle; `attr=NULL` chooses default attributes. The function pointer identifies the routine the new thread will execute. `arg` passes one pointer value to that routine; it does not automatically copy an arbitrary pointed-to object.

For several arguments, place them in a struct that remains alive until the worker is finished. For per-thread IDs, an initialized array `ids[i]` with `&ids[i]` gives distinct stable storage. Reusing `&i` for a loop variable lets workers see later loop values and can create a race. Arbitrary integer-to-pointer casts in the slide's compact Hello World example are not the portable argument-passing pattern to imitate.

Creation and joining return 0 on success and an error number on failure. Check successful creation before joining the associated handle. Which thread runs next is a scheduling decision; creation does not guarantee that the parent or child finishes its next statement first. The [Linux man-pages pthread_create documentation](https://man7.org/linux/man-pages/man3/pthread_create.3.html) verifies these interface and lifecycle details.

### Returning from a worker and returning from main differ

A worker can terminate by returning from its starting routine or by calling `pthread_exit(result)`. Returning a pointer to a local stack object would leave a dangling result; ensure the result object's lifetime extends to its consumer.

Returning from `main` terminates the process, including its remaining threads. A detached worker is still part of that process. Calling `pthread_exit` from the initial thread has different semantics, allowing other threads to continue, but ordinary explicit joins often make ownership and cleanup clearer. Pthread cancellation is another termination mechanism; it needs cleanup and cancellation-point reasoning rather than acting as a harmless arbitrary kill.

![[aapp-h2-omp1-slide-027.png|850]]

*The joining thread cannot pass its join until the specified worker terminates. The worker result is a pointer value, not a deep copy of everything it points to.* [[lecture 16 - OpenMP 1.pdf#page=27|PDF pages 26–28]].

```c
void *result;
int rc = pthread_join(worker, &result);
```

`&result` has type `void **` because join writes the returned `void *` into the caller's variable. Passing `NULL` discards that returned pointer. A joinable thread's remaining resources are reclaimed through joining; a detached thread arranges automatic reclamation on termination and cannot be joined. POSIX's default is joinable, as documented for `pthread_create`; the slide's “not all implementations” remark should not be read as the conforming default being unspecified. [pthread_join documentation](https://man7.org/linux/man-pages/man3/pthread_join.3.html).

### Derive the slide exercise's actual ordering

Pages 29–30 create three additional threads over time:

```text
main:  T1; create worker2; create worker3; T5
       join worker2; join worker3
       create worker1; T7; join worker1; print
worker2: T2
worker3: T3 update; T4
worker1: T6
```

Thus T2 and T5 can overlap the T3→T4 chain. All of them finish before T6 is created. T7 can overlap T6. In particular, **T4 always precedes T6**, because main joins worker3 before creating worker1.

For the exercise's conceptual atomic-action model, treat T3's update and its subsequent T4 as separately ordered task actions, as in the lecture diagram. Their source updates are `D1+=2` then `D1+=4`, so D1 progresses 7→9→13. The spoken calculation briefly uses other numbers; the source's +4 determines this trace.

T2 assigns `D3=D1+5` and can therefore assign 12, 14 or 18. T5 adds 3 to D3. If T5 precedes T2 its effect on D3 is overwritten; if it follows T2 the result is 15, 17 or 21. At the first pair of joins:

$$
D1=13,\quad D2=8,\quad
D3\in\{12,14,15,17,18,21\}.
$$

The final atomic T6/T7 ordering gives:

| Ordering | Final D1 | Final D2 | Reason |
|---|---|---|---|
| T6 then T7 | 7 | 20 | T6 adds 7 to D2 and sets D1=5; T7 adds that 5 and increments D1 |
| T7 then T6 | 5 | 28 | T7 reads old D1=13 and adds it to D2; T6 later adds 7 and overwrites D1 |

Combine either row with the six D3 values above under that abstraction. The code is an exercise sketch, with a missing declaration for `Temp` and unsynchronized shared updates. Without the atomic-action assumption or actual synchronization, it is a racy program; enumerating a few machine interleavings does not make it well-defined C. The exercise teaches partial order, not that every real unsynchronized run must print one of twelve tuples.

## Choose the required synchronization

### Join, barrier, mutex and condition variable solve different problems

| Mechanism | What the caller needs |
|---|---|
| Join | One specified thread has terminated |
| Barrier | A fixed participant count has reached this phase boundary |
| Mutex | Exclusive access while executing a protected region |
| Condition variable plus mutex | A predicate over shared state permits progress |

For a Pthreads barrier, initialize its count to the number of calls participating in each phase. If main waits with $p$ workers, the count is $p+1$. A barrier waits for arrivals, not for an automatic list of all threads. With a count of two and three one-time participants, the first two can pass while the third waits in the next generation; it does not magically synchronize all three.

Barriers can be reused, so participating loops must agree on phases. A barrier is not a join and does not reclaim worker resources. One successful `pthread_barrier_wait` returns `PTHREAD_BARRIER_SERIAL_THREAD`, so checking every nonzero barrier result as failure would also be wrong. Source: [[lecture 16 - OpenMP 1.pdf#page=31|PDF page 31]]; supplementary verification in the [POSIX barrier-wait specification](https://man7.org/linux/man-pages/man3/pthread_barrier_wait.3p.html).

### A mutex protects a region, not a predetermined winner

```c
pthread_mutex_lock(&m);
/* inspect/update the shared state protected by m */
pthread_mutex_unlock(&m);
```

All conflicting accesses governed by the protocol must use the same protection. Different mutexes do not exclude each other. The lock does not promise which waiting thread wins next. Keep expensive independent computation outside the lock where possible.

The deadlock example has one thread acquire A then B and another acquire B then A. If each holds its first lock, both can wait forever for the other. A common global acquisition order prevents that circular pattern. A normal mutex can also deadlock when recursively acquired by its owner. A recursive mutex counts acquisitions and requires matching unlocks; an error-checking mutex reports certain misuse. `trylock` can permit useful alternative work when a lock is busy, but endless retries can waste CPU time. Sources: [[lecture 16 - OpenMP 1.pdf#page=32|PDF pages 32–33]] and the 24 November opening discussion.

### Wait for state, not for a remembered signal

![[aapp-h2-omp1-slide-034.png|850]]

*The waiting thread releases the mutex while asleep, allowing another thread to update the state and signal. Waiting resumes only after the mutex has been reacquired.* [[lecture 16 - OpenMP 1.pdf#page=34|PDF pages 34–37]].

A condition variable is paired with a persistent predicate protected by a mutex:

```c
/* Consumer: m and cv are initialized; ready is shared and protected by m. */
pthread_mutex_lock(&m);
while (!ready)
    pthread_cond_wait(&cv, &m);
use_ready_data();
pthread_mutex_unlock(&m);

/* Producer, in another thread */
pthread_mutex_lock(&m);
produce_data();
ready = 1;
pthread_cond_signal(&cv);
pthread_mutex_unlock(&m);
```

`pthread_cond_wait` atomically releases the mutex while entering its wait and reacquires it before returning. Check the predicate in a **while**, because wakeups can be spurious and another thread can affect the state before a waiter resumes. If the producer updates `ready` before the consumer arrives, the consumer sees that persistent state and need not wait; the signal itself is not stored for a future waiter. [POSIX condition-wait specification, reproduced in the Programmer's Manual](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3p.html).

`signal` wakes a waiter; `broadcast` wakes waiting participants more broadly. Neither substitutes for the predicate or guarantees an arbitrary application order. In the slide's Hello/World example, the predicate means “Hello has been printed.” Merely locking both print calls would prevent overlap but could still print World first. Join both created threads before final cleanup, even though the compact example only explicitly joins the second.

The earlier Hello World program on page 36 lacks joins entirely, so main can exit before all greetings appear. Adding joins ensures completion, while the greeting order remains unspecified unless a protocol orders it. The notebook linked on page 35 was inaccessible through the fetch tool; this chapter explains the supplied slide code rather than reconstructing that notebook or claiming its execution.

## Apply synchronization to parallel patterns

### Monte Carlo pi combines local work with a final aggregation

![[aapp-h2-omp1-slide-038.png|850]]

*Uniform random points estimate a circle/square area ratio. The code uses the equivalent unit-square/quarter-circle test x²+y²≤1.* [[lecture 16 - OpenMP 1.pdf#page=38|PDF pages 38–39]].

For $H$ hits among $N$ samples, estimate $\pi$ by $4H/N$. Workers can independently generate points and maintain private hit counters. A shared total needs a protected update; locking once per worker after a local count is much cheaper than locking on every point.

The slide then has main and workers wait on the **same** barrier, initialized with `num_threads+1`. Mutual exclusion prevents lost updates, but does not tell main that all updates have happened. The barrier establishes that final phase; joins can provide a termination-based alternative. Without either completion protocol, main can read a partial total, possibly zero, rather than necessarily one fixed wrong answer.

Per-thread arguments must remain alive. Random-generator state must also be owned or synchronized appropriately; using an unsafely shared stateful generator would undermine otherwise independent sampling. Account for remainder samples if $N$ is not divisible by the worker count. No random experiment or benchmark is claimed here.

### Pipelines need versions and window ownership

![[aapp-h2-omp1-slide-040.png|850]]

*The FIR/downsample/upsample/FIR chain processes windows. A consumer needs the correct completed predecessor data, while stages can overlap on different windows.* [[lecture 16 - OpenMP 1.pdf#page=40|PDF page 40]].

![[aapp-h2-omp1-slide-041.png|1000]]

*The staged buffer organization and phase barrier illustrate window processing. The shown convolution fragment is not a complete filter, startup/drain protocol, or end-to-end implementation.* [[lecture 16 - OpenMP 1.pdf#page=41|PDF page 41]].

The 24 November explanation uses double buffering: produce into one region while consuming an earlier completed region, then synchronize before exchanging roles. Within the window, independent reads/writes avoid per-item locking. At the exchange, establish both that the new input is ready and that an old buffer can be reused.

Initial fill, final drain, and stage rates still matter. Downsampling and upsampling need an agreed number of valid items per window; a buffer diagram alone does not prove that every stage reads enough data. Any shared-barrier protocol must also keep participating stages in matching phases.

### A one-slot queue exposes the cost of polling

![[aapp-h2-omp1-slide-042.png|850]]

*The producer fills an empty slot and the consumer empties a full slot. The task itself can be processed after removing it from the protected queue.* [[lecture 16 - OpenMP 1.pdf#page=42|PDF pages 42–43]].

The slide implementation repeatedly locks, tests `task_available`, and unlocks. This can preserve the slot's state protocol but wastes resources when nothing changes. A condition-variable implementation waits while full on the producer side and while empty on the consumer side, under one protecting mutex. Changing the predicate and notifying the other side then permits progress.

For shutdown, record a persistent finished state and wake relevant waiters. An empty queue is not enough to distinguish “more work will arrive” from “production is complete.” This is the same termination distinction seen in [[Parallel Patterns - Dependencies and Map#Recognize related patterns]].

## Express teams and divide work with OpenMP

### Directives expose structure without reproducing thread plumbing

The course's C/C++ form is `#pragma omp construct clauses`; `<omp.h>` supplies runtime routines and the GCC build flag is `-fopenmp`. OpenMP also supports Fortran through its corresponding syntax. The exact implementation can use a thread pool rather than creating fresh OS threads for every region.

![[aapp-h2-omp1-slide-046.png|850]]

*A serial instruction stream enters a team region and returns through a join. Nested teams are possible; “fork” describes the logical model.* [[lecture 16 - OpenMP 1.pdf#page=46|PDF pages 44–51]].

```c
#pragma omp parallel num_threads(4)
{
    /* All members of the team execute this block. */
}
```

The team count includes the encountering thread, which has team ID 0. `parallel` alone replicates execution of the block; it does not decide that thread 0 runs the first function and thread 1 the second. A false `if` clause serializes the region to a one-thread team; it **does not skip the block**.

`num_threads`, `omp_set_num_threads` and `OMP_NUM_THREADS` affect the requested team size, subject to runtime limits and dynamic adjustment. The implementation default is not a portable promise of exactly one thread per hardware core. Similarly, page 50's replacement by create/join calls is schematic, not a required eight-new-threads implementation of an eight-member team.

### Work-sharing distributes work among an existing team

![[aapp-h2-omp1-slide-053.png|850]]

*for divides loop iterations, sections divides named blocks, and single/master selects an executor for one block. These constructs do not by themselves create a new team.* [[lecture 16 - OpenMP 1.pdf#page=53|PDF pages 52–54]].

For an independent canonical loop:

```c
#pragma omp parallel
{
    #pragma omp for
    for (int i = 0; i < n; ++i)
        out[i] = f(in[i]);
}
```

The same transformation can be written `#pragma omp parallel for`. Correctness still requires valid indexing, appropriate aliases and a suitable elemental function. A pragma cannot repair a loop-carried recurrence. Normal work-sharing loops have no entry barrier and an implicit completion barrier unless `nowait` removes it; the enclosing parallel region still has its own completion boundary.

## Schedule loops and independent sections

### Choose granularity and balance together

![[aapp-h2-omp1-slide-057.png|1000]]

*The timeline shows why uneven iteration costs can leave workers idle with static assignment. Dynamic allocation can give an available worker another chunk.* [[lecture 16 - OpenMP 1.pdf#page=57|PDF pages 56–57]].

| Schedule | Assignment | Main tradeoff |
|---|---|---|
| `static` | Approximately equal contiguous chunks without an explicit chunk size | Predictable ownership and low scheduling cost |
| `static,c` | Size-c chunks assigned round-robin to team threads | Changes locality and how uneven iteration costs are spread |
| `dynamic,c` | Workers request another chunk after finishing one | Better adaptation can cost more runtime coordination; default c is 1 |
| `guided,c` | Workers request chunks that shrink toward a minimum size c | Reduces early scheduling traffic while adapting near the end |
| `runtime` | Uses the runtime schedule setting, for example `OMP_SCHEDULE` | Allows tuning without choosing the schedule in this directive |
| `auto` | Delegates schedule selection to the implementation | Exact assignment is not specified by the program |

![[aapp-h2-omp1-slide-059.png|1000]]

*Larger chunks reduce coordination but can amplify imbalance. Small chunks increase scheduling opportunities and may harm locality.* [[lecture 16 - OpenMP 1.pdf#page=59|PDF pages 58–59]].

Page 58 calls guided “static”; it is actually request-based dynamic assignment with decreasing chunk sizes. Dynamic scheduling need not be implemented by a particular work-stealing algorithm. Also, `OMP_SCHEDULE` selects the schedule used by `schedule(runtime)`, not an unconditional override of every loop. These distinctions follow the [OpenMP schedule-clause specification](https://www.openmp.org/spec-html/5.2/openmpsu107.html).

As an original exact assignment, ten iterations under `static,4` on four threads give indices 0–3 to thread 0, 4–7 to thread 1, 8–9 to thread 2, and none to thread 3. More threads do not create more useful chunks. Choose a schedule from actual iteration cost/locality rather than assuming the most dynamic policy is always fastest.

### Sections, single and master have different contracts

```c
#pragma omp parallel sections
{
    #pragma omp section
    { foo(); }
    #pragma omp section
    { bar(); }
}
```

Each section executes once, on a team member selected by the implementation. `foo` and `bar` may overlap if independent and resources permit; there is no promise of a distinct core for each section. Without `sections`, putting both calls inside a plain parallel region executes both calls in each thread.

`single` executes its block once on an unspecified team member and has an implicit end barrier unless `nowait` is used. The course's `master` executes only on team thread 0 and has no implicit barrier at entry or exit. It is not correct to assume only thread 0 can ever read a properly completed shared reduction result. Sources: [[lecture 16 - OpenMP 1.pdf#page=60|PDF pages 60–61]].

## Control synchronization and data scope

### Pick the smallest correct coordination contract

| Construct | Guarantee | Does not imply |
|---|---|---|
| `critical(name)` | Mutual exclusion among regions with that name | A chosen thread order or a team-wide barrier |
| `barrier` | All team threads reach the boundary before proceeding | That conflicting updates before the boundary were safe |
| `atomic update` | A permitted update of one storage location is atomic | Atomicity for an arbitrary surrounding multi-statement operation |
| `reduction(+:sum)` | Private accumulation and a defined combining operation | Bitwise equality with every serial floating-point order |

Use actual syntax `#pragma omp critical(counter)`; page 62's `[name]` denotes optional syntax, not literal brackets. All unnamed critical regions share the unnamed mutual-exclusion identity. Different names provide different exclusion domains.

A reduction is often preferable to repeatedly locking a scalar total. Its private copies are initialized according to the operator and combined with the original item as specified; “private copy” does not mean each thread starts from an arbitrary old accumulated value. Ensure completion before consuming the result, especially after `nowait`. Sources: [[lecture 16 - OpenMP 1.pdf#page=55|PDF page 55]] and [[lecture 16 - OpenMP 1.pdf#page=62|PDF pages 62–64]].

### State which object each reference designates

| Clause/rule | Meaning |
|---|---|
| `shared(x)` | References designate the original shared object; safe accesses remain the programmer's responsibility |
| `private(x)` | A separate object for the relevant task/thread; a simple scalar's prior value is not copied |
| `firstprivate(x)` | Private object initialized from the incoming value |
| `default(none)` | Requires explicit choices where attributes are not already predetermined |

For `int x=5`, a private scalar must be initialized before use; firstprivate starts from 5 in each participating context. Making a pointer firstprivate copies its address, not the entire pointed-to array. Independent pointer variables can still address the same shared data.

Not every variable is “shared unless written in a clause.” Associated loop counters and ordinary automatic variables declared inside the construct have predetermined private rules; dynamically allocated objects are shared. Check those rules before applying a default. The [OpenMP data-sharing rules](https://www.openmp.org/spec-html/5.2/openmpsu33.html) make the distinction between predetermined, explicit and implicit attributes. Sources: [[lecture 16 - OpenMP 1.pdf#page=65|PDF pages 65–69]] and the 24 November closing explanation.

## Establish visibility with a correct memory protocol

### Shared does not mean every access is correctly ordered

![[aapp-h2-omp1-slide-070.png|850]]

*Every thread can refer to shared state, while private state and temporary views affect how accesses are implemented. Correct synchronization establishes the relationships the program relies on.* [[lecture 16 - OpenMP 1.pdf#page=70|PDF pages 70–73]].

The 26 November opening distinguishes an addressable shared object from a guaranteed observation of another thread's update. Registers, compiler transformations and memory ordering all matter. This is a reason to use a correct synchronization protocol, rather than reason only about cache coherence.

![[aapp-h2-omp1-slide-071.png|850]]

*Initially x=y=0. One branch writes x then reads y; the other writes y then reads x. These are plain accesses in the slide, so use the sketch as a thought experiment rather than a safe lock implementation.* [[lecture 16 - OpenMP 1.pdf#page=71|PDF pages 71–72]].

Even under an ideal sequentially consistent interleaving, the call can happen **at most once**, not necessarily exactly once. If both writes happen before either read, neither calls it. Ordinary conflicting accesses cannot simply be assumed sequentially consistent; they need a defined synchronization mechanism.

### Flush is not a barrier, a lock, or a cure for a race

The deck introduces `flush` and explains that synchronization constructs imply relevant memory-ordering effects. The broad “global consistency” language on pages 75–77 needs qualification: a flush does not wait for every other thread, does not make a compound update atomic, and does not by itself repair unsynchronized conflicting accesses. The [OpenMP memory-consistency rules](https://www.openmp.org/spec-html/5.2/openmpsu14.html) explicitly distinguish ordering from race prevention.

A clear phase-based version can instead be:

```c
/* payload exists before the region; consume only reads its argument. */
#pragma omp parallel shared(payload)
{
    if (omp_get_thread_num() == 0)
        payload = 42;
    #pragma omp barrier
    consume(payload);
}
```

All participants reach the same barrier, so consumption follows publication. For asynchronous communication, use a correct lock/predicate or atomic publication protocol; merely polling a plain flag is not enough.

The transcript's advice about `volatile` must also be qualified. Volatile access is not inter-thread synchronization or a memory barrier for other objects; it cannot replace the protocol above. [GCC's volatile documentation](https://gcc.gnu.org/onlinedocs/gcc/Volatiles.html) specifically warns that ordinary accesses are not ordered by a volatile object. Keep the course's visibility motivation, while using the actual language/OpenMP rules for a program.

## Synthesis and revision

### Key takeaways

Work and span quantify the opportunity; thread count and scheduling choose how to exploit it. Threads share addresses and resources, so correctness requires ownership, object lifetimes and synchronization. Join waits for termination, a barrier separates phases, a mutex excludes competing accesses, and a condition variable waits for protected state. OpenMP simplifies expression of that structure while retaining the same obligations.

### Questions with short answers

1. **Does W/S prescribe the exact thread count?** No. It measures average parallelism under ideal span-time execution, not peak width or the best latency/utilization tradeoff.
2. **Does passing a pointer to pthread_create copy the object?** No. The argument object must remain valid and its accesses must be safe.
3. **Does a detached thread survive process exit?** No. Detachment controls resource reclamation, not process independence.
4. **Why check a condition in a while loop?** Wakeup does not guarantee the shared predicate is true.
5. **Why does Monte Carlo main need a completion protocol after locking is fixed?** Mutex protection prevents lost updates but does not imply that all workers have updated yet.
6. **Does parallel automatically divide two function calls?** No. It replicates the block; sections or another suitable work decomposition must divide the work.
7. **Is guided static scheduling?** No. Workers request successively smaller chunks.
8. **Can volatile or flush replace synchronization?** Neither is a general replacement for the ownership, atomicity and ordering required to avoid races.

### Original practice

**1. Interpret a DAG.** A serial 2-unit task precedes two independent branches of 3 and 5 units, followed by a serial 1-unit task. Find work, span and average parallelism.

> [!example]- Worked solution
> Work is $2+3+5+1=11$, span is $2+\max(3,5)+1=8$, and average parallelism is $11/8$. The shorter branch being idle before the join contributes to the difference between two possible workers and average utilization.

**2. Count barrier participants.** Three workers add private counts to a shared total under a mutex; main then prints. Main also waits at their final barrier. Which count is needed, and does the barrier reclaim worker resources?

> [!example]- Worked solution
> The count is four. It orders printing after all contributions, but is not a join. Join workers or use an appropriate detached-thread lifecycle before cleaning up resources they may still use.

**3. Distinguish exclusion and order.** Two threads lock the same mutex and print A or B. Is AB guaranteed?

> [!example]- Worked solution
> No. Either can acquire the mutex first. To require AB, use a protected predicate meaning “A is complete” and make B wait while it is false, or establish an equivalent explicit dependency.

**4. Trace a static schedule.** Assign 11 iterations to three threads under static chunks of two.

> [!example]- Worked solution
> Chunks [0,1], [2,3], [4,5], [6,7], [8,9], [10] go round-robin. Thread 0 gets [0,1,6,7], thread 1 [2,3,8,9], and thread 2 [4,5,10]. Costs may differ even though ownership is known in advance.

**5. Compare private and firstprivate.** An incoming scalar is 7 and a pointer points to shared array A. What does firstprivate on both copy?

> [!example]- Worked solution
> Each context gets a scalar initialized to 7 and a pointer initialized with A's address. It does not get a deep copy of A. Subsequent pointer-variable changes are private, while writes through those pointers can still conflict.
