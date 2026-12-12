---
tags:
  - aapp
  - exam-practice
  - question-bank
status: ready
created: 2026-12-07
---
# AAPP — Second Half Exam Question Bank (Deduplicated)

[[AAPP Index|Course index]] · [[Past Exam Question Bank|Original full bank]]

Clean, deduplicated question bank covering the **second half** of [[Past Exam Question Bank]] (**292 raw entries → 112 unique/grouped entries** across 9 thematic sections). Exact repeats are merged, closely related exam variations are grouped under one card, and every answer is rewritten as concise, exam-ready **bullet points** inside a collapsed callout with links to the exact sections of your study notes.

> [!info] How to use this note
> - Write your practice attempt under **My answer**, then expand **Answer** to check key points and traps.
> - Follow the **Context** links at the bottom of each answer whenever you want the full explanation, diagrams, or worked trace from your study notes.
> - Misplaced items from the raw bank were moved to their proper topic (`AAPP-23-028` → OpenMP, `AAPP-18-019` → Parallel patterns / Pipeline) while preserving original IDs for traceability.

## Contents

| Section | Deduplicated cards | Raw bank entries | Primary study notes |
| --- | --- | --- | --- |
| [[#Parallel design and architectures]] | 8 | 16 | [[Parallel Programming Foundations]], [[Designing Parallel Programs]] |
| [[#Dependences and loop parallelization]] | 17 | 41 | [[Parallel Patterns - Dependencies and Map]] |
| [[#Parallel patterns]] | 17 | 66 | [[Parallel Patterns - Dependencies and Map]], [[Parallel Patterns - Reduce and Scan]], [[Parallel Patterns - Data Movement and Layout]] |
| [[#Task graphs and OpenMP implementations]] | 8 | 13 | [[OpenMP - Foundations and POSIX Threads]], [[OpenMP - Runtime, Tasks and SIMD]] |
| [[#OpenMP]] | 24 | 56 | [[OpenMP - Foundations and POSIX Threads]], [[OpenMP - Runtime, Tasks and SIMD]] |
| [[#Pthreads and shared-memory synchronization]] | 9 | 18 | [[OpenMP - Foundations and POSIX Threads]] |
| [[#MPI]] | 20 | 69 | [[MPI - Distributed Memory and Point-to-Point Communication]], [[MPI - Communicators and Collective Communication]] |
| [[#CUDA]] | 5 | 8 | *(Excluded from current syllabus; retained for completeness)* |
| [[#Halide and high-level synthesis]] | 4 | 5 | [[Parallel Programming Foundations]] |

---

## Parallel design and architectures

### PD-01 · Flynn's Taxonomy and SIMD

- List and describe the different kinds of parallelism according to the Flynn taxonomy, together with architectures implementing them when possible.
- *"A single instruction can manipulate different data at a time."* Comment on the sentence and discuss which kind of parallelism it refers to. (1)

*Sources: `AAPP-17-001`, `AAPP-17-011` · 2022-02-11-2nd-a/b, 2024-09-05-2nd*

**My answer**

Flynn Taxonomy covers 2 aspects of the architectures. The first is the Instruction level parallelism, the other data parallelism, both can be single or multiple. This creates the following categories:
SISD: an example are single core simple cpus for example single core risc v
SIMD: data is a vector and one instruction works on each element at the same time, an example are gpuS
MISD: no used
MIMD: modern multicore cpus and gpus

> [!success]- Answer
> - **Flynn's taxonomy** classifies architectures by number of **instruction streams** and **data streams**:
>   - **SISD** (Single Instruction, Single Data): one instruction stream on one data stream — classic sequential uniprocessor core.
>   - **SIMD** (Single Instruction, Multiple Data): one instruction applied simultaneously across multiple data lanes — CPU vector units (SSE, AVX/AVX-512, NEON); GPUs use the closely related **SIMT** model across warps/wavefronts.
>   - **MISD** (Multiple Instruction, Single Data): multiple instruction streams on the same data stream — rare in general-purpose computing (mostly specialized fault-tolerant / redundant systems).
>   - **MIMD** (Multiple Instruction, Multiple Data): independent instruction streams operating on different data — multi-core CPUs, SMP/NUMA servers, and distributed HPC clusters.
> - **Comment on the sentence:** it defines **SIMD** (data parallelism inside a single core). For example, one 256-bit vector `add` processes eight 32-bit `float`s (or four 64-bit `double`s) in lockstep.
> - **Key distinction:** SIMD works *within* one core on uniform operations across lanes, whereas MIMD threading (e.g. OpenMP threads) runs independent control flows across cores.
> - **Context:** [[Parallel Programming Foundations#Bit operations and SIMD are useful even on one core]] · [[OpenMP - Runtime, Tasks and SIMD#5. Exploiting intra-core vector units: OpenMP SIMD]]

### PD-02 · Mixing Multiple Parallel Models (Hybrid Programming) and Multi-Level Hardware

- *True or False:* "It is not recommendable to mix parallelism technologies since doing so increases the complexity of the compiled binaries."
- Is it possible to use multiple parallelization models in the same program? Would it benefit some hardware architectures in particular?
- Based on the architecture illustrated in the figure below, describe how you would exploit the different levels of parallelism to accelerate an application. (1)

![[2026-6-11-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2026-6-11-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-17-002`, `AAPP-17-005`, `AAPP-17-016` · 2022-02-11-2nd-a/b, 2022-09-07-2nd-b, 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Verdict:** **False.** Mixing parallel technologies (**hybrid programming**) is both possible and standard practice in modern HPC; "binary complexity" is not a reason to reject it.
> - **Why hybrid models match real hardware hierarchies:**
>   - **Across cluster nodes (distributed memory):** MPI message passing.
>   - **Across CPU cores inside a node (shared memory):** OpenMP threads (or Pthreads).
>   - **Within each CPU core:** SIMD vector units (`#pragma omp simd`).
>   - **On attached accelerators (GPUs/FPGAs):** CUDA, OpenCL, or OpenMP `target` offloading.
> - **Real tradeoffs to manage:** programming/debugging complexity, data-transfer boundaries between host and device, thread oversubscription, and thread-safety negotiation (e.g., `MPI_Init_thread`).
> - **For the illustrated architecture (2 CPU sockets, multi-core CPUs, 256-bit vector units, shared RAM):**
>   - **Inter-core (MIMD):** spawn an OpenMP thread team across cores (`#pragma omp parallel for`).
>   - **Intra-core (SIMD):** vectorize inner loops (`#pragma omp parallel for simd`) — 256-bit units hold **8 × 32-bit floats** or **4 × 64-bit doubles**.
>   - **NUMA/socket locality:** pin threads and place data close to each socket's memory (shared address space does not mean uniform access latency). Optionally use 1 MPI rank per socket if NUMA traffic dominates.
> - **Context:** [[Parallel Programming Foundations#Combine technologies at different levels]] · [[OpenMP - Foundations and POSIX Threads#Shared addresses vs. distributed nodes]] · [[MPI - Distributed Memory and Point-to-Point Communication#Launching on a supercomputer versus locally]]

### PD-03 · Same Low-Level Implementation from Different High-Level Models

Is it possible to obtain the same low-level implementation starting from different parallel programming model descriptions of the same parallel pattern?

*Sources: `AAPP-17-003` · 2022-06-09-2nd-a/b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Yes.** High-level parallel models are abstractions over the same underlying hardware execution primitives (OS threads, SIMD instructions, locks, messages).
> - **Example:** a `Map` pattern written with `#pragma omp parallel for`, Intel TBB `parallel_for`, or manual Pthreads worker blocks can all compile down to essentially the same multi-threaded loop partitioning and machine instructions on a CPU (in fact, OpenMP runtimes are often built directly on top of OS/POSIX threads).
> - **Caveat:** equivalent high-level behavior makes identical or near-identical low-level code *possible*, not *guaranteed*—different compilers and runtimes make different scheduling, inlining, and synchronization choices.
> - **Context:** [[Parallel Programming Foundations#Why several approaches coexist]] · [[Parallel Patterns - Dependencies and Map#Apply map to SAXPY]]

### PD-04 · Threads vs. Processes and Thread I/O Correctness

- Which are the main differences between parallel programming models based on threads and those based on processes in terms of low-level information management and architectures that can benefit from them?
- *True or False:* "Parallel programming models using threads spawn a single process, therefore the program I/O correctness is always guaranteed."

*Sources: `AAPP-17-004`, `AAPP-17-006` · 2022-06-09-2nd-a/b, 2022-09-07-2nd-b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Threads vs. processes (low-level memory & communication):**
>   - **Threads** (Pthreads, OpenMP) live inside **one process** and **share** code (`Text`), global/static `Data`, `Heap`, and open file descriptors; each thread only has private registers (PC/SP) and a private `Stack`. Communication happens via direct shared-memory reads/writes and requires **explicit synchronization** to prevent data races.
>   - **Processes** (MPI) have **isolated virtual address spaces**. No process can directly corrupt another's variables; data exchange requires explicit message passing (or explicit IPC/shared-memory windows).
> - **Target architectures:**
>   - **Threads** fit single **shared-memory** nodes (multi-core CPUs, SMP/NUMA).
>   - **Processes** scale across **distributed-memory** clusters (and can also run on a single shared-memory node).
> - **Thread I/O statement — False:**
>   - Sharing a process means threads also **share file descriptors and `stdout`/`stderr` buffers**.
>   - Concurrent writes interleave in arbitrary order, and even when individual calls (e.g. `printf`) are internally thread-safe, multi-call output sequences are not atomic and can corrupt logical output or shared file offsets.
>   - Fix: guard logical output blocks with a lock/`critical` region, or buffer per thread and write in deterministic order.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#What threads share—and what stays private]] · [[Parallel Programming Foundations#Compare the relevant execution models]]

### PD-05 · Manual vs. Automatic Parallelization

- Summarize why manual parallelization is preferred to automatic parallelization. (1)
- Comment on: *"Automatic parallelization cannot be used because it produces wrong solutions."* True, false, or partially true? (1)

*Sources: `AAPP-17-007`, `AAPP-17-010` · 2022-12-22-2nd, 2024-09-05-2nd, 2025-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **"Produces wrong solutions" — False.** A sound auto-parallelizing compiler is **conservative**: whenever it cannot *prove* safety for all legal inputs, it refuses to parallelize and preserves sequential semantics. Its flaw is *missed parallelism*, not wrong results (wrong results arise if the *programmer* supplies false promises like an invalid `restrict` or unsafe OpenMP pragma).
> - **Why manual parallelization is generally preferred / needed:**
>   - **Pointer aliasing & unknown inputs:** compilers lack runtime/domain knowledge that two pointers never overlap, so they bail out conservatively.
>   - **Algorithmic redesign:** compilers cannot replace an inherently sequential algorithm (e.g., running prefix sum or naïve recursive Fibonacci) with a parallel one (tree scan, DP/iterative form).
>   - **Structural decisions:** choosing domain vs. functional decomposition, granularity, data layouts (AoS/SoA), and synchronization requires high-level domain knowledge.
> - **Where automatic parallelization still helps:** regular, provably independent inner loops and auto-vectorization (especially with hints like `restrict`).
> - **Context:** [[Parallel Programming Foundations#Why parallelization needs a design]] · [[Parallel Programming Foundations#What a compiler can and cannot infer]]

### PD-06 · Why Extracting All Available Parallelism Is Not Enough

*True or False / Comment:* "Designing a «good» parallel algorithm by extracting all the available parallelism is not enough." (1)

*Sources: `AAPP-17-008`, `AAPP-17-009` · 2022-12-22-2nd, 2024-07-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **True.** Exposing maximum concurrency is only one dimension of parallel algorithm design; ignoring cost and hardware realities often produces code slower than a good sequential baseline.
> - **What else a "good" parallel algorithm requires:**
>   - **Work efficiency:** keep total work close to the best sequential algorithm $T^*$. *(Course example: naïve recursive Fibonacci exposes an exponential tree of parallel tasks, yet loses badly to an $O(n)$ sequential loop because of redundant work.)*
>   - **Granularity vs. overhead:** if task spawn/sync/communication overhead $h$ exceeds saved work ($T_{\mathrm{par}} \approx \max(a,b)+h > a+b$), parallelizing slows execution down.
>   - **Communication & locality:** minimize data movement, synchronization frequency, cache misses, and memory-bandwidth saturation.
>   - **Load balance & scalability:** keep workers evenly busy without starving or oversubscribing the hardware.
> - **Context:** [[Parallel Programming Foundations#Concurrency is an opportunity; overhead determines its value]] · [[Designing Parallel Programs#Apply the method to Fibonacci]]

### PD-07 · PCAM Design Methodology and Agglomeration

- What does the PCAM design methodology mean? Explain its stages. (1)
- Explain the aim of **agglomeration** in the PCAM design methodology. (1)

*Sources: `AAPP-17-012`, `AAPP-17-013`, `AAPP-17-014` · 2025-01-24-2nd, 2025-12-18-2nd, 2026-1-22-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **PCAM** (Foster's methodology) is an iterative 4-stage parallel design framework (**not** strictly one-way—revisit earlier stages when costs dictate):
>   1. **Partitioning:** decompose data (domain) or work (functional) into many fine-grained tasks to expose maximum potential concurrency.
>   2. **Communication:** identify what data must be exchanged between tasks and the ordering/synchronization required.
>   3. **Agglomeration:** combine fine tasks into coarser units to match practical performance tradeoffs.
>   4. **Mapping:** assign tasks onto physical processors/threads (where and when they run) to balance load and preserve locality.
> - **Aim of Agglomeration:**
>   - **Amortize overhead:** reduce task-creation, scheduling, and message-startup costs ($\alpha$ in $T \approx \alpha + \beta m$).
>   - **Improve locality & surface-to-volume ratio:** turn inter-task communication into fast local access (e.g., grouping 2D grid pixels into $s \times s$ tiles cuts boundary-to-interior ratio $\propto 4/s$).
>   - **Preserve enough concurrency:** avoid over-coarsening into too few tasks, which hurts load balance and scalability.
> - **Context:** [[Designing Parallel Programs#Overview and design roadmap]] · [[Designing Parallel Programs#Choose task granularity]]

### PD-08 · AoS vs. SoA Data Layouts

Explain what is meant by **AoS** and **SoA**, and in which cases you would use one or the other. (1)

*Sources: `AAPP-17-015` · 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **AoS (Array of Structures):** stores all fields of one record contiguously (`Point p[N]` $\to$ `x0,y0,z0, x1,y1,z1, ...`).
> - **SoA (Structure of Arrays):** stores each field in its own contiguous array (`float x[N], y[N], z[N]` $\to$ `x0,x1,..., y0,y1,..., z0,z1,...`).
> - **When to use AoS:**
>   - Scalar or irregular/random per-object access that uses **most or all fields** of an object at once (one cache line fetches the whole object).
>   - Cleaner object-oriented encapsulation when SIMD is not the bottleneck.
> - **When to use SoA:**
>   - **SIMD vectorization & GPU memory coalescing:** loading `x[i..i+15]` becomes a single unit-stride vector load instead of expensive strided gathers/scatters (e.g., 16-wide vector norm $d_i = \sqrt{x_i^2+y_i^2+z_i^2}$).
>   - Operations touching only a **subset of fields** (avoids pulling unused fields into cache, saving memory bandwidth) and avoiding per-struct alignment padding waste.
> - **Context:** [[Parallel Patterns - Data Movement and Layout#AoS vs. SoA: how field layout turns vector code into unit-stride loads or costly gathers]] · [[Parallel Patterns - Data Movement and Layout#Alignment, padding, and tracing the 16-wide vectorized norm]]

---

## Dependences and loop parallelization

*(Note: `AAPP-18-019` on Pipeline & flow dependences is grouped in [[#PAT-14 · Pipeline Pattern (Flow Dependences, Scalability and OpenMP Implementation)]].)*

### DEP-01 · What Is a Dependence? (Data, Control, System/Resource)

*"Parallel execution must address control, data, and system dependences."* What is meant by **"dependency"** in this context? (1)

*Sources: `AAPP-18-006` · 2023-02-14-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - A **dependence** is an **ordering constraint** between two operations that must be respected to preserve the program's observable sequential semantics.
> - **Data dependence:** two operations access the **same memory location** and at least one is a **write** (RAW, WAR, or WAW).
> - **Control dependence:** execution of operation $S_2$ depends on the runtime outcome of a branch/condition evaluated in $S_1$ (e.g. `if (cond) S2`).
> - **System / resource dependence:** ordering imposed by shared system resources or observable side effects—I/O, locks, OS/hardware units, or synchronization primitives.
> - **Takeaway:** two operations are independent (safely reorderable/parallelizable) only when none of these constraints link them.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Establish legal reordering]] · [[Parallel Patterns - Dependencies and Map#Independence is about effects, not source-code proximity]]

### DEP-02 · Flow (RAW), Anti (WAR), and Output (WAW) Dependences

- Describe the differences between **flow**, **output**, and **anti-dependencies**. (1–2)
- Is an output dependence a true dependence? True/False? Why? (1)
- What is the difference between a true dependence and an anti-dependence? (1)

*Sources: `AAPP-18-002`, `AAPP-18-005`, `AAPP-18-030`, `AAPP-18-032` · 2022-12-22-2nd, 2023-01-17-2nd, 2025-07-04-2nd, 2025-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> Assume $S_1$ precedes $S_2$ in sequential order, with read set $IN(S)$ and write set $OUT(S)$:
>
> | Type | Also called | Condition | Example (`S1; S2;`) | True or False? |
> | --- | --- | --- | --- | --- |
> | **Flow** | True / **RAW** (Read-After-Write) | $OUT(S_1) \cap IN(S_2) \neq \varnothing$ | `a = 1; b = a;` | **True** (value flow) |
> | **Anti** | **WAR** (Write-After-Read) | $IN(S_1) \cap OUT(S_2) \neq \varnothing$ | `b = a; a = 1;` | **False** (storage reuse) |
> | **Output** | **WAW** (Write-After-Write) | $OUT(S_1) \cap OUT(S_2) \neq \varnothing$ | `a = f(x); a = b;` | **False** (storage reuse) |
>
> - **Is an output dependence a true dependence? False.** WAW transmits no computed value from $S_1$ to $S_2$; it only constrains which write survives as the final value in that memory cell.
> - **True vs. Anti:** RAW transfers an actual produced value from $S_1$ to $S_2$ (cannot be removed by renaming); WAR only protects $S_1$'s read of the *old* value from being clobbered too early by $S_2$'s write (removable by renaming/copying).
> - **Context:** [[Parallel Patterns - Dependencies and Map#Compute read and write sets conservatively]] · [[Parallel Patterns - Dependencies and Map#Remove name conflicts while preserving value flow]]

### DEP-03 · Eliminating Dependences via Renaming vs. Irremovable Dependences

- Describe statement/operation dependency and how and when it can be removed. (2)
- What dependencies can be eliminated by renaming variables? (1)
- Is it possible to eliminate a **flow**, **anti-**, or **output** dependency while keeping the program equivalent? Show examples. (1–2)
- Provide a practical example of an instruction dependency that prevents parallelization and one that does not. (1)

*Sources: `AAPP-18-009`, `AAPP-18-013`, `AAPP-18-017`, `AAPP-18-022`, `AAPP-18-027`, `AAPP-18-038` · 2023-06-19-2nd, 2023-09-11-2nd, 2024-01-26-2nd, 2024-07-24-2nd, 2025-02-14-2nd, 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Removable by renaming / storage separation (False dependences: WAR and WAW):**
>   - **Anti-dependence (WAR) example:** `b = a + 1; a = g(y);` $\to$ snapshot/rename: `a1 = a; b = a1 + 1; a2 = g(y);` (now `b` and `a2` can run in parallel; final live value is `a2`). In loops, copy the read array or write into a separate output array.
>   - **Output dependence (WAW) example:** `a = f(x); a = g(y);` $\to$ rename: `a1 = f(x); a2 = g(y); a = a2;` (both calls run concurrently assuming no hidden side effects; `a` gets the final writer's value).
> - **Not removable by renaming (True / Flow / RAW dependence):**
>   - Example preventing parallelization: `x = f(u); y = g(x);` — `g` genuinely needs the *value* produced by `f`; giving `x` a new name does not make its value available earlier.
>   - **Special algorithmic exception (NOT renaming):** when the operator has algebraic structure (e.g., associative prefix sum `s[i] = s[i-1] + x[i]`), you can *reformulate the algorithm* into a parallel tree scan. This does **not** work for an arbitrary unknown `f`.
> - **Always check hidden state:** calling a function that mutates a global/static variable creates a real dependence even when variable names look disjoint.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Remove name conflicts while preserving value flow]] · [[Parallel Patterns - Dependencies and Map#Follow the actual subscript: true and anti-dependencies differ]]

### DEP-04 · Loop-Carried vs. Loop-Independent and Lexically Forward Dependences

- Explain the differences between **loop-carried** and **loop-independent** dependences. (1)
- *True or False:* "Loop-carried dependences prevent loop parallelization." Why? (1)
- Explain when a dependence is classified as a **lexically forward** dependence. (1)
- Provide a short code snippet demonstrating a loop-carried dependence that cannot be parallelized. (1)

*Sources: `AAPP-18-001`, `AAPP-18-008`, `AAPP-18-025`, `AAPP-18-035`, `AAPP-18-040` · 2022-12-22-2nd, 2023-02-14-2nd, 2025-01-24-2nd, 2026-1-22-2nd, 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Loop-independent dependence:** both accesses occur within the **same iteration** (e.g., `t = f(a[i]); b[i] = g(t);`). Different iterations remain independent; only statement order *inside* each iteration must be preserved.
> - **Loop-carried dependence:** the source and sink occur in **different iterations** (e.g., `a[i] = f(a[i-1]);`).
> - **"Loop-carried dependences prevent parallelization" — False (in general):**
>   - They prevent naive unrestricted **DOALL** execution on that loop level, **but** parallelization can still succeed via:
>     - **Renaming/double-buffering** if it is a loop-carried WAR/WAW.
>     - **Parallelizing an outer/other independent loop** (e.g., parallel rows in a column recurrence) or **$d$ independent residue chains** for distance-$d$ RAW.
>     - **Wavefront / pipelining** or **algebraic reformulation** (e.g., associative scan).
> - **Unparallelizable loop-carried RAW example:**
>   ```c
>   for (int i = 1; i < n; i++)
>       a[i] = f(a[i-1]); // arbitrary non-associative f -> strict sequential chain
>   ```
> - **Lexically forward dependence:** the source statement appears **before** (or at the same place as) the sink statement in textual source order (and in loop nests, the dependence vector is lexicographically positive in the original execution order). A legal transformation must keep all true dependence edges flowing forward in execution order.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Analyze loops and preserve their partial order]] · [[Parallel Patterns - Dependencies and Map#Distinguish the loop description from its iterations]]

### DEP-05 · DOALL Loops, Amdahl's Law, and Connection to Map

- What is meant by a **DOALL** loop? Write short C pseudocode showing an example. (1–2)
- Evaluate: *"DOALL loops have linear speedup even using Amdahl's law."* (2)
- Which parallel pattern is directly connected to the DOALL loop? (2)

*Sources: `AAPP-18-003`, `AAPP-18-011`, `AAPP-18-015` · 2023-01-17-2nd, 2023-07-11-2nd, 2023-12-21-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** a **DOALL** loop has **no loop-carried dependences**—every iteration is completely independent and can execute simultaneously in any order.
> - **C example** (assuming non-aliasing `x, y` and pure `f`):
>   ```c
>   #pragma omp parallel for
>   for (int i = 0; i < n; i++)
>       y[i] = f(x[i]);
>   ```
> - **Directly connected parallel pattern:** **Map** (applies an elemental function independently to every element of a collection).
> - **Amdahl's law & linear speedup claim:**
>   - In the *idealized* Amdahl model, a pure DOALL loop has serial fraction $s = 0$, giving $S(p) = \frac{1}{0 + 1/p} = p$ (linear speedup).
>   - In **practice**, near-linear speedup is *not* guaranteed by independence alone: thread creation/barrier overhead, load imbalance across iterations, cache contention, and **memory-bandwidth saturation** (as seen in SAXPY) introduce effective non-parallel overhead $h(p)$ that causes speedup to plateau.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Distinguish the loop description from its iterations]] · [[Parallel Patterns - Dependencies and Map#Use map for independent elements]] · [[PRAM#Amdahl's law]]

### DEP-06 · Code Analysis: 1D Anti-Dependence (`a[i-10] = a[i] + 100`)

Is the following code parallelizable? (1)

```c
for (i=10; i<100; i++)
    a[i-10] = a[i] + 100;
```

*Sources: `AAPP-18-004` · 2023-01-17-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Dependence:** **loop-carried anti-dependence (WAR)** of distance **10** (iteration $i$ reads the *original* `a[i]` before iteration $i+10$ overwrites `a[i]` as `a[(i+10)-10]`). It is **not** a RAW dependence.
> - **Not directly DOALL in place:** naive `#pragma omp parallel for` risks iteration $i+10$ overwriting `a[i]` before iteration $i$ reads it.
> - **Two legal ways to parallelize:**
>   1. **Best (eliminate WAR via copy/separate buffer):** snapshot `old[i] = a[i]` (or write to a separate `b[i-10]`), then run `a[i-10] = old[i] + 100` completely in parallel (full DOALL).
>   2. **In-place bounded concurrency:** run 10 independent residue chains (`r = 0..9`, stepping by 10), or vectorize with `#pragma omp simd safelen(10)` (ascending chunk order guarantees reads precede overwrites).
> - **Context:** [[Parallel Patterns - Dependencies and Map#Follow the actual subscript: true and anti-dependencies differ]] · [[OpenMP - Runtime, Tasks and SIMD#Bounded anti-dependencies: why safelen permits SIMD where parallel for fails]]

### DEP-07 · Code Analysis: 2D Row-Wise Recurrence and Loop Interchange

Is each of the following codes parallelizable? Are there better parallelizable solutions? (2)

```c
// Variant A (2023-02-14-2nd)
for (j=1; j<100; j++)
    for (i=0; i<100; i++)
        a[i][j] = f(a[i][j-1]);

// Variant B (2023-06-19-2nd)
for (i=0; i<100; i++)
    for (j=1; j<100; j++)
        a[i][j] = f(a[i][j-1]);
```

*Sources: `AAPP-18-007`, `AAPP-18-010` · 2023-02-14-2nd, 2023-06-19-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume pure, thread-safe `f` and valid array bounds.)*
> - **Dependence:** **loop-carried RAW (true)** dependence along **`j`** (column direction, distance 1): `a[i][j]` needs `a[i][j-1]`. Rows (`i`) are **completely independent**.
> - **Cannot parallelize `j` (or use `collapse(2)`):** breaks the sequential recurrence within each row.
> - **Variant B (`i` outer, `j` inner) — already optimal order:**
>   - Parallelize the outer `i` loop (`#pragma omp parallel for` on `i`); keep `j` sequential inside each row.
>   - Gives **coarser granularity** (1 fork/barrier total instead of 99) and **contiguous row-major cache access** along inner `j`.
> - **Variant A (`j` outer, `i` inner) — parallelizable, but improve via loop interchange:**
>   - Parallelizing the inner `i` loop works, but incurs 99 barriers and strided cross-row cache misses in C row-major layout.
>   - **Better solution:** **interchange loops** so `i` is outer (parallel) and `j` is inner (sequential)—turning Variant A into Variant B.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Choose loop order with dependencies and locality together]]

### DEP-08 · Code Analysis: 2D Column-Wise Recurrence and Cache-Friendliness

Consider the following nested loop:

```c
for (j = 0; j < 100; j++) {
    for (i = 1; i < 100; i++) {
        a[i][j] = f(a[i-1][j]);
    }
}
```

Evaluate the cache-friendliness of this code. How does memory layout affect performance, and what changes could improve cache utilization? Is it still parallelizable? How? Justify your answer. (2)

*Sources: `AAPP-18-029` · 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume pure, thread-safe `f` and C row-major memory layout.)*
> - **Cache-friendliness (poor as written):** C stores 2D arrays **row-major** (`a[i][j]` and `a[i][j+1]` are adjacent). Stepping `i` in the inner loop jumps by an entire row stride (`100 * sizeof(elem)`) every iteration $\to$ poor spatial locality and frequent cache-line evictions.
> - **Dependence:** **loop-carried RAW** along **`i`** (row index, distance 1); **columns `j` are independent**.
> - **Improving cache utilization (and parallelization options):**
>   1. **Loop interchange (`i` outer sequential, `j` inner parallel):** fixes spatial locality (contiguous reads/writes across `j`) and enables SIMD vectorization, at the cost of a barrier per row `i` (still cheap if rows are wide).
>   2. **Loop tiling / blocking (strip-mining `j`) + outer parallel over column tiles:** each thread processes a tile of adjacent columns (fitting in cache lines) down `i = 1..99` $\to$ only **one** parallel region/barrier, good spatial locality, and **no false sharing** between threads owning separate column blocks.
>   3. **Transpose `a`** (if the array is reused heavily in column order) so the sequential chain becomes contiguous in memory.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Choose loop order with dependencies and locality together]] · [[Parallel Patterns - Data Movement and Layout#AoS vs. SoA: how field layout turns vector code into unit-stride loads or costly gathers]]

### DEP-09 · Code Analysis: Distance-$d$ Recurrences Along Columns (`d = 9` and `d = 2`)

Are the following codes parallelizable? Are there better parallelizable solutions? (2)

```c
// Variant A — distance 9 (2023-07-11-2nd)
for (i=0; i<100; i++)
    for (j=0; j<91; j++)
        a[i][j+9] = f(a[i][j]);

// Variant B — distance 2 (2024-07-24-2nd)
for (i=0; i<100; i++)
    for (j=2; j<100; j++)
        a[i][j] = f(a[i][j]) + a[i][j-2];
```

*Sources: `AAPP-18-012`, `AAPP-18-023` · 2023-07-11-2nd, 2024-07-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume pure, thread-safe `f` and valid bounds.)*
> - **Dependence:** **loop-carried RAW** along `j` with distance **$d = 9$** (Variant A: `j` writes `j+9`, read 9 iterations later) and distance **$d = 2$** (Variant B: `j` reads `j-2`). Rows `i` are completely independent in both.
> - **Primary parallelization (best for multi-core):** `#pragma omp parallel for` on the **outer `i` loop** (100 independent rows, contiguous access, single barrier).
> - **Extra parallelism along `j` (residue-class chains):**
>   - Because distance is $d$, each row splits into **$d$ independent sequential chains** (`r = 0..d-1`, stepping `j += d`).
>   - Variant A: 9 chains per row (up to $100 \times 9 = 900$ tasks, or SIMD of width $\le 9$ on inner chunks); Variant B: 2 chains per row (even & odd `j`, up to 200 tasks).
>   - **Never** use unrestricted `parallel for` on `j` or `collapse(2)`—iterations within the same chain (`j` and `j+d`) must stay ordered.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Follow the actual subscript: true and anti-dependencies differ]]

### DEP-10 · Code Analysis: Independent 2D Loops, Layout and Runtime Overhead

Under what conditions can each snippet be parallelized? How would you optimize/parallelize them on multi-core systems? (2)

```c
// Variant A (2023-09-11-2nd)
for (i=0; i<100; i++)
    for (j=0; j<10; j++)
        a[i][j] = f(a[i][j]);

// Variant B (2024-01-26-2nd)
for (i=1; i<100; i++)
    for (j=0; j<100; j++)
        c[j][i] += a[i]*b[j];

// Variant C (2024-02-16-2nd)
for (i=1; i<100; i++)
    for (j=0; j<100; j++)
        b[i][j] += f(a[i][j]);

// Variant D (2024-09-05-2nd — runtime overhead focus)
for (i=0; i<1000; i++)
    for (j=0; j<4; j++)
        a[i][j] = f(a[i][j]) + a[i][j];
```

*Sources: `AAPP-18-014`, `AAPP-18-018`, `AAPP-18-020`, `AAPP-18-024` · 2023-09-11-2nd, 2024-01-26-2nd, 2024-02-16-2nd, 2024-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Common conditions for all four (DOALL on both `i` and `j`):**
>   - `f` must be **pure / thread-safe** (no unsynchronized shared/static side effects).
>   - Input and output arrays must **not alias** with shifted overlap (in B and C, `a, b, c` are distinct).
>   - Note: updating `a[i][j]` from `a[i][j]` is only a **loop-independent** dependence within one iteration—not a cross-iteration conflict.
> - **Variant A & C:** parallelize outer `i` (`#pragma omp parallel for`, keeping contiguous row-major `j` inner for cache + `#pragma omp simd`). Use `collapse(2)` only if outer count is too small for the thread count.
> - **Variant B (`c[j][i]`):** **interchange loops** to make `j` outer (parallel) and `i` inner so `c[j][i]` is accessed contiguously in C row-major order (also improves vectorization and prevents false sharing across columns).
> - **Variant D (`1000 × 4`, runtime overhead):**
>   - **Yes, runtime overhead strongly impacts the choice:** parallelizing the tiny inner `j < 4` loop spawns/synchronizes work 1000 times for 4 iterations each $\to$ overhead dominates.
>   - **Best multi-core solution:** `#pragma omp parallel for schedule(static)` on the **outer `i` loop** (1000 coarse chunks, 1 barrier, contiguous rows) + optional `#pragma omp simd` on the 4-element inner loop.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Choose loop order with dependencies and locality together]] · [[Parallel Programming Foundations#Concurrency is an opportunity; overhead determines its value]] · [[OpenMP - Foundations and POSIX Threads#Loop scheduling: balancing overhead against uneven work]]

### DEP-11 · Code Analysis: Triangular Loop and Load Balancing

Under what conditions can the following code be parallelized? If met, how can you write it for better parallelization? (2)

```c
for (i=1; i<100; i++)
    for (j=i; j<100; j++)
        b[i][j] += f(a[i][j]);
```

*Sources: `AAPP-18-021` · 2024-06-26-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Conditions:** pure/thread-safe `f`, non-aliasing `a` and `b`, valid bounds. Every `(i, j)` updates a distinct `b[i][j]`, so both loops are **DOALL**.
> - **Performance issue (load imbalance):** because `j` starts at `i`, early rows do ~99 iterations while late rows do ~1 iteration. Default contiguous `schedule(static)` severely overloads thread 0 and starves the last thread.
> - **Better parallelization:**
>   - Use `#pragma omp parallel for schedule(dynamic, c)` or `schedule(guided)` (or cyclic `schedule(static, 1)` for zero queue overhead) on the outer `i` loop.
>   - Keep `j` as the inner loop for contiguous row-major cache access (and optional SIMD).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Loop scheduling: balancing overhead against uneven work]]

### DEP-12 · Code Analysis: Transposed In-Place Access (`a[i][j] = f(a[j][i-1])`)

Under what conditions can the following code be parallelized? If met, is there a way to write it for better parallelization? (2)

```c
for (i=1; i<100; i++)
    for (j=0; j<10; j++)
        a[i][j] = f(a[j][i-1]);
```

*Sources: `AAPP-18-016` · 2023-12-21-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume pure `f` and array `a` has at least `100 × 99` valid cells so `a[j][i-1]` is in bounds.)*
> - **Tricky mixed dependences in the leading block (`i = 1..10`):**
>   - Writes hit rows `i = 1..99`, columns `j = 0..9`.
>   - Reads hit rows `0..9`, columns `i-1 = 0..98`.
>   - **Overlap region** (both read and written): rows `1..9`, columns `0..9` (active while `i = 1..10`)!
>   - Contains **RAW** dependences—e.g., for $1 \le i \le 9$, iteration `(i, i)` reads `a[i][i-1]`, which was just written by `(i, i-1)` in the same row, and later rows read values written by earlier rows (`i' < i`).
>   - Therefore neither naive `parallel for`, `collapse(2)`, nor a full original-array snapshot preserves exact sequential semantics!
> - **Clean partial parallelization (two phases):**
>   1. **Phase 1 (`i = 1..10`):** run sequentially (or respect the exact small 10×10 dependence graph) to finalize the overlapping region.
>   2. **Phase 2 (`i = 11..99`):** every read uses column `i-1 >= 10`, which this loop **never writes** $\to$ completely **DOALL**! Parallelize freely with `#pragma omp parallel for` (or `collapse(2)`).
> - **Context:** [[Parallel Patterns - Dependencies and Map#Follow the actual subscript: true and anti-dependencies differ]]

### DEP-13 · Code Analysis: Two-Phase Reverse Loop, Fusion and `nowait` (Valid vs. Printed Bug)

Consider each snippet below. Which loop can be parallelized and under what conditions (`i, j` are `int`)? How can you improve the code? Is OpenMP `nowait` a valid option? (2)

```c
// Variant A — valid reverse loop (2025-07-04-2nd)
for (j = 0; j < 100; j++) {
    b[j] = f1(a[j]);
}
for (j = 99; j >= 0; j--) {
    a[j] = f2(b[j]);
}

// Variant B — printed bug (2025-09-05-2nd)
for (i=0; i<100; i++) {
    for (j=0; j<100; j++)
        b[i][j] += f(a[i][j]);
    for (j=99; j>=0; j++)
        a[i][j] += f(b[i][j]);
}
```

*Sources: `AAPP-18-031`, `AAPP-18-033` · 2025-07-04-2nd, 2025-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Printed bug in Variant B (flag first!):** the second inner loop writes `for (j=99; j>=0; j++)` instead of `j--` $\to$ runs out of bounds / infinite (until signed overflow UB). Always state this explicitly before analyzing the intended `j--` loop.
> - **Conditions (Variant A & corrected Variant B):** pure/thread-safe `f1, f2, f` and non-aliasing `a, b`.
> - **Dependence analysis:**
>   - Each individual loop is **DOALL** on its own.
>   - Between loop 1 and loop 2 there is a **RAW** dependence on `b[j]` (`b[i][j]`) and a **WAR** dependence on `a[j]` (`a[i][j]`).
> - **Is `nowait` safe between the two separate loops? No!**
>   - Because loop 1 runs ascending (`0..99`) and loop 2 runs descending (`99..0`), different threads handle the same index `j` in the two loops. Removing the implicit barrier with `nowait` causes a data race (loop 2 reads `b[j]` before loop 1 writes it, or overwrites `a[j]` before loop 1 reads it).
> - **Best improvement — Loop (Code) Fusion:**
>   - Loop 2's reverse order doesn't change the math because each index `j` only depends on its own `b[j]`. Fuse into **one** loop:
>     ```c
>     #pragma omp parallel for
>     for (int j = 0; j < 100; j++) {
>         b[j] = f1(a[j]);
>         a[j] = f2(b[j]);
>     }
>     ```
>   - In corrected Variant B, parallelize outer `i` and fuse the two inner `j` loops per row: cuts memory traffic (keeps `b[i][j]` in register/L1) and eliminates the barrier between phases.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Code fusion retains intermediates locally]] · [[OpenMP - Foundations and POSIX Threads#Work-sharing constructs: for, sections, single, and master]]

### DEP-14 · Code Analysis: Two-Phase Row Reduction + Shifted Array Access

Where and under what conditions can each code be parallelized? How can you write it for better parallelization? (2)

```c
// Variant A (2025-01-24-2nd)
for (i=0; i<100; i++) {
    for (j=1; j<100; j++)
        a[i][0] += f(a[i-5][j]);
    for (j=0; j<100; j++)
        b[i][j] += f(b[i][j]);
}

// Variant B — integer arrays (2025-02-14-2nd)
for (i=3; i<100; i++) {
    for (j=1; j<100; j++)
        a[i][0] *= f(a[i][j]);
    for (j=0; j<100; j++)
        b[i-3][j] += f(b[i][j]);
}
```

*Sources: `AAPP-18-026`, `AAPP-18-028` · 2025-01-24-2nd, 2025-02-14-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume pure `f`, disjoint `a, b`, and no undefined signed integer overflow.)*
> - **Variant A (`2025-01-24-2nd`):**
>   - **Bounds bug first:** `i = 0..4` accesses `a[i-5][j]` (negative row index = UB unless `a` is offset into a padded/halo array or `i` starts at `5`).
>   - **No cross-row dependence despite `i-5`!** The loop only **writes column 0** (`a[i][0]`) and only **reads columns `j = 1..99`** $\to$ read and write regions are completely disjoint!
>   - **Parallelization:** outer `i` loop is **DOALL** (`#pragma omp parallel for` on valid `i`). Inside each row, accumulate `a[i][0]` in a private register (`acc = a[i][0]`) to avoid repeated memory writes; `b[i][j]` is independent (and vectorizable with `simd`).
> - **Variant B (`2025-02-14-2nd`):**
>   - First inner loop (`a[i][0] *= f(a[i][j])`): row-local product reduction (independent across rows `i`; note: if initial `a[i][0] == 0`, watch out for signed overflow if multiplying non-zero chunks separately).
>   - Second inner loop (`b[i-3][j] += f(b[i][j])`): **loop-carried WAR anti-dependence** along `i` of distance **3** (iteration `i` reads original `b[i][j]` before iteration `i+3` updates `b[i][j]`).
>   - **Best parallelization:** snapshot `old_b` (or separate loops + copy `b`), turning the `b` update into a full DOALL outer loop (`b[i-3][j] += f(old_b[i][j])`), and run the `a` loop independently in parallel (or keep `b` in 3 residue chains if no extra memory is allowed).
> - **Context:** [[Parallel Patterns - Dependencies and Map#Follow the actual subscript: true and anti-dependencies differ]] · [[Parallel Patterns - Reduce and Scan#Reduce an ordered collection]]

### DEP-15 · Code Analysis: Even/Odd Parity Phases with Scalar Reductions

Under what conditions can each code be parallelized, and which OpenMP pragmas / optimizations would you use? (2)

```c
// Variant A (2025-12-18-2nd)
double total_sum = 0.0;
for (i = 0; i < 100; i++)
    for (j = 2; j < 100; j += 2) {
        a[i][j] = f(a[i][j]) + b[i][j-2];
        total_sum += a[i][j];
    }
for (i = 0; i < 100; i++)
    for (j = 3; j < 100; j += 2) {
        c[i][j] = f(a[i][j]) + b[i][j-2];
        total_sum += c[i][j];
    }

// Variant B — integer matrices (2026-1-22-2nd)
int acc = 0;
for (i = 0; i < 100; i++)
    for (j = 1; j < 100; j += 2) {
        a[i][j] += a[i][j-1];
        acc += a[i][j];
    }
for (i = 0; i < 100; i++)
    for (j = 2; j < 100; j += 2) {
        c[i][j] += f(a[i][j]) + b[i][j-2];
    }

// Variant C — integer matrices (2026-2-09-2nd)
int acc = 0;
for (i = 3; i < 100; i++)
    for (j = 1; j < 100; j++) {
        a[i][2*j] = f(a[i-3][2*j-1]);
    }
for (i = 0; i < 100; i++)
    for (j = 0; j < 100; j++) {
        c[i][j] += a[i][2*j+1]) + b[i][j];
    }
```

*Sources: `AAPP-18-034`, `AAPP-18-036`, `AAPP-18-037` · 2025-12-18-2nd, 2026-1-22-2nd, 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume pure `f`, non-aliasing `a, b, c`, and no signed integer overflow.)*
> - **Key trick shared by ALL three variants — disjoint even/odd columns:**
>   - **Variant A:** Phase 1 writes **even** columns of `a`; Phase 2 reads **odd** columns of `a` and writes `c` $\to$ **zero inter-phase array dependence!** Both phases accumulate `total_sum`.
>     - **Best solution:** fuse both loops inside one `#pragma omp parallel for reduction(+:total_sum)` over `i = 0..99` (saves a barrier and improves cache locality; note floating-point addition isn't strictly associative so rounding may differ slightly).
>   - **Variant B:** Phase 1 writes **odd** columns of `a` (reading even `j-1`) and reduces `acc`; Phase 2 reads **even** columns of `a` and writes `c` $\to$ **zero inter-phase array dependence!**
>     - **Pragmas:** `#pragma omp parallel` with `#pragma omp for reduction(+:acc)` (or fused over `i` with `reduction(+:acc)` and `nowait` if kept separate, since Phase 2 doesn't use `acc` or odd `a`).
>   - **Variant C (two printed bugs to call out first!):**
>     1. Syntax typo: extra `)` in `a[i][2*j+1])`.
>     2. Bounds requirement: `2*j`, `2*j-1`, `2*j+1` reach `198, 197, 199` $\to$ `a` must have **at least 200 columns** (and `acc` is unused).
>     - Once fixed: Phase 1 writes **even** columns (`2*j`) and reads **odd** columns (`2*j-1`) — so even `i-3` creates **no** RAW dependence! Phase 2 also only reads **odd** columns (`2*j+1`) and writes `c`.
>     - **Pragmas:** single `#pragma omp parallel`, with `#pragma omp for collapse(2) nowait` on Phase 1 and `#pragma omp for collapse(2)` on Phase 2.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Follow the actual subscript: true and anti-dependencies differ]] · [[OpenMP - Foundations and POSIX Threads#Picking the lightest correct synchronization construct]]

### DEP-16 · Code Analysis: Multi-Phase Distance-2 / Distance-4 Recurrences, Side Effects in `g`, Layout and Product-by-Zero Trap

Consider the two integer-matrix snippets below. Discuss:
1. Loop-carried dependences, parallelizable loops, and OpenMP pragmas (including how `sum` must be handled).
2. *(Variant B)* When function `g` prevents parallelization (practical example), and how memory layout of `x, y, z` creates issues (concrete example). (2)

```c
// Variant A (2026-6-11-2nd)
int sum = 0;
for (i = 2; i < 100; i++) {
    for (j = 1; j < 100; j++) {
        x[i][j] = g(x[i-2][j], y[i][j-1]);
    }
}
for (i = 0; i < 100; i++) {
    for (j = 1; j < 100; j++) {
        z[i][j] = z[i][j] + x[i][j] * w[i][j];
        sum += z[i][j];
    }
}

// Variant B (2026-6-29-2nd)
int sum = 0;
for (i = 4; i < 100; i++) {
    for (j = 1; j < 100; j++) {
        x[i][j] = g(x[i-4][j], y[i][j-1]);
    }
}
for (i = 0; i < 100; i++) {
    for (j = 1; j < 100; j++) {
        z[i][j-1] = z[i][j-1] + x[i][j-1] * w[i][j-1];
        sum *= z[i][j-1];
    }
}
```

*Sources: `AAPP-18-039`, `AAPP-18-041` · 2026-6-11-2nd, 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Phase 1 (both variants):**
>   - **Loop-carried RAW** along **`i`** with distance $d = 2$ (Variant A) or $d = 4$ (Variant B). **Columns `j` are independent** (`y` is read-only).
>   - **How to parallelize:** interchange loops and put `#pragma omp for` on `j` (keeping `i` sequential per column; or parallelize the $d$ row residue classes `i % d`), **followed by an implicit barrier** before Phase 2 reads `x`.
> - **Phase 2 & handling `sum`:**
>   - **Variant A:** `z[i][j]` updates are DOALL; `sum += z[i][j]` is a sum reduction $\to$ `#pragma omp for collapse(2) reduction(+:sum)`.
>   - **Variant B — `sum = 0` product trap!** Because `sum` starts at **`0`** and only does `sum *= ...`, in defined integer arithmetic `sum` stays **`0`**! Using `reduction(*:sum)` initializes private copies to `1`, which can trigger **signed integer overflow (UB)** on non-zero partial products even though the serial code never overflows. Parallelize `z` with `#pragma omp for collapse(2)` and keep `sum = 0` (or explicitly note if a non-zero initial value was intended).
> - **When `g` prevents parallelization (practical example):** if `g` has **hidden shared mutable state**—e.g. a `static int counter = 0; counter++;`, modifies a global array, writes to a shared file, or calls non-thread-safe `rand()`—concurrent calls cause data races / order-dependent results.
> - **Memory-layout issues (concrete examples):**
>   - **Strided access:** walking `i` in the inner loop on C row-major `x[i][j]` skips an entire row per step (poor cache-line utilization).
>   - **False sharing:** assigning adjacent columns `j` and `j+1` to different threads causes them to write elements sharing the same 64-byte cache line (`x[i][j]` and `x[i][j+1]`), triggering cache-line ping-pong. Fix by assigning contiguous **blocks of columns** (`schedule(static)`) per thread.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Choose loop order with dependencies and locality together]] · [[OpenMP - Runtime, Tasks and SIMD#The hidden hardware bug: false sharing]]

### DEP-17 · Code Analysis: 2D Wavefront Recurrence + Row Recurrence

Given the following C-based code (integer matrices `x, y, z, w` pre-initialized):

```c
for (i=1; i<n; i++)
    for (j=1; j<m; j++)
        x[i][j] = x[i-1][j] + x[i][j-1] + y[i][j]
for (i = 0; i < 100; i++) {
    for (j = 1; j < 100; j++) {
        z[i][j] = z[i][j-1] - x[i][j-1] + w[i][j-1];
    }
}
```

Discuss when a function `g` prevents parallelization, whether memory layout of `x, y, z, w` creates issues, and how/under what conditions the code can be parallelized. (2)

*Sources: `AAPP-18-042` · 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Printed defects to flag:** missing `;` on `x[i][j] = ...`, Phase 2 hardcodes `100` (requires `n, m >= 100` and matching array sizes), and the prompt mentions `g` even though no `g` call appears in the snippet (for a hypothetical `g`, shared mutable state/side effects like a `static` counter would prevent parallelization).
> - **Phase 1 (`x[i][j] = x[i-1][j] + x[i][j-1] + y[i][j]`):**
>   - **Loop-carried RAW** in **both** `i` (from above, `(1,0)`) and `j` (from left, `(0,1)`). Neither loop is directly DOALL!
>   - **Wavefront (anti-diagonal) parallelization:** all cells on the same anti-diagonal `d = i + j` are independent once diagonal `d - 1` finishes:
>     ```c
>     #pragma omp parallel
>     {
>         for (int d = 2; d <= n + m - 2; d++) {
>             #pragma omp for
>             for (int i = 1; i < n; i++) {
>                 int j = d - i;
>                 if (j >= 1 && j < m)
>                     x[i][j] = x[i-1][j] + x[i][j-1] + y[i][j];
>             } // implicit barrier before next diagonal
>         }
>         #pragma omp for
>         for (int i = 0; i < 100; i++)
>             for (int j = 1; j < 100; j++)
>                 z[i][j] = z[i][j-1] - x[i][j-1] + w[i][j-1];
>     }
>     ```
> - **Phase 2:** RAW along `j` within each row; rows `i` are independent $\to$ `#pragma omp for` on `i`, sequential `j` (after Phase 1 finishes producing `x`).
> - **Memory layout issues & optimization:** walking anti-diagonals `i + j = d` jumps across rows in C row-major layout (poor spatial locality + many barriers + risk of false sharing). **Better in practice:** divide `x` into 2D **tiles** and schedule tiles with `#pragma omp task depend(in: top, left) depend(out: self)` so each tile runs contiguously in cache.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Synchronization preserves the required partial order]] · [[OpenMP - Runtime, Tasks and SIMD#Expressing pipelines and arbitrary DAGs with depend]]


---

## Parallel patterns

### PAT-01 · Map Pattern, Implementation, Shared State and Fusion

- Describe the **Map** parallel pattern: assumptions, complexity, example, and how to implement it in one of the course's models (e.g., OpenMP). (1–2)
- What are the challenges of using **shared state** in a Map function? (1)
- Describe at least one **fusion optimization** that can be applied to Map. (1)

*Sources: `AAPP-19-001`, `AAPP-19-005`, `AAPP-19-014`, `AAPP-19-046`, `AAPP-19-055` · 2022-02-11-2nd-a/b, 2022-06-30-2nd-a/b, 2023-02-14-2nd, 2025-07-04-2nd, 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** applies an elemental function independently to every element of an input collection: $y_i = f(x_i)$ (or $n$-ary, e.g. SAXPY $y_i = a x_i + y_i$).
> - **Assumptions:**
>   - Iterations are completely independent; output cells do not alias unread inputs (`restrict` contract).
>   - $f$ is **"pure-ish"** (no unintended shared mutable state or order-dependent side effects).
> - **Complexity** (constant-cost $f$):
>   - **PRAM (EREW/CREW):** Work $W = \Theta(n)$, ideal Depth $D = \Theta(1)$ with $n$ processors, $T_p = \Theta(\lceil n/p \rceil)$. *(Note: fork/join task distribution adds $O(\log n)$ scheduling overhead in practice.)*
> - **OpenMP implementation:**
>   ```c
>   #pragma omp parallel for
>   for (int i = 0; i < n; i++)
>       y[i] = f(x[i]);
>   ```
> - **Challenges of shared mutable state in Map:**
>   - Breaks independence $\to$ **data races** and non-deterministic / order-dependent results (e.g., incrementing a global counter or calling a shared global PRNG).
>   - Adding a mutex/atomic restores safety but **serializes** the hot path and destroys scalability. Fix: use immutable shared inputs, per-thread private state, or an explicit `reduction`.
> - **Fusion optimizations:**
>   - **Code fusion (Map–Map fusion):** fuse `t[i] = f(x[i]); y[i] = g(t[i]);` into `y[i] = g(f(x[i]))` — eliminates intermediate array allocation, cuts memory traffic (e.g. $6ns \to 2ns$ for 3 maps), and raises arithmetic intensity. *(Watch register pressure; only valid if intermediate array is not needed elsewhere.)*
>   - **Cache fusion:** process small blocks of size $B$ through all stages so materialized intermediates stay hot in L1/L2 cache.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Use map for independent elements]] · [[Parallel Patterns - Dependencies and Map#Reduce data movement with fusion]] · [[Parallel Patterns - Dependencies and Map#Apply map to SAXPY]]

### PAT-02 · Reduce Pattern, Work vs. Sequential and Map–Reduce Fusion

- Describe the **Reduce** pattern: assumptions, PRAM complexity, and an example. (1–2)
- What about the **work done**—is it different from the sequential algorithm? (2)
- Describe **Map–Reduce fusion** (and one lecture example), its PRAM complexity, and its benefit. (1)

*Sources: `AAPP-19-006`, `AAPP-19-018`, `AAPP-19-031`, `AAPP-19-043`, `AAPP-19-047`, `AAPP-19-058`, `AAPP-19-061` · 2022-12-22-2nd, 2023-09-11-2nd, 2024-06-26-2nd, 2024-09-05-2nd, 2025-07-04-2nd, 2025-06-05-2nd, 2026-6-11-2nd, 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** combines a collection of $n$ values into a single summary via a binary operator $\oplus$: $x_0 \oplus x_1 \oplus \cdots \oplus x_{n-1}$.
> - **Assumptions:**
>   - **Associativity** $(a \oplus b) \oplus c = a \oplus (b \oplus c)$ is **required** so the tree can regroup parentheses.
>   - **Identity element** $e$ ($e \oplus x = x$) is needed for empty partitions / initial accumulators (`0` for `+`, `1` for `*`, $-\infty$ for `max`).
>   - **Commutativity is NOT required** if the reduction tree preserves left-to-right operand order (lecture example: string concatenation).
>   - **Floating-point caveat:** IEEE FP addition is *not* strictly associative (rounding/cancellation can change results across tree shapes).
> - **PRAM Complexity (balanced binary tree, EREW):**
>   - **Depth / Time:** $\Theta(\log n)$ with $n$ processors; with $p$ processors (tiled local reduce + tree), $T_p = \Theta(n/p + \log p)$.
>   - **Work vs. Sequential:** **exact same total work**—$n - 1$ combining operations, i.e., $W = \Theta(n)$ (work-efficient!). Only *allocated cost* $C_p = p T_p$ grows if $p = \Theta(n)$ processors sit idle near the root.
> - **Map–Reduce fusion & lecture example:**
>   - **Lecture example:** **dot product** $a \cdot b = \sum_{i=0}^{n-1} a_i b_i$ (Map multiplies $a_i b_i$, Reduce sums). Other examples: sum of squares $\sum x_i^2$, Monte Carlo $\pi$.
>   - **How to fuse:** compute each mapped value directly into a thread-local accumulator (`#pragma omp parallel for reduction(+:dot)` with `dot += a[i] * b[i]`), then combine partial accumulators.
>   - **Benefit:** eliminates the intermediate mapped array, removes an extra memory write+read pass and a barrier, while keeping $W = \Theta(n)$ and $D = \Theta(\log n)$.
> - **Context:** [[Parallel Patterns - Reduce and Scan#Reduce an ordered collection]] · [[Parallel Patterns - Reduce and Scan#Fuse map and reduce and control numerical error]] · [[PRAM#Reduction]]

### PAT-03 · Scan Pattern (Inclusive/Exclusive, Algorithms, Uses and Scan–Reduce)

- Describe the **Scan** (prefix sum) pattern: assumptions, inclusive vs. exclusive scan, complexity, and an example. (1–2)
- Can Scan be implemented using different approaches regarding intermediate values? (Compare work/depth.)
- In which other parallel patterns discussed in lectures is Scan used? (2)
- Describe **Scan followed by Reduce** (PRAM complexity + example). (1)

*Sources: `AAPP-19-002`, `AAPP-19-025`, `AAPP-19-036`, `AAPP-19-044`, `AAPP-19-053`, `AAPP-19-063` · 2022-06-09-2nd-a/b, 2022-09-07-2nd-b, 2023-12-21-2nd, 2025-01-24-2nd, 2025-06-05-2nd, 2026-1-22-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition & assumptions:** computes every prefix of a sequence under an **associative** operator $\oplus$ (commutativity not required if order is preserved; exclusive scan also needs identity $e$).
> - **Inclusive vs. Exclusive Scan** (example input `[1, 2, 5, 4]` with `+`):
>   - **Inclusive:** $y_i = x_0 \oplus \cdots \oplus x_i \implies$ `[1, 3, 8, 12]`.
>   - **Exclusive:** $z_0 = e,\; z_i = x_0 \oplus \cdots \oplus x_{i-1} \implies$ `[0, 1, 3, 8]`.
> - **Two parallel approaches (intermediate-value tradeoff):**
>
>   | Algorithm | How intermediates work | PRAM Work | PRAM Depth | Model |
>   | --- | --- | --- | --- | --- |
>   | **Doubling (Hillis–Steele)** | Every step combines `i` with `i - 2^k` into a new buffer (keeps all elements active; simple, fewer steps) | $\Theta(n \log n)$ *(not work-efficient)* | $\Theta(\log n)$ | CREW |
>   | **Tree Scan (Blelloch up-sweep / down-sweep)** | **Up-sweep** builds and stores subtree summaries; **Down-sweep** pushes incoming left prefixes down the tree | $\Theta(n)$ *(work-efficient!)* | $\Theta(\log n)$ | EREW |
>
>   - On $p$ workers: **3-phase tiled scan** (local tile scan $\to$ exclusive scan of $p$ tile totals $\to$ add incoming offset to each tile) takes $O(n/p + \log p)$ time and $\Theta(n)$ work.
> - **Patterns built on Scan:** **Pack**, **Unpack**, **Split**, **Unsplit**, **Bin** (parallel counting sort), **Expand** (variable output), and graph inversion to CSR (PageRank incoming edges).
> - **Scan followed by Reduce:**
>   - **Complexity:** both work-efficient scan and tree reduce take $W = \Theta(n)$ and $D = \Theta(\log n)$ $\implies$ total $W = \Theta(n), D = \Theta(\log n)$.
>   - **Example:** compute running account balances (or running height/cumsum) with `+`-scan, then find the peak balance with `max`-reduce (or max-subarray style prefix processing). *(Note: if both operators were `+` just to get the grand total, Reduce alone suffices.)*
> - **Context:** [[Parallel Patterns - Reduce and Scan#Define scan and its applications]] · [[Parallel Patterns - Reduce and Scan#Build parallel scans]] · [[Parallel Patterns - Reduce and Scan#Tile and fuse scan]]

### PAT-04 · Gather Pattern, Uses and Gather vs. Scatter

- Describe the **Gather** pattern: assumptions, PRAM complexity, and examples. (1–2)
- Describe the differences between **Gather** and **Scatter**. (1)
- Given an input collection of 100 values and an auxiliary index array of 10, which pattern (Gather or Scatter) produces an output of 10 values? (1)
- In which other parallel patterns discussed in lectures is Gather used? (2)

*Sources: `AAPP-19-007`, `AAPP-19-012`, `AAPP-19-019`, `AAPP-19-027`, `AAPP-19-049`, `AAPP-19-051`, `AAPP-19-056` · 2022-12-22-2nd, 2023-01-17-2nd, 2023-06-19-2nd, 2024-01-26-2nd, 2025-09-05-2nd, 2025-12-18-2nd, 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition (output-owned indexed read):** `b[i] = a[I[i]]` for `i = 0 .. m-1`. Each worker owns one distinct output cell and fetches from an arbitrary input index.
> - **Assumptions:** all indices in `I` are in-bounds for `a`, and output `b` does not dangerously alias `a`.
> - **PRAM Complexity:** Work $W = \Theta(m)$ (where $m = |I|$), Depth $D = \Theta(1)$ on **CREW PRAM** (duplicate indices in `I` only cause concurrent **reads**, never write races!). On real hardware, irregular indirect reads still suffer cache misses.
> - **Gather vs. Scatter:**
>   - **Gather (`b[i] = a[I[i]]`):** output-driven, contiguous exclusive writes, indirect reads $\to$ **inherently race-free** (no collision rule needed).
>   - **Scatter (`b[I[i]] = a[i]`):** input-driven, contiguous reads, indirect writes $\to$ duplicate indices cause **write collisions** (races) requiring explicit collision rules/synchronization.
> - **100-value input + 10-value index array $\to$ **Gather**:** output size equals index-array size (`m = 10`, picking 10 values from the 100-element input). Scatter would need 100 destination indices to scatter 100 inputs.
> - **Where Gather is used in lectures:** **Unpack**, **Unsplit**, specialized regular forms (**Shift**, **Zip**, **Unzip**), and **Pull-based PageRank** (inverting push-scatter into race-free pull-gather).
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Gather values through an index map]] · [[Parallel Patterns - Data Movement and Layout#Case study: converting PageRank from push (scatter) to pull (gather)]]

### PAT-05 · Scatter Pattern, Problems and Collision Rules (Permutation, Merge, Priority, Atomic)

- Describe the **Scatter** pattern (with short pseudocode), assumptions, PRAM complexity, and examples. (2)
- What problems can a parallel Scatter create? Describe **all collision rules** for Scatter, and specifically explain **"permutation scatter"** and **"merge scatter"**. (1–2)
- Is **"merge collision resolution"** related to Gather? (2)
- In which other parallel patterns discussed in lectures is Scatter used? (2)

*Sources: `AAPP-19-008`, `AAPP-19-016`, `AAPP-19-020`, `AAPP-19-028`, `AAPP-19-029`, `AAPP-19-039`, `AAPP-19-050`, `AAPP-19-059` · 2022-12-22-2nd, 2023-02-14-2nd, 2023-06-19-2nd, 2023-07-11-2nd, 2024-01-26-2nd, 2024-02-16-2nd, 2025-02-14-2nd, 2025-12-18-2nd, 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition & pseudocode (input-owned indexed write):**
>   ```text
>   parallel for i = 0 .. n-1:
>       b[I[i]] = a[i]
>   ```
>   Unreferenced cells in `b` remain unchanged. Assumptions: valid bounds in `I`, disjoint `a`/`b`, and a well-defined collision rule if `I` can contain duplicates.
> - **Problems created by Scatter:**
>   - **Write collisions (data races)** when two inputs share the same destination index (`I[i] == I[j]`).
>   - **Hardware penalties** even without logical collisions: **false sharing** (distinct destinations on the same 64-byte cache line) and poor write locality.
> - **PRAM Complexity:** with distinct destinations (permutation scatter), Work $W = \Theta(n)$ and Depth $D = \Theta(1)$ on **EREW PRAM**. With collisions, cost depends on the collision-resolution mechanism (CRCW / atomics / reduction).
> - **Collision resolution rules:**
>   1. **Permutation scatter:** `I` has **no duplicates** (injective / bijection) $\to$ zero collisions, zero synchronization needed.
>   2. **Atomic scatter:** one complete contender wins nondeterministically (prevents torn writes via atomics; serializes colliding threads). *(Analogous to CRCW arbitrary.)*
>   3. **Merge scatter:** combines all colliding inputs using an **associative & commutative** operator (e.g., `+` for histograms, counting sort, or push PageRank) via atomics/combining reduction.
>   4. **Priority scatter:** deterministic winner based on priority (e.g., highest source index, or z-buffering depth); compare-and-update of `(priority, value)` must be **one atomic action** (e.g., CAS/lock).
>   - *(Under PRAM CRCW rules, you may also mention **Common**: collisions allowed only if all contenders write the identical value.)*
> - **Is Merge collision resolution related to Gather? No!** Merge resolves *write* collisions in **Scatter**. Gather assigns a unique owner per output, so duplicate indices only cause safe concurrent *reads*.
> - **Where Scatter is used in lectures:** **Pack**, **Split**, **Bin**, **Expand** (all use Scan to make scatter destinations unique/collision-free), and **Push PageRank** / **Histogram**.
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Scatter and collision semantics]] · [[Parallel Patterns - Data Movement and Layout#Four collision rules for making scatter well-defined]]

### PAT-06 · Pack Pattern (Implementation and PRAM Complexity)

Describe how the **Pack** parallel pattern works, how it is implemented (pseudocode required), and its PRAM work and time complexity. (1–2)

*Sources: `AAPP-19-009`, `AAPP-19-022`, `AAPP-19-030`, `AAPP-19-040`, `AAPP-19-052`, `AAPP-19-060`, `AAPP-19-065` · 2022-12-22-2nd, 2023-07-11-2nd, 2024-02-16-2nd, 2025-02-14-2nd, 2025-12-18-2nd, 2026-6-11-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Purpose:** **stable filtering / compaction** — keeps only elements where a Boolean mask/predicate is `1`, preserving their original relative order in a compact output array.
>   - *Example:* input `[A,B,C,D,E,F,G,H]`, mask `[0,1,1,0,0,1,1,1]` $\to$ `exclusive_scan = [0,0,1,2,2,2,3,4]` $\to$ output `[B,C,F,G,H]` (length $M = 4 + 1 = 5$).
> - **Implementation (Map $\to$ Exclusive Scan $\to$ Collision-Free Scatter):**
>   ```text
>   parallel for i = 0 .. n-1:  m[i] = predicate(in[i]) ? 1 : 0   // Map
>   p = exclusive_scan(m, +, 0)                                    // Scan
>   M = (n == 0) ? 0 : p[n-1] + m[n-1]                             // Output length
>   parallel for i = 0 .. n-1:                                     // Collision-free Scatter
>       if m[i] == 1: out[p[i]] = in[i]
>   ```
> - **Why it is collision-free:** `p[i]` strictly increases on every element with `m[i] == 1`, giving every kept element a unique destination index (and `0`-masked elements do not write).
> - **PRAM Complexity** (constant-cost predicate + work-efficient Blelloch scan on EREW PRAM):
>   - **Work:** $W = \Theta(n)$ (Map $\Theta(n)$ + Scan $\Theta(n)$ + Scatter $\Theta(n)$).
>   - **Time / Depth:** $D = \Theta(\log n)$ (dominated by Scan; Map and Scatter are $\Theta(1)$).
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Pack and Unpack: retaining one class]]

### PAT-07 · Unpack Pattern (Implementation and PRAM Complexity)

Describe how the **Unpack** parallel pattern works, how it is implemented (pseudocode required), and its PRAM complexity. (2)

*Sources: `AAPP-19-024`, `AAPP-19-048`, `AAPP-19-062` · 2023-09-11-2nd, 2025-07-04-2nd, 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Purpose:** inverse placement of Pack — spreads a packed array back into positions selected by the **original Boolean mask** `m`, writing a specified `defaultValue` at `0`-masked slots.
> - **Important caveat (lossy):** Unpack **requires the mask** (and `length(packed) == sum(m)`); it cannot recover previously discarded values—only restore default placeholders.
>   - *Example:* packed `[B,C,F,G,H]`, mask `[0,1,1,0,0,1,1,1]` $\to$ `[_, B, C, _, _, F, G, H]`.
> - **Implementation (Exclusive Scan $\to$ Gather):**
>   ```text
>   p = exclusive_scan(m, +, 0)            // omit if p was saved from Pack
>   parallel for i = 0 .. n-1:             // Gather
>       out[i] = (m[i] == 1) ? packed[p[i]] : defaultValue
>   ```
> - **PRAM Complexity (EREW):**
>   - With work-efficient scan: Work $W = \Theta(n)$, Depth $D = \Theta(\log n)$.
>   - If prefix array `p` is already supplied: Depth drops to $D = \Theta(1)$ (pure EREW Gather, since every kept element reads a distinct index in `packed`).
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Pack and Unpack: retaining one class]]

### PAT-08 · Split and Bin Patterns (Implementation, Complexity and Differences)

- Describe the **Split** pattern: assumptions, implementation (pseudocode), example, and PRAM complexity. (2)
- Describe the differences between **Split** and **Bin** parallel patterns. (1)

*Sources: `AAPP-19-011`, `AAPP-19-026`, `AAPP-19-032`, `AAPP-19-033`, `AAPP-19-045`, `AAPP-19-054` · 2023-01-17-2nd, 2023-12-21-2nd, 2024-06-26-2nd, 2024-07-24-2nd, 2025-06-05-2nd, 2025-09-05-2nd, 2026-1-22-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Split purpose:** stably partitions elements into **2 classes** (`0`s first, then `1`s — or `1`s then `0`s; state your convention!) using a Boolean mask `m`, preserving original order within each group.
>   - *Slide example (`0`s then `1`s):* `ABCDEFGH`, mask `10011000` ($Z = 5$ zeros) $\to$ `BCFGHADE`.
> - **Split implementation (1 Exclusive Scan + Permutation Scatter):**
>   ```text
>   // Convention: 0-class placed in [0, Z), 1-class placed in [Z, n)
>   parallel for i = 0 .. n-1:  z[i] = 1 - m[i]          // 1 where mask is 0
>   q = exclusive_scan(z, +, 0)                          // # of earlier 0s
>   Z = (n == 0) ? 0 : q[n-1] + z[n-1]                   // total # of 0s (safe for any m[n-1]!)
>   parallel for i = 0 .. n-1:
>       dest = (m[i] == 0) ? q[i] : Z + (i - q[i])       // i - q[i] = # of earlier 1s
>       out[dest] = in[i]                                // collision-free permutation scatter
>   ```
> - **Split PRAM Complexity (EREW):** Work $W = \Theta(n)$, Depth $D = \Theta(\log n)$ (one work-efficient scan + $\Theta(1)$ permutation scatter).
> - **Split vs. Bin:**
>   - **Split** partitions into **2 classes** (Boolean key) and needs only **one** exclusive scan because `#earlier 1s = i - #earlier 0s`.
>   - **Bin** generalizes Split to **$K$ classes** (integer keys $0 \dots K-1$ — i.e., **parallel counting sort**, building block of radix sort).
>   - Multi-scan Bin runs $K$ per-bin exclusive scans + an exclusive scan of bin totals to get collision-free destinations $d_i = B_{\text{key}_i} + \text{rank\_in\_bin}_i$: $\Theta(Kn)$ work and $O(\log n)$ depth — great for small $K$, but for large $K$ it blows up memory/work and a **stable sort** by bin key becomes faster.
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Scan-computed write addresses: Pack, Split, and Bin]] · [[Parallel Patterns - Data Movement and Layout#Split and Unsplit: keeping both classes with a single scan]]

### PAT-09 · Unsplit Pattern (Implementation and PRAM Complexity)

Describe how the **Unsplit** parallel pattern works, its PRAM performance, and its implementation (pseudocode required). (2)

*Sources: `AAPP-19-057` · 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Purpose:** **lossless inverse** of a stable 2-way Split — restores the exact original interleaved array using the **retained Boolean mask** `m` (without the mask, the original interleaving cannot be recovered).
> - **Implementation (1 Exclusive Scan + EREW Gather):**
>   ```text
>   // Matching Split convention: 0-class in [0, Z), 1-class in [Z, n)
>   parallel for i = 0 .. n-1:  z[i] = 1 - m[i]
>   q = exclusive_scan(z, +, 0)
>   Z = (n == 0) ? 0 : q[n-1] + z[n-1]
>   parallel for i = 0 .. n-1:
>       src = (m[i] == 0) ? q[i] : Z + (i - q[i])
>       out[i] = split_arr[src]                          // bijection -> collision-free Gather
>   ```
> - **PRAM Complexity (EREW):**
>   - Work $W = \Theta(n)$, Depth $D = \Theta(\log n)$ with a work-efficient scan.
>   - If `q` and `Z` were saved from Split, Gather alone takes $D = \Theta(1)$ depth.
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Split and Unsplit: keeping both classes with a single scan]]

### PAT-10 · Zip and Unzip Patterns

- Describe the differences between **Zip** and **Unzip** parallel patterns. (1)
- Explain how **Zip** and **Unzip** work and provide pseudocode for each. (2)

*Sources: `AAPP-19-015`, `AAPP-19-034`, `AAPP-19-037` · 2023-02-14-2nd, 2024-07-24-2nd, 2025-01-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definitions (regular stride-2 data movement; generalizes to $k$ fields as SoA $\leftrightarrow$ AoS conversion):**
>   - **Zip:** interleaves aligned arrays into one combined array of tuples/pairs (SoA $\to$ AoS). *Example:* `[1,2,3]` + `[10,20,30]` $\to$ `[1,10,2,20,3,30]`.
>   - **Unzip:** de-interleaves a tuple/paired array back into separate component arrays (AoS $\to$ SoA). *Example:* `[1,10,2,20,3,30]` $\to$ `[1,2,3]` and `[10,20,30]`.
> - **Pseudocode** (separate input/output buffers, equal lengths $n$):
>   ```text
>   // Zip (as output-owned Gather over k = 0 .. 2n-1, or per pair i = 0 .. n-1)
>   parallel for i = 0 .. n-1:
>       z[2*i]     = a[i]
>       z[2*i + 1] = b[i]
>
>   // Unzip
>   parallel for i = 0 .. n-1:
>       a[i] = z[2*i]
>       b[i] = z[2*i + 1]
>   ```
> - **PRAM Complexity (EREW):** both have Work $W = \Theta(n)$ and Depth $D = \Theta(1)$ with $n$ processors (every read and write touches a distinct index).
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Zip and unzip: interleaving as stride-2 indexing]] · [[Parallel Patterns - Data Movement and Layout#AoS vs. SoA: how field layout turns vector code into unit-stride loads or costly gathers]]

### PAT-11 · Shift Pattern

Explain how the parallel **Shift** pattern functions, provide its implementation (pseudocode), and state its complexity. (2)

*Sources: `AAPP-19-035` · 2024-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** a specialized regular Gather that moves every element by a fixed displacement $d$ (e.g., left shift $b_i = a_{i+d}$ or right shift $b_i = a_{i-d}$).
> - **Safety rule:** **cannot run in place** in parallel (`a[i] = a[i+1]` creates a WAR anti-dependence race); always write to a separate output buffer `b`.
> - **Boundary policies** (for left shift of `[A,B,C,D]` by $d = 1$):
>   1. **Default / zero fill:** `[B, C, D, 0]`
>   2. **Clamped / duplicate edge:** `[B, C, D, D]`
>   3. **Rotate (cyclic wrap):** `[B, C, D, A]`
> - **Pseudocode (right shift by $d \ge 0$ with padding):**
>   ```text
>   parallel for i = 0 .. n-1:
>       b[i] = (i >= d) ? a[i - d] : default_val   // cyclic: a[(i - d + n) % n]
>   ```
> - **PRAM Complexity:** Work $W = \Theta(n)$, Depth $D = \Theta(1)$ on **EREW PRAM** (each valid input is read once and each output is written once; clamped edge reads would require CREW).
> - **Context:** [[Parallel Patterns - Data Movement and Layout#Shifts and boundary rules]]

### PAT-12 · Stencil Pattern

Describe the **Stencil** pattern: assumptions, complexity, and an example. (1–2)

*Sources: `AAPP-19-010`, `AAPP-19-021` · 2023-01-17-2nd, 2023-07-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** computes each output cell as a function of a **fixed relative neighborhood** of input cells (e.g., 1D 3-point average $y_i = \frac{x_{i-1} + x_i + x_{i+1}}{3}$, or 2D 5-point heat/blur filter).
> - **Assumptions:**
>   - **Separate output buffer (double / ping-pong buffering):** prevents overwriting neighbors still needed by adjacent cells in the current step.
>   - **Explicit boundary condition** (padding/zeros, clamping, wrap-around, or halo/ghost cells).
>   - Constant neighborhood size $k$ and pure combining function.
> - **PRAM Complexity (one step over $n$ cells):**
>   - Work $W = \Theta(n)$ (for constant neighborhood size $k$).
>   - Depth $D = \Theta(1)$ on **CREW PRAM** (overlapping neighborhoods cause concurrent **reads**, zero write conflicts).
> - **Multi-step & hardware optimization:** successive time steps have RAW dependencies between steps $\to$ swap double buffers with a barrier per step; on multi-core/distributed machines, use **tiling with halo exchange** to improve cache reuse and surface-to-volume ratio ($4/s$).
> - **Context:** [[Parallel Patterns - Dependencies and Map#Recognize related patterns]] · [[Designing Parallel Programs#Understand the surface-to-volume tradeoff]]

### PAT-13 · Separating Hyperplane in Recurrence Parallelization

What is meant by a **separating hyperplane** in recurrence parallelization? (1)

*Sources: `AAPP-19-013` · 2023-01-17-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** a geometric family of parallel hyperplanes partitioning a multi-dimensional iteration space into ordered **wavefronts (steps)** such that:
>   1. Every dependence vector points **strictly forward** from an earlier hyperplane to a later one (preserving all RAW dependences).
>   2. All iteration points lying **on the same hyperplane** have no dependences on each other and can execute **in parallel (DOALL)**.
> - **Classic 2D example:** for `x[i][j] = f(x[i-1][j], x[i][j-1])`, dependence vectors are $(1,0)$ and $(0,1)$. The anti-diagonals **$i + j = k$** are separating hyperplanes: iterate $k$ sequentially, and compute all $(i, j)$ with $i + j = k$ concurrently.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Synchronization preserves the required partial order]]

### PAT-14 · Pipeline Pattern (Flow Dependences, Scalability and OpenMP Implementation)

- Describe the **Pipeline** parallel data-management pattern with an example. (1)
- Do **flow dependencies** prevent correct parallelization of the pipeline pattern? (2)
- State one condition required for **good scalability** of a pipeline. (1)
- Can a pipeline be implemented in **OpenMP**? What parallel paradigm is adopted by default in OpenMP? (2)

*Sources: `AAPP-18-019`, `AAPP-19-017`, `AAPP-19-023`, `AAPP-19-038`, `AAPP-19-064` · 2023-02-14-2nd, 2023-07-11-2nd, 2024-02-16-2nd, 2025-02-14-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition & course examples:** splits processing of each item into $k$ ordered stages ($P_1 \to P_2 \to \cdots \to P_k$) and overlaps **different stream items** across stages simultaneously (e.g., DSP audio pipeline `FIR → downsample → upsample → FIR`, or OpenMP 3-stage `I/O read → compute → post-process`).
> - **Do flow dependencies prevent pipelining? No!**
>   - **Within a single item**, flow (RAW) dependencies *define* the ordered stages—the pipeline respects them by passing each item sequentially through $P_1 \dots P_k$ (e.g., via double/ping-pong buffers or bounded queues).
>   - Parallelism comes from **different independent items** being in different stages at the same time. *(Only a cross-item loop-carried recurrence linking item $m$ to item $m-1$'s final output would block overlap.)*
> - **Performance & scalability conditions:**
>   - Ideal $k$ balanced stages of time $t$ on $m$ items: single-item latency $= kt$, total time $= (m + k - 1)t$ vs. sequential $mkt$.
>   - **Key conditions for good scalability:**
>     1. **Many items ($m \gg k$):** amortizes fill/drain startup overhead.
>     2. **Balanced stage costs:** steady-state throughput is bottlenecked by the **slowest stage** ($\max_j t_j$); replicate/parallelize slow stages if needed.
>     3. **Coarse stage work vs. communication/buffer sync cost.**
> - **OpenMP default paradigm & pipeline implementation:**
>   - OpenMP's default execution model is **fork–join** (not pipeline).
>   - **Yes, pipelines can be built in OpenMP** using `#pragma omp task` with `depend(in/out: ...)` clauses inside a `parallel` + `single nowait` region (each chunk's stage $s$ declares `depend(in: stage[s-1][i]) depend(out: stage[s][i])`, keeping buffers alive until completion).
> - **Context:** [[Parallel Programming Foundations#Pipelines overlap different data items]] · [[OpenMP - Runtime, Tasks and SIMD#Expressing pipelines and arbitrary DAGs with depend]]

### PAT-15 · Workpile Pattern and Workpile vs. Map

- Describe the **Workpile** pattern, situations where it applies, and possible implementations.
- How does **Workpile** differ from a standard **Map** pattern? (1)

*Sources: `AAPP-19-003`, `AAPP-19-042` · 2022-06-30-2nd-a/b, 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** a shared pool (queue/bag) of pending work items serviced by a team of worker threads; executing a task may **dynamically generate and push new tasks** back into the pile.
> - **When it applies:** irregular, data-dependent workloads whose total task count or cost isn't known upfront—e.g., tree/graph search, adaptive refinement, branch-and-bound, irregular recursion.
> - **Possible implementations:**
>   - **OpenMP:** `#pragma omp parallel` + `#pragma omp single` spawning `#pragma omp task` items into the runtime task pool (with `taskgroup`/`taskwait`).
>   - **Pthreads:** fixed worker thread pool pulling descriptors from a mutex + condition-variable protected queue.
> - **Key pitfall (termination detection):** an empty queue alone does **not** mean done—an active worker might still push new tasks! Terminate only when `queue_empty && active_workers == 0`.
> - **Workpile vs. Map:**
>   - **Map** has a **fixed, known** input collection with one independent call per element (static/regular domain).
>   - **Workpile** has a **dynamic, irregular** set of tasks where tasks can spawn more tasks, requiring synchronized queue management, dynamic load balancing, and active-worker termination detection.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Recognize related patterns]] · [[OpenMP - Runtime, Tasks and SIMD#4. Dynamic work and pipelines: tasks, dependencies, and taskloop]]

### PAT-16 · Fork-Join Pattern vs. Barrier

How does the **Fork-Join** pattern differ from a **barrier** in parallel programming? (1)

*Sources: `AAPP-19-041` · 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Fork-Join:** **creates/activates** concurrent branches (or child tasks) from a parent flow and then **joins** (waits for them to complete) so **one enclosing control flow** resumes afterward.
> - **Barrier:** a **rendezvous point** among an *already existing* group of peer threads—every participant waits until all $K$ participants arrive, and then **all participating flows continue** forward together (reusable across phases).
> - **Key contrast:** Fork-Join manages hierarchical *branch creation and completion* returning to one flow; a barrier only synchronizes *phase alignment* without spawning or terminating threads. *(A fork-join runtime may use a barrier internally, but they represent different abstractions.)*
> - **Context:** [[Parallel Patterns - Dependencies and Map#Fork/join structures the points of overlap]] · [[OpenMP - Foundations and POSIX Threads#Choosing the right synchronization primitive]]

### PAT-17 · Parallel Quicksort (Design and Bottlenecks)

Is **Quicksort** easy to parallelize? Propose a high-level description of a possible parallelization and analyze its potential bottlenecks.

*Sources: `AAPP-19-004` · 2022-06-30-2nd-a/b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Short answer:** **conceptually easy to expose basic task parallelism, but non-trivial to scale well** unless partitioning is also parallelized.
> - **High-level parallelization (divide-and-conquer / fork-join):**
>   1. Choose a pivot and partition the array into `< pivot` and `> pivot`.
>   2. Spawn the two independent recursive subproblems as concurrent tasks (e.g., `#pragma omp task` + `taskwait` inside `parallel`/`single`).
>   3. Apply a **sequential cutoff** (coarsening) so small subarrays run sequentially without task-creation overhead.
> - **Potential bottlenecks:**
>   1. **Sequential partitioning limits span (major bottleneck!):** the top-level partition alone is $\Theta(n)$ serial work. Even with balanced pivots, $W = \Theta(n \log n)$ while Span $S = \Theta(n) \implies$ average parallelism is only $\mathcal{P} = W/S = \Theta(\log n)$!
>      - *Fix:* use a **parallel partition** (built on **Split** = Map + Exclusive Scan + Scatter) to drop partition depth to $O(\log n)$ $\implies$ balanced span becomes $O(\log^2 n)$ with $O(n \log n)$ work.
>   2. **Poor pivot choices:** skewed splits degrade both work and span toward $\Theta(n^2)$ and cause load imbalance (use random pivot or median-of-three).
>   3. **Task overhead & memory bandwidth:** spawning tasks down to size 1 kills performance; use a size cutoff.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Recognize related patterns]] · [[Parallel Patterns - Data Movement and Layout#Split and Unsplit: keeping both classes with a single scan]]

---

## Task graphs and OpenMP implementations

### DAG-01 · Task Parallelism (PTG / Data Flow Graph) — Evaluation and OpenMP

- Describe what is meant by **task parallelism (Parallel Task Graph)** and how it can be implemented in OpenMP. (2)
- Describe the method to **qualitatively evaluate** a parallel algorithm through its **data flow graph**. (1)

*Sources: `AAPP-20-002`, `AAPP-20-007` · 2023-09-11-2nd, 2024-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Parallel Task Graph (DAG):** models a computation as a Directed Acyclic Graph where **nodes** are discrete tasks (weighted by computational cost $w_v$) and **directed edges** are precedence/data dependencies (defining a **partial order**; independent ready nodes can run concurrently).
> - **Evaluating a parallel algorithm via its DAG:**
>   - **Work ($W$):** sum of all node costs, $W = \sum_v w_v$ (time on 1 thread).
>   - **Span / Makespan ($S$ or $D$):** weight of the **critical path** (longest weighted source-to-sink path), computed by $F(v) = w_v + \max_{u \to v} F(u)$. Even unlimited threads cannot finish faster than $S$.
>   - **Average Parallelism ($\mathcal{P}$):** $\mathcal{P} = W / S$ (upper bound on speedup: $S_p \le \min(p, W/S)$).
>   - **Lower bound on $p$ threads:** $T_p \ge \max(W/p, S)$; utilization $= W / (p T_p)$. Also inspect graph width, granularity, load balance, and communication overhead.
> - **Implementing in OpenMP:**
>   - Create one `#pragma omp parallel` team and use `#pragma omp single` to generate tasks in topological order.
>   - Encode each DAG edge with `#pragma omp task depend(in: ...) depend(out: ...)` using persistent dummy token variables (e.g., `int done[N]`) or actual shared data buffers.
>   - Wrap the graph in `#pragma omp taskgroup` to wait for all tasks (and descendants) without inserting unnecessary global barriers between unrelated branches.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#1. Measuring available parallelism: task DAGs, work, and span]] · [[OpenMP - Runtime, Tasks and SIMD#Revisiting DAGs cleanly: the 8-task graph with depend]]

### DAG-02 · 8-Task Graph (`2023-01-17-2nd`) — Work, Makespan, Min Threads and OpenMP

Given the task graph below with weights:
`W(Task1) = 2, W(Task2) = 1, W(Task3) = 3, W(Task4) = 2, W(Task5) = 1, W(Task6) = 2, W(Task7) = 5, W(Task8) = 1`:

1. Compute the **Work** and **Makespan** of the algorithm. What is the **minimum number of threads** required to guarantee maximum parallelism? (1)
2. Provide a pseudocode implementation using **OpenMP**. (2)

![[2023-01-17-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2023-01-17-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-20-001` · 2023-01-17-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Metrics:**
>   - **Work:** $W = 2 + 1 + 3 + 2 + 1 + 2 + 5 + 1 = 17$.
>   - **Critical path:** $T_1 \to T_3 \to T_4 \to T_6 \to T_8 = 2 + 3 + 2 + 2 + 1 = 10 \implies$ **Makespan (Span) $D = 10$**.
>   - **Average parallelism:** $W / D = 17 / 10 = 1.7$.
> - **Minimum threads for optimal makespan ($D = 10$): 3 threads** *(not $\lceil 1.7 \rceil = 2$!)*
>   - With **3 threads**: `T1` `[0–2]`; `T3` `[2–5]`, `T7` `[2–7]`, `T2` `[2–3]`; `T4` `[5–7]`, `T5` `[5–6]`; `T6` `[7–9]`; `T8` `[9–10]` $\to$ makespan **10**.
>   - With **2 threads**: keeping the tight critical path `T1→T3→T4→T6→T8` busy on thread 1 leaves only `[2–9]` (length 7) on thread 2, where `T2` must finish by `5` (before `T4`), `T5` can't start until `5` (after `T3`) and must finish by `7` (before `T6`), leaving no contiguous 5-unit slot for `T7` before `T8` at `9` $\to$ makespan $> 10$.
> - **OpenMP implementation:**
>   ```c
>   int t[9]; // dependence tokens, kept alive across taskgroup
>   #pragma omp parallel shared(t)
>   {
>       #pragma omp single
>       {
>           #pragma omp taskgroup
>           {
>               #pragma omp task depend(out: t[1])
>               Task1();
>               #pragma omp task depend(in: t[1]) depend(out: t[2])
>               Task2();
>               #pragma omp task depend(in: t[1]) depend(out: t[3])
>               Task3();
>               #pragma omp task depend(in: t[1]) depend(out: t[7])
>               Task7();
>               #pragma omp task depend(in: t[2], t[3]) depend(out: t[4])
>               Task4();
>               #pragma omp task depend(in: t[3]) depend(out: t[5])
>               Task5();
>               #pragma omp task depend(in: t[4], t[5]) depend(out: t[6])
>               Task6();
>               #pragma omp task depend(in: t[6], t[7]) depend(out: t[8])
>               Task8();
>           }
>       }
>   }
>   ```
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Average parallelism and the latency–utilization tradeoff]] · [[OpenMP - Runtime, Tasks and SIMD#Revisiting DAGs cleanly: the 8-task graph with depend]]

### DAG-03 · 10-Task Graph (`2023-12-21-2nd`) — Work, Parallelism, 3 Threads? and OpenMP

Consider the task graph below:
1. Calculate **Work** and **Parallelism**. Is it a good idea to use **3 threads**? (1)
2. Write a corresponding **OpenMP** implementation. (2)

![[2023-12-21-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2023-12-21-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-20-003` · 2023-12-21-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Metrics:**
>   - **Work:** $W = 1000$.
>   - **Critical path:** $T_1 \to T_2 \to T_5 \to T_6 \to T_{10}$ (tied via $T_3$) $\implies$ **Span $D = 700$**.
>   - **Average parallelism:** $W / D = 1000 / 700 \approx 1.43$.
> - **Is 3 threads a good idea? No — 2 threads already achieve the optimal span of 700:**
>   - **2-thread schedule:** `T1` `[0–100]`; Thread A: `T2` `[100–200]`, `T5` `[200–300]`, `T6` `[300–600]`; Thread B: `T3` `[100–200]`, `T4` `[200–250]`, `T7` `[250–300]`, `T8` & `T9` `[300–400]`; finally `T10` `[600–700]`.
>   - Adding a 3rd thread gives **zero** makespan improvement while increasing thread-management overhead and lowering utilization.
> - **OpenMP implementation:**
>   ```c
>   int t[11];
>   #pragma omp parallel shared(t)
>   {
>       #pragma omp single
>       {
>           #pragma omp taskgroup
>           {
>               #pragma omp task depend(out: t[1])                         Task1();
>               #pragma omp task depend(in: t[1]) depend(out: t[2])        Task2();
>               #pragma omp task depend(in: t[1]) depend(out: t[3])        Task3();
>               #pragma omp task depend(in: t[1]) depend(out: t[4])        Task4();
>               #pragma omp task depend(in: t[2], t[3]) depend(out: t[5])  Task5();
>               #pragma omp task depend(in: t[4]) depend(out: t[7])        Task7();
>               #pragma omp task depend(in: t[5]) depend(out: t[6])        Task6();
>               #pragma omp task depend(in: t[7]) depend(out: t[8])        Task8();
>               #pragma omp task depend(in: t[7]) depend(out: t[9])        Task9();
>               #pragma omp task depend(in: t[6], t[8], t[9]) depend(out: t[10]) Task10();
>           }
>       }
>   }
>   ```
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Mapping a weighted DAG onto nested sections—and optimizing it]] · [[OpenMP - Runtime, Tasks and SIMD#Revisiting DAGs cleanly: the 8-task graph with depend]]

### DAG-04 · 9-Task Graph (`2024-07-24-2nd`) — 3 vs. 4 Threads, OpenMP and Zero-Cost Task

Consider the task graph below:
1. Is it better to implement the program with **3 or 4 threads**? (1)
2. Write a corresponding **OpenMP** implementation. (2)
3. If you could optimize **one task** bringing its work to **0** (maintaining the graph structure), which one would yield the best improvement in parallel execution time? (1)

![[2024-07-24-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2024-07-24-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-20-004`, `AAPP-20-005`, `AAPP-20-006` · 2024-07-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **1. 3 vs. 4 threads → **4 threads** (under ideal task costs):**
>   - $W = 1550$; critical path $T_1 \to T_3 \to T_5 \to T_7 \to T_9$ gives **Span $D = 600$** ($\mathcal{P} = 1550/600 \approx 2.58$).
>   - **4 threads** achieve $D = 600$: after `T1` `[0–50]`, run `T2, T3, T4, T8` simultaneously $\implies$ `T5` `[300–350]`, `T7` `[350–550]` (alongside `T6`), `T9` `[550–600]`.
>   - **3 threads** cannot simultaneously satisfy `T8`'s long branch and all three inputs (`T2, T3, T4`) of `T5` in time $\implies$ best non-preemptive makespan is **750** (worse by 150).
> - **2. OpenMP implementation:**
>   ```c
>   int t[10];
>   #pragma omp parallel shared(t)
>   {
>       #pragma omp single
>       {
>           #pragma omp taskgroup
>           {
>               #pragma omp task depend(out: t[1])                              Task1();
>               #pragma omp task depend(in: t[1]) depend(out: t[2])             Task2();
>               #pragma omp task depend(in: t[1]) depend(out: t[3])             Task3();
>               #pragma omp task depend(in: t[1]) depend(out: t[4])             Task4();
>               #pragma omp task depend(in: t[1]) depend(out: t[8])             Task8();
>               #pragma omp task depend(in: t[2], t[3], t[4]) depend(out: t[5]) Task5();
>               #pragma omp task depend(in: t[5]) depend(out: t[6])             Task6();
>               #pragma omp task depend(in: t[5]) depend(out: t[7])             Task7();
>               #pragma omp task depend(in: t[6], t[7], t[8]) depend(out: t[9]) Task9();
>           }
>       }
>   }
>   ```
> - **3. Best single task to reduce to 0:**
>   - Only tasks on the critical path (`T1, T3, T5, T7, T9`) can reduce the span ($D = 600$).
>   - **5-way tie: `T1`, `T3`, `T5`, `T7`, or `T9` all reduce span from 600 to 550 (gain = 50):**
>     - Zeroing `T3` (250→0) drops the `T5` input bottleneck only from 250 to 200 (limited by `T2`/`T4`) $\to 50 + 200 + 50 + 200 + 50 = 550$.
>     - Zeroing `T7` (200→0) makes the `T8` branch critical ($50 + 450 + 50 = 550$).
>     - Zeroing `T1`, `T5`, or `T9` (each weight 50) directly subtracts 50 $\to 550$.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#1. Measuring available parallelism: task DAGs, work, and span]] · [[OpenMP - Runtime, Tasks and SIMD#Revisiting DAGs cleanly: the 8-task graph with depend]]

### DAG-05 · 11-Task Graph (`2025-01-24-2nd`) — Span, Overhead Speedup and OpenMP

Consider the task graph on the source page:
1. Calculate **Span** and **Parallelism**. If **Tasks 0, 2, and 10** represent thread-management overhead, what is the **maximum theoretical speedup** over a sequential implementation? (1)
2. Write a corresponding **OpenMP** implementation. (2)

![[2025-01-24-2nd-p3.png|800]]

*Original source page: [[Tema Esame 2025-01-24-2nd.pdf#page=3|PDF page 3]].*

*Sources: `AAPP-20-008`, `AAPP-20-009` · 2025-01-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **1. Metrics & overhead-adjusted speedup:**
>   - **Total graph Work:** $W = 630$.
>   - **Critical path:** $T_0 \to T_3 \to T_7 \to T_9 \to T_{10} \implies$ **Span $D = 270$**.
>   - **Graph Parallelism:** $\mathcal{P} = W / D = 630 / 270 = 7/3 \approx 2.33$.
>   - **Maximum theoretical speedup over sequential (key exam trap!):**
>     - A sequential implementation does **not** pay thread-management overhead (`T0, T2, T10`, total cost 30), so $T_{\text{seq}} = W_{\text{useful}} = 630 - 30 = 600$.
>     - The parallel execution *must* still pay `T0` and `T10` on its critical path ($T_\infty = 270$).
>     - Therefore $S_{\max} = \frac{W_{\text{useful}}}{D} = \frac{600}{270} = \frac{20}{9} \approx 2.22$ (strictly lower than graph parallelism $2.33$).
> - **2. OpenMP implementation:**
>   ```c
>   int t[11];
>   #pragma omp parallel shared(t)
>   {
>       #pragma omp single
>       {
>           #pragma omp taskgroup
>           {
>               #pragma omp task depend(out: t[0])                                    Task0();
>               #pragma omp task depend(in: t[0]) depend(out: t[1])                   Task1();
>               #pragma omp task depend(in: t[0]) depend(out: t[2])                   Task2();
>               #pragma omp task depend(in: t[0]) depend(out: t[3])                   Task3();
>               #pragma omp task depend(in: t[1]) depend(out: t[4])                   Task4();
>               #pragma omp task depend(in: t[2]) depend(out: t[5])                   Task5();
>               #pragma omp task depend(in: t[2]) depend(out: t[6])                   Task6();
>               #pragma omp task depend(in: t[3]) depend(out: t[7])                   Task7();
>               #pragma omp task depend(in: t[4]) depend(out: t[8])                   Task8();
>               #pragma omp task depend(in: t[7]) depend(out: t[9])                   Task9();
>               #pragma omp task depend(in: t[5], t[6], t[8], t[9]) depend(out: t[10]) Task10();
>           }
>       }
>   }
>   ```
> - **Context:** [[Parallel Programming Foundations#Concurrency is an opportunity; overhead determines its value]] · [[OpenMP - Runtime, Tasks and SIMD#Revisiting DAGs cleanly: the 8-task graph with depend]]

### DAG-06 · 7-Task Equal-Work Graph (`2025-07-04-2nd`) — Critical Path, Parallelism and OpenMP

Consider the task graph below (all tasks contain the same amount of work):
1. Indicate the **critical path** and calculate the **Parallelism**. (1)
2. Write a corresponding **OpenMP** implementation, explaining your choice of work-sharing/tasking construct. (2)

![[2025-07-04-2nd-p3.png|800]]

*Original source page: [[Tema Esame 2025-07-04-2nd.pdf#page=3|PDF page 3]].*

*Sources: `AAPP-20-010`, `AAPP-20-011` · 2025-07-04-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **1. Critical path & Parallelism** (let each task have equal cost $c$):
>   - **Work:** $W = 7c$ (7 tasks).
>   - **Critical path:** $T_1 \to T_3 \to T_6 \to T_5 \to T_7$ (**watch the cross-edge $T_6 \to T_5$!**) $\implies$ **Span $D = 5c$**.
>   - **Parallelism:** $\mathcal{P} = W / D = 7c / 5c = 1.4$.
> - **2. Construct choice & OpenMP implementation:**
>   - **Why `task depend(...)` instead of `sections`:** this is a non-series-parallel DAG (cross-edge $T_6 \to T_5$ means `T5` depends on both `T2` and `T6`, while `T4` only needs `T2`). A single `sections` block cannot express cross-branch dependencies without either nesting or losing concurrency via global barriers.
>   ```c
>   int t[8];
>   #pragma omp parallel shared(t)
>   {
>       #pragma omp single
>       {
>           #pragma omp taskgroup
>           {
>               #pragma omp task depend(out: t[1])                              Task1();
>               #pragma omp task depend(in: t[1]) depend(out: t[2])             Task2();
>               #pragma omp task depend(in: t[1]) depend(out: t[3])             Task3();
>               #pragma omp task depend(in: t[2]) depend(out: t[4])             Task4();
>               #pragma omp task depend(in: t[3]) depend(out: t[6])             Task6();
>               #pragma omp task depend(in: t[2], t[6]) depend(out: t[5])       Task5();
>               #pragma omp task depend(in: t[4], t[5], t[6]) depend(out: t[7]) Task7();
>           }
>       }
>   }
>   ```
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Expressing pipelines and arbitrary DAGs with depend]] · [[OpenMP - Runtime, Tasks and SIMD#Revisiting DAGs cleanly: the 8-task graph with depend]]

### DAG-07 · 7-Task Graph (`2025-12-18-2nd`) — Average Non-Idle Processes and 2 vs. 3 Threads

Given the structure of the parallel algorithm below: what is the **average number of processes that are not idle**? Is it better to run it with **2 or 3 threads**? (1)

![[2025-12-18-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2025-12-18-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-20-012` · 2025-12-18-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Metrics:**
>   - **Work:** $W = 750$.
>   - **Critical path:** $T_1 \to T_2 \to T_5 \to T_7 \implies$ **Span $D = 450$**.
>   - **Average number of non-idle processes** (in an optimal span-attaining run): $W / D = 750 / 450 = 5/3 \approx 1.67$ *(or $W / T_p$ for a specific $p$-thread schedule)*.
> - **2 vs. 3 threads → **3 threads are faster** (ideal makespan 450 vs. 500):**
>   - **3-thread schedule (attains $D = 450$):** `T1` `[0–100]`; `T2` `[100–250]`, `T3` `[100–200]`, `T4` `[100–200]`; `T6` `[200–300]`, `T5` `[250–350]`; `T7` `[350–450]`.
>   - **2-thread schedule (best makespan = 500):** `T1` `[0–100]`; `T2` `[100–250]`, `T3` `[100–200]`, `T4` `[200–300]`; `T5` `[250–350]`, `T6` `[300–400]`; `T7` `[400–500]`.
>   - **Exam lesson:** $\mathcal{P} = 1.67 < 2$ is an *average*, not a peak—width-3 bursts still benefit from 3 threads (ignoring thread overhead).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Average parallelism and the latency–utilization tradeoff]]

### DAG-08 · 11-Task Graph (`2026-9-10-2nd`) — Work, Parallelism and Halving One Task

Consider the task graph below: calculate **Work** and **Parallelism**. If you could optimize **one task** by **halving its computational cost**, which one would you choose to reduce the **span**? Motivate. (2)

![[2026-9-10-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2026-9-10-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-20-013` · 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Metrics:**
>   - **Work:** $W = 200$.
>   - **Two tied critical paths of length 100:** $T_1 \to T_2 \to T_5 \to T_6 \to T_{11}$ and $T_3 \to T_7 \to T_6 \to T_{11} \implies$ **Span $D = 100$**.
>   - **Average parallelism:** $\mathcal{P} = W / D = 200 / 100 = 2$.
> - **Best task to halve → **`T11`** (reduces span from 100 to 90):**
>   - Because **two critical paths tie at 100**, halving a task on only *one* of them (even the largest task `T7`!) leaves the other path at 100 $\to$ **zero span reduction**.
>   - Only tasks shared by **both** critical paths (`T6` and `T11`) can lower the span:
>     - Halving **`T11`** ($30 \to 15$) drops both length-100 paths to **85**; the backup path $T_1 \to T_2 \to T_5 \to T_{10} \to T_9$ (length **90**) then becomes critical $\implies$ new span $= \mathbf{90}$ (gain $= 10$).
>     - Halving **`T6`** only reduces span to **95** (gain $= 5$).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Modeling dependencies before spawning threads]]


---

## OpenMP

### OMP-01 · Target Architecture, Compiler Limitations and Thread Lifespan

- *True or False:* "OpenMP is an API dedicated to the acceleration of applications in distributed-memory environments."
- Are there any **compiler-related limitations** to the use of OpenMP?
- Describe the **multithreading paradigm** used in OpenMP and the **lifespan of threads** with respect to tasks.

*Sources: `AAPP-21-001`, `AAPP-21-005`, `AAPP-21-009` · 2022-02-11-2nd-a/b, 2022-06-09-2nd-a/b, 2022-06-30-2nd-a/b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Distributed-memory claim — False:** OpenMP targets **shared-memory** multi-core CPUs (plus intra-core SIMD and heterogeneous device `target` offloading). A host OpenMP team cannot span separate distributed-memory cluster nodes (use MPI across nodes, optionally hybrid MPI + OpenMP).
> - **Compiler-related limitations:**
>   - Requires a compiler and runtime supporting the needed OpenMP version/features (e.g., task dependencies, SIMD, or GPU offload backends) and explicit enablement (`-fopenmp`).
>   - Without `-fopenmp`, `#pragma omp` directives are silently ignored (serial fallback — incremental parallelism), though `<omp.h>` runtime API calls still require the flag/library.
>   - Loops/regions must obey OpenMP canonical-form and structured-block syntax restrictions.
> - **Multithreading paradigm & thread vs. task lifespan:**
>   - **Fork–join model:** a single primary thread forks a **team** of threads on entering `#pragma omp parallel` and joins at the implicit exit barrier.
>   - **Thread lifespan:** runtimes normally maintain an internal **thread pool** so OS threads persist and are reused across parallel regions (avoiding repeated OS creation/destruction overhead).
>   - **Task lifespan:** explicit `#pragma omp task` units are lightweight work items queued and executed by existing team threads—creating a task does **not** spawn or destroy an OS thread.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]] · [[OpenMP - Runtime, Tasks and SIMD#Incremental parallelism and thread IDs vs. loop indices]] · [[OpenMP - Runtime, Tasks and SIMD#4. Dynamic work and pipelines: tasks, dependencies, and taskloop]]

### OMP-02 · Controlling and Limiting the Number of Threads

- *True or False:* "The maximum number of threads that can be spawned in OpenMP depends on the underlying hardware architecture."
- What is the functionality of `omp_set_num_threads`? What are the other ways to control the number of threads spawned by `#pragma omp parallel`? (1–2)
- List the **factors** that determine the actual number of threads in an OpenMP parallel region. (1)

*Sources: `AAPP-21-004`, `AAPP-21-015`, `AAPP-21-018`, `AAPP-21-035` · 2022-02-11-2nd-a/b, 2022-09-07-2nd-b, 2022-12-22-2nd, 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Hardware-limit claim — False** (as a hard cap equal to physical cores): OpenMP can **oversubscribe** hardware by spawning more software threads than physical cores (though performance plateaus or degrades from contention/context switching once cores saturate).
> - **Three ways to request thread count (precedence from highest to lowest):**
>   1. `num_threads(k)` clause on a specific `#pragma omp parallel` directive (applies to that region only).
>   2. `omp_set_num_threads(k)` runtime API call (sets the default for *subsequent* parallel regions; does **not** resize an already active team).
>   3. `OMP_NUM_THREADS` environment variable (external runtime default, e.g. `OMP_NUM_THREADS=4` or `3,2` for nested levels).
> - **All factors determining the actual team size (query inside with `omp_get_num_threads()`):**
>   - The requested count above, plus any `if(cond)` clause (`false` $\to$ 1-thread team).
>   - **Dynamic adjustment** (`omp_set_dynamic` / `OMP_DYNAMIC`), allowing the runtime to grant fewer threads than requested.
>   - **Nesting & global caps:** `OMP_MAX_ACTIVE_LEVELS` and `OMP_THREAD_LIMIT`.
>   - Available OS/runtime resources (memory/stack limits).
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Querying the runtime and controlling threads externally]] · [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]]

### OMP-03 · Static vs. Dynamic Extent of `omp parallel`

What are the **static** and **dynamic** extents of the `omp parallel` directive?

*Sources: `AAPP-21-013` · 2022-09-07-2nd-b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Static (lexical) extent:** the exact structured block of source code enclosed inside `#pragma omp parallel { ... }` in the source file.
> - **Dynamic extent:** the static extent **plus all functions/routines called** (directly or transitively) while executing that parallel block.
> - **Why it matters:**
>   - Helper functions invoked from inside a parallel region execute concurrently on every thread in the team—even though no `#pragma omp` appears in their function body—so they must be **thread-safe** (watch `static`/global variables).
>   - Orphaned work-sharing directives (`#pragma omp for`, `critical`, `barrier`) placed inside called functions bind dynamically to the enclosing parallel region.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]]

### OMP-04 · Nested Parallelism in OpenMP

- Explain what is meant by **nested parallelism** and how it can be implemented in OpenMP. (2)
- Is it generally a good practice?

*Sources: `AAPP-21-008`, `AAPP-21-021` · 2022-06-09-2nd-a/b, 2023-06-19-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Definition:** encountering a `#pragma omp parallel` region *inside* another active `parallel` region, so each outer thread becomes thread `0` of its own inner team (e.g., outer `num_threads(3)` + inner `num_threads(2)` = **$3 \times 2 = 6$ active threads**, with thread IDs resetting to `0` in each inner team).
> - **How to enable/control:** disabled/serialized to 1 level by default in many runtimes; enable with `OMP_MAX_ACTIVE_LEVELS` / `omp_set_max_active_levels(k)` and optionally `OMP_NUM_THREADS=3,2` (`omp_set_nested` / `OMP_NESTED` are deprecated in OpenMP 5.2).
> - **Is it generally good practice? Usually no (use with caution):**
>   - **Pros:** matches genuinely hierarchical algorithms (e.g. coarse DAG branches whose internals also need parallelism).
>   - **Cons:** easily causes **oversubscription** (exponentially multiplying threads), repeated inner team-creation overhead, and poor load balance across sub-teams.
>   - **Preferred alternatives:** a single flat team using `#pragma omp task` (with `depend`) or `#pragma omp parallel for collapse(2)` when applicable.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Nested parallel regions: how teams multiply and IDs reset]]

### OMP-05 · Work-Sharing Constructs and Plain `for` Loop Inside a Parallel Region

- What are **Work-Sharing constructs** in OpenMP? Describe their use and the conditions required for them to effectively parallelize a task. (2)
- Within a parallel OpenMP section/region, there is only a **plain `for` loop**. What would happen if we didn't use the `omp for` construct? (1)

*Sources: `AAPP-21-006`, `AAPP-21-023`, `AAPP-21-054` · 2022-06-09-2nd-a/b, 2023-07-11-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **What Work-Sharing constructs do:** divide work across an **already existing team** (they do **not** create threads on their own unless combined with `parallel`, e.g. `parallel for`):
>   - **`for`** (Fortran `do`): partitions canonical loop iterations across team threads.
>   - **`sections` / `section`**: assigns a fixed set of independent structured blocks, each executed once by one thread.
>   - **`single`**: executes a block once on one arbitrary thread (others skip and wait at its implicit exit barrier unless `nowait`).
> - **Conditions for effective parallelization:**
>   - Iterations/blocks must be independent (or properly handle reductions/synchronization).
>   - Enough coarse work per thread to amortize fork/barrier/scheduling overhead; balanced workload.
>   - All team threads must encounter work-sharing constructs in the same consistent order.
> - **Plain `for` loop without `omp for`:**
>   - Inside `#pragma omp parallel { for (...) }`: **every thread executes the entire loop redundantly** $\to$ duplicated work and **data races** on shared writes!
>   - *(Literal note: inside one `#pragma omp section` block, only the single thread assigned to that section runs the loop serially.)*
> - **Context:** [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]]

### OMP-06 · `single` vs. `master` (`masked`) Directives

- What is the use of the `omp single` directive? (1)
- List similarities and differences between a **`single`** and a **`master`** region in OpenMP. (1)

*Sources: `AAPP-21-017`, `AAPP-21-032` · 2022-12-22-2nd, 2025-02-14-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Similarity:** both execute a structured block **exactly once** inside an enclosing `#pragma omp parallel` region (useful for initialization, I/O, or spawning tasks); neither creates a new team.
> - **Key differences:**
>
>   | Property | `#pragma omp single` | `#pragma omp master` *(modern: `masked`)* |
>   | --- | --- | --- |
>   | **Which thread runs it?** | **Any** one thread (typically the first to arrive) | **Only thread `0`** (the primary thread) |
>   | **Implicit exit barrier?** | **Yes** (removable with `nowait`) | **No** implicit entry or exit barrier |
>   | **Implied `flush`?** | Yes at exit (unless `nowait`) | No |
>   | **Typical use** | Spawning tasks, one-time init where any thread suffices | Thread-0-only calls (e.g., `MPI_THREAD_FUNNELED` communication) |
>
> - **Context:** [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]] · [[OpenMP - Foundations and POSIX Threads#7. Shared visibility and OpenMP's relaxed memory model]]

### OMP-07 · Barriers (Implicit vs. Explicit and `nowait`)

- Is it possible and/or mandatory to define barriers in OpenMP?
- *True or False:* "It is always necessary to place an explicit barrier at the end of an OpenMP work-sharing construct." Explain. (1)

*Sources: `AAPP-21-012`, `AAPP-21-034` · 2022-06-30-2nd-a/b, 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Possible:** yes, via `#pragma omp barrier` inside a valid parallel region (every thread in the team must encounter it, or the program deadlocks).
> - **Mandatory / always necessary? False!**
>   - OpenMP already places an **implicit barrier** (plus memory flush) at the end of `parallel`, `for`, `sections`, and `single` constructs.
>   - Adding an explicit `#pragma omp barrier` right after a work-sharing construct is redundant unless you previously stripped the implicit barrier with `nowait` (or used `master`, which has no implicit barrier).
>   - Use `nowait` only when subsequent code has **no** data dependence on the work-sharing construct's outputs.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]]

### OMP-08 · Loop Scheduling (`static`, `dynamic`, `guided`) Tradeoffs

- Can the programmer control the distribution of parallel loop iterations across threads in `omp for`? How?
- Explain the differences, pros/cons, and tradeoffs between **`static`** and **`dynamic`** scheduling policies in `#pragma omp for` (and mention `guided`). (1–2)

*Sources: `AAPP-21-014`, `AAPP-21-022`, `AAPP-21-027`, `AAPP-21-037`, `AAPP-21-042`, `AAPP-21-055` · 2022-09-07-2nd-b, 2023-06-19-2nd, 2024-02-16-2nd, 2025-09-05-2nd, 2026-1-22-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Mechanism:** attach `schedule(kind[, chunk])` to `#pragma omp for` (or `parallel for`). *(Scheduling only controls load distribution—it never fixes loop-carried dependences.)*
> - **Comparison:**
>
>   | Policy | How iterations are assigned | Pros | Cons / Best fit |
>   | --- | --- | --- | --- |
>   | **`static`** *(default)* | Contiguous ~equal blocks upfront; `static, c` assigns chunks of size `c` round-robin | **Lowest runtime overhead** (zero queue sync), best cache locality, predictable ownership | **Poor load balance** if iteration costs vary (use `static, c` for regular skew like triangular loops) |
>   | **`dynamic, c`** | Runtime work queue hands out chunks of size `c` (default `1`) as threads finish | **Excellent load balance** for irregular/unpredictable iteration costs | **Higher scheduling/sync overhead** and weaker cache locality (tune `c` large enough to amortize queue locks) |
>   | **`guided, c`** | **Dynamic** request-based with exponentially shrinking chunks down to min `c` | Starts coarse (low overhead) and finishes fine (good tail balance) | Slight dynamic overhead; weak if heavy iterations cluster at the very beginning |
>
> - *(Also available: `schedule(runtime)` reads `OMP_SCHEDULE` env var; `schedule(auto)` leaves choice to compiler/runtime.)*
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Loop scheduling: balancing overhead against uneven work]]

### OMP-09 · Data-Sharing Clauses (`shared`, `private`, `firstprivate`, `default`)

- How is variable visibility/data-sharing managed in OpenMP? Describe `private`, `shared`, `firstprivate`, and `default`. (1–2)
- Specifically: what happens when a variable is declared as **`firstprivate`** in an OpenMP pragma? (1)

*Sources: `AAPP-21-002`, `AAPP-21-010`, `AAPP-21-020`, `AAPP-21-029` · 2022-02-11-2nd-a/b, 2022-06-30-2nd-a/b, 2023-02-14-2nd, 2024-06-26-2nd, 2025-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **`shared(x)`:** all threads reference the **same single memory location** (default for outer variables and heap data). Does **not** provide synchronization or prevent races!
> - **`private(x)`:** each thread gets its own **uninitialized** local copy; modifications never affect the original variable (which stays unchanged after the region). Loop induction variables and variables declared *inside* the parallel block are automatically private.
> - **`firstprivate(x)`:** like `private(x)`, **except** each private copy is **initialized from the original value of `x` at the moment the construct/task is encountered**.
>   - Updates to the private copy remain local (not written back).
>   - **Pointer caveat (shallow copy):** `firstprivate(ptr)` copies the *address*, not the pointed-to array/object (crucial in `#pragma omp task firstprivate(p)` for linked lists—don't free the underlying node early!).
> - **`default(none)` / `default(shared)`:** `default(none)` forces the programmer to explicitly classify every non-predetermined variable (best practice to catch accidental sharing/races at compile time); `default(shared)` makes eligible outer variables shared.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#6. OpenMP synchronization and data-sharing scopes]]

### OMP-10 · Code Debugging: `default(none)` Scoping Error

What error will arise compiling the following code snippet? (1.5)

```c
#pragma omp parallel for private(x) reduction(+:sum) default(none)
for (i=1; i<=num_steps; i++) {
    x = (i - 0.5) * step;
    sum = sum + 4.0 / (1.0 + x * x);
}
```

*Sources: `AAPP-23-028` (relocated from MPI section) · 2024-06-26-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Compile error:** **`num_steps` and `step` have no data-sharing attribute** specified under `default(none)`!
> - **Why the other variables are fine:**
>   - `x` is explicitly `private(x)`.
>   - `sum` is explicitly covered by `reduction(+:sum)`.
>   - `i` is the associated `for`-loop induction variable, which is **predetermined private** by OpenMP.
> - **Fix:** add `shared(num_steps, step)` (or `firstprivate(num_steps, step)`):
>   ```c
>   #pragma omp parallel for private(x) reduction(+:sum) default(none) shared(num_steps, step)
>   ```
> - **Context:** [[OpenMP - Foundations and POSIX Threads#6. OpenMP synchronization and data-sharing scopes]] · [[OpenMP - Runtime, Tasks and SIMD#Fixing false sharing cleanly with reduction]]

### OMP-11 · Code Debugging: `private(offset)` Bug

What is the parallelization issue within the following code fragment that aims to initialize an array? Explain. (2)

```c
int offset = 5;
int result[N];
#pragma omp parallel for default(shared) private(offset)
for (int i = 0; i < N; i++) {
    result[i] = i + offset;
}
```

*Sources: `AAPP-21-046` · 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Bug:** `private(offset)` gives each thread an **uninitialized** local copy of `offset` — it does **not** inherit the value `5`! Reading `offset` produces garbage / undefined behavior.
> - **Fix:**
>   - Replace `private(offset)` with **`firstprivate(offset)`** (copies `5` into each thread's local variable), **or**
>   - Simply **remove `private(offset)`** and leave `offset` **`shared`** (it is read-only inside the loop, so concurrent reads are completely safe).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#6. OpenMP synchronization and data-sharing scopes]]

### OMP-12 · Code Debugging: Monte Carlo $\pi$ Code Fragment

What are the parallelization (and logic) issues within the following Monte Carlo $\pi$ code fragment? (2)

```c
float pi = 0;
#pragma omp parallel default(shared) {
    unsigned int seed = 0;
    #pragma omp for firstprivate(seed) reduction(+:pi) {
        for (int i = 0; i < 100; ++i) {
            const float x = (rand_r(&seed)) / (float) RAND_MAX;
            const float y = (rand_r(&seed)) / (float) RAND_MAX;
            if (x*x + y*y) pi += 1;
        }
    }
}
pi = 4 * pi / 100;
```

*Sources: `AAPP-21-043` · 2026-1-22-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **1. OpenMP scoping violation (`firstprivate(seed)`):** `seed` is declared *inside* `#pragma omp parallel`, so it is already private to the enclosing parallel region — listing it in `firstprivate(seed)` on the nested `#pragma omp for` is illegal in OpenMP (and unnecessary).
> - **2. Identical RNG seeds across threads (statistical bug):** every thread initializes `seed = 0`, so every thread generates the **exact same sequence** of `(x, y)` points instead of independent random samples! Fix: seed differently per thread (e.g., `seed = base_seed + omp_get_thread_num()` or a counter-based/stream-splitting RNG).
> - **3. Syntax errors:** in C, `#pragma omp ...` must be on its own line before `{` (not `{` on the pragma line), and `#pragma omp for` binds directly to the `for` statement, not an extra `{ ... }` wrapper.
> - **4. Math/logic bug:** `if (x*x + y*y)` checks `!= 0` instead of inside the unit circle — must be **`if (x*x + y*y <= 1.0f)`**!
> - **Corrected outline:**
>   ```c
>   int hits = 0;
>   #pragma omp parallel reduction(+:hits)
>   {
>       unsigned int seed = 12345u + (unsigned)omp_get_thread_num();
>       #pragma omp for
>       for (int i = 0; i < 100; ++i) {
>           float x = rand_r(&seed) / (float)RAND_MAX;
>           float y = rand_r(&seed) / (float)RAND_MAX;
>           if (x*x + y*y <= 1.0f) ++hits;
>       }
>   }
>   float pi = 4.0f * hits / 100.0f;
>   ```
> - **Context:** [[OpenMP - Foundations and POSIX Threads#6. OpenMP synchronization and data-sharing scopes]] · [[OpenMP - Foundations and POSIX Threads#Applying Pthreads to three canonical parallel patterns]]

### OMP-13 · Shared-Memory Synchronization, Relaxed Memory Model and `omp critical`

- Why is **synchronization** necessary in the shared-memory model? (1)
- What does it mean that OpenMP has a **relaxed memory model**? (1)
- What is the use of the **`omp critical`** directive? (1)

*Sources: `AAPP-21-019`, `AAPP-21-026`, `AAPP-21-045` · 2023-01-17-2nd, 2024-02-16-2nd, 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Why synchronization is necessary:** threads share memory; concurrent unsynchronized accesses where $\ge 1$ is a write cause **data races** (lost updates like `s += 3; s += 4`, torn reads, undefined behavior). Declaring a variable `shared` does **not** protect it.
> - **OpenMP's relaxed memory model:**
>   - Threads may keep **temporary views** of shared variables (registers, store buffers, compiler caching/reordering) rather than guaranteeing one global sequentially consistent order for unsynchronized accesses.
>   - *Lecture example:* `x = y = 0`; T0 runs `x = 1; if (y == 0) call();`, T1 runs `y = 1; if (x == 0) call();` — under relaxed ordering, *both* threads can read `0` and enter `call()`.
>   - Visibility and ordering are guaranteed only via proper synchronization (`barrier`, `critical`, `atomic`, locks, task dependencies), which carry implied **`flush`** operations (note: bare `flush` or `volatile` does not fix a data race).
> - **Use of `#pragma omp critical[(name)]`:**
>   - Enforces **mutual exclusion**: at most one thread at a time executes any critical block with the same `name` (unnamed critical blocks all share one global lock).
>   - Use for compound updates to shared data structures (unlike `atomic`, which only protects a single simple scalar update); keep blocks short to avoid serializing the team.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#7. Shared visibility and OpenMP's relaxed memory model]] · [[OpenMP - Foundations and POSIX Threads#Picking the lightest correct synchronization construct]]

### OMP-14 · Reductions (`reduction(+:sum)`) and Map–Reduce vs. Atomics

- Is it possible to perform a reduction over a single variable in OpenMP? Describe in detail the effects of `#pragma omp parallel for reduction(+:sum)`. (2)
- A program applies an independent operation to every array element, then combines all processed values into one scalar. How should you structure this in OpenMP, and what correctness/performance problems arise if using **`atomic`** primitives instead? (2)

*Sources: `AAPP-21-016`, `AAPP-21-038`, `AAPP-21-049` · 2022-09-07-2nd-b, 2025-09-05-2nd, 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Effects of `#pragma omp parallel for reduction(+:sum)`:**
>   1. Forks a team of threads and partitions the loop iterations across them.
>   2. Creates a **private copy** of `sum` per thread, initialized to the operator's **identity** (`0` for `+`, `1` for `*`).
>   3. Each thread accumulates locally with zero lock contention and **zero false sharing**.
>   4. At the implicit end barrier, the runtime combines all private partial sums with the **original value** of `sum` (e.g. via a tree reduction).
>   - *Caveat:* floating-point addition is not strictly associative, so rounding may vary slightly with thread count; signed integer overflow must remain absent.
> - **Structuring Map $\to$ Reduce in OpenMP:**
>   - **Best:** fuse both phases into a single `#pragma omp parallel for reduction(op:res)` (`res += f(a[i])`) — eliminates the intermediate array, extra memory pass, and phase barrier.
> - **Problems with using `#pragma omp atomic` per iteration instead:**
>   - **Performance (severe contention):** every thread repeatedly fights over the **same single cache line** holding `res`, serializing hardware execution (false/true sharing cache-line ping-pong).
>   - **Correctness limits:** `atomic` only protects one simple scalar memory update — it does **not** protect hidden shared state inside `f`, cannot express complex multi-statement reductions, and does not provide a phase barrier if the two phases are kept separate.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Fixing false sharing cleanly with reduction]] · [[OpenMP - Foundations and POSIX Threads#Picking the lightest correct synchronization construct]]

### OMP-15 · Implementing Map in OpenMP

Write short pseudocode showing how the **Map** parallel pattern can be implemented in OpenMP. (2)

*Sources: `AAPP-21-028` · 2024-06-26-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Code (assuming pure/thread-safe `f` and non-aliasing `x, y`):**
>   ```c
>   #pragma omp parallel for default(none) shared(x, y, n)
>   for (int i = 0; i < n; ++i) {
>       y[i] = f(x[i]);
>   }
>   ```
> - **Key details:**
>   - Loop index `i` is automatically private; `x` is safely read concurrently; each iteration writes its own disjoint `y[i]`.
>   - Add `schedule(static)` for uniform `f` (or `dynamic`/`guided` if `f` has uneven cost) and optionally `simd` (`parallel for simd`) for intra-core vectorization.
> - **Context:** [[Parallel Patterns - Dependencies and Map#Apply map to SAXPY]] · [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]]

### OMP-16 · `sections` vs. `task` (and Multi-Phase Static + Recursive Completion)

- What is `#pragma omp sections` used for? When is it preferable to tasking? (1)
- When should you use `#pragma omp task`? Can `sections` replace `task`? (Provide a counterexample if no.) (1)
- A program has **3 independent compile-time-known stages**, followed by a **recursive computation** creating an unknown number of irregular subproblems. Choose between `sections` and `task` for each phase (scheduling, load balancing, synchronization) and name the construct ensuring all generated work finishes before continuing. (2)

*Sources: `AAPP-21-011`, `AAPP-21-041`, `AAPP-21-047`, `AAPP-21-053` · 2022-06-30-2nd-a/b, 2026-1-22-2nd, 2026-6-11-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **`#pragma omp sections`:** distributes a **small, fixed, compile-time-known** list of heterogeneous independent blocks (`#pragma omp section`) across an existing team; each runs once, with an **implicit exit barrier** (unless `nowait`).
>   - *Prefer `sections` when:* you have a few static coarse tasks (like the **3 compile-time-known stages** in Phase 1) — clean, low overhead, no task-queue bookkeeping.
> - **`#pragma omp task`:** dynamically spawns lightweight work units into a runtime pool executed by existing team threads.
>   - *Prefer `task` when:* the number/shape of jobs is **unknown at compile time**, recursive, or highly irregular (linked lists, tree traversal, divide-and-conquer, arbitrary DAGs with `depend`).
> - **Can `sections` replace `task`? No (not cleanly/generally):**
>   - *Counterexample:* walking a singly linked list of unknown length or recursive traversal of an arbitrary-depth binary tree — `sections` has a fixed number of textual blocks and cannot dynamically emit tasks per node inside one team (attempting nested `parallel sections` spawns nested teams and causes oversubscription/huge overhead).
> - **Two-phase design & completion construct:**
>   - **Phase 1 (3 fixed stages):** `#pragma omp sections` inside `#pragma omp parallel` (implicit exit barrier guarantees all 3 stages finish before Phase 2).
>   - **Phase 2 (recursive irregular subproblems):** `#pragma omp single` launches the root call, spawning `#pragma omp task` for subproblems (dynamically load-balanced across idle team threads).
>   - **Completion construct:** wrap the Phase 2 launch in **`#pragma omp taskgroup`** (waits for *all* generated tasks **and all nested descendants**; note `#pragma omp taskwait` only waits for *direct children*, so it covers a whole recursive tree only if placed at every recursive level).
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#4. Dynamic work and pipelines: tasks, dependencies, and taskloop]] · [[OpenMP - Runtime, Tasks and SIMD#Controlling task completion: taskwait vs. taskgroup]]

### OMP-17 · Task Dependencies (`#pragma omp task depend(in: status[i])`)

Describe the effects of the following pragma: (2)

```c
#pragma omp task depend(in: status[i])
```

*Sources: `AAPP-21-036` · 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Creates an explicit OpenMP task** that declares an **`in` (read) dependence** on the **memory address** of `status[i]`.
> - **Execution ordering:** the runtime prevents this task from starting until every **previously generated sibling task** with a matching `depend(out: status[i])` or `depend(inout: status[i])` has completed (multiple `depend(in: ...)` tasks on the same address *can* run concurrently with each other).
> - **Common misconception:** it does **not** inspect or wait for the *numerical value* of `status[i]` to become nonzero—`status[i]` is used strictly as a **storage-location token** (and implies a memory flush along the edge).
> - **Practical rules:** matching producer/consumer tasks must be siblings in the same task scope, `status` must remain alive until completion, and `i` should be captured safely (e.g. `firstprivate(i)`) if referenced in the body.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Expressing pipelines and arbitrary DAGs with depend]]

### OMP-18 · Parallelizing Dynamic Structures: Unbalanced Tree, Linked List and BFS

- How can searching an element in an **(unbalanced) binary tree** be accelerated with OpenMP?
- How do you parallelize searching a **linked list of unknown length** using OpenMP?
- Which OpenMP construct would you use to parallelize a **Breadth-First Search (BFS)** on a graph, and why? (1)

*Sources: `AAPP-21-003`, `AAPP-21-007`, `AAPP-21-044` · 2022-02-11-2nd-a/b, 2022-06-09-2nd-a/b, 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Unbalanced binary tree search:**
>   - If **unordered** (must visit both subtrees): `#pragma omp parallel` + `#pragma omp single` + recursive `#pragma omp task firstprivate(node)` for left/right children, with a depth/size cutoff, synchronized `found` flag, and optional `#pragma omp cancel taskgroup` to stop early. *(Note: a degenerate chain still has span $\Theta(n)$.)*
>   - **Trap:** if it is an **ordered BST**, lookup follows only *one* comparison-selected path — spawning tasks on both branches wastes work instead of accelerating it!
> - **Linked list of unknown length:**
>   - Not a canonical counted `for` loop, so `omp for` cannot be applied directly.
>   - **Course idiom:** `#pragma omp parallel` + `#pragma omp single` walks `for (p = head; p; p = p->next)` spawning `#pragma omp task firstprivate(p) { check(p); }`. Waiting threads at `single`'s implicit barrier immediately steal and run queued tasks. *(Batch multiple nodes per task if per-node work is tiny, since pointer chasing is serial; alternatively copy node pointers into an array first, then `omp for`.)*
> - **Graph BFS (level-synchronous):**
>   - Process **one frontier level at a time** so shortest-path level order is preserved!
>   - Use **`#pragma omp for schedule(dynamic)`** (or `guided`) over the current frontier array (or tasks if vertex degrees are hugely skewed), claim unvisited neighbors atomically (`atomic capture` / CAS) to avoid duplicates, build thread-local next-frontier buffers, and **barrier** before advancing to the next level. *(Naive recursive tasks without level barriers become parallel DFS, not BFS.)*
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#4. Dynamic work and pipelines: tasks, dependencies, and taskloop]]

### OMP-19 · Code Exercise: Parallelizing Recursive Tree DFS Printing

Consider the C snippet below that prints all elements in a binary tree (output line order does not matter):

```c
typedef struct node {
    int value;
    struct node *left;
    struct node *right;
} node;

void dfs(node *root) {
    if (root == NULL) return;
    printf("%d\n", root->value);
    dfs(root->left);
    dfs(root->right);
}

Int main() {
    node root;
    // initialize the tree (code omitted)
    dfs(&root);
}
```

1. Why can't we use `#pragma omp sections` to parallelize this code? (1)
2. Which OpenMP construct is suitable instead? (1)
3. Show the exact OpenMP pragmas and where to place them. (2)

*Sources: `AAPP-21-050`, `AAPP-21-051`, `AAPP-21-052` · 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **1. Why `sections` fails here:** `sections` requires a fixed, compile-time-known set of blocks and cannot dynamically generate an arbitrary recursive tree of subproblems inside one team (attempting nested `parallel sections` spawns new teams at every node $\to$ massive overhead/oversubscription).
> - **2. Suitable construct:** **`#pragma omp task`** (task-generating construct inside a single `parallel` + `single` region; technically distinct from static work-sharing `for`/`sections`).
> - **3. Exact OpenMP decoration** *(also note printed typo `Int main()` $\to$ `int main()`)*:
>   ```c
>   void dfs(node *root) {
>       if (root == NULL) return;
>       printf("%d\n", root->value); // order doesn't matter; guard if non-thread-safe I/O
>       #pragma omp task firstprivate(root)
>       dfs(root->left);
>       #pragma omp task firstprivate(root)
>       dfs(root->right);
>       #pragma omp taskwait         // optional if outer taskgroup handles completion
>   }
>
>   int main(void) {
>       node root;
>       // initialize tree
>       #pragma omp parallel
>       {
>           #pragma omp single
>           {
>               #pragma omp taskgroup
>               dfs(&root);
>           }
>       }
>   }
>   ```
> - **Notes:** `firstprivate(root)` preserves the pointer value; the tree must stay alive/immutable until completion; in production add a depth cutoff to avoid tiny-task overhead.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#4. Dynamic work and pipelines: tasks, dependencies, and taskloop]] · [[OpenMP - Runtime, Tasks and SIMD#Controlling task completion: taskwait vs. taskgroup]]

### OMP-20 · Cooperative ("Best-Effort") Cancellation (`cancel` and `cancellation point`)

- Why is cancellation in OpenMP described as **"best-effort"** cancellation? (1.5)
- When should you use `#pragma omp cancel <construct>`, and why do you also need `#pragma omp cancellation point <construct>`? (2)

*Sources: `AAPP-21-030`, `AAPP-21-040` · 2024-06-26-2nd, 2025-12-18-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **When to use `#pragma omp cancel <construct>`** (`for`, `sections`, `parallel`, or `taskgroup`): when remaining work is no longer needed—e.g. a parallel search finds its target early (must be enabled at runtime via **`OMP_CANCELLATION=true`**).
> - **Why it is "best-effort" (cooperative, not preemptive):**
>   - OpenMP refuses to violently kill OS threads mid-instruction (which could leave mutexes locked or memory corrupted).
>   - `cancel` only raises a **cancellation flag** and immediately exits the calling thread to the end of the construct; **already executed side effects are NOT rolled back**, and `reduction`/`lastprivate` values become undefined.
> - **Why `#pragma omp cancellation point <construct>` is needed:**
>   - Peer threads only notice cancellation when they reach an **explicit `cancellation point`** or an **implicit/explicit barrier** (or another `cancel`).
>   - Without explicit `cancellation point`s inside long loops/workloads, peer threads keep running until the end of the region, wasting work.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Stopping early: cooperative cancellation]]

### OMP-21 · Cancellation Timeline Diagram (`2024-01-26-2nd`)

Describe how each thread in the diagram below behaves at runtime as it encounters points marked **1** (`#pragma omp cancel`) and **2** (`#pragma omp cancellation point`). (2)

![[2024-01-26-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2024-01-26-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-21-025` · 2024-01-26-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume `OMP_CANCELLATION=true` and all directives target the same enclosing cancellable construct.)*
> - **Thread 1:** reaches the earliest **point 1** (`cancel`) $\to$ activates cancellation and **exits immediately** to the end of the region (never reaches its later point 2).
> - **Thread 3:** continues until its **point 1** (`cancel`), sees/triggers cancellation, and **exits there** (never reaches its later point 2).
> - **Threads 2 and 4:** reach their **point 2** (`cancellation point`) *after* Thread 1 activated cancellation $\to$ detect the active flag and **exit immediately** there (never reach their later point 1).
> - **If `OMP_CANCELLATION` is disabled (`false`, default):** all 1s and 2s are ignored and every thread runs to normal completion.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Stopping early: cooperative cancellation]]

### OMP-22 · Cancellation Timeline Diagram (`2025-02-14-2nd`)

Describe how each thread in the diagram below behaves at runtime as it encounters points marked **1** (`#pragma omp cancel`) and **2** (`#pragma omp cancellation point`). (2)

![[2025-02-14-2nd-p3.png|800]]

*Original source page: [[Tema Esame 2025-02-14-2nd.pdf#page=3|PDF page 3]].*

*Sources: `AAPP-21-033` · 2025-02-14-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Assume `OMP_CANCELLATION=true` and all directives target the same enclosing cancellable construct.)*
> - **Threads 2 and 4 (first encounter):** pass their **point 2** (`cancellation point`) *before* anyone has triggered `cancel` $\to$ flag is false, so **they continue executing** (cancellation is not retroactive).
> - **Thread 1:** reaches **point 1** (`cancel`) $\to$ activates cancellation and **exits immediately**.
> - **Thread 3:** reaches its **point 2** (`cancellation point`) *after* Thread 1 activated cancellation $\to$ detects it and **exits immediately**.
> - **Threads 2 and 4 (later encounter):** continue until reaching their own **point 1**, where they see cancellation is active and **exit there**.
> - **If `OMP_CANCELLATION=false`:** all threads ignore points 1 and 2 and complete normally.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Stopping early: cooperative cancellation]]

### OMP-23 · OpenMP SIMD (`#pragma omp simd`, Multi-Core + SIMD and `schedule(simd:static, 5)`)

- Describe the **`simd`** directive in OpenMP. (2)
- Provide an example of how OpenMP exploits **both multi-core parallelism and intra-core data parallelism**. (1)
- Describe the effect of `#pragma omp for simd schedule(simd:static, 5)`. (2)

*Sources: `AAPP-21-024`, `AAPP-21-031`, `AAPP-21-039` · 2023-09-11-2nd, 2024-09-05-2nd, 2025-12-18-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **`#pragma omp simd`:** instructs the compiler to execute loop iterations concurrently across **intra-core SIMD vector lanes** (without spawning OS threads). Shifts dependence/aliasing safety responsibility onto the programmer (overrides conservative compiler refusal; supports `safelen(k)` for bounded ascending anti-dependences like `a[i] = b[i] + a[i+17]`, `simdlen(L)`, `reduction`, and `declare simd` for helper functions).
> - **Multi-core + intra-core SIMD example:** combine `#pragma omp parallel for simd` — threads split chunks across CPU cores while each core vectorizes its chunk:
>   ```c
>   #pragma omp parallel for simd reduction(+:sum)
>   for (int i = 0; i < N; i++)
>       sum += a[i] * a[i];
>   ```
> - **Effect of `#pragma omp for simd schedule(simd:static, 5)`:**
>   - Distributes loop iterations across an **already existing team** (does not create a team on its own) and vectorizes each thread's assigned chunks.
>   - `static, 5` requests round-robin static chunks of 5, **but** the **`simd:` modifier** rounds interior chunk sizes up to a multiple of the implementation's SIMD width $L$: **$\lceil 5 / L \rceil \cdot L$** (e.g., if $L = 4$, chunks become **8** iterations instead of 5; first/last chunks may differ for alignment/tail).
>   - **Purpose:** keeps thread chunk boundaries aligned to SIMD width $L$, eliminating unaligned scalar prologue/epilogue tails on every thread.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#5. Exploiting intra-core vector units: OpenMP SIMD]] · [[OpenMP - Runtime, Tasks and SIMD#Combining threads and SIMD—and eliminating unaligned leftovers]]

### OMP-24 · Code Exercise: Multi-Core + 256-bit SIMD Reduction (`2026-6-11-2nd`)

Based on the two-socket, multi-core, 256-bit SIMD architecture illustrated below, how would you parallelize the following code snippet using OpenMP pragmas? (2)

```c
float a[N], b[N]; // initialization of a and b is omitted
float c = 0.0f;
for (int i = 0; i < N; i++) {
    c += (a[i] + b[i]) * (a[i] + b[i]) + a[i] * 3.0f;
}
```

![[2026-6-11-2nd-p4.png|800]]

*Original source page: [[Tema Esame 2026-6-11-2nd.pdf#page=4|PDF page 4]].*

*Sources: `AAPP-21-048` · 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **OpenMP solution (multi-core threads + intra-core 256-bit SIMD + race-free scalar reduction):**
>   ```c
>   #pragma omp parallel for simd reduction(+:c) schedule(simd:static)
>   for (int i = 0; i < N; i++) {
>       float t = a[i] + b[i];
>       c += t * t + a[i] * 3.0f;
>   }
>   ```
> - **Why each piece matters:**
>   - `parallel for`: distributes uniform-cost iterations across cores on both sockets.
>   - `simd` + `schedule(simd:static)`: exploits the **256-bit vector units** (**8 × 32-bit `float`s** per vector op) with SIMD-aligned contiguous chunks.
>   - `reduction(+:c)`: eliminates races and false sharing on `c` via private vector/thread accumulators combined at the end (note FP rounding may differ slightly from sequential order).
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Combining threads and SIMD—and eliminating unaligned leftovers]] · [[OpenMP - Runtime, Tasks and SIMD#Fixing false sharing cleanly with reduction]]

---

## Pthreads and shared-memory synchronization

### PTH-01 · Passing Arguments and Returning Results in Pthreads

- When a new thread is spawned and assigned a routine, is it possible to **automatically** pass arguments to that routine?
- How can a thread **communicate the result** of its computation after completing its routine?

*Sources: `AAPP-22-001`, `AAPP-22-005` · 2022-02-11-2nd-a/b, 2022-06-30-2nd-a/b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Passing arguments — NOT automatic (explicit single `void *`):**
>   - `pthread_create(&tid, attr, start_routine, void *arg)` passes **one explicit `void *` pointer** to `void *start_routine(void *)` (local variables are never captured automatically).
>   - For multiple inputs, pack them into a `struct` and pass its address.
>   - **Classic bug:** never pass `&i` of a changing loop variable (race!). Allocate a persistent per-thread array/struct that outlives the thread's read.
> - **Returning results:**
>   - **Option 1 (`pthread_join`):** a joinable worker returns a `void *` (or calls `pthread_exit(ptr)`), and another thread retrieves it via `pthread_join(tid, &res)`. **Lifetime rule:** the pointed-to data must live on the **heap** or caller-owned memory—**never** return a pointer to the worker's local stack!
>   - **Option 2 (shared output buffer):** write into a caller-allocated slot passed inside `arg`, synchronized via `pthread_join` (or mutex/condvar/barrier for detached threads).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Creating threads and passing safe arguments]] · [[OpenMP - Foundations and POSIX Threads#3. Explicit threading with POSIX Threads (Pthreads)]]

### PTH-02 · Joinable vs. Detached Threads and Synchronization

- What is the difference between **joinable** and **detached** threads in Pthreads? (1–2)
- Can **detached** threads' execution still be synchronized with other threads? (2)

*Sources: `AAPP-22-006`, `AAPP-22-011`, `AAPP-22-014` · 2022-06-30-2nd-a/b, 2023-02-14-2nd, 2024-01-26-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Joinable thread (default):** retains its exit status and OS bookkeeping resources after terminating until another thread calls `pthread_join(tid, &ret)` (failing to join leaks resources). Allows waiting for termination and retrieving the `void *` result.
> - **Detached thread** (`PTHREAD_CREATE_DETACHED` or `pthread_detach(tid)`): automatically reclaims its OS resources upon termination; **cannot** be passed to `pthread_join`.
> - **Can detached threads be synchronized? Yes!** Detachment only disables `pthread_join`—detached threads still share the process address space and freely synchronize via **mutexes, condition variables, barriers, and semaphores/atomics** (and still terminate if the whole process exits).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#3. Explicit threading with POSIX Threads (Pthreads)]]

### PTH-03 · Letting Spawned Threads Finish When `main()` Exits

Which Pthreads API call is needed to ensure that spawned threads can finish their execution after `main()` ends? (1)

*Sources: `AAPP-22-016` · 2024-02-16-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - Call **`pthread_exit(NULL)`** at the end of `main()` **instead of `return`**.
> - **Why:** a normal `return` (or `exit()`) from `main()` terminates the **entire process**, abruptly killing all remaining threads (even detached ones). Calling `pthread_exit(NULL)` terminates *only* the initial thread while keeping the process alive until all other spawned threads finish.
> - *(Alternative for joinable workers: explicitly call `pthread_join` on every worker before returning from `main()`.)*
> - **Context:** [[OpenMP - Foundations and POSIX Threads#3. Explicit threading with POSIX Threads (Pthreads)]]

### PTH-04 · Synchronization Model, Critical Sections and Execution-Flow Control

- Does Pthreads use an **explicit or implicit** synchronization model? Describe common approaches to manage access to **critical sections**.
- What are the possible approaches for managing the **execution flow** of different threads using Pthreads?

*Sources: `AAPP-22-003`, `AAPP-22-004` · 2022-06-09-2nd-a/b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Synchronization model:** **explicit** — Pthreads provides no automatic barriers, reductions, or data protection; the programmer must explicitly insert synchronization primitives.
> - **Protecting critical sections:**
>   - **Mutex (`pthread_mutex_lock` / `unlock` / `trylock`):** mutual exclusion for all threads accessing the same shared state (enforce a consistent lock order when acquiring multiple mutexes to avoid deadlock).
>   - **Read-write lock (`pthread_rwlock_t`):** allows concurrent readers while giving writers exclusive access (useful for read-heavy state).
>   - **Atomics:** lock-free hardware protection for single simple scalar updates (note `volatile` is *not* synchronization).
> - **Managing thread execution flow:**
>   - Lifecycle: `pthread_create`, `pthread_exit`, `pthread_join` (wait for termination), detached attributes.
>   - Phase alignment: **barriers** (`pthread_barrier_wait`).
>   - Predicate / event waiting: **condition variables** (`pthread_cond_wait` / `signal` / `broadcast`) paired with a mutex (e.g., producer–consumer queues or fixed worker pools).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#4. Coordinating threads: barriers, mutexes, condition variables, and classic patterns]]

### PTH-05 · Barriers (`pthread_barrier_wait`) vs. `pthread_join`

- Using Pthreads, can you synchronize multiple threads so they proceed past a point only after all have reached it? What is `pthread_barrier_wait` meant for? (1–2)
- What happens when threads encounter a barrier in Pthreads, and what is the **difference between joining and waiting on a barrier**? Is the same behavior achievable via joining? (1)

*Sources: `AAPP-22-009`, `AAPP-22-012`, `AAPP-22-015`, `AAPP-22-018` · 2022-12-22-2nd, 2023-06-19-2nd, 2024-01-26-2nd, 2025-02-14-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Yes — `pthread_barrier_t` / `pthread_barrier_wait(&bar)`:**
>   - Initialized with a participant count $K$ (`pthread_barrier_init(&bar, NULL, K)` — remember $K = p + 1$ if `main` also participates!).
>   - Every thread calling `pthread_barrier_wait` blocks until all $K$ threads arrive; then all $K$ are released together and the barrier automatically resets for reuse in the next phase.
>   - **Return-value quirk:** exactly **one** arbitrary thread receives `PTHREAD_BARRIER_SERIAL_THREAD` (useful for single-thread phase-transition work) and the other $K - 1$ receive `0` — neither is an error!
> - **`pthread_barrier_wait` vs. `pthread_join` (not interchangeable!):**
>   - **Barrier:** reusable **mid-computation rendezvous** among continuing threads (threads stay alive and keep running).
>   - **Join:** waits for a target thread to **terminate** and reclaims its OS resources/return value. To mimic a mid-program barrier with joins, you would have to destroy and respawn threads every phase (high overhead and different lifecycle semantics).
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Choosing the right synchronization primitive]]

### PTH-06 · Condition Variables in Pthreads

What are Pthreads **condition variables** and what is their use? (2)

*Sources: `AAPP-22-007`, `AAPP-22-010` · 2022-09-07-2nd-b, 2023-01-17-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Purpose:** let threads **sleep without busy-waiting** until a shared-state Boolean **predicate** becomes true (e.g., queue non-empty, producer–consumer handoff, ordering `"Hello"` before `"World"`).
> - **Mandatory usage idiom (always paired with a mutex + `while` loop):**
>   ```c
>   pthread_mutex_lock(&m);
>   while (!predicate)                    // MUST be while, NEVER if!
>       pthread_cond_wait(&cv, &m);       // atomically unlocks m & sleeps; re-locks m on wake
>   /* consume/update shared state */
>   pthread_mutex_unlock(&m);
>   ```
>   - Producer updates shared state under `m`, then calls `pthread_cond_signal(&cv)` (wakes one waiter) or `pthread_cond_broadcast(&cv)` (wakes all).
> - **Why `while` (not `if`) is mandatory:**
>   1. **Spurious wakeups** are allowed by POSIX.
>   2. Another awakened thread may consume the resource before this thread reacquires `m`.
> - **Key fact:** signals are **not queued/remembered**—if nobody is waiting when signaled, the signal is lost, which is why the persistent shared predicate is the true state.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Choosing the right synchronization primitive]] · [[OpenMP - Foundations and POSIX Threads#Applying Pthreads to three canonical parallel patterns]]

### PTH-07 · Fixed-Size Thread Pool (Workpile) in Pthreads

Is it possible to share work over a **fixed-size thread pool** spawned once at program startup? What kind of parallel pattern can be implemented this way?

*Sources: `AAPP-22-008` · 2022-09-07-2nd-b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Yes.** Spawn $P$ worker threads once at startup; each worker runs a loop pulling task descriptors from a shared **task queue** protected by a **mutex** and **condition variable** (sleeping when empty, waking when tasks arrive).
> - **Patterns implemented:** primarily **Workpile** (workers can also enqueue newly discovered tasks), as well as **Map** / task-parallel workloads without per-task `pthread_create`/`pthread_join` overhead.
> - **Key correctness details:**
>   - Execute the task body **outside** the queue mutex so workers actually run in parallel.
>   - Use a persistent `done` flag + active-worker counter (terminate only when queue is empty **and** no active worker can push more tasks), then `pthread_cond_broadcast` to wake sleeping workers for clean exit.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Applying Pthreads to three canonical parallel patterns]] · [[Parallel Patterns - Dependencies and Map#Recognize related patterns]]

### PTH-08 · Fixed-Depth Parallel Pipeline in Pthreads

Can Pthreads be used to implement a **fixed-depth parallel pipeline**? How should the pipeline stages synchronize their execution?

*Sources: `AAPP-22-002` · 2022-02-11-2nd-a/b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Yes.** Assign worker thread(s) to each fixed pipeline stage ($P_1 \to P_2 \to \cdots \to P_k$) so different items overlap across stages simultaneously.
> - **Two standard synchronization designs:**
>   1. **Double (ping-pong) buffering + phase barriers** *(course 4-stage DSP pipeline: FIR $\to$ downsample $\to$ upsample $\to$ FIR)*: each stage reads completed buffer $A$ while the upstream stage writes buffer $B$; a `pthread_barrier_wait` synchronizes every step before swapping buffer roles (zero per-sample locks).
>   2. **Bounded producer–consumer queues between adjacent stages:** each queue uses a **mutex** + two **condition variables** (`not_empty`, `not_full`) checked in `while` loops, plus an explicit end-of-stream (`done`/poison-pill) token to shut stages down cleanly.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#Applying Pthreads to three canonical parallel patterns]] · [[Parallel Programming Foundations#Pipelines overlap different data items]]

### PTH-09 · Pthreads vs. OpenMP (Main Differences and Advantages)

Describe the **main differences** between Pthreads and OpenMP, and the **main advantages of OpenMP over Pthreads**. (1)

*Sources: `AAPP-22-013`, `AAPP-22-017` · 2023-12-21-2nd, 2025-01-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Common ground:** both target **shared-memory** OS threads inside one process (and both still require handling data dependences/races).
> - **Core differences:**
>
>   | Dimension | Pthreads | OpenMP |
>   | --- | --- | --- |
>   | **Abstraction level** | Low-level C library API (`<pthread.h>`) | High-level compiler directives (`#pragma omp`) + runtime |
>   | **Parallelism setup** | Manual `pthread_create`, `void *` arg structs, `pthread_join`, manual work partitioning | Declarative fork–join teams, automatic loop/task partitioning, internal thread pool |
>   | **Synchronization & data** | Explicit mutexes, condvars, barriers, manual private accumulators | Built-in `reduction`, `private`/`firstprivate`, implicit barriers, `task depend`, SIMD, GPU `target` |
>   | **Incremental adoption** | Invasive code rewrite | Add pragmas incrementally (compiles serially without `-fopenmp`) |
>
> - **Main advantages of OpenMP over Pthreads:** drastically less boilerplate and fewer low-level bugs (dangling arg pointers, forgotten joins, false-sharing arrays), faster prototyping, built-in dynamic scheduling/reductions/SIMD/offload.
> - **When Pthreads still wins:** fine-grained OS-level control (custom thread attributes, detached background daemons, complex custom mutex/condvar protocols) or environments without OpenMP compiler support.
> - **Context:** [[OpenMP - Foundations and POSIX Threads#5. Lifting the plumbing: OpenMP teams, work-sharing, and loop schedules]]


---

## MPI

### MPI-01 · MPI Standard vs. Implementations, Components and Portability

- What is the main difference between **MPI**, **Open MPI**, and **MPICH**? Why are there multiple MPI implementations? (1)
- What **software components** do you get from an MPI implementation (e.g., Open MPI)? If you looked "inside MPI", what would you expect to find? (1)
- Why is it important to write **standard-compliant** MPI code and rely on the **MPI standard** rather than just testing what works on your local implementation? (1)

*Sources: `AAPP-23-023`, `AAPP-23-026`, `AAPP-23-036`, `AAPP-23-041`, `AAPP-23-047`, `AAPP-23-053`, `AAPP-23-060`, `AAPP-23-063` · 2024-01-26-2nd, 2024-02-16-2nd, 2024-09-05-2nd, 2025-02-14-2nd, 2025-07-04-2nd, 2025-12-18-2nd, 2026-2-09-2nd, 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **MPI vs. Open MPI vs. MPICH:**
>   - **MPI** is an **open standard / PDF specification** (currently **MPI 4.1**, maintained by the MPI Forum) defining function APIs, message-matching rules, communicator semantics, collectives, and thread-support levels—it is *not* a piece of software.
>   - **Open MPI** and **MPICH** (along with vendor variants like Intel MPI and Cray MPICH) are **independent concrete implementations** of that specification. Multiple implementations exist to optimize for different interconnects (InfiniBand, Slingshot), topologies, schedulers, and licensing/ecosystem needs.
> - **What you get from an MPI implementation (3 core components):**
>   1. **Headers & runtime library** (`mpi.h`, `libmpi.so`) implementing transports, buffering, and tree/ring collective algorithms.
>   2. **Compiler wrappers** (`mpicc`, `mpicxx`, `mpifort`) that inject the required include/link flags automatically.
>   3. **Process launcher** (`mpirun` / `mpiexec`) to spawn and wire up processes across nodes.
>   - *("Inside MPI":* in the **standard** you find API signatures and semantic guarantees like completion rules and non-overtaking; in an **implementation** you find eager/rendezvous transport protocols, shared-memory intra-node paths, and collective algorithms.)
> - **Why rely on the standard instead of testing locally:**
>   - The standard intentionally leaves some behaviors implementation-defined—most famously **whether standard `MPI_Send` buffers eagerly or waits for a matching receive**.
>   - Code that accidentally relies on generous local buffering (e.g., symmetric `MPI_Send` before `MPI_Recv`) can pass small local tests yet **deadlock** on another cluster, a newer library version, or larger message sizes.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#Why MPI exists—and why standard compliance matters]] · [[MPI - Distributed Memory and Point-to-Point Communication#What an MPI implementation gives you]]

### MPI-02 · Launching MPI Applications (`mpirun` and `mpirun -np 4 echo hello world`)

- Why do you need **`mpirun`** to execute a valid MPI application? (1)
- Assuming `echo` is a serial executable printing its command-line arguments to `stdout`, what is the output of `mpirun -np 4 echo hello world`? (1)

*Sources: `AAPP-23-032`, `AAPP-23-057`, `AAPP-23-062` · 2024-07-24-2nd, 2026-1-22-2nd, 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Why `mpirun` (or `mpiexec` / scheduler launcher like SLURM `srun`) is needed:**
>   - Running `./app` directly launches only **1 standalone OS process** (singleton).
>   - `mpirun -np p ./app` performs three jobs: (1) forks/spawns **$p$ processes** across the allocated local cores or cluster nodes, (2) executes the binary while injecting MPI runtime environment/CLI metadata so `MPI_Init_thread` can connect peers into `MPI_COMM_WORLD`, and (3) optionally pins processes to cores/sockets.
> - **Output of `mpirun -np 4 echo hello world`:**
>   - Prints **`hello world` four times** (4 lines, in unspecified order).
>   - **Why:** `mpirun` is a process launcher that spawns 4 independent OS processes running whatever executable you pass—`echo` does not need to link or initialize MPI to run and print its arguments.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#Launching on a supercomputer versus locally]]

### MPI-03 · Processes vs. Threads, Scaling Distributed Systems and MPI vs. OpenMP/Pthreads

- Which **memory architectures** does MPI support? Does MPI parallelize over **threads or processes**?
- How does **MPI differ from Pthreads and OpenMP**? Explain when MPI usage **overlaps** with OpenMP and when **OpenMP cannot replace MPI**. (2–3)
- Why does MPI enable distributed architectures and allow using **millions of cores** on modern HPC systems where plain OpenMP cannot? (1)

*Sources: `AAPP-23-004`, `AAPP-23-007`, `AAPP-23-014`, `AAPP-23-021`, `AAPP-23-044`, `AAPP-23-050` · 2022-06-09-2nd-b, 2022-06-30-2nd-b, 2022-12-22-2nd, 2023-12-21-2nd, 2025-06-05-2nd, 2025-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Processes vs. threads:**
>   - **MPI** parallelizes across **OS processes** with **separate, isolated virtual address spaces** communicating via explicit messages.
>   - **OpenMP & Pthreads** parallelize across **threads** inside **one process** sharing a single virtual address space (`Data`/`Heap`).
> - **Supported architectures & why MPI scales to millions of cores:**
>   - **Hardware wall of shared memory:** cache-coherent shared memory cannot scale physically to millions of cores; supercomputers (Frontier, LUMI, Leonardo) consist of thousands of independent **distributed-memory nodes** connected by high-speed networks.
>   - Because MPI relies on explicit message passing instead of hardware shared memory, processes can run across **any number of distributed nodes** (and MPI implementations automatically use fast shared-memory paths for processes on the *same* node).
> - **Where MPI and OpenMP overlap vs. where OpenMP cannot replace MPI:**
>   - **Overlap:** on a **single shared-memory node**, either OpenMP threads or multiple MPI ranks can utilize its cores.
>   - **Where OpenMP cannot replace MPI:** across **multiple distributed-memory nodes**—a plain host OpenMP team is confined to one OS process/node and cannot spawn threads or share pointers across a network.
>   - **Best practice on HPC clusters:** **hybrid MPI + OpenMP** (MPI across nodes/sockets, OpenMP across cores inside each node).
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#1. Why distributed memory requires explicit message passing]] · [[OpenMP - Foundations and POSIX Threads#Shared addresses vs. distributed nodes]]

### MPI-04 · Do You Need a Mutex in Pure MPI?

In an application that uses **only MPI** to parallelize computation, would it make sense to use a **mutex**? Explain. (1)

*Sources: `AAPP-23-066` · 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **No (for ordinary single-threaded message-passing MPI):** each MPI rank is a separate OS process with its own **isolated address space**. No other rank can directly read or write its local memory, so thread-level data races cannot occur and a standard `pthread_mutex_t` is useless (and cannot even be shared across separate processes by default).
> - **Important exceptions where synchronization IS needed:**
>   - If an MPI rank is also **multithreaded** (hybrid MPI + OpenMP/Pthreads) and threads inside that rank share local memory.
>   - If multiple MPI ranks coordinate access to a shared external resource (e.g., a shared file) or use **MPI shared-memory windows** (one-sided RMA) on the same node—which require MPI synchronization/locks, not a plain thread mutex.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#1. Why distributed memory requires explicit message passing]] · [[OpenMP - Foundations and POSIX Threads#What threads share—and what stays private]]

### MPI-05 · Synchronization Model and Protocol Restrictions in MPI

- Is process synchronization in MPI **explicit or implicit**? Describe MPI's synchronization model.
- Are there **restrictions** on the use of MPI communication routines, especially in relation to other routines?

*Sources: `AAPP-23-001`, `AAPP-23-009`, `AAPP-23-010` · 2022-02-11-2nd-b, 2022-06-30-2nd-b, 2022-09-07-2nd-b*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Synchronization model — Explicit:** MPI processes execute asynchronously in separate address spaces and synchronize only when the programmer explicitly invokes communication or synchronization calls:
>   - **Point-to-point:** `MPI_Recv` blocks until a matching send delivers data; `MPI_Send` returns when its local buffer is safe to reuse (may or may not wait for the receiver); non-blocking calls (`MPI_Isend`/`MPI_Irecv`) synchronize upon `MPI_Wait`/`MPI_Test`.
>   - **Collectives:** `MPI_Barrier` is an explicit group rendezvous; data-moving collectives (`Bcast`, `Gather`, `Reduce`) guarantee local buffer safety on return, **not** global barrier synchronization.
> - **Key protocol restrictions:**
>   1. **Lifecycle:** call `MPI_Init` / `MPI_Init_thread` before ordinary MPI calls, complete all pending requests before `MPI_Finalize`, and never re-initialize after `MPI_Finalize`.
>   2. **Matching envelopes & types:** point-to-point calls must match communicator, ranks, tags, and compatible datatypes; receive capacity must be $\ge$ incoming message length.
>   3. **Collective contract:** **every** rank in `comm` must invoke matching collectives in the **same logical order** (skipping on one rank deadlocks).
>   4. **Active non-blocking buffers:** never read/write a receive buffer or modify a send buffer until `MPI_Wait` or successful `MPI_Test` completes.
>   5. **Thread safety:** when mixing MPI with threads, call `MPI_Init_thread`, check `provided >= required`, and respect the granted thread level (`SINGLE`/`FUNNELED`/`SERIALIZED`/`MULTIPLE`).
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#3. Process lifecycle, thread safety, and communicators]] · [[MPI - Communicators and Collective Communication#The collective contract]]

### MPI-06 · `MPI_Send` and Blocking Point-to-Point Semantics

- Describe the `MPI_Send` procedure and its parameters. (2)
- Explain **blocking semantics** in point-to-point communication and the **problems** it introduces. (2)

*Sources: `AAPP-23-017`, `AAPP-23-034` · 2023-06-19-2nd, 2024-07-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Signature & parameters:** `MPI_Send(const void *buf, int count, MPI_Datatype datatype, int dest, int tag, MPI_Comm comm)`
>   - Sends `count` elements of type `datatype` starting at `buf` to rank `dest` in communicator `comm`, labeled with integer `tag`.
> - **What "blocking" actually guarantees:**
>   - **Blocking send (`MPI_Send`, standard mode):** does not return until **`buf` is safe for the caller to overwrite or free** (either copied into an internal buffer via *eager* protocol, or transferred directly via *rendezvous* handshake). **It does NOT guarantee the receiver has already received it**, nor does it guarantee returning without a matching receive! *(Variants: `MPI_Ssend` synchronous, `MPI_Bsend` user-buffered, `MPI_Rsend` ready.)*
>   - **Blocking receive (`MPI_Recv`):** blocks until a matching send arrives **and** the full payload + status are written into the receive buffer.
> - **Two main problems introduced by blocking semantics:**
>   1. **Deadlocks:** if two ranks both call standard `MPI_Send` before `MPI_Recv`, they deadlock whenever the implementation uses rendezvous mode (e.g., large messages); if both call `MPI_Recv` first, they always deadlock.
>   2. **Idle waiting / no latency hiding:** the calling thread stalls during network transfer instead of overlapping communication with independent local computation (solved by non-blocking `MPI_Isend`/`MPI_Irecv` or multithreading).
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#4. Blocking point-to-point communication]] · [[MPI - Distributed Memory and Point-to-Point Communication#Why blocking falls short—and the split-phase solution]]

### MPI-07 · `MPI_Recv` `count` Parameter and Buffer Allocation Strategies

- Given the signature:
  ```c
  int MPI_Recv(void *buf, int count, MPI_Datatype datatype,
               int source, int tag, MPI_Comm comm, MPI_Status *status)
  ```
  What value should you provide to the **`count`** parameter? (1)
- What are the **two main strategies** a receiver can use to allocate a suitably sized receiving buffer in point-to-point communication? (1–2)

*Sources: `AAPP-23-022`, `AAPP-23-048`, `AAPP-23-058` · 2024-01-26-2nd, 2025-07-04-2nd, 2026-1-22-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Meaning of `count` in `MPI_Recv`:**
>   - The **maximum capacity** of `buf` expressed in **number of `datatype` elements** (NOT bytes, unless `datatype == MPI_BYTE`).
>   - **Asymmetry rule:** receiving *fewer* elements than `count` is completely valid (retrieve actual received count via `MPI_Get_count(&status, datatype, &actual)`), whereas receiving *more* causes **message truncation / error / UB**.
> - **Two main buffer-allocation strategies:**
>   1. **Static / protocol-known allocation:** when message length is fixed or has an affordable tight upper bound (or sent in a prior size-header message), allocate that max size upfront, call `MPI_Recv`, and read the actual count with `MPI_Get_count`.
>   2. **Dynamic sizing via `MPI_Probe`:** call `MPI_Probe(source, tag, comm, &status)` (blocks until a matching message arrives *without consuming it*) $\to$ call `MPI_Get_count(&status, datatype, &n)` $\to$ `malloc(n * sizeof(...))` $\to$ call `MPI_Recv` pinning **`status.MPI_SOURCE` and `status.MPI_TAG`**.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#4. Blocking point-to-point communication]]

### MPI-08 · `MPI_Probe` (When and Why to Use It + Concrete Example)

- Why should you use **`MPI_Probe`**? (1)
- Give a **concrete example** where correct execution requires `MPI_Probe`. (1)

*Sources: `AAPP-23-029`, `AAPP-23-045` · 2024-06-26-2nd, 2025-06-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Why use `MPI_Probe`:** inspects an incoming message's metadata (`MPI_Status`: sender rank, tag, and payload length) **without receiving/consuming it**, allowing the receiver to allocate an exact-sized buffer or branch on message type *before* calling `MPI_Recv`.
> - **Concrete course example — Farfallino alphabet:**
>   - Rank 0 reads variable-length strings from `stdin` and sends each word to a worker (`TAG_WORK`) or a zero-byte shutdown signal (`TAG_STOP`). Workers do **not** know string lengths in advance (and have no fixed upper bound):
>     ```c
>     MPI_Status st;
>     MPI_Probe(0, MPI_ANY_TAG, MPI_COMM_WORLD, &st);
>     if (st.MPI_TAG == TAG_STOP) {
>         MPI_Recv(NULL, 0, MPI_CHAR, st.MPI_SOURCE, st.MPI_TAG, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
>         break;
>     }
>     int len;
>     MPI_Get_count(&st, MPI_CHAR, &len);
>     char *buf = malloc((size_t)len);
>     MPI_Recv(buf, len, MPI_CHAR, st.MPI_SOURCE, st.MPI_TAG, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
>     ```
> - **Crucial detail:** in the follow-up `MPI_Recv`, always pass **`st.MPI_SOURCE` and `st.MPI_TAG`** (not wildcards) so you receive the exact message you probed! *(Under multithreaded concurrent receivers, use matched probing `MPI_Mprobe`/`MPI_Mrecv`.)*
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#Example 2 — Farfallino alphabet]] · [[MPI - Distributed Memory and Point-to-Point Communication#4. Blocking point-to-point communication]]

### MPI-09 · Message Tags, Ranks and `MPI_ANY_TAG` (Concrete Examples)

- State the type and usage of the **`tag`** parameter in MPI point-to-point routines, and explain when/why **`MPI_ANY_TAG`** is used (including inside `MPI_Probe`). (1)
- Provide a **concrete application example** where `tag` and `rank` matter (vague/generic examples do not count). (1)

*Sources: `AAPP-23-020`, `AAPP-23-030`, `AAPP-23-051`, `AAPP-23-059`, `AAPP-23-065` · 2023-12-21-2nd, 2024-06-26-2nd, 2025-09-05-2nd, 2026-2-09-2nd, 2026-6-29-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Type & role of `tag`:** a non-negative C **`int`** (up to `MPI_TAG_UB`, $\ge 32767$) forming part of the message envelope `(comm, source, dest, tag)`. It distinguishes **different kinds or phases of messages** traveling between the same pair of ranks on the same communicator.
> - **Role of `rank`:** integer ID (`0 .. size-1`) inside a communicator used for addressing peers, assigning roles (e.g. Rank 0 reads `stdin`), and partitioning data.
> - **When to use `MPI_ANY_TAG`** (in `MPI_Recv` / `MPI_Probe` only, never in `MPI_Send`): when a process expects one of **several possible message types** in unpredictable order and inspects `status.MPI_TAG` to decide how to handle it.
> - **Concrete examples:**
>   1. **Farfallino worker protocol (course example):** Rank 0 sends names with `TAG_WORK = 0` and an end-of-stream signal with `TAG_STOP = 1`. Each worker calls `MPI_Probe(0, MPI_ANY_TAG, comm, &st)` and checks `st.MPI_TAG`: if `TAG_STOP`, consume the 0-byte message and exit; if `TAG_WORK`, allocate `len` bytes and cipher the word.
>   2. **Two-message stream from same worker:** Rank 3 sends a matrix dimension with `TAG_META = 10` and payload values with `TAG_DATA = 11` (or boundary rows with `TAG_NORTH` / `TAG_SOUTH`). Matching on exact tags ensures a metadata integer is never accidentally received into the payload buffer.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#4. Blocking point-to-point communication]] · [[MPI - Distributed Memory and Point-to-Point Communication#Example 2 — Farfallino alphabet]]

### MPI-10 · Deadlocks in MPI (Distributed Memory, Fixes and Non-Blocking Counterexample)

- Since each MPI process has its own separate address space (and may run on two separate HPC nodes), **how is a deadlock possible**? Give an example and show how to solve it. (1–2)
- Give a concrete example where **non-blocking semantics (`MPI_Isend`/`MPI_Irecv`) do NOT solve an MPI deadlock**. (1–2)

*Sources: `AAPP-23-025`, `AAPP-23-037`, `AAPP-23-039`, `AAPP-23-042`, `AAPP-23-055` · 2024-02-16-2nd, 2024-09-05-2nd, 2025-01-24-2nd, 2025-02-14-2nd, 2025-12-18-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Why deadlock happens without shared memory (even across two separate HPC nodes):**
>   - Deadlock in MPI is a **circular communication-dependency wait**, not a mutex lock cycle!
>   - *Example 1 (guaranteed deadlock):* Rank 0 calls `MPI_Recv` from Rank 1 before sending, and Rank 1 calls `MPI_Recv` from Rank 0 before sending $\to$ neither ever reaches its `MPI_Send`.
>   - *Example 2 (unsafe / large-message deadlock):* both Rank 0 and Rank 1 call blocking `MPI_Send` before `MPI_Recv` $\to$ deadlocks whenever the MPI library uses synchronous rendezvous mode (e.g., large payloads).
>   - *Example 3 (collective mismatch):* Rank 0 calls `MPI_Barrier(MPI_COMM_WORLD)` while Rank 1 skips it (or calls a different collective).
> - **How to solve pairwise exchange deadlock:**
>   1. **Break symmetry:** Rank 0 calls `Send` then `Recv`; Rank 1 calls `Recv` then `Send`.
>   2. **Combined call:** both use **`MPI_Sendrecv`**.
>   3. **Proper non-blocking order:** both post `MPI_Irecv` and `MPI_Isend` **first**, then call `MPI_Waitall`.
> - **Example where non-blocking does NOT solve a deadlock:**
>   ```c
>   // Both Rank 0 and Rank 1 run this -> DEADLOCK!
>   MPI_Irecv(rbuf, n, MPI_INT, peer, 0, MPI_COMM_WORLD, &req);
>   MPI_Wait(&req, MPI_STATUS_IGNORE);   // blocks BEFORE either rank posts its send!
>   MPI_Isend(sbuf, n, MPI_INT, peer, 0, MPI_COMM_WORLD, &sreq);
>   ```
>   Calling `MPI_Wait` immediately after `MPI_Irecv` recreates blocking receive-before-send; non-blocking calls also cannot fix mismatched tags/ranks or missing collective participants.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#4. Blocking point-to-point communication]] · [[MPI - Distributed Memory and Point-to-Point Communication#6. Hiding latency with non-blocking communication]]

### MPI-11 · Code Analysis: 3-Process `MPI_Recv`/`MPI_Send` Deadlock Check (`2026-9-10-2nd`)

Consider the MPI snippet below with 3 processes (`4th param = rank`, `5th param = tag`). Can it lead to a deadlock? Explain. (1)

```c
int x = 10;
if (rank == 0) {
    MPI_Recv(&x, 1, MPI_INT, 2, 2, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    MPI_Recv(&x, 1, MPI_INT, 1, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
} else if (rank == 1) {
    MPI_Send(&x, 1, MPI_INT, 0, 1, MPI_COMM_WORLD);
} else if (rank == 2) {
    MPI_Send(&x, 1, MPI_INT, 0, 2, MPI_COMM_WORLD);
}
```

*Sources: `AAPP-23-068` · 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **No — it cannot deadlock** (assuming valid MPI initialization and 3 processes).
> - **Why (no circular dependency):**
>   1. Rank 0 first waits specifically for `(source = 2, tag = 2)`. Rank 2 unconditionally posts its matching `MPI_Send` to Rank 0 with `tag = 2` (it does **not** wait on Rank 1). So this first transfer is guaranteed to complete.
>   2. Once that finishes, Rank 0 immediately enters its second `MPI_Recv` for `(source = 1, tag = 1)`, which matches Rank 1's `MPI_Send`.
>   3. Even if Rank 1's `MPI_Send` uses synchronous rendezvous and waits while Rank 0 finishes with Rank 2, it is only a **temporary wait**, not a cycle.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#4. Blocking point-to-point communication]]

### MPI-12 · Non-Blocking Communication vs. Hybrid MPI + OpenMP (Overlapping Communication and Computation)

- What is the **relationship** between (i) blocking MPI, (ii) non-blocking MPI, and (iii) MPI + multithreading (OpenMP)? What common problem do non-blocking MPI and multithreading both solve? (2)
- Give a **scenario** where non-blocking semantics are useful, and explain how both approaches work (including `MPI_Init_thread` levels). (1–2)

*Sources: `AAPP-23-027`, `AAPP-23-046`, `AAPP-23-067`, `AAPP-23-069` · 2024-02-16-2nd, 2025-06-05-2nd, 2026-6-29-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Common problem solved:** **hiding communication latency by overlapping communication with independent local computation** (which plain blocking MPI prevents because the single thread stalls until transfer finishes).
> - **Concrete scenario (stencil halo exchange):** post non-blocking `MPI_Irecv`/`MPI_Isend` for boundary/ghost rows with neighbors, compute all **interior grid cells** (which do not need neighbor data), call `MPI_Waitall`, then compute the boundary cells.
> - **Approach 1 — Pure MPI with non-blocking semantics (`MPI_Isend`, `MPI_Irecv`, `MPI_Test`, `MPI_Wait`):**
>   - Split initiation from completion; do independent work between them (strictly **never** touching active send/receive buffers until `MPI_Wait` or `MPI_Test` confirms completion; periodic `MPI_Test` also drives MPI's internal progress engine).
>   - *Pros:* no MPI thread-safety lock overhead, supports `MPI_Cancel` + `MPI_Wait` on receives. *Cons:* manual request/buffer lifetime management (e.g. double buffering).
> - **Approach 2 — Hybrid MPI + OpenMP (multithreading):**
>   - Use **one thread** to run blocking (or non-blocking) MPI calls while **other OpenMP threads** execute independent computation on the remaining CPU cores (also exploits intra-node shared memory without duplicating data per core).
>   - Must initialize with `MPI_Init_thread(..., required, &provided)` and verify `provided >= required`:
>     - `MPI_THREAD_SINGLE`: no threads.
>     - `MPI_THREAD_FUNNELED`: only main/initializing thread calls MPI (lowest lock overhead).
>     - `MPI_THREAD_SERIALIZED`: any thread may call MPI, one at a time (user-serialized).
>     - `MPI_THREAD_MULTIPLE`: concurrent MPI calls from multiple threads (highest internal lock overhead; not always fastest).
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#6. Hiding latency with non-blocking communication]] · [[MPI - Distributed Memory and Point-to-Point Communication#Initializing MPI and negotiating thread safety]]

### MPI-13 · Code Exercise: Parallelizing `MPI_Irecv` + `MPI_Test` Loop with OpenMP (`2026-6-11-2nd`)

Describe how you could use **OpenMP** to parallelize the pseudocode below that overlaps communication with computation: (2)

```c
MPI_Irecv_c(/* parameter recv 1 */, &request);
int request_is_complete = 0;
while (request_is_complete == 0) {
    do_work(); // this function performs the computation
    MPI_Test(&request, &request_is_complete, /* the status of recv */)
}
```

*Sources: `AAPP-23-064` · 2026-6-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> *(Also note printed syntax typo: missing `;` after `MPI_Test(...)`.)*
> - **1. Negotiate MPI thread safety first:** initialize MPI with `MPI_Init_thread(&argc, &argv, MPI_THREAD_FUNNELED, &provided)` and verify `provided >= MPI_THREAD_FUNNELED` (so the main thread can call MPI while worker threads compute).
> - **2. Dedicate thread 0 (`#pragma omp master` / `masked`) to communication and remaining threads to independent work:**
>   ```c
>   #pragma omp parallel shared(request)
>   {
>       #pragma omp master // guarantees main/initializing thread (required for FUNNELED!)
>       {
>           MPI_Irecv_c(/* recv args */, &request);
>           MPI_Wait(&request, MPI_STATUS_IGNORE); // or plain blocking MPI_Recv_c
>       }
>       if (omp_get_thread_num() != 0) {
>           // partition independent chunks across non-master threads
>           do_independent_work_chunk();
>       }
>   } // implicit barrier ensures receive buffer is complete before subsequent use
>   ```
> - **Key rules & pitfalls:**
>   - **Use `master` (not `single`!)** under `MPI_THREAD_FUNNELED`, because `single` can run on *any* thread, violating `FUNNELED`! (Using `single` requires `MPI_THREAD_SERIALIZED` or `MULTIPLE`.)
>   - Partition `do_work()` so worker threads don't duplicate work and **never read/write the active receive buffer** until the parallel region's end barrier confirms `MPI_Wait` finished.
> - **Context:** [[MPI - Distributed Memory and Point-to-Point Communication#Canceling pending requests and comparing non-blocking vs. multithreading]] · [[MPI - Distributed Memory and Point-to-Point Communication#Initializing MPI and negotiating thread safety]]

### MPI-14 · Communicators and `MPI_Comm_split` (Purpose, Manipulation and Concrete Scenarios)

- What is an **MPI communicator**? Can you create custom communicators at runtime, and what are the advantages of defining multiple communicators? (1–2)
- Explain what **`MPI_Comm_split`** does (without needing exact signature details) and give a **concrete application scenario** showing how and why you use it. (1–2)

*Sources: `AAPP-23-003`, `AAPP-23-012`, `AAPP-23-015`, `AAPP-23-031`, `AAPP-23-033`, `AAPP-23-040`, `AAPP-23-049`, `AAPP-23-054`, `AAPP-23-070` · 2022-02-11-2nd-b, 2022-09-07-2nd-b, 2023-01-17-2nd, 2024-06-26-2nd, 2024-07-24-2nd, 2025-01-24-2nd, 2025-12-18-2nd, 2026-9-10-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **What an MPI communicator (`MPI_Comm`) is:** an **independent communication universe** bundling an ordered **group of processes** (with local ranks `0 .. k-1`) and an **isolated message-matching context** (messages/collectives on one communicator never collide with another). Predefined: `MPI_COMM_WORLD` and `MPI_COMM_SELF`.
> - **Advantages of creating multiple communicators at runtime:**
>   1. **Scoped collectives & lower sync overhead:** collectives (`Bcast`, `Reduce`, `Barrier`) only involve the subset of $k$ participating ranks instead of all of `MPI_COMM_WORLD`.
>   2. **Library / module message isolation:** duplicating `MPI_COMM_WORLD` with `MPI_Comm_dup` prevents a library's messages from accidentally matching an application's `MPI_ANY_SOURCE`/`MPI_ANY_TAG`.
>   3. **Algorithmic topology fit:** naturally expresses grids, subgroups, or shrinking active sets.
> - **How `MPI_Comm_split` works (collective over parent `comm`):**
>   - Every process passes a **`color`** (non-negative integer or `MPI_UNDEFINED`) and a **`key`** (integer).
>   - Processes with the **same non-negative `color`** are grouped into a brand-new disjoint communicator, ranked `0, 1, ...` in ascending **`key`** order (ties broken by original rank).
>   - Passing **`MPI_UNDEFINED`** excludes that process and sets its output handle to `MPI_COMM_NULL`. Always release custom communicators with `MPI_Comm_free` (never free `MPI_COMM_WORLD` or `MPI_COMM_NULL`).
> - **Concrete scenarios (use either on exams!):**
>   1. **Spike on Seven tournament (course example):** after each round, the eliminated player (`ball == 7`) passes `color = MPI_UNDEFINED` while surviving players pass `color = 0, key = active_rank`. `MPI_Comm_split` produces a smaller communicator of only active players so subsequent rounds/barriers exclude eliminated ranks cleanly.
>   2. **2D distributed matrix (process grid `R × C`):** call `MPI_Comm_split` with `color = row_id, key = col_id` to form **row communicators** (and `color = col_id, key = row_id` for **column communicators**). Each row/column can then `MPI_Bcast` or `MPI_Reduce` matrix blocks independently in parallel without involving other rows/columns.
> - **Context:** [[MPI - Communicators and Collective Communication#1. Shaping communication universes: communicator management]] · [[MPI - Communicators and Collective Communication#Completing the Spike on Seven tournament]]

### MPI-15 · Collective vs. Point-to-Point Data Exchange

What are the main differences between **collective** and **point-to-point** communication functions when focusing on data exchange? (2)

*Sources: `AAPP-23-024` · 2024-01-26-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
>
> | Feature | Point-to-Point (`Send`/`Recv`) | Collective (`Bcast`, `Gather`, `Scatter`, `Reduce`) |
> | --- | --- | --- |
> | **Participants** | Exactly **2 processes** (one sender, one receiver) | **All processes** in the communicator (universal participation required; skipping deadlocks) |
> | **Tags / matching** | Matched by `(comm, src, dest, tag)` — supports wildcards | **No tags** — matched strictly by call order on `comm` |
> | **Scaling / topology** | Naive root loop pays $\Theta(P)$ sequential startups and saturates root | Library uses topology-aware **trees / rings** ($O(\log P)$ latency steps) |
> | **Code clarity** | Manual loops, higher deadlock risk | Single declarative call, portable & tuned per cluster |
>
> - **Common point:** blocking return in *both* (except `MPI_Barrier`) only guarantees **local buffer safety**, not that every peer has already finished.
> - **Context:** [[MPI - Communicators and Collective Communication#The collective contract]] · [[MPI - Communicators and Collective Communication#Why collective transfers beat hand-written point-to-point loops]]

### MPI-16 · `MPI_Barrier` (When It Is Useful)

Provide an example of when it is useful to use **`MPI_Barrier`**. (1)

*Sources: `AAPP-23-035` · 2024-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **What `MPI_Barrier(comm)` guarantees:** unlike data-moving collectives, no process in `comm` returns until **every** process in `comm` has entered the barrier (explicit global synchronization point).
> - **Concrete useful examples:**
>   1. **Benchmarking / timing a parallel phase:** call `MPI_Barrier(comm)` right before `t0 = MPI_Wtime()` so all ranks start the timed phase together (then measure local elapsed time and `MPI_Reduce(..., MPI_MAX, ...)` for total phase time).
>   2. **Clean phase/logging separation (course Spike on Seven example):** call `MPI_Barrier(active_comm)` at the end of each elimination round so round-$k$ log lines finish printing before round-$(k+1)$ starts.
> - **Caveats:** avoid unnecessary barriers (load imbalance forces fast ranks to sit idle); `MPI_Barrier` transfers no data and does not synchronize hardware clocks.
> - **Context:** [[MPI - Communicators and Collective Communication#2. Explicit group synchronization: MPI_Barrier and full Spike on Seven]]

### MPI-17 · `MPI_Bcast` (Behavior and Parameters)

Describe the behavior and parameter meanings of **`MPI_Bcast`**. (2)

*Sources: `AAPP-23-002`, `AAPP-23-011`, `AAPP-23-018` · 2022-02-11-2nd-b, 2022-09-07-2nd-b, 2023-07-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Signature:** `MPI_Bcast(void *buffer, int count, MPI_Datatype datatype, int root, MPI_Comm comm)`
> - **Behavior:** **one-to-all identical copy** — copies `count` elements of `datatype` from rank `root` into the `buffer` of **every** process in `comm` (implemented internally with an $O(\log P)$ tree).
> - **Parameter meanings:**
>   - `buffer`: **input (source)** on `root`, **output (destination)** on all non-root ranks (must already be allocated!).
>   - `count`, `datatype`: number of elements and their MPI type (all ranks must pass matching type signatures).
>   - `root`: local rank in `comm` holding the source data (every rank must pass the same `root`).
>   - `comm`: communicator whose members all participate collectively.
> - **Course example & caveat:** broadcasting simulation parameters from Rank 0 in Monte Carlo light scattering. Remember: blocking return guarantees *local* buffer usability—it is **not** a global barrier.
> - **Context:** [[MPI - Communicators and Collective Communication#3. Collective data movement: broadcast, gather, and scatter]]

### MPI-18 · `MPI_Gather` (Behavior, `root` and Buffer Parameters)

- Describe the functionality and parameter meanings of **`MPI_Gather`**. (2)
- What is the role of the **`root`** parameter in `MPI_Gather`, and how does it relate to the sending and receiving buffers? (1)

*Sources: `AAPP-23-005`, `AAPP-23-013`, `AAPP-23-019`, `AAPP-23-038` · 2022-06-09-2nd-b, 2022-12-22-2nd, 2023-09-11-2nd, 2025-01-24-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Signature:** `MPI_Gather(sendbuf, sendcount, sendtype, recvbuf, recvcount, recvtype, root, comm)`
> - **Behavior:** **all-to-one collection** — every rank in `comm` (including `root` itself!) contributes `sendcount` elements from `sendbuf`, concatenated in **rank order** (`rank 0, rank 1, ...`) into `recvbuf` on `root`.
> - **Role of `root` & buffer asymmetry:**
>   - **`root`** designates the single receiving rank in `comm` (all ranks must pass the same `root`).
>   - **`sendbuf` / `sendcount` / `sendtype`:** significant on **every rank** (including `root`).
>   - **`recvbuf` / `recvcount` / `recvtype`:** significant **ONLY on `root`** (ignored on non-roots, which may pass `NULL` / `0`).
> - **Classic exam trap:** **`recvcount` is the count received PER PROCESS, NOT the total!** For $P = 4$ ranks each sending 10 `double`s: `sendcount = 10`, **`recvcount = 10`**, and `root` must allocate $4 \times 10 = 40$ `double`s.
> - **Variants:** use **`MPI_Gatherv`** when ranks send unequal counts (`recvcounts[]`, `displs[]`), or **`MPI_Allgather`** when every rank needs the assembled array.
> - **Context:** [[MPI - Communicators and Collective Communication#3. Collective data movement: broadcast, gather, and scatter]]

### MPI-19 · `MPI_Scatter`, `MPI_Scatterv` (User-Defined Distributions and Leftovers) and P2P Implementation

- Given the `MPI_Scatter` signature:
  ```c
  int MPI_Scatter(const void *sendbuf, int sendcount, MPI_Datatype sendtype,
                  void *recvbuf, int recvcount, MPI_Datatype recvtype,
                  int root, MPI_Comm comm)
  ```
  Why are `sendcount` and `recvcount` **scalar**? What if data must be spread according to a **user-defined distribution** or there are **leftovers** ($N \not\equiv 0 \pmod P$)? (1)
- Write **pseudocode** showing how to implement a scatter using **MPI point-to-point** operations on root and non-root processes. (2)

*Sources: `AAPP-23-006`, `AAPP-23-056`, `AAPP-23-061` · 2022-06-09-2nd-b, 2026-1-22-2nd, 2026-2-09-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Why `sendcount` and `recvcount` are scalar:** standard `MPI_Scatter` splits `root`'s `sendbuf` into **$P$ equal-sized contiguous chunks** (one chunk per rank). Both `sendcount` (elements sent *to each rank*, NOT total!) and `recvcount` are therefore a single uniform integer (`root`'s `sendbuf` holds $P \times \text{sendcount}$ elements; `sendbuf` is ignored on non-roots).
> - **Handling leftovers or user-defined distributions — `MPI_Scatterv`:**
>   - Replaces scalar `sendcount` with arrays **`sendcounts[P]`** and **`displs[P]`** on `root` (e.g., for leftovers: `sendcounts[r] = N / P + (r < N % P)` and `displs` = exclusive prefix sum of `sendcounts`).
>   - Each rank still supplies its own scalar `recvcount = local_count` matching `sendcounts[rank]` (distribute counts first if needed; use derived datatypes or packing for non-contiguous layouts).
> - **Point-to-point implementation of uniform scatter (chunk size `k` of type `T`):**
>   ```c
>   if (rank == root) {
>       // Copy root's own slice locally (avoids blocking self-send deadlock!)
>       memcpy(recvbuf, sendbuf + root * k, k * sizeof(T));
>       for (int r = 0; r < size; r++) {
>           if (r != root)
>               MPI_Send(sendbuf + r * k, k, MPI_T, r, SCATTER_TAG, comm);
>       }
>   } else {
>       MPI_Recv(recvbuf, k, MPI_T, root, SCATTER_TAG, comm, MPI_STATUS_IGNORE);
>   }
>   ```
>   *(Note: linear $\Theta(P)$ root loop is simple and correct, whereas built-in `MPI_Scatter` uses an $O(\log P)$ tree.)*
> - **Context:** [[MPI - Communicators and Collective Communication#3. Collective data movement: broadcast, gather, and scatter]]

### MPI-20 · `MPI_Reduce` (Single-Element vs. Multi-Element Buffers)

- Describe the behavior and purpose of **`MPI_Reduce`**. (2)
- How does `MPI_Reduce` work when buffers have a **single element** vs. **more than one element**? What are the **size and content** of the output buffer? (2)

*Sources: `AAPP-23-008`, `AAPP-23-016`, `AAPP-23-043`, `AAPP-23-052` · 2022-06-30-2nd-b, 2023-02-14-2nd, 2025-02-14-2nd, 2025-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Signature:** `MPI_Reduce(sendbuf, recvbuf, count, datatype, op, root, comm)`
> - **Single element (`count == 1`):** combines one scalar from each of the $P$ processes using associative operator `op` (e.g., `MPI_SUM`, `MPI_MAX`, `MPI_LAND`, `MPI_MAXLOC` with paired types like `MPI_DOUBLE_INT`) and writes the single scalar result to `recvbuf[0]` on `root`.
> - **Multi-element buffers (`count == k > 1`) — CRITICAL DISTINCTION:**
>   - `MPI_Reduce` does **NOT** collapse all $k$ entries into a single scalar!
>   - It performs **$k$ independent element-wise reductions across processes**:
>     $$\text{recvbuf}[j] = \text{sendbuf}_0[j] \circ \text{sendbuf}_1[j] \circ \cdots \circ \text{sendbuf}_{P-1}[j], \qquad j = 0, \dots, k-1.$$
>   - **Output buffer size on `root`:** **`count` ($= k$) elements** of `datatype` (same length as each rank's `sendbuf`; `recvbuf` is ignored on non-roots).
> - **Course example:** **Monte Carlo light scattering** — each rank accumulates a local histogram `double local_heat[M]`, then one `MPI_Reduce(local_heat, global_heat, M, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD)` sums all $M$ radial bins element-wise in an $O(\log P)$ tree.
> - **Related routine:** use **`MPI_Allreduce`** when every rank needs the resulting length-$k$ buffer. *(Note: floating-point reassociation in the reduction tree may slightly alter last bits.)*
> - **Context:** [[MPI - Communicators and Collective Communication#4. Combining distributed data: reductions and Monte Carlo light scattering]]

---

## CUDA

> [!note] Syllabus status
> [[Course Introduction]] and [[AAPP Index]] explicitly state that **CUDA is excluded from the current syllabus**. These 5 deduplicated cards preserve the 8 historical 2022 exam questions just in case.

### CUDA-01 · What Is CUDA?

Describe what **CUDA** is.

*Sources: `AAPP-24-004` · 2022-06-09-2nd-a*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **CUDA** (Compute Unified Device Architecture) is **NVIDIA's proprietary parallel computing platform and programming model** for general-purpose GPU computing (GPGPU).
> - **Execution model (host + device):** the CPU (**host**) allocates device memory, copies input data, and launches C/C++ **kernels** (`__global__` functions) executed in parallel by thousands of lightweight GPU threads (**device**), then copies results back.
> - **Components:** language extensions (`<<<grid, block>>>`), runtime/driver APIs, and GPU-accelerated libraries (cuBLAS, cuFFT, Thrust).
> - **Best fit:** large, regular, data-parallel computations with high arithmetic intensity and coalesced memory access.
> - **Context:** [[Parallel Programming Foundations#Compare the relevant execution models]] · [[OpenMP - Runtime, Tasks and SIMD#6. Going beyond the CPU: heterogeneous target offloading]]

### CUDA-02 · Thread Grouping (Grid, Blocks, Warps) and Thread Identification

- Briefly describe how threads are **grouped** in CUDA.
- How are parallel threads **identified** inside a CUDA kernel?

*Sources: `AAPP-24-005`, `AAPP-24-008` · 2022-06-09-2nd-a, 2022-06-30-2nd-a*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Logical hierarchy:**
>   - **Thread:** single scalar execution lane.
>   - **Block:** 1D/2D/3D group of threads that execute on the same Streaming Multiprocessor (SM), share fast **shared memory**, and can synchronize via `__syncthreads()`.
>   - **Grid:** 1D/2D/3D collection of independent **blocks** launched by one kernel. Blocks must be **independent** (no execution-order guarantee across blocks; not all blocks are simultaneously resident).
> - **Hardware execution unit — Warp:** SMs schedule and execute threads in lockstep groups of **32 threads** (SIMT). Conditional branches inside a warp cause **warp divergence** (both paths serialize with masked lanes).
> - **Thread identification (built-in 3D structs `x, y, z`):**
>   - `threadIdx`: thread's coordinate inside its block.
>   - `blockDim`: number of threads per block.
>   - `blockIdx`: block's coordinate inside the grid.
>   - `gridDim`: number of blocks in the grid.
>   - **1D global index formula:** `int i = blockIdx.x * blockDim.x + threadIdx.x;` — always guard with **`if (i < n)`** because the final block may exceed `n`.
> - **Context:** [[Parallel Programming Foundations#Compare the relevant execution models]]

### CUDA-03 · CUDA Memory Hierarchy

Briefly describe the **hierarchy of memories** in the CUDA programming model.

*Sources: `AAPP-24-001`, `AAPP-24-007` · 2022-02-11-2nd-a, 2022-06-30-2nd-a*

**My answer**

*Write your answer here.*

> [!success]- Answer
>
> | Memory space | Scope | Lifetime | Location & Speed |
> | --- | --- | --- | --- |
> | **Registers** | Private to 1 thread | Thread | On-chip SM; **fastest** |
> | **Local memory** | Private to 1 thread | Thread | **Off-chip global DRAM** (used for register spills/local arrays — **slow** despite the name "local"!) |
> | **Shared memory** | Shared by 1 **block** | Block | On-chip SM scratchpad; **very fast**, programmer-managed |
> | **Global memory** | All threads (whole grid) + host transfers | Application | Off-chip GPU DRAM; **large, high latency** (needs coalescing; backed by L1/L2 caches) |
> | **Constant / Texture** | Read-only across grid | Application | Off-chip DRAM with dedicated on-chip **read-only caches** |
>
> - **Host RAM** is a separate physical domain requiring explicit copies (`cudaMemcpy`) or Unified Memory.
> - **Context:** [[OpenMP - Runtime, Tasks and SIMD#Managing separate physical memories with map]]

### CUDA-04 · Main Issues and Disadvantages vs. OpenMP

- Briefly describe the **main issues** in implementing a parallel application with CUDA.
- What are the **main disadvantages** of CUDA compared to **OpenMP**?

*Sources: `AAPP-24-002`, `AAPP-24-006` · 2022-02-11-2nd-a, 2022-06-30-2nd-a*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Main implementation & performance issues in CUDA:**
>   - **Host–device PCIe data transfers & kernel launch overhead:** small or memory-light kernels spend more time copying data than computing.
>   - **Memory coalescing & bank conflicts:** adjacent threads in a warp must access contiguous global addresses (favoring SoA over AoS) and avoid shared-memory bank conflicts.
>   - **Warp divergence:** branches splitting a 32-thread warp serialize execution.
>   - **Occupancy & resource limits:** excessive registers/shared memory per block limits active warps hiding latency.
>   - **Synchronization scope:** `__syncthreads()` synchronizes only within one block, not across the entire grid.
> - **Main disadvantages vs. OpenMP:**
>   - **Vendor lock-in:** CUDA runs **only on NVIDIA GPUs** (not portable to AMD GPUs like LUMI or plain CPUs, unlike portable OpenMP / OpenMP `target`).
>   - **Much higher programming effort:** requires rewriting loops as explicit kernels, manual 1D/2D/3D thread indexing, explicit memory allocation/transfers, and hardware-specific tuning, whereas OpenMP allows incremental pragma-based parallelization on existing C/C++ code.
> - **Context:** [[Parallel Programming Foundations#Compare the relevant execution models]] · [[OpenMP - Runtime, Tasks and SIMD#6. Going beyond the CPU: heterogeneous target offloading]]

### CUDA-05 · Concurrent CUDA Streams (In-Order Execution)

*True or False:* "Concurrent CUDA Streams: operations within a given stream occur in order."

*Sources: `AAPP-24-003` · 2022-02-11-2nd-a*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **True.** A CUDA **stream** is a FIFO sequence of device commands (memory copies, kernel launches): operations enqueued in the **same stream** always execute strictly **in issue order** (e.g., H2D copy $\to$ kernel $\to$ D2H copy).
> - **Across different streams:** operations placed in *distinct* non-default streams **may overlap concurrently** (e.g., overlapping data transfer of chunk $k+1$ with kernel execution of chunk $k$) when hardware resources and dependencies permit—though concurrency is not guaranteed and default-stream synchronization rules must be respected.
> - **Context:** [[Parallel Programming Foundations#Compare the relevant execution models]]

---

## Halide and high-level synthesis

### HLS-01 · Halide: Core Characteristic and Meaning of "Schedule"

- Shortly describe the **main characteristic** of the domain-specific language **Halide**. (2)
- Briefly discuss what the term **"schedule"** means in Halide. (2)

*Sources: `AAPP-25-001`, `AAPP-25-002` · 2023-07-11-2nd, 2023-09-11-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **Main characteristic of Halide:** a domain-specific language (embedded in C++) for image-processing and array pipelines that strictly **separates the Algorithm from the Schedule**:
>   - **Algorithm:** pure mathematical definition of *what* value each coordinate computes (e.g., `blur_y(x, y) = ...`), independent of execution order or hardware.
>   - **Schedule:** separate specification of *where* and *when* values are computed and stored.
> - **What "schedule" controls:**
>   - Loop ordering (`reorder`), splitting/tiling (`split`, `tile`), unrolling (`unroll`), intra-core SIMD (`vectorize`), multi-core threading (`parallel`), and GPU mapping.
>   - Producer–consumer locality & storage placement (`compute_root`, `compute_at`, `store_at`), letting the programmer explore the classic **recomputation vs. memory-bandwidth/locality tradeoff** without ever touching or risking breaking the mathematical algorithm.
> - **Context:** [[Parallel Programming Foundations#Separate algorithm and schedule with Halide]]

### HLS-02 · Halide `split` + `vectorize` Schedule Snippet

Describe the effect of the following Halide schedule: (1)

```cpp
gradient.split(x, x_outer, x_inner, 4);
gradient.vectorize(x_inner);
```

*Sources: `AAPP-25-003` · 2024-02-16-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **`gradient.split(x, x_outer, x_inner, 4)`:** splits the single loop over dimension `x` into two nested loops—an outer loop `x_outer` stepping by groups of 4 and an inner loop `x_inner` iterating `0..3` (conceptually `x = x_min + 4 * x_outer + x_inner`, with the compiler automatically handling any non-multiple-of-4 boundary tail).
> - **`gradient.vectorize(x_inner)`:** maps the 4-iteration inner loop `x_inner` onto **4-wide SIMD vector lanes**, evaluating 4 consecutive `x` values simultaneously in one vector instruction per `x_outer` step.
> - **Note:** this exploits **intra-core SIMD** only—it does **not** spawn multi-core CPU threads (that would require `.parallel(...)` on an outer dimension).
> - **Context:** [[Parallel Programming Foundations#Separate algorithm and schedule with Halide]] · [[Parallel Programming Foundations#Bit operations and SIMD are useful even on one core]]

### HLS-03 · Halide Scheduling Order (Output to Input)

*True or False:* "In Halide, it is good practice to schedule pipeline stages from the output to the input." Explain. (1)

*Sources: `AAPP-25-004` · 2024-09-05-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **True (as a practical scheduling workflow, not runtime execution order):**
>   - First schedule the **final output (consumer) stage**—choosing its tiling, parallelization, and vectorization—because that fixes the exact loop nest and region sizes consumed at each step.
>   - Then work backward to **producer stages**, choosing where each producer is computed/stored relative to the consumer's loops (`compute_at`, `store_at`, `compute_root`, or inline) to maximize cache locality and minimize redundant recomputation.
> - **Distinction:** runtime execution still evaluates **producers before consumers** to obey data dependencies; only the *design/scheduling decisions* flow backward from output to input.
> - **Context:** [[Parallel Programming Foundations#Separate algorithm and schedule with Halide]]

### HLS-04 · High-Level Synthesis (HLS) Input vs. RTL

*True or False:* "The input to a High-Level Synthesis tool is a Register-Transfer Level (RTL) description of an accelerator." Explain. (1)

*Sources: `AAPP-25-005` · 2025-07-04-2nd*

**My answer**

*Write your answer here.*

> [!success]- Answer
> - **False — the statement reverses input and output!**
> - **Input to HLS:** a high-level **behavioral / algorithmic** description (typically a synthesizable subset of **C/C++** or SystemC) annotated with directives/constraints (e.g., pipelining, unrolling, target clock period).
> - **Output of HLS:** a **Register-Transfer Level (RTL)** hardware description (e.g., **Verilog** or **VHDL** specifying registers, datapaths, FSMs, and cycle-accurate transfers), which is then fed into downstream **logic synthesis** for FPGA/ASIC implementation.
> - **Context:** [[Parallel Programming Foundations#Compare the relevant execution models]]
