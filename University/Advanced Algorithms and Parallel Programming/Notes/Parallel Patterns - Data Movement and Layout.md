---
tags:
  - aapp
  - lecture
part: second-half
deck: "03c"
source: "[[03-Patterns-c.pdf]]"
transcripts:
  - "[[fourth.txt]]"
  - "[[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt]]"
transcript_status: current-edition-core-covered
---
# Parallel Patterns - Data Movement and Layout

[[AAPP Index|Course index]] · Previous: [[Parallel Patterns - Reduce and Scan]] · Next: [[OpenMP - Foundations and POSIX Threads]]

## Overview

In [[Parallel Patterns - Dependencies and Map]] and [[Parallel Patterns - Reduce and Scan]], we focused on parallelizing arithmetic—applying a function across independent elements (`map`) or combining them (`reduce`, `scan`). On modern hardware, however, **moving data across the memory hierarchy dominates both execution time and energy** ([[03-Patterns-c.pdf#page=4|PDF pages 4–5]]). Abundant independent arithmetic helps little if writes collide, traffic saturates caches, or SIMD lanes must hunt for scattered fields.

This chapter connects all of parallel data movement into one continuous chain:

1. **Output-owned reads (`Gather`)** establish safe parallel indexing—and specialize into regular **shifts**, **zip**, and **unzip**.
2. **Input-owned writes (`Scatter`)** flip the index to the write side, creating **write collisions** that force explicit collision rules and expose cache-line false sharing.
3. **PageRank push vs. pull** proves the central design principle: a one-time graph inversion (built with a histogram and exclusive scan) converts repeated contended **scatters** into collision-free **gathers**.
4. **Scan-computed write addresses** generalize that exact exclusive-scan trick to turn filtering (**Pack/Unpack**), 2-way partitioning (**Split/Unsplit**), $K$-way grouping (**Bin**, i.e., parallel counting sort), fused filtering (**Map–Pack**), and variable-length outputs (**Expand**) into **collision-free scatters** (and gather inverses).
5. **Domain ownership and memory layout** close the loop: **Partitions/Segments** separate worker regions, and **AoS vs. SoA** determines whether SIMD loads stay unit-stride or fall back to costly gathers and scatters.

Sources: [[03-Patterns-c.pdf|98-page deck]], the closing indexed-gather introduction in [[fourth.txt]], and [[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt|17 November lecture]] (no passage timestamps). Prerequisites: [[Parallel Patterns - Dependencies and Map#Use map for independent elements]] and [[Parallel Patterns - Reduce and Scan#Define scan and its applications]].

## Gather values through an index map

### Output ownership: reading by index without write conflicts

When an algorithm needs to assemble a new array from arbitrary positions of an existing array $a$, the safest parallel formulation assigns **one worker per output cell**. Given a source array $a$ and an index map $I_0, \ldots, I_{m-1}$ with $0 \le I_i < \text{length}(a)$, **gather** computes:

$$
b_i = a_{I_i}, \qquad 0 \le i < m.
$$

Notice that the output $b$ takes its **length** from the index map $I$ (which can be smaller, equal to, or larger than $a$) and its **element type** from $a$. Conceptually, gather is a `map` over output positions whose body performs an indexed read:

```text
parallel for i = 0 .. m-1
    j = I[i]
    b[i] = a[j]
```

The diagram below traces gather on source `A–H` with index map `[1, 5, 0, 2, 2, 4]`:

![[aapp-h2-data-slide-010.png|850]]

*Output position `i` reads `I[i]` to find its source cell in `a`. For `i = 1`, `I[1] = 5` fetches `a[5] = F` into `b[1]`. Even though both `i = 3` and `i = 4` read `a[2] = C`, every output cell has a single writer.* [[03-Patterns-c.pdf#page=10|PDF pages 6–18]].

*(Note on source handoff: the end of `fourth.txt` and the start of the 17 November recording both walk through this diagram; automatic speech-to-text occasionally writes "getter" for gather. Follow the formula $b_i = a_{I_i}$ rather than intermediate animation captions that briefly swap index and value roles.)*

### Why gather is race-free—and what it still costs on real hardware

Because $a$ and $I$ are read-only and separate from $b$, iteration $i$ writes **exclusively** to $b_i$. Duplicate entries in $I$ create concurrent reads of the same source cell, never a write race. On a **CREW PRAM** (Concurrent Read, Exclusive Write), gather therefore has $\Theta(m)$ work and $\Theta(1)$ depth with $m$ processors. (On a stricter EREW machine, concurrent reads would require replication or scheduling.)

The slide quiz below tests this rule on indices `[1, 9, 6, 9, 3]`, where index `9` is read twice cleanly:

![[aapp-h2-data-slide-020.png|850]]

*Indices `[1, 9, 6, 9, 3]` pull `[7, 3, 0, 3, 1]` from the input array. Reading index `9` twice produces two `3`s without any write conflict.* [[03-Patterns-c.pdf#page=20|PDF pages 19–22]].

In practice, however, $\Theta(1)$ PRAM depth does **not** mean constant wall-clock speed. The slides call gather's reads "random reads"—meaning **indirect, potentially irregular** addresses rather than random number generation. While grouping adjacent output indices per thread gives contiguous, cache-friendly writes, arbitrary index maps can bounce reads across cache lines and DRAM pages.

> **Bridge to regular gathers:** Irregular index maps hurt cache and vector performance—what happens when the index relationship is a predictable formula instead of an arbitrary table?

## Specializing gather for regular index patterns

When $I_i$ follows a closed-form arithmetic rule, the index array disappears altogether and compilers or hardware can exploit contiguous memory streams and SIMD instructions. Two regular gather families appear throughout parallel programming: **shifts** and **zip/unzip**.

### Shifts and boundary rules

A **left shift** by one sets $b_i = a_{i+1}$ for every interior element, while a **right shift** sets $b_i = a_{i-1}$. Because the edge index falls outside the array, a shift is complete only once you choose a **boundary policy** ([[03-Patterns-c.pdf#page=24|PDF pages 23–25]]):

| Boundary policy | Left shift of `[A, B, C, D]` | How the edge is filled |
|---|---|---|
| Default / zero fill | `[B, C, D, _]` | Insert a fixed sentinel or identity value |
| Clamped / duplicate | `[B, C, D, D]` | Repeat the nearest boundary element |
| Rotate (cyclic) | `[B, C, D, A]` | Wrap around modulo $n$ |

The slide below illustrates all three left-shift boundary behaviors side by side:

![[aapp-h2-data-slide-024.png|850]]

*Interior indices follow the fixed offset $i + 1$; only the final element changes across default fill, duplication, and rotation.* [[03-Patterns-c.pdf#page=24|PDF pages 23–25]].

Even though shifts are completely regular, writing **in place** (`a[i] = a[i+1]`) in parallel is unsafe because one thread can overwrite `a[i+1]` before its neighbor reads the old value—a classic anti-dependence (WAR) from [[Parallel Patterns - Dependencies and Map]]. Using a separate output buffer $b$ keeps the shift race-free.

### Zip and unzip: interleaving as stride-2 indexing

Many scientific codes store paired quantities—such as real and imaginary parts of complex numbers, or $(x, y, z)$ coordinates—either in separate arrays or interleaved in one array. **Zip** interleaves two length-$n$ collections $a$ and $b$ into one length-$2n$ stream $z$, and **unzip** reverses the layout:

$$
\text{Zip:}\quad z_{2i} = a_i,\;\; z_{2i+1} = b_i \qquad\Longleftrightarrow\qquad \text{Unzip:}\quad a_i = z_{2i},\;\; b_i = z_{2i+1}.
$$

Equivalently (as derived in the 17 November lecture), an output index $k$ in zip reads `a[k/2]` when $k$ is even and `b[k/2]` when $k$ is odd. The two diagrams below show how zip and unzip act on complex numbers (reals `[1, 2, 3]`, imaginaries `[10, 20, 30]`):

![[aapp-h2-data-slide-028.png|850]]

*Zip merges two separate streams into interleaved pairs `[1, 10, 2, 20, 3, 30]`.* [[03-Patterns-c.pdf#page=28|PDF pages 26–29]].

![[aapp-h2-data-slide-032.png|850]]

*Unzip selects even and odd positions (stride 2) to recover two separate streams. With separate input/output buffers, both reads and writes are completely exclusive (EREW).* [[03-Patterns-c.pdf#page=32|PDF pages 30–33]].

Keep this pair in mind: generalizing zip/unzip to $k$ typed fields is literally the conversion between **Structure of Arrays (SoA)** and **Array of Structures (AoS)** that closes this chapter.

> **Bridge to scatter:** Every pattern so far placed the index computation on the **read** side (`b[i] = a[I[i]]`), guaranteeing exclusive writes. What changes the moment we move the index map to the **write** side?

## Scatter and collision semantics

### Flipping ownership to the write side

**Scatter** is the structural dual of gather. Each worker owns an **input** element $a_i$, reads its destination from $I_i$, and writes into the output array:

$$
b_{I_i} \leftarrow a_i, \qquad 0 \le i < n.
$$

Because writes are now data-dependent, two distinct input indices can target the **same** output slot. The diagram below uses the exact same index map `[1, 5, 0, 2, 2, 4]` from our gather example—but now on the write side:

![[aapp-h2-data-slide-040.png|850]]

*Inputs `A–F` scatter to destinations `[1, 5, 0, 2, 2, 4]`. Both `D` and `E` target cell `2` (a write collision), while unreferenced cells retain their initial value.* [[03-Patterns-c.pdf#page=40|PDF pages 34–43]].

This exposes the fundamental exam rule emphasized in the 17 November lecture:
- **Gather** = indexed read, contiguous exclusive write $\implies$ **no write races**.
- **Scatter** = contiguous read, indexed write $\implies$ **potential write races whenever $I$ has duplicates**.

If you run a naive parallel loop on the quiz below without specifying how collisions resolve, changing thread scheduling changes the answer—violating correctness. The slide solution shows one specific *sequential increasing-index overwrite* outcome:

![[aapp-h2-data-slide-042.png|850]]

*Under sequential increasing-index order, earlier writes to cell `1` (`0`, `5`) are overwritten by the final `1`, yielding `[0, 1, 3, unchanged, 0, 4]`. Under parallel execution, the answer is undefined until you specify a collision rule.* [[03-Patterns-c.pdf#page=42|PDF pages 41–43]].

### Four collision rules for making scatter well-defined

Just as CRCW PRAM needed a write-conflict policy ([[PRAM#CRCW write rules]]), a parallel scatter is incomplete until you declare **what should happen when multiple writes hit the same destination** ([[03-Patterns-c.pdf#page=44|PDF pages 44–53]]):

| Collision rule | Required outcome at a colliding cell | Key condition / implementation cost |
|---|---|---|
| **Atomic scatter** | Exactly one complete contender value survives (no torn write) | Nondeterministic winner; serializes colliding threads via atomic stores |
| **Permutation scatter** | No collisions ever occur ($I$ is injective; bijective for full permutation) | Zero synchronization cost; requires unique destinations by construction |
| **Merge scatter** | All contenders are combined via an operator (e.g., `+`) | Requires an associative, commutative combiner + atomic read-modify-write (or local reduction) |
| **Priority scatter** | The contender with highest priority wins deterministically | Must compare-and-update **(priority, value)** together atomically |

Let's walk through each of the four rules and the specific subtle points raised in class:

1. **Atomic scatter:** guarantees that cell `2` receives either `D` or `E` cleanly (never a corrupted half-D/half-E value), without fixing *which* thread wins. As clarified during student Q&A in the 17 November lecture, the runtime schedule decides the winner—so atomic scatter is only acceptable when any contender is valid.

![[aapp-h2-data-slide-048.png|850]]

*Atomic scatter guarantees one intact contender (`D` or `E`) lands at cell `2`, leaving the winner nondeterministic.* [[03-Patterns-c.pdf#page=48|PDF pages 44–48]].

2. **Permutation scatter:** eliminates collisions at the source by guaranteeing all destinations in $I$ are distinct (changing `[1, 5, 0, 2, 2, 4]` to `[1, 5, 0, 2, 3, 4]`). If input and output have the same size, $I$ is a bijection—and if you know its inverse $I^{-1}$, you can even rewrite the permutation scatter as a gather!

![[aapp-h2-data-slide-049.png|850]]

*Distinct destinations `[1, 5, 0, 2, 3, 4]` remove the `D`/`E` collision completely, producing `[C, A, D, E, F, B]` with zero write-conflict synchronization.* [[03-Patterns-c.pdf#page=49|PDF page 49]].

3. **Merge scatter:** combines every colliding contribution using a binary reduction operator (for example, building a histogram via atomic increment as in counting sort, or summing incoming scores starting from additive identity `0`). Because floating-point addition is only approximately associative ([[Parallel Patterns - Reduce and Scan#Floating-point addition is not exactly associative]]), thread scheduling can still slightly alter floating-point rounding.

![[aapp-h2-data-slide-052.png|850]]

*Starting from identity `0`, colliding values `1` and `5` targeting cell `2` merge via addition to produce `6`.* [[03-Patterns-c.pdf#page=52|PDF pages 50–52]].

4. **Priority scatter:** attaches a priority to each contender (e.g., largest source index, or smallest camera distance in 3D z-buffering) so the highest-priority write always wins deterministically.

![[aapp-h2-data-slide-053.png|850]]

*With priority equal to source index, `E` (index 4) deterministically beats `D` (index 3) at cell `2`.* [[03-Patterns-c.pdf#page=53|PDF page 53]].

> [!warning] The priority-scatter race trap (17 November Q&A)
> A student pointed out the classic implementation bug: if Thread 1 and Thread 2 both read the cell's old priority, both see that they beat it, and then both write, the lower-priority thread could overwrite the higher-priority one last! Storing priority and payload with two separate atomic writes does **not** fix this. The comparison and update of `(priority, value)` must execute as **one atomic critical action** (e.g., via a lock or a combined compare-and-swap loop).

### Why hardware still penalizes scatter: false sharing and write locality

Even when a scatter has **zero logical collisions** (such as a permutation scatter), irregular writes still pay a steep hardware penalty ([[03-Patterns-c.pdf#page=54|PDF page 54]]):

- **False sharing:** two threads writing to *different* array slots that happen to live on the same 64-byte cache line force the cache-coherence protocol to ping-pong ownership of that line between cores.
- **Poor write locality:** irregular write addresses break write combining and cache prefetching.

Hence the lecturer's practical rule of thumb: **whenever an algorithm repeatedly scatters onto the same structure, look for a way to invert ownership and convert it into a gather.**

> **Bridge to PageRank:** Can we really take a real-world algorithm that naturally looks like a contended merge scatter, invert its data structure once, and turn every iteration into a collision-free gather? PageRank shows exactly how—and introduces the scan technique that powers the rest of the chapter.

## Case study: converting PageRank from push (scatter) to pull (gather)

### The graph and the PageRank update

PageRank estimates the stationary probability $r[v]$ of landing on web page $v$ during a random walk over a directed web graph of $N$ pages: with damping probability $d = 0.85$ the walker follows a uniformly chosen outgoing link, and with probability $1 - d$ it jumps uniformly to any page. On the 4-node graph below (where every vertex has at least one outgoing edge, so there are no dangling nodes), all pages begin with uniform rank $r[v] = 0.25$:

![[aapp-h2-data-slide-055.png|950]]

*Directed graph with edges `A→C`, `B→C`, `C→A`, `C→D`, `D→A`, `D→B` ($|V|=4$, $|E|=6$). Initial ranks are `0.25` and damping is $d = 0.85$.* [[03-Patterns-c.pdf#page=55|PDF page 55]].

Each fixed-point iteration computes the new rank vector $r_{\mathrm{next}}$ from the previous vector $r$ (kept in separate storage so partially updated values never contaminate the current step):

$$
r_{\mathrm{next}}[v] = \frac{1 - d}{N} + d \sum_{u \to v} \frac{r[u]}{\operatorname{outdeg}(u)}.
$$

### Push PageRank: natural outgoing edges create a merge scatter

Standard graphs are stored by **outgoing edges** (each page lists the links it points to). Iterating over every source page $u$ and pushing its share $d \cdot r[u] / \operatorname{outdeg}(u)$ to each outgoing neighbor $v$ is straightforward to write—and immediately produces a **merge scatter**:

![[aapp-h2-data-slide-056.png|950]]

*Base jump probability is $(1-0.85)/4 = 0.0375$. Both `A` and `B` have out-degree 1 and push $0.85 \times 0.25 / 1 = 0.2125$ into `next[C]`, producing $0.0375 + 0.2125 + 0.2125 = 0.4625$.* [[03-Patterns-c.pdf#page=56|PDF page 56]].

Checking all four vertices after iteration 1 confirms probability mass is conserved ($0.25 + 0.14375 + 0.4625 + 0.14375 = 1$):

$$
r_{\mathrm{next}} = [0.25,\; 0.14375,\; 0.4625,\; 0.14375].
$$

The problem with **push** is contention: popular hub pages receive thousands of incoming edges, so every iteration hammers the same `r_next[v]` entries with **atomic adds** across cores.

### Inverting the graph once using histogram + exclusive scan

To let each destination $v$ become the **sole writer** of `r_next[v]`, we need to know $v$'s **incoming** neighbors (`inNbr`) instead of outgoing neighbors. Converting the edge list into incoming **Compressed Sparse Row (CSR)** format takes four steps—notice Step 2, which will become our master tool for the next section:

1. **Histogram destinations:** count how many incoming edges hit each vertex: `hist = [2, 1, 2, 1]` for `[A, B, C, D]`.
2. **Exclusive prefix scan:** scan `hist` to get the starting offset of each vertex's slice in `inNbr`, and append the total $|E| = 6$: `inPtr = [0, 2, 3, 5, 6]`. Now vertex $v$'s incoming edges live in the half-open slice `[inPtr[v], inPtr[v+1])`.
3. **Copy `inPtr` into mutable `cursor`:** keep `inPtr` untouched so row boundaries survive.
4. **Fill `inNbr`:** for each edge $u \to v$, claim slot `pos = atomic_fetch_add(cursor[v], 1)` and store `inNbr[pos] = u`.

The figure below traces all four steps on our 6-edge graph:

![[aapp-h2-data-slide-058.png|950]]

*Destination counts `[2, 1, 2, 1]` scan into row pointers `inPtr = [0, 2, 3, 5, 6]`, partitioning `inNbr = [C, D, D, A, B, C]` into slices `A:[0,2)`, `B:[2,3)`, `C:[3,5)`, and `D:[5,6)`.* [[03-Patterns-c.pdf#page=58|PDF pages 57–58]].

Notice the honesty of the tradeoff: building `inNbr` still performs scatter work (histogram + atomic cursor reservation) in $O(|V| + |E|)$ work—**scatter did not vanish; we moved it out of the inner loop into a one-time preprocessing step.**

### Pull PageRank and the break-even amortization condition

Once `inPtr` and `inNbr` exist, every PageRank iteration flips into a **pull (gather)** loop: each worker owns one vertex $v$, gathers $r[u] / \operatorname{outdeg}(u)$ from its incoming slice `[inPtr[v], inPtr[v+1])`, reduces locally in a private register, and writes `r_next[v]` **once** with zero atomics:

![[aapp-h2-data-slide-059.png|950]]

*Worker `C` gathers from its incoming neighbors `A` and `B`, sums locally, and performs a single exclusive write to `next[C]`.* [[03-Patterns-c.pdf#page=59|Physical PDF page 59, printed label 58]].

Pull does not automatically beat push for a single iteration—you must amortize the one-time inversion cost $T_{\mathrm{build}}$ over $K$ iterations:

![[aapp-h2-data-slide-060.png|950]]

*Comparing $K$ contended scatter iterations against one graph-inversion build plus $K$ atomic-free gather iterations.* [[03-Patterns-c.pdf#page=60|Physical PDF page 60, printed label 59]].

$$
T_{\mathrm{push}} = K \, T_{\mathrm{scatter}}, \qquad T_{\mathrm{pull}} = T_{\mathrm{build}} + K \, T_{\mathrm{gather}}.
$$

Pull strictly wins whenever $T_{\mathrm{scatter}} > T_{\mathrm{gather}}$ and

$$
K > \frac{T_{\mathrm{build}}}{T_{\mathrm{scatter}} - T_{\mathrm{gather}}}.
$$

For instance, if building `inNbr` takes $12\text{ ms}$ and each pull iteration saves $2\text{ ms}$, the two break even at $K = 6$ iterations and pull strictly wins from $K = 7$ onward (while skewed in-degrees can still create load imbalance across pull workers).

> **Bridge to scan-based patterns:** Look back at Step 2 of building `inPtr`: an **exclusive prefix scan** turned per-bucket counts into exact, non-overlapping write offsets. That exact same idea solves an entire family of data-reorganization problems where you don't know where an element belongs until you count what came before it!

## Scan-computed write addresses: Pack, Split, and Bin

In serial code, filtering or partitioning an array is trivial because a running counter tracks the next free output slot. In parallel, worker $i$ cannot wait for workers $0 \dots i-1$ to finish writing before learning its destination. The key insight unifying **Pack**, **Split**, and **Bin** is that an **exclusive prefix scan computes every element's exact, unique write address in $O(\log n)$ depth**, turning an unknown write layout into a **collision-free, order-preserving (stable) scatter** (see [Blelloch, *Prefix Sums and Their Applications*, $\S1.3$](https://www.cs.cmu.edu/~guyb/papers/Ble93.pdf)).

### Pack and Unpack: retaining one class

**Pack** (stream compaction / filtering) keeps only elements whose Boolean mask $m_i \in \{0, 1\}$ is `1`, preserving their original relative order in a contiguous output array ([[03-Patterns-c.pdf#page=65|PDF pages 61–66]]).

How does worker $i$ know where to write `input[i]`? Its output position is simply the number of retained `1`s strictly to its left—the **exclusive prefix sum** of the mask:

$$
p_i = \sum_{j < i} m_j, \qquad M = \sum_{j=0}^{n-1} m_j = p_{n-1} + m_{n-1} \;\;(n > 0).
$$

Then every worker executes one conditional write: if $m_i = 1$, write `out[p[i]] = input[i]`.

![[aapp-h2-data-slide-065.png|850]]

*Mask `01100111` over `A–H` scans to exclusive prefixes `[0, 0, 1, 2, 2, 2, 3, 4]`. Only elements with mask `1` write, compacting `B, C, F, G, H` into slots `0..4`.* [[03-Patterns-c.pdf#page=65|PDF pages 61–66]].

**Why are there zero write collisions (17 November Q&A)?** Look at elements `D`, `E`, and `F`: all three see `p[i] = 2`! Yet `D` and `E` have `m = 0`, so they stay silent. For any two retained elements $i < k$ ($m_i = m_k = 1$), $p_k$ includes at least the `1` at position $i$, so $p_k \ge p_i + 1 > p_i$. Retained destinations are therefore **strictly increasing and unique**—making Pack a **collision-free scatter**.

**Complexity:** converting booleans to `0/1` takes $O(1)$ depth, the work-efficient exclusive scan takes $\Theta(n)$ work and $O(\log n)$ PRAM depth, and the final exclusive write takes $O(1)$ depth—so **the scan dominates**, giving $\Theta(n)$ work and $O(\log n)$ depth overall.

> [!note] Slide 66 code label typo
> The diagram on [[03-Patterns-c.pdf#page=66|PDF page 66]] starts from `ABCDEFGH`, while its typed header lists `DataInput: BCFGH` (already packed). In Pack's loop, `DataInput[i]` must be the full 8-element `ABCDEFGH`; `BCFGH` is the input to **Unpack** on page 68.

**Unpack** is the read-side dual of Pack: given the original mask $m$ and the compacted array `packed`, it expands retained elements back to their original indices and fills discarded positions with a `defaultValue` (discarded values are permanently lost by Pack and cannot be recovered):

$$
\mathrm{out}_i =
\begin{cases}
\mathrm{packed}_{p_i}, & m_i = 1, \\
\mathrm{defaultValue}, & m_i = 0.
\end{cases}
$$

![[aapp-h2-data-slide-068.png|850]]

*Using the same mask `01100111` and exclusive prefix `[0, 0, 1, 2, 2, 2, 3, 4]` on the **read** side reconstructs `[_, B, C, _, _, F, G, H]`.* [[03-Patterns-c.pdf#page=68|PDF pages 67–68]].

> [!tip] Exam trap flagged by the lecturer
> Keep the duality straight so you don't swap them on an exam:
> - **Pack** uses `p[i]` on the **write** side (`out[p[i]] = in[i]`) $\implies$ **collision-free scatter**.
> - **Unpack** uses `p[i]` on the **read** side (`out[i] = packed[p[i]]`) $\implies$ **gather**.
> Both have $O(\log n)$ depth when computing the scan (or $O(1)$ depth for Unpack if `p` was saved).

### Split and Unsplit: keeping both classes with a single scan

Pack throws away all `0`-masked items. What if we want to keep **both** classes—placing all `0`-items first (in original order), followed immediately by all `1`-items (in original order)? That is **Split** ([[03-Patterns-c.pdf#page=71|PDF pages 69–73]]).

![[aapp-h2-data-slide-071.png|850]]

*Split partitions `ABCDEFGH` under mask `10011000` into the `0`-group (`B, C, F, G, H`) followed by the `1`-group (`A, D, E`), preserving relative order inside each group.* [[03-Patterns-c.pdf#page=71|PDF pages 69–73]].

A naive parallel Split runs **two** exclusive scans—one for `0`s and one for `1`s—to pack each group side by side. Better yet, because every element before index $i$ is *either* a `0` or a `1`, knowing how many `0`s precede $i$ ($q_i$) immediately gives how many `1`s precede $i$:

$$
p_i = i - q_i.
$$

If $Z$ is the total number of `0`s in the entire array, **one single exclusive scan of zeros** gives every element's exact destination:

$$
d_i =
\begin{cases}
q_i, & m_i = 0, \\
Z + (i - q_i), & m_i = 1,
\end{cases}
\qquad \mathrm{out}_{d_i} = \mathrm{input}_i.
$$

Tracing `ABCDEFGH` with mask `10011000` ($Z = 5$) shows how every slot `0..7` is hit exactly once:

| Index $i$ | Input | Mask $m_i$ | Earlier zeros $q_i$ | Earlier ones $i - q_i$ | Destination $d_i$ |
|---|---|---|---|---|---|
| 0 | A | 1 | 0 | 0 | $5 + 0 = 5$ |
| 1 | B | 0 | 0 | 1 | $0$ |
| 2 | C | 0 | 1 | 1 | $1$ |
| 3 | D | 1 | 2 | 1 | $5 + 1 = 6$ |
| 4 | E | 1 | 2 | 2 | $5 + 2 = 7$ |
| 5 | F | 0 | 2 | 3 | $2$ |
| 6 | G | 0 | 3 | 3 | $3$ |
| 7 | H | 0 | 4 | 3 | $4$ |

Because `0`-destinations strictly increase across `[0, Z)` and `1`-destinations strictly increase across `[Z, n)`, the map $d_i$ is a bijection—making **Split a permutation scatter** (as the lecturer emphasizes for the exam: the output address is computed, so it is a scatter, even though it has zero races!).

> [!warning] Fix the slide's `LastOf0` formula before coding or taking the exam
> Pages 72–75 write `LastOf0 = ExScanOf0[last] + 1`. That shortcut works **only** when the final mask bit is `0` (as in `10011000`). If the final mask bit is `1`, adding `1` invents a phantom zero! Always compute the exact zero count:
> $$Z = q_{n-1} + (1 - m_{n-1}) \quad (\text{for } n > 0),$$
> or append the total at position $n$ during the scan.

Because Split discards nothing, its dual **Unsplit** is **exact and lossless**: using the exact same address map $d_i$ on the **read** side (`out[i] = splitInput[d[i]]`) turns Unsplit into a **gather** that restores `ABCDEFGH` completely:

![[aapp-h2-data-slide-075.png|850]]

*Unsplit gathers from `BCFGHADE` using the same destination formula $d_i$ as a read index, recovering `ABCDEFGH` with zero data loss.* [[03-Patterns-c.pdf#page=75|PDF pages 74–75]].

### Bin: generalizing from 2 classes to $K$ classes (parallel counting sort)

What if each element belongs not to 2 classes (`0/1`), but to one of $K$ classes (`0 .. K-1`)? **Bin** generalizes Split to $K$ groups while preserving stability inside every bin—which, as the lecturer highlights, is literally **parallel [[Sorting#Counting sort|counting sort]]**, the exact stable building block needed for each digit pass of **[[Sorting#Radix sort|radix sort]]** ([[03-Patterns-c.pdf#page=76|PDF pages 76–78]]).

![[aapp-h2-data-slide-076.png|850]]

*Keys `[2, 0, 1, 3, 3, 1, 1, 2]` on `A–H` have bin sizes `[1, 3, 2, 2]` and starting offsets `[0, 1, 4, 6]`, stably permuting `A–H` into `BCFGAHDE`.* [[03-Patterns-c.pdf#page=76|PDF pages 76–78]].

Computing destinations directly extends Split's formula:
1. For each class $k \in \{0, \dots, K-1\}$, run an exclusive scan on the indicator $[\mathrm{key}_i = k]$ to get each element's within-bin rank and total $\mathrm{count}_k$.
2. Run an exclusive scan on the bin totals $\mathrm{count}_0, \dots, \mathrm{count}_{K-1}$ to get each bin's starting offset $B_k = \sum_{\ell < k} \mathrm{count}_\ell$.
3. Scatter stably to $d_i = B_{\mathrm{key}_i} + \#\{j < i : \mathrm{key}_j = \mathrm{key}_i\}$.

For a fixed small $K$, this runs in $\Theta(n)$ work and $O(\log n)$ depth—but notice the hidden factor: running $K$ separate indicator scans takes $O(Kn)$ work and extra temporary memory! As $K$ grows, an alternative implementation simply **stably sorts** elements by their bin key. The supplied NVIDIA A100 CUDA benchmark below compares the two implementations across input sizes and bin counts $K$:

![[aapp-h2-data-slide-079.png|950]]

*Supplied A100 measurements comparing multi-scan binning against sorting-based binning as $K$ increases.* [[03-Patterns-c.pdf#page=79|PDF page 79]].

Two careful readings of this table matter:
- Multi-scan binning dominates for small $K$ ($K = 2, 4$), while sorting catches up as $K$ grows (and avoids the `OOM` memory blowup seen at `3 GiB, K = 8`).
- Notice a minor annotation mismatch on the slide: at `2 GiB, K = 6`, the "takeover" callout sits where scans (`29.404 ms`) are still slightly faster than sort (`29.629 ms`); sort strictly edges ahead at `3 GiB, K = 6` (`44.11 ms` vs. `44.58 ms`). The exact crossover always depends on the algorithm, data size, and hardware.

> **Bridge to fusion and variable output:** In Pack, Split, and Bin, every input element produced either $0$ or $1$ output item. Two practical questions follow immediately: (1) if Pack follows a `map`, can we avoid writing rejected items to memory first? And (2) what if a single input element produces **multiple** ($c_i \ge 0$) outputs?

## Fusing filters and handling variable output: Map–Pack and Expand

### Map–Pack fusion

In pipelines like collision detection—where a `map` tests many candidate pairs and only a tiny fraction actually collide—materializing the full `map` output to RAM only to discard 99% of it in a subsequent `pack` wastes memory bandwidth. **Map–Pack fusion** combines candidate evaluation with compaction so only surviving results are written out:

![[aapp-h2-data-slide-081.png|850]]

*Testing candidate pairs and packing only true collisions scales output traffic with actual hits rather than all tested pairs.* [[03-Patterns-c.pdf#page=81|PDF pages 80–81]].

Keep the cost distinction clear: fusion reduces **output memory traffic**, not the $O(n)$ compute work of testing all candidates—and if prefix computation sits between predicate evaluation and writing, you decide whether to buffer surviving values or recompute them.

### Expand: generalizing 0/1 masks to arbitrary output counts

Pack is the special case where each input $i$ produces $m_i \in \{0, 1\}$ outputs. **Expand** generalizes this to an arbitrary non-negative count $c_i \ge 0$ per producer (for example, each geometry primitive emitting $0, 1, 2,$ or $3$ sub-triangles). Once each producer computes its count $c_i$, a single **exclusive prefix scan** reserves a **disjoint output interval** $[o_i, o_i + c_i)$ for every producer:

$$
o_i = \sum_{j < i} c_j, \qquad M = \sum_{j=0}^{n-1} c_j.
$$

![[aapp-h2-data-slide-084.png|850]]

*Output counts `[2, 0, 0, 1, 0, 3, 2, 0, 1]` scan to exclusive start offsets `[0, 2, 2, 2, 3, 3, 6, 8, 8]` (total length 9). Producer 0 fills `[0, 2)`, producer 5 fills `[3, 6)`, and zero-count producers reserve empty intervals that share endpoints harmlessly.* [[03-Patterns-c.pdf#page=84|PDF pages 82–85]].

Notice how this mirrors Pack's collision-freedom proof: every non-empty interval $[o_i, o_i + c_i)$ is strictly disjoint from every other, so producers scatter their entire variable-length blocks concurrently without conflicts. *(On [[03-Patterns-c.pdf#page=85|PDF page 85]], treat `CopyOf` as copying the whole $c_i$-element block into `[o[i], o[i] + c[i])`, not a single scalar.)* Total work is $\Theta(n + M)$, and if one worker copies all $c_i$ elements of producer $i$ sequentially, overall parallel time also depends on $\max_i c_i$.

> **Bridge to domain ownership and memory layout:** We now have a complete toolkit for reorganizing data without write collisions. One decisive question remains before running on real multicore/SIMD hardware: **how should we divide the data across workers and arrange its fields in physical memory so caches and vector units run at full speed?**

## Domain ownership and memory layout

### Partitions and Segments: dividing ownership across workers

Connecting back to [[Designing Parallel Programs#Expose independent work]], dividing data into non-overlapping regions gives each worker exclusive ownership of its output slice:

- **Partitioning** splits a 1D or multidimensional domain into **equal-sized** non-overlapping tiles:

![[aapp-h2-data-slide-089.png|850]]

*Equal-sized non-overlapping tiles in 1D/2D give each worker a regular output region (though stencil reads may still cross halo boundaries, and equal element counts do not guarantee equal compute cost).* [[03-Patterns-c.pdf#page=89|PDF pages 86–89]].

- **Segmentation** splits a flat array into **variable-length** non-overlapping contiguous sub-arrays, represented by boundary flags or start-offset pointers—the exact same representation we already built in PageRank's `inPtr` and Expand's `o[i]`!

![[aapp-h2-data-slide-090.png|850]]

*Segments generalize partitions to unequal slice lengths, enabling irregular structures (graph adjacency rows, expanded blocks) to live contiguously in one flat array.* [[03-Patterns-c.pdf#page=90|PDF page 90]].

### AoS vs. SoA: how field layout turns vector code into unit-stride loads or costly gathers

Suppose we store $n$ 3D points `(x, y, z)` (with an optional output distance `d`). Logically it is the same data, yet we can lay it out in memory in two opposite ways—linked directly by the **Zip / Unzip** operations from Section 2 ([[03-Patterns-c.pdf#page=91|PDF pages 91–93]]):

- **Array of Structures (AoS):** `struct Point { float x, y, z; }; Point p[n];` places all fields of object $i$ side by side (`x0, y0, z0, x1, y1, z1, ...`). This gives great cache locality when a thread processes **all fields of one randomly selected object**.

![[aapp-h2-data-slide-092.png|850]]

*AoS clusters each object's fields contiguously, which means consecutive `x` values are separated by `sizeof(Point)` bytes.* [[03-Patterns-c.pdf#page=92|PDF pages 91–92]].

- **Structure of Arrays (SoA):** `struct Points { float x[n], y[n], z[n]; };` groups the **same field across consecutive objects** (`x0, x1, x2, ...`, then `y0, y1, y2, ...`).

![[aapp-h2-data-slide-093.png|850]]

*SoA makes each field a contiguous unit-stride array across objects.* [[03-Patterns-c.pdf#page=93|PDF page 93]].

### Alignment, padding, and tracing the 16-wide vectorized norm

Before tracing SIMD execution, notice how compilers align memory records to hardware boundaries ([[03-Patterns-c.pdf#page=94|PDF page 94]]):

![[aapp-h2-data-slide-094.png|950]]

*Illustrative padding options: forcing per-record alignment in AoS adds tail padding to **every** element, whereas aligning each field array in SoA pads at most once per array.* [[03-Patterns-c.pdf#page=94|PDF page 94]].

> [!note] Clarification on array indexing and padding
> In the 17 November lecture, the discussion of power-of-two record alignment mentions avoiding costly division instructions. In standard C/C++ ABIs, computing `&p[i]` uses **`base + i * sizeof(Point)`** (multiplication—or a shift when `sizeof` is a power of two—not division), and a struct of three 4-byte `float`s is naturally 12 bytes with 4-byte alignment rather than automatically padded to 16 bytes. Explicitly aligning each record to 16 bytes (for instance, for 16-byte vector alignment) trades extra memory ($1024 \times 16 = 16{,}384$ bytes vs. $12{,}288$ bytes) for simpler address shifts and aligned starts; SoA aligns each field array once at its base instead.

Now watch what happens when a 16-lane SIMD unit computes Euclidean norms $d_i = \sqrt{x_i^2 + y_i^2 + z_i^2}$ across 16 objects at a time ([[03-Patterns-c.pdf#page=95|PDF pages 95–98]]; notation `[i:16]` is vector pseudocode):

![[aapp-h2-data-slide-096.png|950]]

*Both versions perform the exact same arithmetic over 16 objects, but AoS must gather strided `x`, `y`, `z` fields from 16 separate records (and scatter `d` back), whereas SoA performs contiguous unit-stride vector loads and stores.* [[03-Patterns-c.pdf#page=96|PDF pages 95–98]].

This brings the entire chapter **full circle**:
- In **AoS** (say 12 bytes per `(x, y, z)` record), 16 consecutive `x` values sit 12 bytes apart across 16 structs. Filling one SIMD register with `x[i:16]` forces a **strided gather** (packing non-contiguous floats into a vector), repeating for `y` and `z`, and then **scattering** results back out.
- In **SoA**, `x[i:16]`, `y[i:16]`, and `z[i:16]` are each a single contiguous 64-byte **unit-stride vector load**, and `d[i:16]` is a single contiguous vector store (see [Intel Vectorization Guidelines](https://www.intel.com/content/www/us/en/docs/dpcpp-cpp-compiler/developer-guide-reference/2024-0/vectorization-programming-guidelines.html)).

Notice one subtle point: when all three fields are used, 16 points carry the exact same $16 \times 12 = 192$ payload bytes in both layouts—SoA wins on SIMD because of **contiguous unit-stride vector access** (and even saves bandwidth if a kernel touches only one field, such as `x`), whereas AoS remains preferable when scalar threads access all fields of sparse, randomly indexed objects.

## Synthesis and revision

### Key takeaways

- **Ownership defines race safety:** **Gather** (`b[i] = a[I[i]]`) owns outputs and is race-free under CREW; **Scatter** (`b[I[i]] = a[i]`) owns inputs and requires an explicit collision rule (**atomic**, **permutation**, **merge**, or **priority**), while still risking cache-line false sharing.
- **Amortize scatter into gather when iterating:** **PageRank** proves that a one-time $O(|V|+|E|)$ graph inversion (histogram + exclusive scan) replaces $K$ contended merge-scatter push rounds with atomic-free pull gathers whenever $T_{\mathrm{build}} < K(T_{\mathrm{scatter}} - T_{\mathrm{gather}})$.
- **One exclusive-scan trick unifies parallel reorganization:** computing write offsets via exclusive prefix scan turns **Pack** (1 class), **Split** (2 classes via $p_i = i - q_i$), **Bin** ($K$ classes / parallel counting sort), and **Expand** (variable counts $c_i \ge 0$) into **collision-free, stable scatters** in $O(\log n)$ scan depth—while moving those offsets to the read side yields **Unpack** and **Unsplit** as gathers.
- **Layout closes the loop:** **Zip/Unzip** converts between **AoS** (object locality) and **SoA** (unit-stride SIMD loads), determining whether vectorized loops run at peak throughput or fall back to costly gathers and scatters.

### Questions with short answers

1. **How can you tell immediately on an exam whether a pattern is a gather or a scatter?** Look at where the index map sits: indexed read (`out[i] = in[I[i]]`) is a **gather** (exclusive write); indexed write (`out[I[i]] = in[i]`) is a **scatter** (potential write collisions unless proven injective, as in Pack/Split/Bin).
2. **Why doesn't atomic scatter guarantee a deterministic output?** Atomicity prevents torn/corrupted writes so one intact contender survives, but leaves *which* thread writes last up to runtime scheduling.
3. **Why does pull PageRank still involve scatter work, and why can it still be faster?** Building the incoming CSR adjacency (`inNbr`) uses histogramming and atomic cursor reservation (scatter), but executes **once** before the loop; across many iterations, atomic-free pull gathers amortize that setup cost.
4. **In Pack, why don't discarded elements that share a prefix value overwrite a retained element?** Only elements with `mask[i] == 1` write; discarded elements (`0`) do nothing, and every retained `1` strictly increments the prefix seen by all later `1`s.
5. **Why is Split a scatter rather than a gather, even though it uses a prefix scan?** The scan computes the **write destination** `d[i]` (`out[d[i]] = input[i]`), making it a collision-free **permutation scatter**. Its inverse, Unsplit (`out[i] = splitInput[d[i]]`), is a gather.
6. **Why does `LastOf0 = ExScanOf0[last] + 1` fail on some masks in Split?** It assumes the last element is a `0`. When the last mask bit is `1`, it overcounts zeros by 1; always use $Z = q_{n-1} + (1 - m_{n-1})$.
7. **Why does SoA speed up SIMD loops over `(x, y, z)` points even though all 3 fields are read?** In AoS, loading 16 `x` values requires a strided gather across 16 structs; in SoA, those 16 `x` values are contiguous in memory, enabling unit-stride vector loads and stores.

### Original practice

**1. Shift safely.** Rotate `[2, 4, 6, 8]` left by two positions. Give the gather index map $I$ and explain why parallelizing `a[i] = a[(i+2) % 4]` in place fails.

> [!example]- Worked solution
> The gather index map is $I = [2, 3, 0, 1]$, producing $b = [6, 8, 2, 4]$ with one exclusive writer per output cell. Running `a[i] = a[(i+2) % 4]` in place in parallel introduces write-after-read (WAR) races: thread 0 may overwrite `a[0]` with `6` before thread 2 reads the original `a[0] = 2`, corrupting `a[2]`. Use a separate output buffer or synchronized cycle swaps.

**2. Fix the Split total.** Split `ABCD` with mask `[0, 1, 0, 1]` using a single zero-prefix scan. Compute $q_i$, $Z$, every destination $d_i$, and the final output.

> [!example]- Worked solution
> Counting zeros strictly before each position gives $q = [0, 1, 1, 2]$. Since the last mask bit is `1`, the exact zero count is $Z = q_3 + (1 - m_3) = 2 + 0 = 2$ (the slide's `+1` shortcut would wrongly give 3!).
>
> - `A` ($i=0, m=0$): $d_0 = q_0 = 0$
> - `B` ($i=1, m=1$): $d_1 = Z + (1 - 1) = 2$
> - `C` ($i=2, m=0$): $d_2 = q_2 = 1$
> - `D` ($i=3, m=1$): $d_3 = Z + (3 - 2) = 3$
>
> Destinations are `[0, 2, 1, 3]`, producing `ACBD`.

**3. Pack vs. Unpack lossiness.** Pack `ABCDE` under mask `[1, 0, 1, 0, 1]`, then Unpack the result with default `_`. Why does Unpack differ from Unsplit?

> [!example]- Worked solution
> Exclusive prefix of the mask is `[0, 1, 1, 2, 2]`, so Pack writes `A` to 0, `C` to 1, `E` to 2, yielding `ACE`. Unpack reads `packed[p[i]]` where `mask[i] == 1` and writes `_` otherwise, yielding `[A, _, C, _, E]`. Because Pack discards `0`-masked elements (`B`, `D`), Unpack cannot recover them, whereas Split preserves both classes so Unsplit is lossless.

**4. Expand intervals.** Five producers emit counts $c = [0, 3, 1, 0, 2]$. Compute the exclusive scan offsets $o_i$, each producer's half-open output interval $[o_i, o_i + c_i)$, and the total output length $M$.

> [!example]- Worked solution
> Exclusive prefix offsets are $o = [0, 0, 3, 4, 4]$ and total length is $M = 6$. The intervals are `[0, 0)`, `[0, 3)`, `[3, 4)`, `[4, 4)`, and `[4, 6)`. Empty intervals (`[0, 0)` and `[4, 4)`) write zero elements, so sharing endpoints with neighbors creates no conflict.

**5. PageRank pull break-even.** Inverting a fixed web graph takes $T_{\mathrm{build}} = 20\text{ ms}$. Each push iteration takes $9\text{ ms}$ and each pull iteration takes $6\text{ ms}$. What is the smallest integer number of iterations $K$ for which pull is strictly faster?

> [!example]- Worked solution
> Pull strictly wins when $T_{\mathrm{build}} < K(T_{\mathrm{scatter}} - T_{\mathrm{gather}})$, i.e., $20 < 3K \implies K > 6.67$. Thus $K = 7$ iterations ($T_{\mathrm{pull}} = 20 + 42 = 62\text{ ms} < T_{\mathrm{push}} = 63\text{ ms}$) is the first strict win.
