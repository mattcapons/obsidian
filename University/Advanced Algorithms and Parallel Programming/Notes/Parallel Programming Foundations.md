---
tags:
  - aapp
  - lecture
part: second-half
deck: "01"
source: "[[01-Parallel AlgorithmsandParallelProgramming.pdf]]"
transcripts:
  - "[[first.txt]]"
transcript_status: previous-edition
---
# Parallel Programming Foundations

[[AAPP Index|Course index]] · Next: [[Designing Parallel Programs]]

## Overview

Parallel programming connects three decisions: **which operations can overlap without changing the answer, how that overlap maps to hardware, and how to express it to a compiler or runtime**. A program can contain abundant independent work and still run poorly if task creation, communication, or memory access costs more than the work saved.

Read this chapter as a progression: establish independence, choose the level of parallelism, account for overhead and communication, then choose an implementation model. [[Designing Parallel Programs]] turns these decisions into the PCAM design method; [[Parallel Patterns - Dependencies and Map]] makes the dependence analysis precise.

Sources: [[01-Parallel AlgorithmsandParallelProgramming.pdf|42-page source deck]] and [[first.txt|curated previous-edition lecture excerpt]]. The transcript explains the introduction, including aliasing, buffering, infrastructure choices, and Halide; it has no timestamps. Its recording date is unknown. The technology tables are course-era comparisons, not a current product-compatibility catalogue.

## Why parallelization needs a design

### What a compiler can and cannot infer

The tempting approach is to write a sequential algorithm, implement it, and ask the compiler to uncover parallel execution automatically. The following diagram makes the division of responsibility explicit: the tool receives a sequential specification and must establish which changes preserve its meaning.

![[aapp-h2-foundations-slide-003.png|800]]

*The automatic route starts from sequential intent. Recovering a parallel algorithm requires more information than translating arithmetic instructions.* [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=3|PDF page 3]].

A compiler can exploit many regular opportunities, including vectorizing independent loop iterations. It must nevertheless preserve the language's observable behavior for the inputs permitted by the program. A programmer's unrecorded intention that two arrays are different is not sufficient evidence.

The lecture's example computes bitwise AND in one loop and bitwise OR in another. With separate inputs and outputs, both the iterations and the loops appear independent. However, pointer parameters can designate overlapping storage:

![[aapp-h2-foundations-slide-005.png|850]]

*The call at the bottom intends to alias output pointers and an input region. In literal C, its offset pointer arguments would need `&array_a[1]` or `array_a+1`, rather than the displayed scalar `array_a[1]`. Following the intended addresses, rather than the parameter names, exposes the dependence problem.* [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=5|PDF pages 4–5]].

There are two separate hazards. If the outputs overlap, changing which loop writes last can change the final value. If an output overlaps an input at an offset, one iteration may change a value that another iteration still needs to read. The relevant question is therefore **which memory cells are accessed, in which order**, not whether the variables have different names.

An original small illustration isolates the second hazard. Start with `A = [1,10,100,1000]` and execute `A[i+1] = A[i]+1` for `i=0,1,2`. Sequential execution produces `[1,2,3,4]`, since each iteration reads the value just written by its predecessor. Simultaneously reading the original values would instead produce `[1,2,11,101]`. The arithmetic is unchanged; its data dependencies are not.

### Express the missing information

The deck revisits the example with C's `restrict` qualifier. Under an appropriate non-aliasing contract, the compiler can establish that the intended accesses do not conflict. A simple sufficient condition for this example is that the output regions are disjoint from one another and from the input regions. This is stronger than necessary in some read-only cases, but easy to reason about.

`restrict` is a promise about accesses, not a runtime test and not a mechanism that makes overlapping buffers separate. Its exact language rules matter; violating the required contract can invalidate the program. Also distinguish C's keyword from compiler extensions used in C++: GCC documents `__restrict__` and `__restrict` for G++, whereas plain `restrict` is a C99 feature. [GCC: restricting pointer aliasing](https://gcc.gnu.org/onlinedocs/gcc/Restricted-Pointers.html).

Removing an aliasing obstacle establishes an opportunity, not a guarantee that every compiler will parallelize the code or that parallel execution will be faster.

### Design the parallel algorithm first when necessary

The alternative is to expose the intended parallel structure yourself and let the tools compile it:

![[aapp-h2-foundations-slide-007.png|800]]

*The manual route starts with a parallel algorithm. The compiler still performs translation and optimization, but no longer has to infer all of the intended structure from a sequential description.* [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=7|PDF pages 6–8]].

This can mean annotating independent loops, choosing a task decomposition, or replacing the sequential algorithm with another formulation. For example, a running prefix sum has a sequential dependency chain, while a tree-based scan reorganizes the computation. Merely adding threads to the original recurrence does not create that tree.

The previous-edition lecture discusses the limitations of automatic tools and the value of programmer-supplied information in [[first.txt]], in the passages beginning with automatic compilation of the pointer example and later discussing `restrict`. Its broad comments about particular languages should be read as motivation; language names alone do not prove independence.

## Choose the level of parallelism

The deck distinguishes three useful levels. These levels can coexist inside one application.

| Level | What is performed together? | Example and main constraint |
|---|---|---|
| Bit | Several bit positions within a machine word | Bitwise AND of two words; the representation must give each bit the intended meaning |
| Instruction | Operations within or around one instruction stream | Superscalar issue, pipelining, vector/SIMD execution; actual dependencies and execution resources limit overlap |
| Task | Larger logically separate computations | Several loop bodies, graph nodes, or processing stages; scheduling and communication become explicit design concerns |

Source: [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=9|PDF pages 9–12]]. The lecture groups SIMD with instruction-level mechanisms; distinguish that course classification from the data-parallel meaning of applying one vector instruction to several lanes.

### Bit operations and SIMD are useful even on one core

If each bit represents membership in a set, a word-wide AND computes many membership intersections in one operation. Likewise, the lecture describes simulating several Boolean circuit inputs by placing the different simulations in different bit positions. The word's width bounds how many bits are handled by that operation.

SIMD instead supplies several lanes for arithmetic on values. Four lanes can compute four independent additions together. A speedup greater than the number of CPU cores is consequently possible when the baseline did not exploit the same vector instructions. The comparison should state what each version already uses; “two cores” does not imply that every possible speedup is at most two.

### Task graphs expose a partial order

A task contains a logically discrete piece of work. In a task graph, a vertex denotes that work and an edge denotes a required precedence or data transfer.

![[aapp-h2-foundations-slide-013.png|800]]

*After START, T1, T2, and T3 can become ready together. T4 waits for T1 and T2; T5 waits for T2 and T3. The graph constrains execution without prescribing one total ordering.* [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=13|PDF page 13]].

Suppose, as an original illustration, that all five tasks take one time unit and the edge/launch overhead is zero. Three processors can execute T1–T3 in the first unit and T4–T5 in the second. Total work is five units, while the longest task chain has two units. Extra processors cannot shorten that chain. For realistic edge costs, data movement can extend the time before a successor is ready.

The graph can be implemented through shared memory or messages. Shared memory and cache coherence are one possible infrastructure, not a requirement for task parallelism itself.

### Pipelines overlap different data items

A chain of stages looks sequential for one item: P2 needs P1's result, P3 needs P2's, and so on. A stream provides an additional dimension. While P2 processes item 1, P1 can produce item 2.

![[aapp-h2-foundations-slide-014.png|800]]

*The arrows preserve stage order for an individual item. Different items can occupy different stages at the same time.* [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=14|PDF page 14]].

The lecturer explains double buffering in [[first.txt]], in the discussion of producer/consumer tasks and ping-pong buffers. One buffer is being written while a different, completed buffer is being read. After suitable synchronization, their roles change. Buffering preserves which version of the data a consumer sees; it does not permit reading incomplete producer output.

With $k$ balanced stages, each taking time $t$, one item's latency is approximately $kt$. For $m$ items, an ideal pipeline takes $(m+k-1)t$ rather than $mkt$. This original model assumes enough stage resources, negligible transfer overhead, and balanced stage times. An unbalanced pipeline's steady-state throughput is limited by its slowest stage.

## Turn available parallelism into performance

### Concurrency is an opportunity; overhead determines its value

Parallel work has to be launched, assigned, synchronized, and completed. For two tasks with compute costs $a$ and $b$, an illustrative comparison is

$$
T_{\mathrm{seq}}=a+b,\qquad
T_{\mathrm{par}}\approx \max(a,b)+h,
$$

where $h$ collects launch, synchronization, and relevant communication costs. The parallel version wins only if its saved computation exceeds that overhead. With $a=b=10$ and $h=15$, the sequential time is 20 and the parallel time is 25.

![[aapp-h2-foundations-slide-026.png|850]]

*The chart compares typical granularity and overhead qualitatively. It is not a calibrated performance ranking or a prediction for every implementation.* [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=26|PDF pages 17, 25–26]].

Hardware descriptions can expose very fine operations, while a distributed framework generally needs coarser tasks to justify its coordination costs. GPU execution can also support fine-grained work, but kernel launches, memory transfers, scheduling, and synchronization still have costs. The transcript's informal “costs nothing” descriptions mean comparatively cheap in that setting, not universally zero time.

Use the best appropriate sequential algorithm as the baseline for speedup, rather than assuming the parallel program running on one worker is the best sequential solution. This becomes central in the Fibonacci example in [[Designing Parallel Programs#Apply the method to Fibonacci]].

### Communication requires both a storage model and ordering

| Model | How tasks exchange data | What the programmer still has to establish |
|---|---|---|
| Shared memory | Tasks access a common address space | Which accesses conflict, when writes become usable, and what synchronization orders them |
| Message passing | Tasks explicitly send and receive data | Ownership, matching communication, readiness, and progress |

Source: [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=15|PDF page 15]].

A common address space does not make every read instantaneously observe every write in the required order. Cache coherence concerns copies of locations; a correct producer/consumer protocol must also establish when the consumer may use the produced data. Conversely, messages can run between processes on the same physical machine as well as between networked nodes.

## Choose a programming model and infrastructure

### Why several approaches coexist

There are two broad development paths: introduce a language designed around parallel execution, or extend an existing language through libraries and directives. A new language can express useful restrictions and abstractions, but also needs compilers, debugging tools, runtime support, and adoption. An extension can reuse a mature ecosystem, while exposing only some forms of computation conveniently.

The long catalogue on [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=20|PDF pages 19–24]] illustrates different ideas rather than a list to reproduce from memory. Actors, coordination languages, message passing, and communicating sequential processes organize interactions. Functional/dataflow approaches make value dependencies central. Monitors and threaded/object-oriented systems organize shared-state concurrency. PGAS models expose a global-address-space abstraction with locality distinctions. Event-driven hardware languages describe concurrent hardware behavior. APIs and frameworks package these ideas for applications.

### Compare the relevant execution models

The following consolidates the deck's architecture, tooling, and tradeoff tables. These are the roles emphasized by the supplied material, not exhaustive restrictions on every modern implementation.

| Infrastructure | Typical role and memory view | What it gives you | Main design cost |
|---|---|---|---|
| Verilog/VHDL | Describe ASIC/FPGA hardware, storage, and concurrent behavior | Detailed control over datapaths and communication | Hardware design expertise, resource/timing constraints, and vendor tools |
| MPI | Coordinate processes, commonly across distributed-memory nodes | Explicit communication and scalable decomposition | Message movement, synchronization, and distributed reasoning |
| Pthreads | Manage threads sharing a process address space | Low-level control over thread lifecycle and synchronization | Substantial manual coordination and task-management overhead |
| OpenMP | Compiler directives and runtime support, especially shared-memory loops/tasks | Convenient parallel regions and work distribution | Correct data sharing, dependencies, granularity, and synchronization |
| CUDA | Program NVIDIA GPU kernels and their orchestration | Many lightweight work items and optimized libraries | Sufficient parallel work, data movement, memory access, and device-specific tuning |
| OpenCL | Host/device programming across supported heterogeneous targets | A common programming interface for different devices | Portability of source does not ensure equal performance or capabilities |
| Spark | Distributed data-processing tasks and transformations | High-level data operations and runtime orchestration | Framework overhead, partitioning, shuffles, and deployment |

Sources: [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=27|PDF pages 25–30]] and [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=31|PDF pages 31–37]]. The dates and author/developer entries on pages 23–24 are the deck's historical provenance. MPI Forum, OpenMP ARB, and Khronos exemplify standards ecosystems; CUDA illustrates a vendor-specific platform.

The slide table's “implicit” and “explicit” labels refer to the abstraction being discussed. MPI makes communication explicit while processes are assumed to execute concurrently; Pthreads explicitly creates threads while reads/writes use shared storage. Neither label means synchronization is unnecessary.

> [!note] Read the comparison tables at their intended level
> “No overhead” for hardware descriptions excludes software thread-management machinery; hardware still has latency, synchronization, and resource costs. Likewise, a table entry saying that CUDA does not expose instruction-level parallelism is not a claim that a GPU has no such execution mechanisms. OS support, GPU support, and tool availability in older tables are not verified current compatibility guarantees. In particular, retain Spark page 37's GPU remark as a dated slide statement, not a timeless restriction.

### Combine technologies at different levels

The combinations on [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=38|PDF pages 38–40]] follow directly from hierarchy. MPI can distribute work across nodes while OpenMP exploits CPU cores within each node. OpenMP can organize CPU work while CUDA runs selected GPU kernels. A host/runtime layer can also coordinate FPGA accelerators whose kernels are described in hardware languages.

Each combination needs an ownership and synchronization story at its boundary: when has a buffer been produced, where does it live, who transfers it, and when can it be reused? Adding several programming systems is useful only if their division of responsibility matches the application.

## Separate algorithm and schedule with Halide

The Halide example separates **what value is computed** from **where and in which order the computation runs**. An image operation can define output pixels mathematically, then choose loop nesting, tiling, vectorization, unrolling, and parallel execution through its schedule. Changing the schedule can explore performance without rewriting the mathematical definition.

This is the concrete lesson of [[01-Parallel AlgorithmsandParallelProgramming.pdf#page=41|PDF page 41]] and the closing Halide discussion in [[first.txt]]. For example, a two-dimensional pixel function may traverse rows serially, compute vector-sized runs, or split the image into tiles. These are schedule choices; the output definition remains the same when the transformations preserve its semantics. [Halide's scheduling tutorial](https://halide-lang.org/docs/tutorial/lesson_05_scheduling_1.html) demonstrates splitting, reordering, vectorizing, parallelizing, and tiling a function. This is supplementary implementation context, not an extra course assignment.

## Synthesis and revision

### Key takeaways

Parallel design begins with dependencies, then considers execution resources, data movement, and overhead. Bit, instruction/SIMD, and task parallelism can coexist. Task graphs expose partial orders; pipelines overlap different items while preserving each item's stage order. Programming systems help express these structures, but none removes the need to reason about correctness and cost.

### Questions with short answers

1. **Why can different parameter names still block parallelization?** They may refer to overlapping memory cells, so a read can depend on a write through another name.
2. **Does `restrict` test for overlap?** No. It supplies a contract that the actual accesses must satisfy.
3. **Can a dependency chain form a useful pipeline?** Yes, across different stream items, provided buffering and synchronization preserve each item's dependencies.
4. **Why can more parallel work be slower?** Launch, synchronization, transfer, or memory costs can exceed the computation saved.
5. **Why use a domain-specific schedule?** It allows the same output definition to be explored under several execution arrangements.

### Original practice

**1. Aliasing trace.** For `A=[2,20,200,2000]`, execute `A[i+1]=A[i]+1` for three iterations. Compare sequential execution with simultaneous reads from the initial array.

> [!example]- Worked solution
> Sequentially the array becomes `[2,3,4,5]`. Reads from the original array instead give `[2,3,21,201]`. The second and third iterations require particular versions of the predecessor value; naming each iteration separately does not remove that dependence.

**2. Pipeline model.** Four balanced stages take 3 ms each. Under the ideal model above, how long do 10 items take sequentially and through a pipeline?

> [!example]- Worked solution
> Sequential time is $10\cdot4\cdot3=120$ ms. The pipeline takes $(10+4-1)\cdot3=39$ ms. One item's latency is still 12 ms; the gain comes from overlapping different items. Transfer and coordination costs would change these ideal figures.

**3. Choose the division of responsibility.** An application runs on several CPU/GPU nodes. Which role could MPI, OpenMP, and CUDA each play, and what must be synchronized?

> [!example]- Worked solution
> MPI can exchange data among nodes, OpenMP can coordinate CPU work within a node, and CUDA can execute GPU kernels. Correctness requires knowing when host and device buffers are ready, when inter-node transfers are complete, and when storage can be reused. The choice is justified by the decomposition, not by assuming that more technologies automatically improve speed.
