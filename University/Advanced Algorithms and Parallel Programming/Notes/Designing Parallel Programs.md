---
tags:
  - aapp
  - lecture
part: second-half
deck: "02"
source: "[[02-Parallel Design.pdf]]"
transcripts:
  - "[[second.txt]]"
transcript_status: previous-edition
---
# Designing Parallel Programs

[[AAPP Index|Course index]] · Previous: [[Parallel Programming Foundations]] · Next: [[Parallel Patterns - Dependencies and Map]]

## Overview and design roadmap

A parallel program is a proposed solution to a design problem: expose useful concurrency while controlling communication, locality, synchronization, and scheduling costs. There is rarely one universally best decomposition. A design suitable for a GPU may be a poor fit for a distributed cluster, even when both compute the same mathematical answer.

The chapter follows **PCAM**: partition the work, determine communication, agglomerate tasks, and map them onto execution resources. These decisions form one connected argument. We finish by applying the whole method to Fibonacci, where a plausible parallelization turns out to retain unnecessary work.

Sources: [[02-Parallel Design.pdf|33-page source deck]] and [[second.txt|curated previous-edition lecture excerpt]]. The excerpt covers design guidelines through profiling and tool support, without timestamps. It substitutes for part of one missing current-year recording; it is not evidence of a separate current-year lecture date. All substantive slide topics are explained here; the supplied speech and supplementary examples remain distinguished.

![[aapp-h2-design-slide-005.png|850]]

*PCAM moves from a problem to many small tasks, then a communication graph, coarser groups, and a placement on processors. The arrows summarize design decisions, not an irreversible pipeline.* [[02-Parallel Design.pdf#page=5|PDF pages 2–5]].

| Decision | Main question | Useful intermediate result |
|---|---|---|
| Partitioning | What work and data can be separated? | A fine-grained decomposition |
| Communication | What must each task obtain from others? | Data transfers and required ordering |
| Agglomeration | Which tasks should be combined? | Tasks large enough to run efficiently |
| Mapping | Which resource executes each task, and when? | An assignment or scheduling policy |

Begin with concurrency rather than immediately choosing one task per core. Later measurements can force a return to an earlier decision. This interpretation is consistent with [Foster's original PCAM methodology](https://www.mcs.anl.gov/~itf/dbpp/text/node15.html), which also distinguishes dynamic task-based designs from SPMD designs. Treat the framework as a disciplined exploration, not an automatic algorithm that guarantees an optimum.

## Expose independent work

### Decompose the data or decompose the functions

**Domain decomposition** divides the data. Each task applies an operation to one portion of the domain. An image can be split into rectangles, an array into contiguous intervals, or a matrix into blocks.

![[aapp-h2-design-slide-007.png|850]]

*The different colors represent task ownership. Block, cyclic, and multidimensional arrangements change access locality and the distribution of work.* [[02-Parallel Design.pdf#page=7|PDF pages 6–7]].

Equal numbers of elements are useful only when their processing costs are reasonably similar. Ten graph vertices with huge adjacency lists can take longer than a thousand low-degree vertices. Partition computation as well as storage, and retain alternatives until the communication pattern and target architecture are understood.

**Functional decomposition** separates kinds of work. Different tasks may implement different operations on shared or exchanged data.

![[aapp-h2-design-slide-008.png|850]]

*The instruction set is divided into task blocks. Their distinct functions do not by themselves establish independence: the edges and data flow still have to be analyzed.* [[02-Parallel Design.pdf#page=8|PDF page 8]].

The two approaches can be combined. For example, a signal-processing stage can contain a domain-parallel operation on a block of samples, while the stages themselves form a functional pipeline.

### Dependencies can coexist with useful concurrency

The ecosystem example assigns different population groups to tasks. Each group computes a new state from information about neighboring groups, then exchanges the values needed for the next simulated time step.

![[aapp-h2-design-slide-009.png|850]]

*Population tasks advance through simulated time. Exchanging the correct time-step values preserves the model; reading a partially updated neighbor state can change the simulated dynamics.* [[02-Parallel Design.pdf#page=9|PDF page 9]].

A straightforward implementation uses separate old/new state storage: all tasks read time $t$ and produce time $t+1$, then establish that the new values are ready before using them as the next old state. This is an explanatory implementation of the slide's ordering requirement, not a claim that every ecosystem simulator uses a global barrier.

The signal-processing example exposes a different structure:

![[aapp-h2-design-slide-010.png|850]]

*Each segment visits P1 through P4 in order, while successive segments occupy different stages concurrently. The figure's useful parallelism is across segments.* [[02-Parallel Design.pdf#page=10|PDF page 10]].

In [[second.txt]], the producer/consumer discussion explains using separate buffer regions, including double or ping-pong buffering. A producer writes the next block while a consumer reads an earlier completed block. Their work overlaps because those versions occupy different storage, with a protocol controlling when the buffers may be exchanged.

### Check the partition before optimizing it

The checklist on [[02-Parallel Design.pdf#page=11|PDF page 11]] asks whether there are enough tasks, comparable task sizes, unnecessary repeated work or storage, and a task count that grows with problem size. Having substantially more tasks than processors gives a scheduler room to balance work; the slide's “order of magnitude” is a heuristic, not a universal correctness condition.

An original example makes the flexibility concrete. Suppose 16 equal-cost array elements are assigned to four workers. Four tasks of four elements each are simple and balanced. Sixteen independent tasks leave finer scheduling choices, but may incur more task-management cost. One task of 16 elements exposes no worker-level parallelism. PCAM first makes the independent elements visible, then chooses the practical grouping later.

## Organize communication

### Describe what is exchanged before choosing the mechanism

Once tasks exist, identify which values must move and when they become necessary. The slide classifications describe independent aspects of that exchange:

| Axis | Alternatives | Why it matters |
|---|---|---|
| Reach | Local versus global | Few neighbors versus many participants |
| Structure | Structured versus unstructured | Predictable grids/trees versus irregular connectivity |
| Predictability | Static versus dynamic | Partners and transfers known beforehand versus discovered during execution |
| Visibility | Explicit versus implicit | Message operations versus shared-memory accesses |
| Coordination | Synchronous versus asynchronous | Required waiting/handshaking versus opportunities to progress independently |

Sources: [[02-Parallel Design.pdf#page=12|PDF pages 12–13]] and [[second.txt]], in the communication discussion after the partitioning checklist.

These are not synonyms. An exchange can be explicit and asynchronous, or use shared storage while still requiring synchronization. The exact meaning of completion depends on the programming interface; an asynchronous-looking call does not establish that its destination data is already usable.

Regular communication is often easier to organize and predict. In an irregular graph, neighbors, message sizes, and processing costs can differ substantially, complicating locality and load balance. The lecture uses this contrast to explain why a nominally parallel computation may not exploit a GPU's memory system effectively.

### Recognize collective shapes

![[aapp-h2-design-slide-014.png|850]]

*Broadcast sends one value outward, scatter distributes different portions, gather collects portions, and reduction combines contributions. Read the arrows as data movement, not merely as extra parallel tasks.* [[02-Parallel Design.pdf#page=14|PDF page 14]].

Point-to-point communication connects a sender and receiver. Collective operations describe a group-wide intent. The slide calls point-to-point communication “unfeasible” for global exchanges; read this as a warning about naïve design, not a prohibition. A collective can itself be implemented through a carefully chosen set of point-to-point transfers, such as a tree rather than one sender sending everything sequentially.

The key questions are how much data moves, how many messages are started, which transfers can proceed together, and whether useful computation can overlap them. A simple supplementary model for a message of $m$ bytes is

$$
T_{\mathrm{message}}\approx \alpha+\beta m,
$$

where $\alpha$ is startup latency and $\beta$ is time per byte. This explains why combining messages can help even when their total byte count is unchanged.

For example, with illustrative values $\alpha=5\,\mu s$ and $\beta=0.01\,\mu s/\text{byte}$, ten separate 10-byte messages cost about $10(5+0.1)=51\,\mu s$ in a serialized model. One 100-byte message costs about $5+1=6\,\mu s$. These are not benchmark measurements, and batching may introduce waiting or reduce overlap.

### Evaluate overlap and imbalance

The communication checklist on [[02-Parallel Design.pdf#page=16|PDF pages 15–16]] follows from those costs. Check whether transfers are balanced, whether data can stay local, and whether independent computation can occur while transfers progress. If a task immediately needs the message it has just requested, merely choosing a nonblocking interface does not create independent work to overlap.

Communication can cancel a theoretical computation gain. Reducing its volume, its startup count, or its exposed critical-path time can therefore be as important as reducing arithmetic.

## Choose task granularity

### Agglomerate to improve locality and amortize overhead

Agglomeration combines fine tasks into larger tasks. Work that was inter-task communication may then become an internal access. Fewer tasks can also mean fewer launches, messages, and coordination events.

![[aapp-h2-design-slide-018.png|850]]

*The examples combine adjacent regions, coalesce subtrees, or merge nodes. Each changes the task/communication graph; the best grouping depends on the geometry and dependencies.* [[02-Parallel Design.pdf#page=18|PDF pages 17–20]].

The lecturer explains in [[second.txt]] that a communication between two remote tasks can become a local access when those tasks are grouped. Replicating some inexpensive data or recomputing a cheap value can also remove a costly transfer. The aim is a better total execution, not the smallest possible count of arithmetic operations at any price.

[Foster's agglomeration chapter](https://www.mcs.anl.gov/~itf/dbpp/text/node18.html) gives the same tradeoff between message startup, granularity, replication, and flexibility. Increasing granularity can improve efficiency while reducing the amount of work available to run simultaneously.

### Understand the surface-to-volume tradeoff

For an illustrative two-dimensional grid task that owns an $s\times s$ region, useful cell updates scale as $s^2$. A nearest-neighbor boundary exchange scales approximately as $4s$, ignoring corners and protocol details. The communication/computation ratio is consequently proportional to $4/s$.

A $4\times4$ region has 16 cells and approximately 16 boundary values under this model; an $8\times8$ region has 64 cells and approximately 32 boundary values. The ratio halves while work per task quadruples. For fixed total problem size, there are then fewer tasks. Coarser regions help locality but may leave too little parallelism or make balancing less flexible.

This interpretation explains [[02-Parallel Design.pdf#page=19|PDF page 19]] rather than treating “agglomerate in all dimensions” or “always beneficial” as unconditional rules. If merged tasks cannot run concurrently anyway, merging may remove overhead, but memory limits, locality, and the remaining schedule still need checking.

Before accepting an agglomeration, revisit balance, replicated storage/work, scalability with input size, and whether enough tasks remain. Saving messages by collapsing the whole problem into one sequential task would defeat the original purpose.

## Map tasks onto processors

Partitioning identifies work; mapping decides **where** it runs and a scheduling policy determines **when** ready work runs. Placement seeks both processor utilization and locality. These goals can conflict: separating two ready tasks increases compute overlap, while colocating them may reduce a large communication cost.

| Choice | Advantage | Cost or limitation |
|---|---|---|
| Static assignment | Low runtime decision cost; predictable ownership | Can perform badly if task costs or readiness vary unexpectedly |
| Dynamic assignment | Can give newly ready work to available workers | Scheduling, queues, synchronization, and moving work have costs |
| Centralized scheduling | A direct view of ready work and worker state | A coordinator may become a bottleneck |
| Decentralized scheduling | Distributes coordination | Requires suitable protocols and may add coordination traffic |

Sources: [[02-Parallel Design.pdf#page=21|PDF pages 21–23]] and the mapping discussion in [[second.txt]].

The general scheduling/placement problem can be computationally hard; the deck summarizes it as NP-complete. That statement concerns a general optimization formulation, not every restricted assignment problem. Practical systems use heuristics matched to their task structure. Even on shared-memory machines, placement can matter because locality and resource contention remain.

For equal-cost independent array blocks, a static partition is a reasonable starting point. For graph tasks whose costs depend on degrees discovered at runtime, dynamic work distribution may be worth its overhead. The justified choice follows from the workload, rather than from assuming dynamic scheduling is always more advanced.

## Apply the method to Fibonacci

### Start from the computation that is actually specified

The recursive definition is

$$
F(0)=0,\quad F(1)=1,\quad F(n)=F(n-1)+F(n-2).
$$

The naïve implementation makes two recursive calls. A fine-grained partition seems obvious: put the two subcalls into parallel tasks and combine their answers. The recursion tree exposes many tasks:

![[aapp-h2-design-slide-027.png|850]]

*Colors identify equal subproblems in the tree for $F(6)$. Different vertices can be recomputing the same mathematical value, so a large task tree is not evidence of useful work.* [[02-Parallel Design.pdf#page=27|PDF pages 24–27]].

Under unit-cost arithmetic, the naïve work satisfies $W(n)=W(n-1)+W(n-2)+\Theta(1)$ and grows exponentially. Merely executing its branches concurrently does not remove this repeated work.

> [!note] The code and the illustrative task tree describe different levels
> PDF page 25 defines `fibonacci` but its sections call `fib`, the sequential routine shown on page 24. As written, this wrapper parallelizes the two top-level subcalls; it does not recursively parallelize every vertex of the displayed tree. A hypothetical fully recursive fork/join version would have exponential work and linear dependency depth, but those depth bounds should not be attributed to the wrapper unchanged.

A real recursive parallel implementation would also need an appropriate task/runtime design and a cutoff for tiny subproblems. Creating new nested teams for every call is not a cost-free realization of the abstract tree.

### Communicate and aggregate repeated results

After computing $F(4)$ once, another branch asking for $F(4)$ can reuse that result rather than build a second subtree. Collapsing all equal subproblems leaves one computation for each $F(k)$ and edges to $F(k-1)$ and $F(k-2)$:

![[aapp-h2-design-slide-028.png|850]]

*The coalesced graph has far less work, but the recurrence shown still contains a chain of dependent values. Removing repeated work changes what remains useful to parallelize.* [[02-Parallel Design.pdf#page=28|PDF pages 28–30]].

A simple iterative solution maintains the two previous values:

```text
FIBONACCI(n)
    previous = 0
    current = 1
    repeat n times
        next = previous + current
        previous = current
        current = next
    return previous
```

After $k$ repetitions, `previous = F(k)` and `current = F(k+1)`. The invariant starts true at $k=0$. One update forms $F(k+2)$ from the previous pair, so it remains true for $k+1$. Returning `previous` after $n$ repetitions therefore returns $F(n)$.

For $n=6$, the stored pairs are

$$
(0,1)\to(1,1)\to(1,2)\to(2,3)\to(3,5)\to(5,8)\to(8,13).
$$

The shown algorithm uses $\Theta(n)$ additions and $O(1)$ stored numeric values. With arbitrary-precision integers, the values grow in bit length, so unit-cost arithmetic is an explicit simplification. The slide's key comparison is between algorithms, not a proof that the mathematical Fibonacci problem has no other parallel or faster formulations.

### What PCAM taught us

Partitioning revealed many recursive tasks. Communication analysis exposed repeated values. Agglomerating/reusing them removed exponential duplication. The remaining recurrence did not offer enough independent useful work to justify the original task scheme. This is why the best sequential algorithm matters when evaluating speedup: beating an inefficient recursive baseline can still lose to the simple linear method.

## Identify hotspots and verify the design

The final slides turn the method into an experimental workflow. Profile a representative application, find where time is spent, determine whether that work can be reorganized, and measure the revised design. Tools can help identify hotspots, detect conflicting accesses, and estimate performance; they do not replace the need for a correct model of the problem.

Source: [[02-Parallel Design.pdf#page=31|PDF pages 31–32]] and the end of [[second.txt]], beginning with the discussion of profiling the application.

A hotspot is a large consumer of runtime. A bottleneck limits overall progress. Optimizing a negligible part cannot produce a large total gain; a hotspot with a genuine dependency may require an algorithmic change rather than more workers. Measurements should separate useful computation, coordination, and data movement when possible. No notebook or benchmark execution is claimed in this chapter.

## Synthesis and revision

### Key takeaways

PCAM connects concurrency to implementation cost. Partitioning should expose alternatives; communication identifies required values and ordering; agglomeration trades some concurrency for locality and lower overhead; mapping turns the resulting graph into a practical schedule. Iterate when measurements reveal a poor tradeoff. Fibonacci demonstrates that useful work and the chosen baseline matter more than the visual size of a task graph.

### Questions with short answers

1. **Why not immediately create one task per processor?** It can conceal finer opportunities and make later balancing or scaling unnecessarily restrictive.
2. **How can a pipeline have dependencies and still overlap work?** Different stages process different items or time-step versions, with buffering and required ordering.
3. **Why can batching help without reducing bytes?** It reduces the number of message startups.
4. **Why can agglomeration reduce scalability?** It leaves fewer independently schedulable tasks and may increase imbalance or per-task resource needs.
5. **What is wrong with the naïve parallel Fibonacci baseline?** Much of its apparent parallel work is repeated computation eliminated by a better sequential algorithm.

### Original practice

**1. Compare communication costs.** Under the model $\alpha=5\,\mu s$, $\beta=0.01\,\mu s/\text{byte}$, compare 20 serialized messages of 50 bytes with one message of 1000 bytes. What does the model leave out?

> [!example]- Worked solution
> Separate messages cost $20(5+0.5)=110\,\mu s$. The batch costs $5+10=15\,\mu s$. This ignores concurrency between messages, batching delay, network contention, and the possibility that a receiver could use some data earlier.

**2. Analyze granularity.** A fixed $64\times64$ grid uses square tasks. Compare $4\times4$ and $8\times8$ tasks using boundary volume $4s$. What changes in task count?

> [!example]- Worked solution
> There are 256 small tasks or 64 larger tasks. Useful work per task rises from 16 to 64 cells, while approximate boundary volume rises from 16 to 32 values. The ratio falls from 1 to $1/2$. The larger tasks improve this locality model but provide only a quarter as many scheduling units.

**3. Evaluate a claimed Fibonacci speedup.** A parallel recursive program is 20 times faster than the sequential naïve recursion. Does this establish a good implementation?

> [!example]- Worked solution
> No. Compare its absolute runtime and work against a suitable improved sequential algorithm, such as the linear iteration in this chapter. A large speedup over redundant exponential work can still be a poor result. State the arithmetic model and input sizes as well.
