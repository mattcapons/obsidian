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

Until now, our parallel patterns (`map`, `reduce`, `scan`, `gather`, `scatter`) lived in an abstract, machine-independent world. This chapter bridges that gap to **real shared-memory programs**: how do we measure the parallelism available in a computation, map it onto operating-system threads that share one address space, prevent data races with explicit POSIX synchronization, and then replace that low-level plumbing with OpenMP directives—without getting tripped up by OpenMP's relaxed memory model?

Read the chapter as one connected progression:

1. **Task DAGs, work, and span ($\S1$):** quantify how much parallelism a problem actually exposes before choosing a thread count.
2. **Processes, threads, and data races ($\S2$):** see what shared-memory hardware and OS threads share—and why unsynchronized writes break correctness.
3. **POSIX Threads lifecycle ($\S3$):** create threads, pass safe arguments, join results, and reason about partial execution order.
4. **Synchronization primitives and patterns ($\S4$):** match barriers, mutexes, and condition variables to real workloads (Monte Carlo $\pi$, pipelines, and queues)—exposing how verbose manual threading becomes.
5. **OpenMP teams, work-sharing, and schedules ($\S5$):** express the same shared-memory parallelism declaratively with `#pragma omp` directives.
6. **OpenMP synchronization and data scopes ($\S6$):** protect shared state cleanly and distinguish `shared`, `private`, and `firstprivate`.
7. **OpenMP's relaxed memory model ($\S7$):** understand why "shared" does not automatically mean visible across threads without proper synchronization.

Sources: [[lecture 16 - OpenMP 1.pdf|79-page deck]] (credited to Serena Curzel), [[Davide Gadioli's Personal Room-20261119 1703-1 (transcribed on 26-nov-2026 23-57-43).txt|19 November lecture]] (work/span through Pthreads barriers/mutexes), [[Advanced_Algorithms_2026-11-24_transcript.txt|24 November lecture]] (synchronization patterns through OpenMP data scopes), and the opening of [[Davide Gadioli's Personal Room-20261126 1702-2 (transcribed on 26-nov-2026 23-53-48).txt|26 November lecture]] (OpenMP memory model, pp. 70–77; no passage timestamps). Technical semantics are cross-checked against POSIX man-pages and the OpenMP 5.2 specification.

## 1. Measuring available parallelism: task DAGs, work, and span

### Modeling dependencies before spawning threads

Before picking a threading library or counting cores, represent the computation as a **directed acyclic graph (DAG)**: each vertex is a task, and each directed edge represents a precedence constraint (typically a data dependency). In the lecture's vocabulary, **concurrent** tasks *can* overlap in time (even interleaved on one core), whereas **parallel** tasks *physically execute* at the same instant on distinct execution units.

The diagram below shows a 9-task DAG where every vertex has unit execution cost:

![[aapp-h2-omp1-slide-005.png|850]]

*Nine unit-cost tasks give total work $W = 9$, while the longest dependency chain spans 5 vertices ($S = 5$). Edges record precedence constraints rather than extra task cost.* [[lecture 16 - OpenMP 1.pdf#page=5|PDF pages 2–5]].

Two quantities summarize any task DAG:

- **Work ($W$):** the sum of all task costs—the time taken by a single processor executing every task sequentially.
- **Span ($S$):** the cost along the **critical path** (the longest directed chain of dependent tasks)—the fastest possible time even with infinitely many processors.

When combining two sub-computations $(W_1, S_1)$ and $(W_2, S_2)$, total work always adds, while span depends on whether they run serially or concurrently ([[lecture 16 - OpenMP 1.pdf#page=6|PDF pages 6–7]]):

| Composition | Combined work | Combined span |
|---|---|---|
| Serial ($A$ then $B$) | $W_1 + W_2$ | $S_1 + S_2$ |
| Parallel ($A$ and $B$ independent) | $W_1 + W_2$ | $\max(S_1, S_2)$ |

### Average parallelism and the latency–utilization tradeoff

Dividing total work by the critical-path length gives the **average parallelism**:

$$
\mathcal{P} = \frac{W}{S}.
$$

With $p$ ideal processors, execution time $T_p$ obeys two fundamental lower bounds: $T_p \ge W/p$ (even with zero idle time, work must be shared across $p$ cores) and $T_p \ge S$ (no schedule can beat the critical path). Consequently, ideal speedup relative to the DAG's own sequential execution is bounded by $\min(p, W/S)$, and processor utilization (efficiency) is $W / (p T_p)$.

A crucial subtlety from the 19 November lecture is that **$\mathcal{P}$ is an average, not a hard cap on useful processors or peak concurrency**. On the 9-node DAG above, $\mathcal{P} = 9/5 = 1.8$, yet look at what happens with 2 vs. 3 workers:

- **3 workers** can hit the minimum span $T_3 = 5$ (busy counts `1, 3, 2, 2, 1`), giving utilization $9 / (3 \cdot 5) = 60\%$.
- **2 workers** finish in $T_2 = 6$ steps, raising utilization to $9 / (2 \cdot 6) = 75\%$ at the cost of one extra time step.

Adding a third worker *does* reduce latency even though $3 > \mathcal{P}$; the choice trades faster completion against lower core efficiency. Comparing two DAGs with the exact same total work ($W = 18$) shows how dependency structure directly controls both span and average parallelism:

![[aapp-h2-omp1-slide-008.png|850]]

*Both graphs perform $W = 18$ unit tasks, but the shallower graph on the left has span $S = 4$ ($\mathcal{P} = 4.5$), whereas the deeper graph on the right has span $S = 6$ ($\mathcal{P} = 3$).* [[lecture 16 - OpenMP 1.pdf#page=8|PDF pages 8–9]].

> **Bridge to hardware and threads:** A DAG reveals the theoretical concurrency inside an algorithm. To turn those vertices into real concurrent execution on a multicore machine, we need to understand how shared-memory hardware and OS threads organize memory—and why sharing memory immediately creates data races.

## 2. Shared-memory hardware, processes, and threads

### Shared addresses vs. distributed nodes

Parallel machines split into two broad memory architectures (compare [[Parallel Programming Foundations]] and [[MPI - Distributed Memory and Point-to-Point Communication]]). The sketch below contrasts a shared-memory node—where all cores see one address space, even on **NUMA** boards where remote memory banks have higher latency—against distributed nodes connected over a network:

![[aapp-h2-omp1-slide-010.png|850]]

*Shared-memory cores access one common address space (uniform or NUMA); distributed nodes have separate RAMs and require explicit network messages.* [[lecture 16 - OpenMP 1.pdf#page=10|PDF pages 10–12]].

This hardware hierarchy maps directly to our programming models: **Pthreads and OpenMP** exploit shared memory inside a node, while **MPI** communicates explicitly across nodes (often combined as hybrid MPI + OpenMP).

### What threads share—and what stays private

Two independent OS **processes** live in isolated virtual address spaces; to share variables, they must explicitly map a shared-memory IPC region, as shown below:

![[aapp-h2-omp1-slide-013.png|850]]

*Separate processes do not share ordinary variables by default; sharing requires explicit OS-managed shared-memory regions.* [[lecture 16 - OpenMP 1.pdf#page=13|PDF page 13]].

Spawning multiple **threads** inside *one* process avoids that isolation. The three diagrams below trace the progression from one process containing several instruction streams, to its virtual memory segments, to the per-thread state added for each new thread:

![[aapp-h2-omp1-slide-014.png|850]]

*Multiple threads execute concurrently within the same process, potentially running different functions while sharing process-wide resources.* [[lecture 16 - OpenMP 1.pdf#page=14|PDF page 14]].

![[aapp-h2-omp1-slide-015.png|850]]

*A single-threaded process owns code (`Text`), global/static `Data`, dynamic `Heap`, open files, and one `Stack` plus register state.* [[lecture 16 - OpenMP 1.pdf#page=15|PDF page 15]].

![[aapp-h2-omp1-slide-016.png|850]]

*Each additional thread receives its own registers (including instruction pointer and stack pointer) and private stack, while sharing the process's `Text`, `Data`, `Heap`, and file descriptors.* [[lecture 16 - OpenMP 1.pdf#page=16|PDF pages 16–18]].

Keep one crucial subtlety straight from the 19 November lecture: a thread's stack is "private" only by **convention**, not by hardware memory protection. If thread 1 passes `&local_var` to thread 2, thread 2 can legally dereference that address—meaning lifetime bugs (using a stack variable after its function returns) and races apply to stack pointers just as much as to heap or global variables. Creating a thread is much lighter than forking a process, though stack reservation (e.g., an 8 MiB Linux default) and scheduling still carry real overhead.

### Data races: the immediate cost of shared memory

Because threads share the same heap and globals, any unsynchronized concurrent access where **at least one thread writes** produces a **data race** ([[lecture 16 - OpenMP 1.pdf#page=19|PDF pages 19–21]]).

Consider two threads updating a shared integer `s = 0`—one executing `s = s + 3` and the other `s = s + 4`. At the machine level, each update splits into three instructions: **load `s` into a register $\to$ add constant $\to$ store back to `s`**. If both threads load `0` before either stores, one write overwrites the other and the final value is `3` or `4` instead of `7` (a **lost update**). Worse yet, in C/C++ a data race is **undefined behavior**, not merely a neat choice between two interleavings. (By contrast, multiple threads concurrently *reading* immutable data never race.)

> **Bridge to Pthreads:** We now know what threads share and how conflicting writes corrupt shared state. Let's look at **POSIX Threads (Pthreads)**—the foundational C API for explicitly creating threads, passing arguments safely, joining them, and synchronizing their shared accesses.

## 3. Explicit threading with POSIX Threads (Pthreads)

### Creating threads and passing safe arguments

Pthreads (`#include <pthread.h>`, compiled with `-pthread` on GCC/Linux) gives explicit control over thread creation, joining, mutexes, barriers, and condition variables. Unlike OpenMP's structured fork–join teams, Pthreads uses a **flat creation model**: any thread can spawn another, with no automatic parent-waits-for-child rule:

![[aapp-h2-omp1-slide-024.png|850]]

*Any thread may spawn peers via `pthread_create`; the branching arrows record creation events, not an automatic join hierarchy.* [[lecture 16 - OpenMP 1.pdf#page=24|PDF pages 22–25]].

```c
int pthread_create(pthread_t *thread,
                   const pthread_attr_t *attr,
                   void *(*start_routine)(void *),
                   void *arg);
```

- `thread` stores the opaque handle; `attr = NULL` uses default attributes (joinable per POSIX; [Linux `pthread_create(3)`](https://man7.org/linux/man-pages/man3/pthread_create.3.html)).
- `start_routine` is the function the new thread enters; `arg` passes a single `void *` pointer value (it does **not** copy the pointed-to data!).
- Return value is `0` on success or an error code on failure; always check creation before later joining.

**Classic argument-passing bug:** passing `&i` of a loop counter `for (int i = 0; i < N; ++i)` into `pthread_create` creates a race because the parent increments `i` before workers read `*arg`. Instead, give each thread its own persistent storage—such as an initialized array `ids[i]` (passing `&ids[i]`) or a dedicated `struct` that stays alive until the worker finishes.

### Termination, `pthread_join`, and detached threads

A worker ends either by returning a `void *` from `start_routine` or by calling `pthread_exit(result)` (never return a pointer to a local stack variable that disappears upon return!). Notice the vital difference for **`main`**: returning from `main` terminates the **entire process**, killing all remaining threads—even detached ones—whereas calling `pthread_exit` in `main` lets sibling threads finish.

To wait for a specific worker and reclaim its OS resources, another thread calls `pthread_join`:

![[aapp-h2-omp1-slide-027.png|850]]

*The calling thread blocks at `pthread_join` until the target worker exits and delivers its `void *` return pointer into `result`.* [[lecture 16 - OpenMP 1.pdf#page=27|PDF pages 26–28]].

```c
void *result;
int rc = pthread_join(worker, &result); // pass NULL if return value is unused
```

Notice the double pointer `void **` so `pthread_join` can write the worker's `void *` return address into `result` ([Linux `pthread_join(3)`](https://man7.org/linux/man-pages/man3/pthread_join.3.html)). A thread marked **detached** reclaims its resources automatically on exit and can never be joined.

### Tracing execution order on the Pthreads DAG exercise

Pages 29–30 test how `pthread_create` and `pthread_join` impose a **partial order** across three worker threads and `main`:

```text
main:    T1 (init D1=7, D2=8); create worker2; create worker3; T5 (D3+=3)
         join worker2; join worker3
         create worker1; T7 (D2+=D1; D1+=2); join worker1; print
worker2: T2 (D3 = D1 + 5)
worker3: T3 (D1 += 2); T4 (D1 += 4)
worker1: T6 (D2 += 7; D1 = 5)
```

Follow the causal boundaries enforced by `create` and `join`:

1. **Before the two joins:** `T2`, `T5`, and the serial chain `T3 → T4` run concurrently. Because `main` joins `worker2` and `worker3` *before* creating `worker1`, **`T4` is strictly guaranteed to finish before `T6` starts**.
2. **Values at the join boundary** (using the slide's conceptual atomic-task model and actual printed `D1 += 4` update—note that the spoken detour briefly used different arithmetic):
   - `D1` progresses $7 \to 9 \to 13$ across `T3` then `T4`, so $D_1 = 13$ and $D_2 = 8$.
   - `T2` reads `D1` as `7`, `9`, or `13`, setting `D3 = 12, 14,` or `18`. If `T5` runs *before* `T2`, `T2` overwrites `T5`'s `+3`; if `T5` runs *after* `T2`, `D3` becomes `15, 17,` or `21`. Thus at the join:
     $$D_1 = 13, \qquad D_2 = 8, \qquad D_3 \in \{12, 14, 15, 17, 18, 21\}.$$
3. **After the joins (`T6` vs. `T7`):**

| Interleaving | Final `D1` | Final `D2` | Why |
|---|---|---|---|
| `T6` then `T7` | `7` | `20` | `T6` sets `D2 = 8 + 7 = 15`, `D1 = 5`; `T7` adds `5` to `D2` (`20`) and `+2` to `D1` (`7`) |
| `T7` then `T6` | `5` | `28` | `T7` adds old `D1 = 13` to `D2` (`21`) and sets `D1 = 15`; `T6` adds `7` to `D2` (`28`) and overwrites `D1 = 5` |

Combining the 6 values of `D3` with the 2 `(D1, D2)` outcomes yields 12 conceptual tuples under the atomic-action model. *(In actual C, without synchronization these concurrent writes to `D1`, `D2`, and `D3` are data races—the exercise is a partial-order thought experiment, and also shows why real code needs explicit synchronization!)*

> **Bridge to synchronization:** `pthread_join` only synchronizes at thread *death*. When long-lived threads must protect shared data, align between phases, or wait for work to arrive, Pthreads provides three dedicated primitives.

## 4. Coordinating threads: barriers, mutexes, condition variables, and classic patterns

### Choosing the right synchronization primitive

Each Pthreads mechanism answers a fundamentally different coordination question ([[lecture 16 - OpenMP 1.pdf#page=31|PDF pages 31–37]]):

| Primitive | Question it solves | Common misconception |
|---|---|---|
| **Join** | Has this specific worker terminated? | Cannot synchronize threads that keep running |
| **Barrier** | Have $K$ participants all reached this phase boundary? | Does *not* reclaim thread resources (not a join) |
| **Mutex** | Is only one thread inside this critical section right now? | Guarantees *mutual exclusion*, not a fixed arrival order |
| **Condition variable (+ mutex)** | Has a shared state predicate become true? | Signals are *not* remembered if no one is waiting |

Let's unpack the operational traps of the three active primitives:

- **Barriers (`pthread_barrier_wait`):** you initialize a barrier with a fixed arrival **count**. If `main` waits alongside $p$ workers, the count must be **$p + 1$** (initializing with 2 when 3 threads arrive lets the first two pass while the third hangs forever!). One thread receives `PTHREAD_BARRIER_SERIAL_THREAD` rather than `0`, so do not treat every nonzero return as an error ([POSIX `pthread_barrier_wait(3p)`](https://man7.org/linux/man-pages/man3/pthread_barrier_wait.3p.html)).
- **Mutexes (`pthread_mutex_lock` / `unlock`):** every conflicting access to a shared object must lock the *same* mutex, keeping independent compute outside the critical section. Acquiring two locks in opposite orders (`Thread 1: lock A → lock B`, `Thread 2: lock B → lock A`) causes **deadlock**—prevent it by enforcing one global lock-acquisition order. Standard mutexes also deadlock on self-relocking (unlike recursive or error-checking mutex types); `trylock` lets a thread pivot to other work instead of blocking, though tight polling wastes CPU.
- **Condition variables (`pthread_cond_wait` / `signal` / `broadcast`):** when a thread must wait for shared state (such as "Hello has been printed" or "queue is non-empty"), spinning in a lock loop burns CPU cycles. Instead, pair a condition variable with a mutex and a persistent Boolean predicate:

![[aapp-h2-omp1-slide-034.png|850]]

*`pthread_cond_wait` atomically releases the mutex and puts the thread to sleep; once signaled, it reacquires the mutex before returning.* [[lecture 16 - OpenMP 1.pdf#page=34|PDF pages 34–37]].

```c
/* Consumer: waits until shared predicate `ready` becomes true */
pthread_mutex_lock(&m);
while (!ready)
    pthread_cond_wait(&cv, &m);
use_ready_data();
pthread_mutex_unlock(&m);

/* Producer: updates shared state and wakes one waiter */
pthread_mutex_lock(&m);
produce_data();
ready = 1;
pthread_cond_signal(&cv);
pthread_mutex_unlock(&m);
```

Always check the predicate in a **`while` loop**—never an `if`—because POSIX allows spurious wakeups and another thread may consume the state before the woken thread reacquires `m` ([POSIX `pthread_cond_wait(3p)`](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3p.html)). If the producer sets `ready = 1` *before* the consumer enters, the consumer sees `ready` true and skips waiting entirely—which is why the persistent predicate matters (signals themselves are never queued). In the Hello/World slide example (p. 37), locking both `printf` calls alone prevents garbled characters but still lets `"World"` print first; enforcing `"Hello"`-before-`"World"` requires a shared flag plus a condition variable (and joining both threads before exiting `main`, unlike p. 36's unjoined Hello World).

### Applying Pthreads to three canonical parallel patterns

Walking through three real workloads from the 24 November lecture shows both how these primitives compose and how much boilerplate Pthreads forces you to write by hand:

**1. Monte Carlo $\pi$ (local reduction + mutex + completion barrier):** throwing $N$ uniform random points into the unit square and counting hits $H$ satisfying $x^2 + y^2 \le 1$ estimates $\pi \approx 4H/N$.

![[aapp-h2-omp1-slide-038.png|850]]

*Points inside the unit quarter-circle estimate $\pi / 4$. Each thread accumulates a private hit counter before locking once to update the global total.* [[lecture 16 - OpenMP 1.pdf#page=38|PDF pages 38–39]].

Notice two crucial lessons here:
- **Lock once per thread, not once per sample:** accumulating into a private counter avoids turning parallel sampling into a mutex bottleneck (while also using thread-safe/per-thread RNG state!).
- **Mutex $\ne$ completion:** protecting `global_hits += local_hits` prevents lost updates, but does *not* stop `main` from printing `global_hits` before workers finish! Adding a `num_threads + 1` barrier (or joining all workers) establishes completion before `main` reads the total.

**2. Staged signal-processing pipeline (double buffering + phase barriers):** in a four-stage DSP chain (FIR $\to$ downsample $\to$ upsample $\to$ FIR), each stage depends on its predecessor's completed window, yet all four stages can overlap on *different* windows:

![[aapp-h2-omp1-slide-040.png|850]]

*Successive pipeline stages run concurrently on different data windows.* [[lecture 16 - OpenMP 1.pdf#page=40|PDF page 40]].

![[aapp-h2-omp1-slide-041.png|950]]

*Double (ping-pong) buffers decouple each producer from its consumer within a window, and a phase barrier coordinates safe buffer swaps without per-sample locking.* [[lecture 16 - OpenMP 1.pdf#page=41|PDF page 41]].

Connecting back to [[Designing Parallel Programs]], double buffering eliminates fine-grained locking inside each window, leaving only phase synchronization (plus startup fill, final drain, and matching window rates across downsampling/upsampling).

**3. One-slot producer–consumer queue (polling vs. condition variables):**

![[aapp-h2-omp1-slide-042.png|850]]

*The producer fills an empty slot and the consumer empties a full slot, doing the heavy task computation outside the lock.* [[lecture 16 - OpenMP 1.pdf#page=42|PDF pages 42–43]].

The slide's initial sketch polls `task_available` inside a lock/unlock spin loop, which is functionally valid but burns CPU cycles whenever nothing changes. Replacing polling with condition variables (`while (full)` for the producer, `while (empty && !done)` for the consumer) puts idle threads to sleep cleanly, and a persistent `done` flag distinguishes "temporarily empty" from "production finished."

> **Bridge to OpenMP:** Look at how much delicate manual code Pthreads demanded just to split Monte Carlo $\pi$ across cores: allocating argument structs, creating/joining threads, avoiding lock contention with private accumulators, and wiring a barrier. **OpenMP** keeps the exact same shared-memory thread model underneath, but lets the compiler and runtime generate that entire threading scaffold from concise `#pragma omp` directives.

## 5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules

### Fork–join teams with `#pragma omp parallel`

OpenMP (`#include <omp.h>`, compiled with `-fopenmp` in GCC) embeds parallel structure directly into C/C++ via preprocessor directives (`#pragma omp construct clauses`). Its execution model is **fork–join**: the initial thread runs serially until hitting a `parallel` region, forks a **team of threads** (often drawn from an internal thread pool rather than creating fresh OS threads every time), and joins back to one thread at the region's implicit barrier:

![[aapp-h2-omp1-slide-046.png|850]]

*A single thread forks a team at `#pragma omp parallel` and joins at the closing brace; nested parallel regions can fork inner teams.* [[lecture 16 - OpenMP 1.pdf#page=46|PDF pages 44–51]].

```c
#pragma omp parallel num_threads(4)
{
    /* Executed by ALL 4 members of the team (thread IDs 0..3) */
}
```

Two rules trip up beginners immediately:
1. **The encountering thread is included in the team** as thread `0` (so `num_threads(4)` runs 4 threads total, not $1 + 4$).
2. **`parallel` alone *replicates* the block—it does not split work.** Every thread in the team runs the entire block. Also, a false `if(cond)` clause serializes the team to 1 thread; it **never skips** executing the block.

Team size can be requested via `num_threads(p)`, `omp_set_num_threads(p)`, or `OMP_NUM_THREADS` (subject to runtime caps).

### Work-sharing constructs: `for`, `sections`, `single`, and `master`

To actually **divide** work across an existing team (without creating a new team), place a **work-sharing construct** inside the `parallel` region (or use the combined shorthand `#pragma omp parallel for` / `parallel sections`):

![[aapp-h2-omp1-slide-053.png|850]]

*Work-sharing constructs distribute iterations (`for`), named independent blocks (`sections`), or a single-executor block (`single` / `master`) across the current team.* [[lecture 16 - OpenMP 1.pdf#page=53|PDF pages 52–54]].

```c
#pragma omp parallel for
for (int i = 0; i < n; ++i)
    out[i] = f(in[i]);
```

Remember that `#pragma omp for` does **not** magically eliminate loop-carried dependencies ([[Parallel Patterns - Dependencies and Map]]); the programmer still guarantees iteration independence. Every work-sharing construct (`for`, `sections`, `single`) has **no entry barrier** and an **implicit exit barrier** unless you append `nowait`—whereas **`master`** runs exclusively on thread `0` and has **no implicit barrier at all** ([[lecture 16 - OpenMP 1.pdf#page=60|PDF pages 60–61]]).

For heterogeneous independent tasks (like running `foo()` and `bar()` concurrently), use `sections`:

```c
#pragma omp parallel sections
{
    #pragma omp section
    { foo(); }
    #pragma omp section
    { bar(); }
}
```

Each `section` executes exactly once on some team member (without `sections`, every thread would call both `foo()` and `bar()`!).

### Loop scheduling: balancing overhead against uneven work

When every iteration of a `for` loop takes identical time, chopping the range into equal blocks is optimal. When iterations have **uneven costs** (for example, triangular loops or irregular graph vertices), static blocks leave fast threads sitting idle at the end barrier, as shown below:

![[aapp-h2-omp1-slide-057.png|950]]

*Static blocks finish unevenly when iteration costs vary; dynamic scheduling hands out new chunks as workers become free.* [[lecture 16 - OpenMP 1.pdf#page=57|PDF pages 56–57]].

OpenMP lets you pick the exact assignment policy via `schedule(kind[, chunk])` ([OpenMP 5.2 Schedule Clause](https://www.openmp.org/spec-html/5.2/openmpsu107.html)):

| Schedule | How iterations are assigned | Tradeoff |
|---|---|---|
| `static` | Contiguous approximately equal blocks (one per thread) | Lowest scheduling overhead, best spatial locality; fragile to imbalance |
| `static, c` | Chunks of size $c$ assigned round-robin at compile/entry time | Spreads skewed costs cleanly while keeping zero runtime queue traffic |
| `dynamic, c` | Threads request chunks of size $c$ (default $c = 1$) from a runtime queue as they finish | Adapts to unpredictable costs; pays synchronization overhead per chunk |
| `guided, c` | Threads dynamically request chunks whose size shrinks exponentially down to minimum $c$ | Low early coordination overhead, fine-grained balancing near the tail |
| `runtime` | Defers choice to the `OMP_SCHEDULE` environment variable | Tune schedules without recompiling |
| `auto` | Delegates choice to the compiler/runtime | Implementation-defined |

Choosing chunk size $c$ balances coordination overhead against tail imbalance:

![[aapp-h2-omp1-slide-059.png|950]]

*Large chunks cut scheduling overhead but risk stragglers at the end; tiny chunks balance well but raise runtime contention and hurt cache locality.* [[lecture 16 - OpenMP 1.pdf#page=59|PDF pages 58–59]].

> [!note] Two slide clarifications on scheduling
> - **Guided is dynamic, not static:** PDF page 58 labels `guided` as static, but in [OpenMP 5.2](https://www.openmp.org/spec-html/5.2/openmpsu107.html) `guided` is request-based dynamic assignment with shrinking chunk sizes.
> - **`OMP_SCHEDULE` only governs `schedule(runtime)`:** setting `OMP_SCHEDULE` does not override loops that explicitly specify `static` or `dynamic`.

**Quick trace (`static, 4` on 10 iterations, 4 threads):** chunks are `[0–3]`, `[4–7]`, and `[8–9]` assigned to threads `0`, `1`, and `2`; thread `3` receives no iterations because only 3 chunks exist.

> **Bridge to synchronization and scoping:** OpenMP loops and sections distribute *work* cleanly, but threads inside a `parallel` region still share variables declared outside the pragma. Next, we need OpenMP's equivalents of mutexes/barriers/reductions and explicit control over which variables are shared vs. private.

## 6. OpenMP synchronization and data-sharing scopes

### Picking the lightest correct synchronization construct

Rather than manually initializing `pthread_mutex_t` or `pthread_barrier_t` objects, OpenMP provides four declarative synchronization/aggregation constructs ([[lecture 16 - OpenMP 1.pdf#page=55|PDF page 55]]; [[lecture 16 - OpenMP 1.pdf#page=62|PDF pages 62–64]]):

| Construct | What it guarantees | What it does **not** guarantee |
|---|---|---|
| `#pragma omp critical(name)` | Mutual exclusion among all `critical` blocks sharing `name` (unnamed blocks all share one global lock) | Execution order, or waiting for other threads |
| `#pragma omp barrier` | All team threads arrive before any thread passes | Race freedom for unsynchronized writes before the barrier |
| `#pragma omp atomic update` | Hardware-level atomic update of one simple memory operation (e.g., `x += v`) | Atomicity across multi-statement blocks |
| `reduction(op : var)` | Private identity-initialized copy per thread, combined cleanly into `var` at construct exit | Exact bitwise match with serial floating-point order |

*(Syntax note: page 62 writes `[name]` to mean an optional identifier—write `#pragma omp critical(counter)`, not literal brackets!)*

Whenever threads accumulate into a shared scalar (like our Monte Carlo $\pi$ hit counter), **`reduction(+:hits)`** is almost always cleaner and faster than `critical` or `atomic`: OpenMP automatically creates each thread's private copy initialized to the operator's identity (`0` for `+`, `1` for `*`, etc.) and combines them at the end barrier.

### Data-sharing clauses: `shared`, `private`, `firstprivate`, `default(none)`

Because `#pragma omp parallel` appears right in the middle of an existing C function, variables declared *before* the pragma are in scope for every thread. OpenMP classifies variable visibility via data-sharing attributes ([[lecture 16 - OpenMP 1.pdf#page=65|PDF pages 65–69]]; [OpenMP 5.2 Data-Sharing Rules](https://www.openmp.org/spec-html/5.2/openmpsu33.html)):

| Clause | Semantics inside the construct |
|---|---|
| `shared(x)` | All threads access the single original `x` (programmer ensures race-free synchronization) |
| `private(x)` | Each thread gets its own **uninitialized** local copy of `x` (prior value is *not* copied in) |
| `firstprivate(x)` | Each thread gets its own local copy **initialized** from `x`'s incoming value |
| `default(none)` | Forces the programmer to explicitly list every variable without a predetermined attribute—best practice for catching accidental sharing bugs! |

Watch out for two classic subtleties:
1. **Predetermined rules:** loop induction variables of a `for` construct and ordinary local variables declared *inside* the parallel block are automatically **private**; dynamically allocated heap storage is **shared**.
2. **Shallow pointer copy:** marking a pointer `firstprivate(p)` copies only the **pointer address** into each thread—not the array `p` points to! All threads still point into the same shared heap buffer.

> **Bridge to the memory model:** Suppose you carefully mark a variable `shared(flag)`, have thread 0 write `flag = 1`, and have thread 1 read `flag`. Does thread 1 immediately see `1`? On modern compilers and CPUs, the answer is **no**—which brings us to OpenMP's relaxed memory model.

## 7. Shared visibility and OpenMP's relaxed memory model

### Why "shared" does not mean immediately visible

OpenMP models memory with two layers: a shared memory accessible by all threads, plus per-thread temporary views (representing CPU registers, store buffers, and compiler-cached values):

![[aapp-h2-omp1-slide-070.png|850]]

*Each thread has private storage and a temporary view of shared memory; writes by one thread are not guaranteed visible to others until a synchronization point.* [[lecture 16 - OpenMP 1.pdf#page=70|PDF pages 70–73]].

To see why compilers and hardware break naive shared-flag assumptions, examine the two-thread thought experiment below (`x = y = 0` initially):

![[aapp-h2-omp1-slide-071.png|850]]

*Thread 0 writes `x = 1` then checks `if (y == 0)`; Thread 1 writes `y = 1` then checks `if (x == 0)`. Even under ideal sequential consistency, `call()` runs **at most once** (and zero times if both writes happen before both reads).* [[lecture 16 - OpenMP 1.pdf#page=71|PDF pages 71–72]].

Even if you assume perfect sequential consistency, both threads could write first and neither would call `call()`. Worse still, real C/C++ compilers optimize assuming single-threaded execution (promoting variables into registers or reordering independent stores and loads), and modern CPUs buffer stores—meaning **both** threads could read `0` and enter `call()`! Maintaining strict sequential consistency everywhere would cripple performance, so OpenMP defines a **relaxed memory consistency model**: shared updates are guaranteed to become mutually visible only at defined **synchronization points**.

### `flush`—where it is implied, and what it cannot replace

OpenMP exposes explicit memory synchronization via `#pragma omp flush`, and—so you do not have to sprinkle flushes everywhere—**automatically implies `flush`** at standard synchronization boundaries ([[lecture 16 - OpenMP 1.pdf#page=75|PDF pages 75–77]]):

- **Implied `flush`:** at `barrier`, at entry and exit of `parallel` and `critical`, and at the **exit** of work-sharing constructs (`for`, `sections`, `single`) *unless* `nowait` is present.
- **Not implied:** at the *entry* of work-sharing constructs, or at the entry/exit of `master`.

> [!warning] Qualifications on `flush` and `volatile`
> - **`flush` is not a barrier, a lock, or a race cure:** a `flush` orders memory views for the executing thread, but does not wait for other threads to arrive, does not make compound updates atomic, and does not legalize unsynchronized data races ([OpenMP 5.2 Memory Model](https://www.openmp.org/spec-html/5.2/openmpsu14.html)).
> - **`volatile` is not inter-thread synchronization:** while the 26 November lecture mentions `volatile` to motivate why single-threaded compilers optimize away repeated loads, `volatile` does **not** establish inter-thread memory ordering for surrounding non-volatile variables ([GCC `volatile` documentation](https://gcc.gnu.org/onlinedocs/gcc/Volatiles.html)).

In practice, rely on structured synchronization—such as a barrier for phased publication, or locks/atomics for asynchronous handoffs—rather than raw flag-polling:

```c
#pragma omp parallel shared(payload)
{
    if (omp_get_thread_num() == 0)
        payload = 42;
    #pragma omp barrier   /* orders publication and waits for all threads */
    consume(payload);
}
```

Every thread reaches the barrier after thread `0` writes `payload`, establishing both execution order and memory visibility cleanly.

## Synthesis and revision

### Key takeaways

- **Quantify before coding:** task DAGs define work $W$, span $S$, and average parallelism $\mathcal{P} = W/S$; ideal speedup is bounded by $\min(p, W/S)$, and choosing $p$ trades latency against core utilization.
- **Threads share memory, not safety:** OS threads share code, globals, heap, and file descriptors while keeping private stacks/registers; any unsynchronized concurrent access with a write is a data race.
- **Match the Pthreads tool to the coordination need:** `pthread_join` waits for termination, barriers align fixed arrival counts, mutexes enforce mutual exclusion (requiring global lock order against deadlock), and condition variables wait in a `while` loop on a mutex-protected predicate.
- **OpenMP raises the abstraction without changing the rules:** `#pragma omp parallel` forks a team that replicates code; `for`/`sections`/`single` share work across it; `schedule(...)` balances overhead vs. uneven tasks; `reduction` beats manual locking; and `default(none)` + explicit `shared`/`private`/`firstprivate` prevent scoping bugs.
- **Shared requires synchronization for visibility:** under OpenMP's relaxed memory model, structured barriers, locks, reductions, or atomics—not raw flag polling, bare `flush`, or `volatile`—make one thread's writes safely visible to others.

### Questions with short answers

1. **Does average parallelism $\mathcal{P} = W/S = 1.8$ mean a third processor can never speed up execution?** No. $\mathcal{P}$ is the *average* busy core count at span time; if peak concurrency reaches 3, a third core can still cut latency (e.g., from 6 to 5 steps) at the expense of lower core utilization.
2. **Does passing `&x` to `pthread_create` copy `x` for the new thread?** No. Only the pointer address is passed; the object must remain alive and free of races until the worker finishes reading it.
3. **Does a detached thread keep running after `main` executes `return 0;`?** No. Returning from `main` terminates the entire process and all its threads; detaching only automates resource reclamation upon thread exit.
4. **Why must `pthread_cond_wait` sit inside a `while (!predicate)` loop instead of an `if`?** Because wakeups can be spurious and another thread can change the shared predicate before the woken thread reacquires the mutex.
5. **In Monte Carlo $\pi$, why does locking `global_hits += local_hits` still need a barrier or `pthread_join`?** The mutex prevents lost updates, but does not prevent `main` from reading `global_hits` before all workers have reached the lock.
6. **If you write two function calls `foo(); bar();` inside `#pragma omp parallel`, do they run one per thread?** No. `parallel` replicates the block, so *every* thread runs both calls; wrap them in `#pragma omp parallel sections` with separate `section` blocks to divide them.
7. **Is `schedule(guided)` a static schedule?** No. Workers dynamically request chunks whose size shrinks down toward the specified minimum chunk size.
8. **Can `volatile` or bare `flush` replace locks and barriers for inter-thread synchronization?** No. Neither provides mutual exclusion, waiting, or complete happens-before ordering for arbitrary shared data.

### Original practice

**1. Work, span, and average parallelism.** A serial 2-unit startup task precedes two independent branches of 3 and 5 units, followed by a serial 1-unit wrap-up task. Find work $W$, span $S$, average parallelism $\mathcal{P}$, and ideal speedup on 2 processors.

> [!example]- Worked solution
> - **Work:** $W = 2 + 3 + 5 + 1 = 11$.
> - **Span:** $S = 2 + \max(3, 5) + 1 = 8$.
> - **Average parallelism:** $\mathcal{P} = 11 / 8 = 1.375$.
> - **Ideal speedup on $p = 2$:** the two branches run concurrently in $\max(3, 5) = 5$ steps, so $T_2 = 8 = S$ and speedup is $11 / 8 = 1.375$ (bounded by $\min(2, 11/8)$).

**2. Barrier count vs. thread cleanup.** Three workers accumulate private sums into a shared total under a mutex, then synchronize with `main` at a barrier so `main` can print the total. What count must initialize the barrier, and is the program cleanly finished right after `main` prints?

> [!example]- Worked solution
> Initialize the barrier with count **4** (3 workers + `main`). However, a barrier is **not** a join: it orders `main`'s print after the workers' updates, but does not reclaim joinable workers' OS resources or wait for any post-barrier cleanup. Join all three workers (or detach them cleanly if safe) before freeing shared structures and exiting.

**3. Mutual exclusion vs. execution order.** Two threads lock the same mutex `m`; thread 1 prints `"A"` and thread 2 prints `"B"`. Is `"AB"` guaranteed? How do you enforce `"AB"` in Pthreads?

> [!example]- Worked solution
> No—the mutex only prevents interleaved execution inside the critical section; either thread may acquire `m` first, so `"BA"` is equally valid. To enforce `"AB"`, protect a shared flag `a_done = 0` with `m` and a condition variable `cv`: thread 1 prints `"A"`, sets `a_done = 1`, and signals `cv`; thread 2 waits in `while (!a_done) pthread_cond_wait(&cv, &m);` before printing `"B"`.

**4. Tracing `schedule(static, 2)`.** Eleven iterations (`0 .. 10`) run across 3 threads under `schedule(static, 2)`. Which exact iterations does each thread receive?

> [!example]- Worked solution
> Chunks of size 2 are `[0, 1]`, `[2, 3]`, `[4, 5]`, `[6, 7]`, `[8, 9]`, and remainder `[10]`, dealt round-robin:
> - **Thread 0:** `0, 1, 6, 7`
> - **Thread 1:** `2, 3, 8, 9`
> - **Thread 2:** `4, 5, 10`

**5. `private` vs. `firstprivate` on scalars and pointers.** Before a parallel region, `int k = 7;` and `int *p = A;` where `A` is a heap array. Compare `private(k, p)` and `firstprivate(k, p)`.

> [!example]- Worked solution
> - Under **`private(k, p)`**, each thread gets an uninitialized `k` and an uninitialized pointer `p` (reading `k` or dereferencing `p` before initializing them is undefined behavior).
> - Under **`firstprivate(k, p)`**, each thread starts with `k == 7` and `p == A`. Crucially, `firstprivate(p)` copies only the **pointer address**, not the contents of `A`: reassigning `p = other` inside one thread is private, while writing `p[i]` still accesses the shared array `A`.
