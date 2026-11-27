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

Parallel algorithms need a plan for **where values come from, who owns each output, and how data reaches that owner**. A large number of independent arithmetic operations helps little if their memory accesses create collisions, excessive traffic, or poor locality. This chapter develops a vocabulary for reorganizing data, then uses prefix scans to compute safe destinations and compares layouts for vectorized computation.

Sources: [[03-Patterns-c.pdf|98-page deck]], the closing indexed-gather discussion in [[fourth.txt]], and [[Fabrizio Ferrandi's Personal Room-20261117 1515-1 (transcribed on 27-nov-2026 00-01-19).txt|17 November lecture]]. The dated lecture resumes gather rather than starting a new topic, then covers the remaining core topics through AoS/SoA. Its date comes from the recording filename; the export contains no passage timestamps. Short recaps are integrated here rather than treated as a second gather lesson.

The reading path is gather → scatter and collision rules → PageRank ownership → scan-based packing and grouping → layout. Prerequisites are [[Parallel Patterns - Dependencies and Map#Use map for independent elements]] and [[Parallel Patterns - Reduce and Scan#Define scan and its applications]]. PDF pages 4–5 motivate designing data movement first; the power/performance comments are qualitative, not energy measurements.

## Gather values through an index map

### Separate the output position from the input address

For a source collection $a$ and valid indices $I_0,\ldots,I_{m-1}$, gather computes

$$
b_i=a_{I_i},\qquad 0\le i<m.
$$

The output has $m$ elements, matching the index collection's shape, while each output element has the source's element type. The source can be a different size. The elemental computation is a map whose body performs an indexed read:

```text
parallel for i = 0 .. m-1
    j = I[i]
    require 0 <= j < length(a)
    b[i] = a[j]
```

![[aapp-h2-data-slide-010.png|850]]

*The source is A–H and the indices are [1,5,0,2,2,4], so the output is [B,F,A,C,C,E]. Several arrows can leave the same source cell; each output still has one writer.* [[03-Patterns-c.pdf#page=10|PDF pages 6–18]].

This is the handoff between the end of `fourth.txt` and the opening of the 17 November lecture. The transcript's “getter” is gather. Reading `I[1]=5` means reading source cell `a[5]=F` and writing output cell `b[1]`; it does not mean reading source cell 1 or treating the value F as an index. Some intermediate animation captions mix these roles; follow the arrows and the formula.

### Prove safety and state the model

With immutable inputs and separate output storage, iteration $i$ exclusively writes $b_i$. Repeated indices create concurrent reads, not output collisions. A CREW PRAM supports those reads directly. With constant-cost accesses, work is $\Theta(m)$ and time with $m$ processors is $\Theta(1)$. EREW needs an implementation that respects exclusive reads; arbitrary shifted input/output aliasing also needs separate analysis.

“Random read” here means indexed or potentially irregular, not that the algorithm generates random numbers. On a real machine the addresses can scatter across cache lines and memory pages, so constant PRAM time is not a bandwidth or latency prediction. Assigning nearby output positions to a worker often improves writes even when its reads remain irregular.

![[aapp-h2-data-slide-020.png|850]]

*For the quiz indices [1,9,6,9,3], the output is [7,3,0,3,1]. Index 9 is read twice without creating a write conflict.* [[03-Patterns-c.pdf#page=20|PDF pages 19–22]].

## Exploit regular gathers

### Shifts specify their boundary behavior

A left shift by one uses $b_i=a_{i+1}$ where the source position exists. A complete algorithm must also specify the final output:

| Boundary rule | Left shift of [A,B,C,D] |
|---|---|
| Default value _ | [B,C,D,_] |
| Duplicate the last value | [B,C,D,D] |
| Rotate | [B,C,D,A] |

![[aapp-h2-data-slide-024.png|850]]

*The regular offsets stay the same through most of the array; the different schemes specify what happens at the edge. Right shifts have the corresponding first-element boundary issue.* [[03-Patterns-c.pdf#page=24|PDF pages 23–25]].

Regularity can enable vector instructions and contiguous transfers. This does not make an arbitrary in-place parallel shift safe: one worker might overwrite another's unread input. The separate-output formula or an otherwise valid ordered implementation must still preserve the intended values.

### Zip and unzip turn layout changes into index formulas

For two length-$n$ collections, zip interleaves matching elements:

$$
z_{2i}=a_i,\qquad z_{2i+1}=b_i.
$$

![[aapp-h2-data-slide-028.png|850]]

*Separate real and imaginary components become adjacent pairs. For reals [1,2,3] and imaginaries [10,20,30], the result is [1,10,2,20,3,30].* [[03-Patterns-c.pdf#page=28|PDF pages 26–29]].

Unzip reverses that arrangement by reading even and odd positions:

$$
a_i=z_{2i},\qquad b_i=z_{2i+1}.
$$

![[aapp-h2-data-slide-032.png|850]]

*The two output streams select different offsets with stride two. With separate storage, these particular zip/unzip examples can use exclusive reads and writes.* [[03-Patterns-c.pdf#page=32|PDF pages 30–33]].

The 17 November explanation derives the same even/odd indexing. More fields generalize the offset and stride. If fields have unlike types, a typed tuple/record representation must account for those types; “zip” does not imply an untyped C array containing arbitrary mixed values.

## Scatter with an explicit collision rule

### Move the index to the write side

Scatter distributes source elements to destinations:

$$
b_{I_i}\leftarrow a_i.
$$

![[aapp-h2-data-slide-040.png|850]]

*A–F use destinations [1,5,0,2,2,4]. D and E both target cell 2. The output domain must contain every valid destination; cells with no writer retain an explicitly specified initial/default state.* [[03-Patterns-c.pdf#page=40|PDF pages 34–43]].

Gather owns outputs and finds inputs; scatter owns inputs and computes outputs. If two indices coincide, simply putting the original loop on different threads does not define which value survives. Ordinary conflicting unsynchronized C/C++ writes cannot be justified as “whichever wins.”

The slide quiz illustrates a sequential overwrite result:

![[aapp-h2-data-slide-042.png|850]]

*Processing source indices in increasing order gives [0,1,3,unchanged,0,4]. Cell 3 has no writer. This is one ordered overwrite interpretation, not a unique answer for an unspecified parallel collision rule.* [[03-Patterns-c.pdf#page=42|PDF pages 41–43]].

For example, several source positions target output cell 1 and propose 0, 5, and 1. An arbitrary atomic-winner rule can retain one of those values; an increasing-source-order overwrite retains the final 1. State the rule before solving the problem.

### Choose the semantics before choosing synchronization

| Rule | Required result | Important condition |
|---|---|---|
| Atomic scatter | One complete contender value survives | Atomic writes prevent torn/conflicting plain accesses; the winner can remain nondeterministic |
| Permutation scatter | Every item has its own destination | A bijection between equally sized input/output domains gives a full permutation |
| Merge scatter | Combine all contributions to a destination | Unordered merging requires an appropriate associative, commutative operator |
| Priority scatter | Keep the contender with the best priority | Compare/update priority and payload as one correctly synchronized operation |

![[aapp-h2-data-slide-048.png|850]]

*Atomic scatter allows D or E at cell 2. Atomicity specifies valid updates; it does not specify their relative execution order.* [[03-Patterns-c.pdf#page=48|PDF pages 44–48]].

The lecturer also discusses histogram increments. An atomic increment is a read-modify-write operation that preserves all increments; it is more specific than merely atomically storing one contender's value.

![[aapp-h2-data-slide-049.png|850]]

*Changing the destinations to [1,5,0,2,3,4] removes the D/E collision. On the six populated positions this gives [C,A,D,E,F,B]; the picture also shows unused surrounding storage.* [[03-Patterns-c.pdf#page=49|PDF page 49]].

An injective destination map removes collisions but can still leave holes in a larger output. Full permutation additionally requires the destination domain to match. If a permutation's inverse is available, output owners can gather from the inverse map.

![[aapp-h2-data-slide-052.png|850]]

*Merge scatter adds contributions. In the displayed example, the colliding values 1 and 5 produce 6 at cell 2, starting from additive identity 0.* [[03-Patterns-c.pdf#page=52|PDF pages 50–52]].

The mathematical operation can be order-independent while its implementation still needs atomic updates, local aggregation, or another safe reduction scheme. Floating-point addition also inherits the rounding qualifications in [[Parallel Patterns - Reduce and Scan#Floating-point addition is not exactly associative]].

![[aapp-h2-data-slide-053.png|850]]

*Priority by largest source index selects E over D. A graphics analogy instead gives nearer geometry higher visibility priority; define how distance is translated into that priority.* [[03-Patterns-c.pdf#page=53|PDF page 53]].

The student's question in the 17 November recording identifies the implementation trap: two workers might both read an old priority, both decide to win, then write in the wrong order. A mutex around the comparison and both fields, or a suitable atomic combined-state algorithm, must protect the complete decision. Independent atomic writes to the priority and payload are not automatically sufficient.

### Distinguish collisions from false sharing

Distinct output cells can still occupy the same cache line. Different cores repeatedly writing those cells can cause coherence traffic: **false sharing**. This is a performance problem even when logical ownership eliminates a data race. Irregular scatter writes can also have poor locality. PDF page 54 therefore motivates converting repeated scatters to gathers when the conversion cost can be amortized; it is a design opportunity, not a theorem that every gather beats every scatter.

## Turn PageRank push into pull

### Start from the exact graph and update

![[aapp-h2-data-slide-055.png|1000]]

*The graph has A→C, B→C, C→A,D, and D→A,B. Every node has an outgoing edge. Start with rank 0.25 per node and damping d=0.85.* [[03-Patterns-c.pdf#page=55|PDF page 55]].

For this no-dangling-node graph,

$$
r_{\mathrm{next}}[v]=\frac{1-d}{N}
+d\sum_{u\to v}\frac{r[u]}{\operatorname{outdeg}(u)}.
$$

Use separate old/new rank arrays for one iteration. Reading partially updated ranks would implement another update scheme. The formula models a uniform random jump with probability $1-d$ and following a uniformly selected outgoing link with probability $d$. It is not simply a count of incoming edges: the source ranks and their out-degrees matter.

### Push creates a merge scatter

![[aapp-h2-data-slide-056.png|1000]]

*Each source distributes a share to its outgoing neighbors. A and B both add 0.2125 to next[C]; with base 0.0375, next[C] becomes 0.4625.* [[03-Patterns-c.pdf#page=56|PDF page 56]].

Initialize all `r_next` entries before starting contributions. Each edge then performs an atomic add or an equivalent correctly synchronized merge. Parallel sources expose work, but popular destinations can become contended. A phase boundary before swapping rank arrays ensures that every contribution is complete.

A full first-iteration check is

$$
r_{\mathrm{next}}=[0.25,\ 0.14375,\ 0.4625,\ 0.14375].
$$

Its entries sum to 1. The source formula explicitly assumes no dangling pages; a graph containing zero-out-degree vertices needs an additional rule rather than division by zero.

### Build incoming adjacency once

![[aapp-h2-data-slide-058.png|1000]]

*Destination histogram [2,1,2,1] becomes row pointers [0,2,3,5,6]. The last pointer is the total six edges. Each half-open row interval identifies one destination's incoming sources.* [[03-Patterns-c.pdf#page=58|PDF pages 57–58]].

The construction combines familiar patterns:

1. Histogram destinations to count each row's incoming edges.
2. Exclusive-scan those counts to compute row starts; append $|E|$.
3. Copy starts into mutable cursors.
4. For every edge $u\to v$, reserve a position in row $v$ and store $u$.

For the pictured fill order, `inNbr=[C,D,D,A,B,C]`. Thus A reads positions `[0,2)`, B `[2,3)`, C `[3,5)`, and D `[5,6)`. Keep `inPtr` unchanged; cursor increments would otherwise destroy the row boundaries.

In a parallel fill, multiple edges can reserve positions in one row. An atomic fetch-and-increment on that row's cursor can assign distinct slots, followed by completion before the structure is consumed. Histograms can also need atomic merging. The conversion moves some scatter work to preprocessing; it does not make that work disappear. Total construction work is $O(|V|+|E|)$ under the stated counting/scan model; contention can affect parallel time.

### Pull gives each destination a single writer

![[aapp-h2-data-slide-059.png|1000]]

*Worker C reads its incoming sources A and B, reduces their contributions locally, and writes next[C] once. The mathematical update is the same as push.* [[03-Patterns-c.pdf#page=59|Physical PDF page 59, printed label 58]].

A local reduction replaces repeated shared output updates. All workers read the old rank array and each owns its new rank cell. Skewed in-degrees can still cause imbalance, and irregular reads still cost memory traffic; single-writer ownership solves a particular contention problem rather than every performance problem.

![[aapp-h2-data-slide-060.png|1000]]

*The recurring iteration cost is traded against one-time graph inversion and extra adjacency storage.* [[03-Patterns-c.pdf#page=60|Physical PDF page 60, printed label 59]].

For $K$ iterations,

$$
T_{\mathrm{push}}=K T_{\mathrm{scatter}},\qquad
T_{\mathrm{pull}}=T_{\mathrm{build}}+K T_{\mathrm{gather}}.
$$

Pull wins in this model when $T_{\mathrm{build}}<K(T_{\mathrm{scatter}}-T_{\mathrm{gather}})$ and the difference is positive. As an original example, a 12 ms build and a 2 ms saving per iteration break even after six iterations and give a strict saving from seven. These numbers are illustrative, not a PageRank benchmark.

## Pack and unpack with prefix offsets

### Compute where retained items belong

Pack removes elements whose Boolean mask is false and keeps the others contiguous **in their original order**. Let $m_i\in\{0,1\}$ and define

$$
p_i=\sum_{j<i}m_j,\qquad
M=\sum_{j=0}^{n-1}m_j.
$$

Then, only when $m_i=1$, write `out[p[i]]=input[i]`.

![[aapp-h2-data-slide-065.png|850]]

*For A–H with mask 01100111, the exclusive prefix is [0,0,1,2,2,2,3,4] and the packed output is BCFGH.* [[03-Patterns-c.pdf#page=65|PDF pages 61–66]].

Why are writes unique? If two retained positions satisfy $i<k$, the prefix at $k$ includes at least the 1 at $i$, so $p_k>p_i$. Thus retained elements get increasing distinct destinations. Repeated prefix values at discarded elements are harmless because those elements do not write.

For $n>0$, output length is $M=p_{n-1}+m_{n-1}$; the empty input has length 0. The scan gives $\Theta(n)$ work and $O(\log n)$ depth with a work-efficient implementation and adequate processors. Predicate conversion and final exclusive writes have constant ideal depth. This is the lecturer's explanation that the scan, rather than the final copy, determines the overall bound. [Blelloch's prefix-sum chapter, section 1.3](https://www.cs.cmu.edu/~guyb/papers/Ble93.pdf) supplies the original scan-to-split/radix-sort connection.

> [!note] Read the pack code with the full input
> Page 66's diagram correctly starts from ABCDEFGH, but its typed `DataInput: BCFGH` is already the packed result. In the pack assignment, `DataInput[i]` must designate the original eight-element input. The five-element BCFGH collection is appropriate as the input to unpack on page 68.

### Unpack uses the same offsets as read addresses

![[aapp-h2-data-slide-068.png|850]]

*The mask and packed BCFGH reconstruct [_,B,C,_,_,F,G,H]. Discarded values are replaced by the chosen default; they cannot be recovered from the packed data.* [[03-Patterns-c.pdf#page=68|PDF pages 67–68]].

For each original position, write

$$
\mathrm{out}_i=
\begin{cases}
\mathrm{packed}_{p_i},&m_i=1,\\
\mathrm{defaultValue},&m_i=0.
\end{cases}
$$

Pack uses prefix results on the **write** side and is a collision-free scatter. Unpack uses them on the **read** side and is a gather. Its newly computed scan also gives $O(\log n)$ ideal depth; if the prefix map was retained, the remaining reconstruction alone has constant ideal depth. An inverse mask does not recreate discarded information.

## Split, unsplit and bin stably

### Split keeps both mask classes

Split places all mask-0 items first and all mask-1 items second, preserving order within each group. For `m=10011000` over ABCDEFGH, the result is BCFGHADE.

![[aapp-h2-data-slide-071.png|850]]

*The first group is B,C,F,G,H, followed by A,D,E. “Half” in the slide means a group, not a requirement that both groups have equal sizes.* [[03-Patterns-c.pdf#page=71|PDF pages 69–73]].

Let $q_i$ count zeros strictly before $i$, and let $Z$ be the total number of zeros. Counting ones separately gives $p_i$, but every earlier item is either zero or one, so

$$
p_i=i-q_i.
$$

One zero-prefix scan is consequently enough:

$$
d_i=
\begin{cases}
q_i,&m_i=0,\\
Z+i-q_i,&m_i=1.
\end{cases}
\qquad \mathrm{out}_{d_i}=\mathrm{input}_i.
$$

| Input | Mask | Earlier zeros q | Earlier ones i−q | Destination |
|---|---|---|---|---|
| A | 1 | 0 | 0 | 5 |
| B | 0 | 0 | 1 | 0 |
| C | 0 | 1 | 1 | 1 |
| D | 1 | 2 | 1 | 6 |
| E | 1 | 2 | 2 | 7 |
| F | 0 | 2 | 3 | 2 |
| G | 0 | 3 | 3 | 3 |
| H | 0 | 4 | 3 | 4 |

Each group has strictly increasing destinations, and their destination ranges are disjoint. This proves uniqueness and stability. It is a permutation scatter, even though its destination map was built through a scan.

> [!warning] Use the actual total, not an unconditional +1
> Pages 72–75 set `LastOf0=ExScanOf0[last]+1`. This works for the displayed mask because its final item is zero. In general use $Z=q_{n-1}+(1-m_{n-1})$, or the appended total at prefix position $n$. If the last item is one, adding 1 invents an extra zero. Handle $n=0$ separately.

### Unsplit applies the same map in reverse

![[aapp-h2-data-slide-075.png|850]]

*The grouped input BCFGHADE returns to ABCDEFGH using the original mask and its prefix offsets.* [[03-Patterns-c.pdf#page=75|PDF pages 74–75]].

The destination formula $d_i$ above becomes a source index: `out[i]=splitInput[d[i]]`. Split changes where each original item is written; unsplit lets each original position find that item again. Both preserve all values, unlike pack followed by default-filled unpack.

### Bin generalizes from two classes to K

![[aapp-h2-data-slide-076.png|850]]

*For keys [2,0,1,3,3,1,1,2] on A–H, stable grouping gives BCFGAHDE, with bin sizes [1,3,2,2].* [[03-Patterns-c.pdf#page=76|PDF pages 76–78]].

For each class $k$, scan the indicator $[\mathrm{key}_i=k]$ to find each member's within-bin rank. Scan class sizes to obtain bin offsets:

$$
B_k=\sum_{\ell<k}\mathrm{count}_\ell,\qquad
d_i=B_{\mathrm{key}_i}+
\#\{j<i:\mathrm{key}_j=\mathrm{key}_i\}.
$$

Here the offsets are `[0,1,4,6]` and A–H receive destinations `[4,0,1,6,7,2,3,5]`. Stability is precisely what lets binning serve as a digit pass in [[Sorting#Radix sort]]. The alternative on page 78 stably sorts by the bin key; an arbitrary comparison sort is not automatically stable.

For fixed $K$, the multiple-indicator-scan method has linear work in $n$ and logarithmic scan depth. If $K$ grows, its $K$ scans cost $O(Kn)$ work and potentially large temporary storage; account for combining the bin totals as well. A “logarithmic parallel time” statement requires sufficient processors and a parallel scan of offsets, not an uncharged serial loop over arbitrarily many bins.

![[aapp-h2-data-slide-079.png|1000]]

*These are supplied A100 measurements comparing a particular scan implementation with a particular sort implementation. They were not rerun for these notes.* [[03-Patterns-c.pdf#page=79|PDF page 79]].

The table shows scans winning for few bins and sorting becoming competitive as $K$ rises. Its `2 GiB, K=6` “takeover” annotation is not a strict sort win: 29.404160 ms for scans is still below 29.629440 ms for sorting. At `3 GiB, K=6`, sorting is marginally faster. OOM records memory limits in that experiment. Neither the annotation nor the “past 8” comment defines a universal crossover for other inputs, algorithms, or hardware.

## Fuse filtering and allocate variable output

### Map–pack fusion avoids storing discarded results

![[aapp-h2-data-slide-081.png|850]]

*A map tests candidate pairs; pack retains only actual collisions. Output traffic can scale with reported results rather than all tested candidates.* [[03-Patterns-c.pdf#page=81|PDF pages 80–81]].

Compute the predicate/result, determine retained positions, and store only required output values. Computing all candidates can still cost $O(n)$; reducing output traffic does not mean the rejected candidates cost no work. If prefix construction separates production from writing, decide whether expensive mapped results must be retained or recomputed.

### Expand reserves a disjoint interval per producer

![[aapp-h2-data-slide-084.png|850]]

*Each elemental computation can produce a different number of results; the final collection concatenates those groups in input order.* [[03-Patterns-c.pdf#page=84|PDF pages 82–85]].

Let $c_i\ge0$ be the number of values producer $i$ emits. Its exclusive prefix

$$
o_i=\sum_{j<i}c_j
$$

reserves interval $[o_i,o_i+c_i)$. Once counts and offsets are ready, copy that producer's values into its interval. Zero counts reserve empty intervals and can share offsets safely.

The source counts `[2,0,0,1,0,3,2,0,1]` give offsets `[0,2,2,2,3,3,6,8,8]` and total output length 9. Page 85's `CopyOf` assignment is schematic: a producer emitting three items must fill three consecutive cells, not only one scalar cell. The prefix phase can have logarithmic depth, but total work includes producing and copying $M=\sum c_i$ values. If one worker serially copies each producer's block, the largest $c_i$ also contributes to time.

## Partition the data domain

![[aapp-h2-data-slide-089.png|850]]

*Partitions are non-overlapping, equal-sized regions in one or more dimensions. Their ownership can remove conflicting output writes.* [[03-Patterns-c.pdf#page=89|PDF pages 86–89]].

![[aapp-h2-data-slide-090.png|850]]

*Segments are non-overlapping regions whose lengths may differ. Their starts can be recorded as offsets or flags.* [[03-Patterns-c.pdf#page=90|PDF page 90]].

Both are data decompositions, connecting to [[Designing Parallel Programs#Expose independent work]]. Disjoint regions prove independent writes only when the operations stay within those ownership rules. A stencil may still need neighboring input halos; equal element counts may also hide unequal computational costs. Segment boundaries describe irregular data, while a scheduling policy decides how workers handle its imbalance.

## Choose a layout for the access pattern

### AoS keeps fields of one object together

![[aapp-h2-data-slide-092.png|850]]

*Each array element is a record containing several fields. Accessing several fields of one selected object can use locality within that record.* [[03-Patterns-c.pdf#page=92|PDF pages 91–92]].

For example, `struct Point { float x, y, z; }; Point p[n];` stores records one after another. Iterating over `p[i].x` alone advances by `sizeof(Point)`, not necessarily one float.

### SoA keeps one field across objects together

![[aapp-h2-data-slide-093.png|850]]

*Separate x, y, and z arrays make same-field accesses across neighboring objects contiguous.* [[03-Patterns-c.pdf#page=93|PDF page 93]].

This is often useful when SIMD lanes process different objects. Each lane needs an x value; an SoA layout can load a contiguous x vector instead of gathering x fields from separate records. [Intel's vectorization guide](https://www.intel.com/content/www/us/en/docs/dpcpp-cpp-compiler/developer-guide-reference/2024-0/vectorization-programming-guidelines.html) explains this unit-stride advantage while also recognizing AoS locality when all components of a record are consumed. Neither layout is universally fastest, and neither automatically eliminates all false sharing.

### Alignment is a constraint, not a promise of power-of-two records

![[aapp-h2-data-slide-094.png|1000]]

*The dashed cells illustrate possible padding around records or component arrays. These are layout alternatives, not a guarantee that a compiler chooses every shown arrangement by default.* [[03-Patterns-c.pdf#page=94|PDF page 94]].

The lecture emphasizes alignment and offset computation. The important qualification is that an array address uses `base + i*sizeof(element)`, with constant field offsets where applicable; computing that address does not inherently require division. A record size need not be a power of two.

For an illustrative ABI with 4-byte floats and 4-byte record alignment, three floats can form a 12-byte record. Deliberately requiring 16-byte record alignment can add tail padding, increasing 1024 records from 12,288 to 16,384 bytes. That particular padding is an explicit layout choice, not a universal language default. SoA may instead require alignment at the start of each field array.

### Trace what the vectorized norm actually reads

![[aapp-h2-data-slide-096.png|1000]]

*Both versions compute distances $\sqrt{x_i^2+y_i^2+z_i^2}$ across groups of 16 objects. Their arithmetic matches; their data access differs.* [[03-Patterns-c.pdf#page=96|PDF pages 95–98]].

In a 12-byte AoS example, successive x addresses are 12 bytes apart. Sixteen x values occupy positions spread across sixteen records; similar gathers are needed for y and z. In SoA, sixteen x values form a contiguous 64-byte run, as do the y and z values. If all three fields are needed, both layouts contain the same 192 payload bytes for those sixteen records; SoA's benefit is the access organization, not an automatic reduction of all payload bytes by a factor of three.

The slides use array-section notation such as `[i:16]` to illustrate vectors. It is not ordinary ISO C/C++ array syntax. Actual vector code depends on compiler support and a valid treatment of tails, aliases, and alignment. Page 97's broad “prevents efficient vectorization” statement is a warning about this field-wise access pattern, not a proof that no AoS program can vectorize.

## Synthesis and revision

### Key takeaways

Gather owns outputs; scatter requires a destination and collision contract. Prefix scans turn retention flags, class labels, or output counts into safe ordered addresses. PageRank shows how preprocessing can replace repeated contended writes with local reduction and one output owner. Layout determines whether those accesses become efficient vector streams.

### Questions with short answers

1. **Why are repeated gather indices safe in the stated model?** They create shared reads of unchanged data, while outputs have distinct writers.
2. **Does atomic scatter define one deterministic answer?** Not without a deterministic winner or merge rule.
3. **Why does pull PageRank still involve scatter work?** Building incoming adjacency can require atomic histogramming and slot reservation, but that work is done once for a fixed graph.
4. **Why can discarded elements share prefix offsets?** They do not write; retained elements still receive strictly increasing destinations.
5. **Is split a gather because it uses a scan?** No. The prefix determines the write position, so it is a permutation scatter.
6. **What must survive to undo a split?** The grouped data plus the original class map or equivalent inverse addressing information.
7. **Why might SoA help SIMD?** Corresponding fields across objects become unit-stride streams.

### Original practice

**1. Shift safely.** Rotate [2,4,6,8] left by two. Give a gather index map and explain an in-place hazard.

> [!example]- Worked solution
> Indices [2,3,0,1] give [6,8,2,4]. With separate input/output, each destination has one writer. An arbitrary parallel in-place version can overwrite an old value before its consumer reads it; use a valid cycle/temporary-buffer strategy instead.

**2. Correct the split total.** Split ABCD with mask [0,1,0,1]. Compute the zero-prefix and destinations.

> [!example]- Worked solution
> The zero-prefix is [0,1,1,2], and total zeros is $2+(1-1)=2$. Destinations are [0,2,1,3], producing ACBD. The slide shortcut of adding 1 would incorrectly count three zeros.

**3. Undo packing.** Pack ABCDE under [1,0,1,0,1], then unpack with default _.

> [!example]- Worked solution
> Prefix [0,1,1,2,2] gives ACE. Unpacking gives [A,_,C,_,E]. B and D were discarded, so the packed collection and mask cannot reconstruct them.

**4. Reserve variable output.** Counts [0,3,1,0,2] are known. Give each producer's interval and the total size.

> [!example]- Worked solution
> Offsets are [0,0,3,4,4]. Intervals are [0,0), [0,3), [3,4), [4,4), and [4,6), with total size 6. Empty intervals can share endpoints without conflicting writes.

**5. Decide whether conversion pays.** A gather index costs 20 ms to build and saves 3 ms per repeated iteration. What is the first integer iteration count with a strict saving?

> [!example]- Worked solution
> Require $20<3K$, so $K=7$ is the first strict win under this cost model. Extra storage and changes to the access pattern may alter the real costs.
