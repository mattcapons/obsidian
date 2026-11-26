---
tags:
  - aapp
  - lecture
part: second-half
deck: "03a"
source: "[[03-Patterns-a.pdf]]"
transcripts:
  - "[[third.txt]]"
  - "[[fourth.txt]]"
transcript_status: current-edition-core-covered
---
# Parallel Patterns - Dependencies and Map

[[AAPP Index|Course index]] · Previous: [[Designing Parallel Programs]] · Next: [[Parallel Patterns - Reduce and Scan]]

## Overview

This chapter answers two connected questions: **when may operations be reordered safely, and how can that independence be expressed as a reusable parallel pattern?** Dependence analysis establishes the legal execution order. Structured patterns then organize that freedom, with **map** as the main example. Fusion and SAXPY show why memory access and task granularity remain important even when independence is straightforward.

Sources: [[03-Patterns-a.pdf|70-page source deck]], [[third.txt|current-year lecture: dependencies through unary and n-ary map]], and [[fourth.txt|current-year continuation: map optimization, related patterns, and SAXPY]]. No transcript timestamps are available. The notes cover the complete supplied deck; worked traces and formal qualifications below also use the slides and clearly identified supplementary reasoning, rather than attributing every detail to speech.

Reading path: [[#Establish legal reordering]] → [[#Analyze loops and preserve their partial order]] → [[#Build algorithms from structured patterns]] → [[#Use map for independent elements]] → [[#Reduce data movement with fusion]] → [[#Recognize related patterns]] → [[#Apply map to SAXPY]].

## Establish legal reordering

### Independence is about effects, not source-code proximity

For the lecture's abstract statements, independence means that executing $S_1;S_2$ or $S_2;S_1$ leaves the same observable outcome. Being placed on two processors does not make statements independent. A correct program must work for the relevant execution orders, rather than relying on one processor usually being faster.

Source: [[03-Patterns-a.pdf#page=4|PDF pages 4–7]] and the opening dependence discussion in [[third.txt]]. The slides use “sequential consistency” while illustrating order-independent statements. Here the operational test is independence under reordering; do not treat that simplified illustration as a complete definition of a language's memory model or a proof about all interleavings of compound operations.

A dependency can involve data, a branch condition, or a resource needed for execution. We first isolate data dependencies, assuming distinct scalar locations and no hidden effects from called functions.

| Statements in original order | Dependency | Why order matters |
|---|---|---|
| `a=1; b=1;` | None, if `a` and `b` are distinct | Each writes its own location |
| `a=1; b=a;` | Flow / true / RAW | The second reads the value written by the first |
| `a=f(x); a=b;` | Output / WAW | Both write `a`; the intended final writer matters |
| `a=b; b=1;` | Anti / WAR | The first must read the old value of `b` before it is overwritten |

RAW means read after write, WAW write after write, and WAR write after read. “Anti” reverses the read/write relationship of a flow dependence; it does not mean the dependency can simply be ignored. Sources: [[03-Patterns-a.pdf#page=8|PDF pages 8–10]].

### Remove name conflicts while preserving value flow

Flow dependencies connect a produced value to its use. Output and anti-dependencies can instead arise because the same storage name is reused for different values. For suitable scalar variables, renaming those versions can remove the storage conflict.

For example, an original illustration starts from:

```text
a = f(x)
b = a + 1
a = g(y)
c = a + 1
```

A versioned form is:

```text
a1 = f(x)
b1 = a1 + 1
a2 = g(y)
c1 = a2 + 1
```

Now the `f → b1` chain and `g → c1` chain can overlap, provided the functions and other locations do not introduce additional effects. An eventual use of the original `a` after these statements must use `a2`, the latest version. Renaming is not permission to choose versions arbitrarily.

The lecturer's answer to the renaming question in [[third.txt]] makes this point: analyze the original sequential order, track the latest version of each name, update uses, and create a new version at each assignment. This is the intuition behind the straight-line single-assignment form discussed in class. General compiler SSA also needs machinery for merging control-flow paths; that machinery is outside this deck.

![[aapp-h2-map-slide-011.png|850]]

*The graph distinguishes flow edges from storage-name edges. Removing the output and anti edges does not remove the remaining flow chain S1 → S2 → S3 → S4 in this particular example.* [[03-Patterns-a.pdf#page=11|PDF pages 11–12]].

Arrays make the problem harder: different expressions can name the same element, while the same array name can designate independent elements. Renaming the array identifier alone does not establish which values each access needs. Side effects, aliases, I/O, and shared state used by `f` must also be considered.

### Compute read and write sets conservatively

For a statement $S$, define $IN(S)$ as the set of memory locations it may read, and $OUT(S)$ as those it may write. For $S_1$ before $S_2$, potential conflicts are detected by

$$
\begin{aligned}
OUT(S_1)\cap IN(S_2)&\ne\varnothing &&\text{flow},\\
IN(S_1)\cap OUT(S_2)&\ne\varnothing &&\text{anti},\\
OUT(S_1)\cap OUT(S_2)&\ne\varnothing &&\text{output}.
\end{aligned}
$$

For `a=b+c`, $IN=\{b,c\}$ and $OUT=\{a\}$. If the next statement is `d=a+1`, their first intersection contains `a`, exposing a producer/consumer relation.

These sets must include effects hidden behind pointers and function calls. Conservative “may” sets can overlap even when a particular execution does not; nonempty intersections then identify a possible conflict requiring analysis, not proof that every input conflicts. If all relevant intersections are empty, data accesses are independent under this model. Control and resource constraints still need attention. Sources: [[03-Patterns-a.pdf#page=13|PDF pages 13–14]].

## Analyze loops and preserve their partial order

### Distinguish the loop description from its iterations

`for (i=0; i<n; ++i)` expresses a domain of iteration indices. Although the syntax computes each index from the previous one, an independent iteration need not wait for another processor to increment one shared variable. A worker can be given its own index or range.

![[aapp-h2-map-slide-016.png|850]]

*Conceptual unrolling creates statement instances for each index. Analyze the cells those instances access. Edges between operations within one iteration do not automatically imply edges between different iterations.* [[03-Patterns-a.pdf#page=16|PDF pages 15–17]].

A **DOALL** loop has independent iterations. For `a[i]=i`, distinct indices write distinct elements. For two assignments to `a[i]` and `b[i]`, that argument also requires appropriate non-aliasing conditions. A distinct-index proof about `a` is insufficient if `b` is an overlapping view of the same storage.

The multi-loop example has 200 unit assignments across two length-100 independent arrays. Ignoring launch and memory overhead, four processors can perform 50 assignments each and fifty can perform four each. More processors reduce elapsed time only until the available independent work and access model are saturated.

### Follow the actual subscript: true and anti-dependencies differ

![[aapp-h2-map-slide-018.png|900]]

*The first loop propagates newly computed values forward. The second reads higher-index values before they are overwritten. Both have ordering constraints in place, but those constraints have different types.* [[03-Patterns-a.pdf#page=18|PDF pages 18–21]].

For the first loop,

```text
for i = 1 .. 99
    a[i] = a[i-1] + 100
```

iteration $i$ consumes the value produced by iteration $i-1$: a true dependence. Directly executing the original updates in arbitrary order is wrong. For mathematical integers, the special arithmetic can instead be rewritten as $a[i]=a[0]+100i$, enabling independent outputs. That is an algorithmic reformulation. It must respect the actual language's overflow and numerical semantics.

Replacing the body by `a[i]=f(a[i-1])` generally leaves a chain when no efficient special form of the repeated computation is available. The fact that `f` is pure removes hidden effects; it does not remove the explicit need for the predecessor's result.

> [!note] The second loop on page 18 is an anti-dependence example as written
> Its assignment is `a[i-5] = a[i] + 100`, with increasing `i`. Iteration `i` must read `a[i]` before iteration `i+5` overwrites it. This is WAR, not a produced-value RAW recurrence. Five residue-class chains preserve the original in-place order; copying the old input or writing to separate output storage can remove this name conflict. Do not classify it solely from the spoken phrase “chain of dependence.”

An original miniature example uses distance 2. From `[1,10,100,1000,10000,100000]`, perform `a[i-2]=a[i]+100` for `i=2..5`. The sequential outputs are `[200,1100,10100,100100,10000,100000]`. If the update writing `a[2]` happens before the iteration that must read old `a[2]`, the latter can instead read 10100 and produce 10200. Saving the old input avoids that accidental change.

By contrast, [[03-Patterns-a.pdf#page=21|PDF page 21]] writes `a[i+10]=f(a[i])`. Here iteration `i+10` really reads an element produced by iteration `i`, creating ten true-dependence chains. With 100 iterations and enough workers, each chain contains ten updates. The array must hold elements through index 109. For a growing problem with fixed distance 10, the chain depth still grows with problem size.

### Synchronization preserves the required partial order

A **loop-carried** dependence connects different iterations; a **loop-independent** one is not carried by that loop. Lexically forward/backward descriptions concern where statements appear in the source, so conceptual unrolling helps identify the actual source and target instances.

![[aapp-h2-map-slide-022.png|850]]

*The arrows connect particular producers and consumers across iterations. Independent work can overlap as long as these edges are preserved.* [[03-Patterns-a.pdf#page=22|PDF pages 20–22, 25–26]].

For a concrete version of the schematic, suppose `g` and `h` are pure and `B` is disjoint from `A`:

```text
for i = 1 .. 99
    A[i] = g(i)
    B[i] = h(A[i-1])
```

One valid transformation first computes all `A[1..99]` in parallel, then establishes completion, then computes all `B[1..99]` in parallel, using the initial `A[0]` where needed. Alternatively, a finer pipeline can release each consumer after its particular producer. The unspecified right-hand sides in the slide must not be assumed to satisfy these conditions without checking them.

A barrier waits for a group to reach a point; it does not eliminate the underlying dependency. This is why a barrier between producer and consumer phases can make their ordering correct. The [OpenMP worksharing-loop specification](https://www.openmp.org/spec-html/5.2/openmpse66.html) explicitly describes work distribution within an existing team and the implied barrier unless removed with `nowait`.

### Choose loop order with dependencies and locality together

The nested-loop example computes `A[i][j]=f(A[i][j-1])`. Rows are independent under the stated pure-function assumptions, while each row has a chain across columns.

| Arrangement | Legal parallel dimension | Practical consequence for row-major storage |
|---|---|---|
| Outer `i`, inner `j` | Parallelize rows; keep each row's `j` order | Coarser row tasks, contiguous inner accesses, fewer coordination phases |
| Outer `j`, inner `i` | Keep columns ordered; parallelize rows at each column | Repeated fine-grained phases; accesses across rows are strided |

Source: [[03-Patterns-a.pdf#page=23|PDF pages 23–24]]. Changing loop order preserves the same per-row progression here, but may change runtime costs. In row-major storage adjacent columns in one row are contiguous. Column-major storage reverses that locality consideration. The lecturer's discussion in [[third.txt]] connects this example to coarsening, cache use, memory layout, and the need to profile rather than infer performance from legal parallelism alone.

## Build algorithms from structured patterns

### Composition gives algorithms a vocabulary

A pattern describes a recurring arrangement of work and data. It can be nested inside another pattern when its inputs, outputs, and dependencies satisfy the enclosing block's contract.

![[aapp-h2-map-slide-030.png|850]]

*The expanded task block contains another pattern. Composition preserves the surrounding interface and ordering while exposing the internal structure.* [[03-Patterns-a.pdf#page=30|PDF pages 27–31]].

The slides distinguish nesting, control patterns, data-management patterns, and programming-model support. The distinction is useful because changing instruction order and reorganizing data are different ways to obtain parallelism.

### Understand the serial pattern before relaxing it

A **sequence** imposes a textual order. True data dependencies may justify that order, but otherwise some parts might overlap after a valid transformation.

![[aapp-h2-map-slide-032.png|800]]

*The right-hand sequence diagram separates computations where the data flow permits it. The important question is which call consumes which value.* [[03-Patterns-a.pdf#page=32|PDF page 32]].

These are two different data-flow examples: on the left, `g(T)` consumes `f`'s result; on the right, `g(A)` uses the original input and can overlap `f(A)`, assuming no conflicting effects. Replacing `g(T)` with `g(A)` in an arbitrary program would change its meaning. Independence follows from the specified inputs, not from simply redrawing a chain as branches.

A **selection** first obtains a condition and then executes the chosen branch:

![[aapp-h2-map-slide-033.png|800]]

*The condition controls whether branch a or b runs. This is control dependence, even if no ordinary data value is passed from the condition into the branch body.* [[03-Patterns-a.pdf#page=33|PDF page 33]].

The lecturer discusses speculative execution in [[third.txt]]. Computing tentative branch results can overlap work with condition evaluation, but committing both branches' visible effects would generally change the program. Speculation therefore requires a way to preserve the chosen branch's semantics, including side effects and exceptional behavior.

An **iteration** repeats a body while its condition remains true:

![[aapp-h2-map-slide-034.png|800]]

*Parallelizing the loop requires understanding the body-to-next-condition and cross-iteration dependencies, not simply distributing a repeated block.* [[03-Patterns-a.pdf#page=34|PDF pages 34–35]].

**Recursion** dynamically nests calls. Independent subproblems can be spawned, while a required combination waits for their results. Tail recursion can often be expressed iteratively, but not every recursive function is tail-recursive, and becoming iterative does not itself prove independence.

### Fork/join structures the points of overlap

A fork creates several flows of work; the matching join waits for their required completion before continuing. Nested forks and joins form a structured task hierarchy. In the lecture's model, a join continues one enclosing flow, whereas a barrier allows the participating flows to continue after they have all arrived.

Source: [[03-Patterns-a.pdf#page=37|PDF pages 36–38]]. The Cilk Plus `spawn`/`sync` terminology is part of the supplied historical material. The concept is broader than that particular implementation. Additional cross-branch dependencies can require synchronization beyond a simple fork/join tree, potentially reducing its available overlap.

## Use map for independent elements

### Define the elemental function and its domain

For inputs $x_0,\ldots,x_{n-1}$ and an elemental function $f$, a unary map produces

$$
y_i=f(x_i),\qquad 0\le i<n.
$$

Each output position has an owner. The function may read immutable values, but the computation of one position must not accidentally depend on another position's concurrent updates.

![[aapp-h2-map-slide-039.png|850]]

*Each vertical path connects an input element, one elemental function instance, and its output. Independence permits the paths to run together.* [[03-Patterns-a.pdf#page=39|PDF pages 39–40]].

![[aapp-h2-map-slide-041.png|800]]

*Adding one or doubling illustrates the same shape with different elemental functions. A map describes this access/independence structure, not a specific arithmetic operation.* [[03-Patterns-a.pdf#page=41|PDF page 41]].

For multiple input collections, an n-ary map combines matching positions. For example, $z_i=x_i+y_i$ reads two immutable inputs and writes one separate output position:

![[aapp-h2-map-slide-052.png|850]]

*The two rows are paired by index. The first three outputs are $3+2=5$, $7+4=11$, and $0+2=2$.* [[03-Patterns-a.pdf#page=52|PDF pages 49–52]].

The code-like array-return notation on pages 50 and 52 communicates the elemental operation; it is not literal compilable C for multiplying or adding whole arrays.

### State the cost model before answering complexity questions

For a constant-cost elemental function and a suitable PRAM access model, with required scalar inputs already available, map has work $W(n)=\Theta(n)$ and ideal dependency depth $D(n)=\Theta(1)$. With $p$ processors and balanced work, $T_p=\Theta(\lceil n/p\rceil)$. In particular, $p=n$ gives constant ideal elapsed time.

![[aapp-h2-map-slide-046.png|850]]

*The parallel paths finish earlier than the sequential chain. The diagram assumes enough execution resources and does not quantify a particular runtime's launch cost.* [[03-Patterns-a.pdf#page=46|PDF pages 42–46]].

> [!note] PRAM time and implementation overhead are different quantities
> Page 42 mentions an $O(\log n)$ implementation overhead. The end of [[third.txt]] explicitly distinguishes this from the ideal PRAM answer: map's constant-cost independent body can take $\Theta(1)$ with enough processors. A fork/join implementation may add a logarithmic task-distribution depth; a real machine can also be limited by bandwidth and launch costs. State which model is being charged. EREW, CREW, and other access rules still have to match the actual reads and writes.

The “pure-ish” warning on [[03-Patterns-a.pdf#page=47|PDF pages 47–48]] prohibits unintended shared-state interactions. It does not prohibit intended writes to separate output cells or concurrent reads of immutable data. A global increment inside every elemental call would create a conflict; adding atomics could make it defined, but would introduce a different coordination cost.

Languages expose map in different ways: a parallel loop directive, a higher-order function plus a range, an array expression, or one work-item kernel body plus a launch domain. The abstraction is shared even when the syntax differs.

## Reduce data movement with fusion

### Why a sequence of maps may waste bandwidth

Suppose three pure maps apply $f$, then $g$, then $h$ to the same domain. A naïve implementation materializes two complete intermediate arrays:

![[aapp-h2-map-slide-053.png|850]]

*Each green intermediate row is a collection that can be written and reread between blue computation stages.* [[03-Patterns-a.pdf#page=53|PDF page 53]].

An original traffic model assumes one same-sized input and output per stage, each element occupying $s$ bytes. Three separate passes transfer about $6ns$ bytes: three reads and three writes. This simplified model ignores caching, write allocation, and other streams, but explains why a chain with little arithmetic per element can become memory-bound.

### Code fusion retains intermediates locally

A fused elemental function computes $h(g(f(x_i)))$ before moving to the next position:

![[aapp-h2-map-slide-054.png|850]]

*The three blue operations remain, while the full intermediate collections disappear. Values can flow through local temporary storage or registers.* [[03-Patterns-a.pdf#page=54|PDF page 54]].

Under the same model, one input read and one final output write transfer about $2ns$ bytes. Fusion raises arithmetic intensity by reducing data traffic, not necessarily by adding mathematical operations. If each stage costs one arithmetic operation and $s=4$, intensity rises from $3/24$ to $3/8$ operations per byte.

The opening discussion of [[fourth.txt]] connects this to chains of machine-learning operations and points out register pressure. Combining more operations can need more simultaneously live values; spilling or other resource limits can reduce the benefit. Fusion must also preserve dependencies, aliasing behavior, and any externally observable intermediates.

### Cache fusion keeps intermediate blocks close

When full code fusion is impractical, process a small block through the stage sequence before taking the next block:

![[aapp-h2-map-slide-055.png|850]]

*The outlined columns are blocks. Intermediate arrays still exist locally, but a block can be reused before it is evicted from cache.* [[03-Patterns-a.pdf#page=55|PDF page 55]].

For example, four live arrays of $B$ 4-byte elements occupy approximately $16B$ bytes, before other working data. A block size of 1024 therefore accounts for about 16 KiB. The appropriate size depends on cache sharing, access patterns, and implementation details; this is a sizing illustration, not a recommended universal setting.

Code fusion minimizes materialization; cache fusion improves where and when materialized data is reused. Both apply the locality and granularity reasoning from [[Designing Parallel Programs#Choose task granularity]].

## Recognize related patterns

**Stencil.** Each output reads a neighborhood, not just one corresponding input:

![[aapp-h2-map-slide-057.png|850]]

*Several blue output computations share green input values. Overlapping reads of an unchanged input do not themselves create a write conflict.* [[03-Patterns-a.pdf#page=57|PDF pages 56–57]].

For $y_i=x_{i-1}+x_i+x_{i+1}$, use appropriate boundary handling and a distinct output or otherwise proven safe storage scheme. A block may load its interior plus a halo of neighboring values, reusing them locally. An in-place update that is meant to use newly updated neighbors is a different dependency problem. [[fourth.txt]] supplies the neighborhood, shared-storage, and reuse intuition.

**Workpile.** Work items can be discovered while the computation is running. Workers obtain ready work from a managed pool, unlike a fixed-size map's known initial domain. Termination requires no remaining queued work and no active work that can create more; a temporarily empty queue alone is insufficient. A thread pool can reuse workers rather than create a fresh OS thread for every item. Source: [[03-Patterns-a.pdf#page=58|PDF page 58]] and the runtime-manager questions in [[fourth.txt]].

**Divide and conquer.** Recursively split a problem, solve independent subproblems, and combine their results when needed:

![[aapp-h2-map-slide-059.png|850]]

*The grid illustrates nested subdivisions. A leaf tile can become one task; independence, overlap boundaries, and combination costs determine the valid parallel structure.* [[03-Patterns-a.pdf#page=59|PDF page 59]].

This pattern is not restricted to a flat loop. A cutoff can coarsen small subproblems, linking recursive decomposition to the same PCAM tradeoffs as array chunks.

## Apply map to SAXPY

### Derive independence from the formula

SAXPY computes scaled vector addition,

$$
y_i\leftarrow a x_i+y_i,\qquad 0\le i<n.
$$

Each iteration reads the old values of its pair and writes its own `y[i]`. The map argument requires no cross-index overlap or other side effects that invalidate this independence. Exact equality of some views needs its own analysis; an arbitrary shifted overlap is not safe by default.

![[aapp-h2-map-slide-062.png|900]]

*Each red column is assigned to one worker. The scalar is $a=4$; each output should follow the same multiply-add rule.* [[03-Patterns-a.pdf#page=62|PDF pages 60–62]].

> [!warning] Arithmetic mismatch in the slide's repeated SAXPY table
> With the displayed zero-based inputs, column 7 gives $4\cdot5+4=24$, while column 8 gives $4\cdot5+5=25$. The figures on pages 61–64 show 49 and 50 instead. Those two results do not match the stated formula and visible inputs. The source image is preserved; the corrected output vector is `[11,23,8,5,36,12,36,24,25,7,9,4]`.

Several iterations can instead be grouped per worker:

![[aapp-h2-map-slide-064.png|900]]

*Two workers each own six consecutive columns. Page 63 shows the intermediate six-worker/two-column grouping. Changing the grouping changes scheduling costs, not the intended per-element result.* [[03-Patterns-a.pdf#page=64|PDF pages 63–64]].

### Separate the iteration domain from the elemental body

The serial version loops over indices. TBB's version passes a blocked range and a callable, whose body handles its assigned subrange; the `[&]` syntax shown in the slide is a C++ lambda capture. The library/runtime distributes ranges among workers. The Cilk Plus example expresses the same independence through the historical `cilk_for` syntax. OpenMP adds a worksharing directive around a conventional loop.

Sources: [[03-Patterns-a.pdf#page=65|PDF pages 65–69]] and the corresponding range/lambda and kernel discussion in [[fourth.txt]]. An illustrative OpenMP form is:

```c
#pragma omp parallel for
for (int i = 0; i < n; ++i) {
    y[i] = a * x[i] + y[i];
}
```

The directive does not repair an unsafe aliasing relationship. It requests a parallel organization under the conditions the program must satisfy. See the [OpenMP specification](https://www.openmp.org/spec-html/5.2/openmpse66.html) for the actual team, scheduling, and completion rules.

A kernel-style formulation instead describes one index's body and obtains the index from its execution environment. The following is an explanatory OpenCL correction, not a claim of a compiled device test:

```c
__kernel void saxpy(float a, __global const float *x,
                    __global float *y, int n) {
    size_t i = get_global_id(0);
    if (i < (size_t)n)
        y[i] = a * x[i] + y[i];
}
```

Page 68's scalar declaration `__constant float a` should not be copied as valid kernel-parameter syntax: the scalar is passed by value, while `__global` on the pointer types identifies the storage they reference. For a nonnegative length `n` and valid buffers, the guard also permits a launch domain larger than `n`. These distinctions follow the [Khronos OpenCL C specification, address-space and function-argument rules](https://registry.khronos.org/OpenCL/specs/unified/html/OpenCL_C.html). No host-side launch implementation is supplied by this example.

### Interpret performance without inventing a diagnosis

![[aapp-h2-map-slide-070.png|850]]

*For the supplied vector size of 500,000,000, time improves initially, levels off around four to eight threads, and then rises. This is the slide's measured curve, not a benchmark rerun for these notes.* [[03-Patterns-a.pdf#page=70|PDF page 70]].

The curve demonstrates that increasing the worker count need not divide runtime proportionally. It is consistent with overhead, resource saturation, or oversubscription, but cannot by itself prove the machine's exact core count or one sole cause.

SAXPY also performs very little arithmetic per transferred element: in a simple 32-bit traffic model it reads `x` and `y` and writes `y`, approximately 12 bytes for two floating-point operations. Finite memory bandwidth can therefore limit scaling even when every iteration is independent. This supplements the lecturer's discussion of thread management and hardware threads in [[fourth.txt]]; it does not reinterpret the plot as a newly measured bandwidth result.

## Synthesis and revision

### Key takeaways

Prove independence with locations and value versions. Remove name conflicts without deleting true value flow. Analyze loop instances, not just loop syntax, and preserve the remaining partial order with appropriate synchronization. Map captures independent per-position work; fusion and sensible chunking then improve its data movement and execution costs.

### Questions with short answers

1. **Why can renaming fail to create parallelism?** The program may retain a chain of true produced-value dependencies, as in slide 11.
2. **Does a pure function eliminate `f(a[i-1])`'s recurrence?** No. It removes hidden effects, not the explicit predecessor input.
3. **Why is page 18's second loop a WAR case?** A later iteration overwrites a higher-index value that an earlier iteration must first read.
4. **Is map constant time or logarithmic time?** Its independent constant-cost body has constant ideal depth with enough suitable PRAM processors; a particular implementation may add dispatch or synchronization overhead.
5. **Why can cache fusion help without eliminating intermediates?** Blocks can reuse intermediate data while it is still in cache.
6. **Does a stencil's shared read require serialization?** Not when the input is immutable and the access model allows the reads; conflicting in-place updates are a separate issue.

### Original practice

**1. Name versus value dependence.** Classify `u=v; v=w;` and show a valid renaming, preserving the original input value of `v`.

> [!example]- Worked solution
> Reading `v` before its overwrite is an anti-dependence. Use `u1=v0; v1=w0;` under the assumption that other locations and effects do not conflict. A later use of the final `v` must use `v1`. The renamed assignments no longer contend for the same value version.

**2. Partial parallelism.** Generalize `A[i+10]=f(A[i])` to distance $d$ and $n$ iterations. Assume valid storage, pure constant-cost `f`, and no other conflicts. What is the direct-loop dependency depth?

> [!example]- Worked solution
> There are at most $d$ residue-class chains; the longest has $\lceil n/d\rceil$ updates. With enough workers the direct loop's depth is $\Theta(\lceil n/d\rceil)$. A fixed $d$ gives linear asymptotic depth as $n$ grows. Special properties of `f` might permit a different algorithm, but are not implied by purity.

**3. Fusion traffic.** Four unary maps each read and write $n$ 4-byte elements. Compare the idealized traffic before and after full per-element fusion.

> [!example]- Worked solution
> Four separate passes transfer $8n$ elements, or $32n$ bytes. A fused pass transfers one input and one output, or $8n$ bytes. The mathematical elemental work need not change. Cache effects, extra inputs, spills, and visible intermediates can change the practical result.

**4. Correct the slide calculation.** For $a=4$, $x_7=5$, and old $y_7=4$, compute the new value and explain why a different thread grouping cannot justify 49.

> [!example]- Worked solution
> The value is 24. A valid map schedule preserves each elemental function's result; grouping affects runtime, not the formula. Thus the source's 49 is an arithmetic mismatch, rather than a valid scheduling consequence.
