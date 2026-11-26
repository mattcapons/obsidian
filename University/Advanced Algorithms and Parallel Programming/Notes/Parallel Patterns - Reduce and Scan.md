---
tags:
  - aapp
  - lecture
part: second-half
deck: "03b"
source: "[[03-Patterns-b.pdf]]"
transcripts:
  - "[[fourth.txt]]"
transcript_status: current-edition-core-covered
---
# Parallel Patterns - Reduce and Scan

[[AAPP Index|Course index]] · Previous: [[Parallel Patterns - Dependencies and Map]]

## Overview and collective patterns

Map produces independent per-position results. **Reduce** combines a collection into one summary; **scan** produces a summary for every prefix. Both obtain parallelism by changing the shape of the dependency graph while preserving the intended combination of input values.

Sources: [[03-Patterns-b.pdf|28-page source deck]] and [[fourth.txt|current-year lecture continuation]]. The transcript covers the core reduce/scan discussion, including associativity, commutativity, vectorization, floating-point qualifications, work-efficient scan, tiling, and fusion. It does not narrate every numerical step or develop all applications; those explanations below come from the slides and supplementary reasoning. No timestamps are available. Later speech can refine these sections without replacing the note.

The slide outline names sorting, but the supplied deck stops after scan fusion. Sorting is therefore not treated as a developed topic of this deck. Partition, scatter, and gather are introduced as members of the collective family, not as fully supplied standalone lectures.

Source: [[03-Patterns-b.pdf#page=3|PDF pages 3–5]]. These algorithmic “collective patterns” describe what happens to a collection; they should not automatically be identified with the exact semantics of a similarly named MPI routine.

| Pattern | Input/output shape | Key dependency |
|---|---|---|
| Map | A collection to a collection of per-position results | Independent elemental computations |
| Reduce | A collection to one combined value | An ordered combination tree |
| Scan | A collection to a collection of prefix summaries | Prefix information propagated through a suitable graph |

We first establish reduce's algebra and cost, then address numerical behavior and fusion, then build scan from the same principles.

## Reduce an ordered collection

### Change parentheses while preserving the answer

Let the ordered inputs be $x_0,\ldots,x_{n-1}$ and the combiner be $\oplus$. Reduction computes their combined value. To replace a sequential chain by an order-preserving tree, require **associativity**:

$$
(a\oplus b)\oplus c=a\oplus(b\oplus c).
$$

An identity $e$ satisfies $e\oplus x=x=x\oplus e$. It is useful for empty inputs, padding, and initial accumulators. Addition uses 0, multiplication 1, and maximum uses a domain-appropriate lower identity such as $-\infty$ for extended real values. Initializing a maximum to 0 would be wrong for an all-negative collection.

![[aapp-h2-scan-slide-007.png|850]]

*The sequential left side accumulates one value at a time. The right side first combines independent neighboring groups, then combines their summaries.* [[03-Patterns-b.pdf#page=7|PDF pages 6–7]].

The correctness argument is local: every internal tree node summarizes the inputs in its subtree. If both children summarize consecutive input ranges correctly, combining the left summary with the right summary summarizes their union in order. Associativity permits the new grouping.

### Associativity does not require commutativity

Commutativity is the additional property $a\oplus b=b\oplus a$. An ordered tree can preserve input order while changing parentheses, so it need not assume commutativity. String concatenation illustrates the semantic distinction: `("a"+"b")+"c"` and `"a"+("b"+"c")` give `abc`, while swapping operands can give a different string. This example concerns order; variable-length concatenation is not assumed constant-cost.

The lecturer explicitly emphasizes this distinction in [[fourth.txt]], in the reduction discussion beginning with the requirement that the combiner be associative. A particular implementation may additionally regroup inputs by worker or SIMD lane in a way that permutes them. That implementation needs commutativity or a proof that its particular permutation is harmless. Vectorization itself does not universally require commutativity; the access and combination order determine the requirement.

### Trace the slide's addition example

Read the input order from the actual figures:

$$
x=[1,2,5,4,9,7,0,1].
$$

The sequential running totals are $1,3,8,12,21,28,28,29$:

![[aapp-h2-scan-slide-011.png|800]]

*Each blue operation consumes the previous partial result. The final value is 29.* [[03-Patterns-b.pdf#page=11|PDF pages 10–11]].

The balanced tree instead forms

$$
\begin{aligned}
[1+2,\ 5+4,\ 9+7,\ 0+1]&=[3,9,16,1],\\
[3+9,\ 16+1]&=[12,17],\\
12+17&=29.
\end{aligned}
$$

![[aapp-h2-scan-slide-013.png|800]]

*The completed tree has four, then two, then one combining operation. It changes the grouping, not the ordered list of leaves.* [[03-Patterns-b.pdf#page=13|PDF pages 12–13]].

For $n$ leaves, a binary reduction needs $n-1$ combining operations. A balanced tree has $\Theta(\log n)$ levels. With constant-cost operators and enough suitable processors, work is $\Theta(n)$ and depth is $\Theta(\log n)$, compared with the sequential chain's $\Theta(n)$ time. Idle processors near the root do not add useful operations to the work count.

### Adapt the tree to SIMD and practical worker counts

![[aapp-h2-scan-slide-008.png|850]]

*SIMD groups several combination operations into vector operations. The implementation must still preserve the order assumptions required by its combiner.* [[03-Patterns-b.pdf#page=8|PDF page 8]].

![[aapp-h2-scan-slide-009.png|850]]

*Each worker first reduces a tile; the lower chain combines the tile summaries sequentially. This trades very fine tasks for local work. A tree can replace that lower chain if its sequential cost becomes limiting.* [[03-Patterns-b.pdf#page=9|PDF page 9]].

For $p\le n$ workers, balanced contiguous tiles have roughly $n/p$ values. Local reduction takes $\Theta(n/p)$ time. The pictured sequential summary chain adds $\Theta(p)$, giving $\Theta(n/p+p)$. Replacing it with a balanced tree over the $p$ summaries instead gives $\Theta(n/p+\log p)$ in the idealized model. Contiguous summaries combined in order also preserve a noncommutative combiner's operand order. Launch, synchronization, and memory costs are additional practical concerns.

## Fuse map and reduce and control numerical error

### Avoid materializing values that only feed a summary

When $z_i=f(x_i)$ and the only required result is $\bigoplus_i z_i$, an intermediate vector need not always be stored. A worker can compute an elemental value and immediately contribute it to a local reduction:

![[aapp-h2-scan-slide-014.png|850]]

*The left arrangement materializes map outputs before reducing. The fused arrangement feeds generated values directly into the combination structure.* [[03-Patterns-b.pdf#page=14|PDF page 14]].

This is algorithmic map/reduce composition. It does not by itself imply a distributed MapReduce framework. Fusion saves an intermediate write/read stream, provided the values have no other required consumers and the transformation preserves their semantics.

### Dot product is a map followed by a reduction

For equal-length vectors,

$$
a\cdot b=\sum_{i=0}^{n-1}a_i b_i.
$$

The elemental map forms products and the reduction combines them by addition. For an original trace with $a=[1,2,3,4]$ and $b=[2,0,-1,3]$, products are $[2,0,-3,12]$, and their sum is 11. A fused implementation need not allocate that product array.

![[aapp-h2-scan-slide-016.png|850]]

*The dot-product formula exposes the two patterns. Geometrically it is also $\|a\|\|b\|\cos\theta$ for real Euclidean vectors.* [[03-Patterns-b.pdf#page=16|PDF pages 16–17]].

The boost-pad illustration on page 17 uses directional alignment as an analogy: perpendicular vectors have zero dot product, and larger aligned components contribute more. This motivates projection; it does not establish an actual game's physics implementation. The same multiply-then-sum structure appears inside matrix multiplication.

### Floating-point addition is not exactly associative

The arithmetic model matters. Finite-precision operations round intermediate results, so changing a reduction tree can change the answer. With ordinary binary64 round-to-nearest arithmetic and $L=2^{60}$, an original cancellation example is

$$
(L+(-L))+1=1,\qquad L+((-L)+1)=0,
$$

because the 1 in $(-L)+1$ is rounded away. Consequently, a difference need not always be a tiny relative error in the final result.

Source: [[03-Patterns-b.pdf#page=15|PDF page 15]] and the numerical-accuracy discussion in [[fourth.txt]]. Supplementary verification: [NVIDIA's floating-point white paper, operations and accuracy](https://docs.nvidia.com/cuda/floating-point/index.html#operations-and-accuracy) explains how grouping and rounding affect sums and dot products. Its mathematical discussion applies here; older hardware comparisons in that document are not adopted as current hardware facts.

Specify whether the application needs a particular operation order, reproducible results under a specified implementation, or an acceptable numerical error. Fusion into a multiply-add can also change where rounding occurs. A parallel sum is not automatically incorrect when it differs from a sequential floating-point baseline, but agreement or acceptable error must be assessed under the application's requirements.

## Define scan and its applications

### Every prefix has an output

An **inclusive scan** produces

$$
y_i=x_0\oplus x_1\oplus\cdots\oplus x_i.
$$

An **exclusive scan** produces the summary before the current element:

$$
z_0=e,\qquad z_i=x_0\oplus\cdots\oplus x_{i-1}\quad(i>0).
$$

For the addition input used above:

| Kind | Output |
|---|---|
| Inclusive | `[1,3,8,12,21,28,28,29]` |
| Exclusive | `[0,1,3,8,12,21,28,28]` |

Reduction returns only 29; scan preserves the intermediate prefix information. Sources: [[03-Patterns-b.pdf#page=18|PDF pages 18–19]]. The transcript's repeated “exclusive” around the definition is an automatic-speech/transcription ambiguity; the slide's include/exclude distinction resolves it.

### Why prefix information is useful

The applications listed on page 19 include lexical comparison and analysis, multi-precision addition, polynomial evaluation, sorting-related routines, deleting marked items, processor allocation, regular-expression search, image components, and tree computations. Their common requirement is to turn information about **what precedes a position** into a value available at that position. The slide lists the applications; it does not supply all of their algorithms, and the lecturer skips that list in the available speech.

A worked supplementary example makes one application concrete. Suppose flags `[1,0,1,1,0,1]` mark items to retain. Their exclusive sum is `[0,1,1,2,3,3]`. Each kept item writes to the position given by its exclusive prefix: old indices 0, 2, 3, and 5 go to positions 0, 1, 2, and 3. Those destinations are distinct and preserve the original order. The total count is the last prefix plus the last flag, namely 4.

This explains the deletion/compaction use without adding an unseen sorting chapter. [[PRAM#Inclusive scan, exclusive scan, and compaction]] provides a relevant archived prerequisite.

## Build parallel scans

### The sequential chain can be reorganized

![[aapp-h2-scan-slide-020.png|850]]

*The left scan carries each prefix into the next position. The right structure shares partial combinations to produce many prefixes with less dependency depth.* [[03-Patterns-b.pdf#page=20|PDF page 20]].

One approach updates prefixes in rounds whose covered range grows exponentially. For a representative doubling scheme, each stage reads the previous stage's values and combines an appropriate predecessor summary. The stage boundary or separate storage prevents accidentally using a value already changed within the same round. It takes $\Theta(\log n)$ stages and $\Theta(n\log n)$ work.

![[aapp-h2-scan-slide-022.png|850]]

*The PRAM sketch reuses partial values through concurrent reads, marked CR. Its broadcasts require the stated access permissions; parallel elapsed time alone does not specify total work.* [[03-Patterns-b.pdf#page=22|PDF page 22]].

The available lecture explicitly compares this earlier PRAM-style discussion with a work-efficient tree. These are alternative organizations, not conflicting definitions of scan.

### Up-sweep computes interval summaries

![[aapp-h2-scan-slide-021.png|850]]

*The first part reduces neighboring intervals. The second passes the prefix information needed to complete outputs. Intermediate summaries must remain available where the second part needs them.* [[03-Patterns-b.pdf#page=21|PDF page 21]].

For eight inputs `[1,2,5,4,9,7,0,1]`, an up-sweep produces pair summaries `[3,9,16,1]`, half summaries `[12,17]`, and total 29. Each internal node represents one contiguous interval of the ordered input.

### Down-sweep supplies what came before each interval

To describe an exclusive scan, associate each interval with its **incoming prefix**: the combination of every input strictly to its left. At the root that prefix is $e$. If a parent has incoming prefix $P$, its left child receives $P$; its right child receives $P\oplus L$, where $L$ is the left child's up-sweep summary. Preserve that order even if the operator is not commutative.

For addition, the root passes 0 to the left half and 12 to the right half. Their child prefixes are 0, 3, 12, and 28. Continuing to the leaves yields `[0,1,3,8,12,21,28,28]`. Combining each leaf prefix with its own input gives the inclusive result.

The invariant proves correctness: the left child has the same predecessors as its parent; the right child has those predecessors followed by the entire left interval. [Blelloch's original scan chapter, §1.2](https://www.cs.cmu.edu/~guyb/papers/Ble93.pdf) is the supplementary implementation reference for this tree method. See also [[PRAM#How the work-efficient tree scan works]] for the archived prerequisite treatment.

A balanced tree has logarithmic height. Each of its $n-1$ internal nodes performs constant work in each sweep, so scan has $\Theta(n)$ work and $\Theta(\log n)$ depth. The precise number of copies, writes, and arithmetic operations depends on the storage algorithm; the two-sweep argument does not mean literally every implementation executes exactly $2n$ instructions.

> [!note] Work, processor utilization, and energy are different measures
> The lecturer contrasts $n\log n$ work with a linear-work tree and uses energy as an intuition. Work counts operations under a model; it is not a measurement of joules. Keeping every processor busy is not a guarantee of efficiency if much of that work is avoidable. Reproducing the tree with barriers, scratch storage, or a specific memory-access discipline also introduces costs that the abstract depth omits.

### Trace a maximum scan from its figure

The maximum example's actual input order is `[1,4,0,2,7,2,4,3]`:

![[aapp-h2-scan-slide-024.png|900]]

*Both organizations produce the inclusive maxima `[1,4,4,4,7,7,7,7]`. The right-hand tree reuses interval maxima and propagates the necessary earlier-prefix information.* [[03-Patterns-b.pdf#page=24|PDF pages 23–24]].

The exclusive maxima would be `[-infinity,1,4,4,4,7,7,7]` for the extended-real identity. Do not copy input order from raw text extraction when it has interleaved labels from several rows of a diagram.

## Tile and fuse scan

### Three phases adapt the algorithm to available workers

![[aapp-h2-scan-slide-026.png|850]]

*Local tile work produces summaries, the middle phase scans those summaries, and the final phase supplies the correct carry to each tile.* [[03-Patterns-b.pdf#page=26|PDF pages 25–26]].

For contiguous tiles, first compute local totals. Next perform an exclusive scan over those totals to find the incoming prefix for every tile. Finally apply that prefix to the tile's local scan, or recompute the local scan starting from the incoming value. Intermediate total readiness and carry readiness must be ordered correctly.

With two-element tiles, the addition example becomes:

| Tile | Local inclusive scan | Tile total | Incoming offset | Final inclusive results |
|---|---|---|---|---|
| `[1,2]` | `[1,3]` | 3 | 0 | `[1,3]` |
| `[5,4]` | `[5,9]` | 9 | 3 | `[8,12]` |
| `[9,7]` | `[9,16]` | 16 | 12 | `[21,28]` |
| `[0,1]` | `[0,1]` | 1 | 28 | `[28,29]` |

The tile offsets are the exclusive scan of `[3,9,16,1]`. For a general operator, combine the incoming prefix on the left of the local prefix; addition can hide an ordering error because it commutes.

The pictured middle phase is a sequential chain over tile summaries; with $p$ balanced tiles, that organization takes $O(n/p+p)$ ideal time. Replacing the middle chain with a work-efficient parallel summary scan gives $O(n/p+\log p)$ time and $O(n)$ total useful work for $p\le n$. Under this latter organization, choosing approximately $n/\log n$ processors still gives logarithmic time and linear processor-time order. Practical block sizes also depend on memory hierarchy, synchronization, and the operator's actual cost.

### Fuse transformations when their values are needed

![[aapp-h2-scan-slide-028.png|850]]

*The left graph has explicit map stages around a tiled scan. The right merges compatible elemental work into the local scan phases, reducing intermediate materialization.* [[03-Patterns-b.pdf#page=28|PDF pages 27–28]].

For example, to scan $f(x_i)$, compute the mapped values while building local summaries instead of necessarily storing a separate full array. If a later pass needs those values again, decide whether to store or recompute them; purity, cost, and numerical behavior matter. Scan fusion must retain the inter-tile prefix dependencies and the defined output positions.

## Lecture extension: indexed gather

The end of [[fourth.txt]] introduces gather using slides not included in the four supplied decks. Preserve its central definition here as a labelled lecture extension, while leaving a full future deck note to its actual source material:

$$
b_i=a_{I_i},\qquad 0\le i<m.
$$

The index collection $I$ selects and reorders values from the input collection $a$. For `[A,B,C,D,E,F]` and indices `[1,5,1]`, the output is `[B,F,B]`. With separate output storage, each iteration owns its `b[i]`; repeated input indices create concurrent reads, not concurrent writes. A CREW model can support those reads directly, while EREW needs a suitable alternative. Valid indices and any input/output aliasing still require checking.

For constant-cost accesses, work is $\Theta(m)$ and ideal CREW time with $m$ processors is $\Theta(1)$. The transcript's final use of the word “scatter” conflicts with the read-by-index formula being described; that formula is indexed gather. This access-pattern use of “gather” is distinct from assuming the exact interface of MPI_Gather. The missing extension slides remain an explicit source gap.

## Synthesis and revision

### Compare the costs under one model

Assume constant-cost operators, suitable memory access, and enough processors; omit launch and communication overhead:

| Pattern/algorithm | Work | Dependency depth | Result |
|---|---|---|---|
| Map | $\Theta(n)$ | $\Theta(1)$ | Independent elemental results |
| Tree reduce | $\Theta(n)$ | $\Theta(\log n)$ | One summary |
| Representative doubling scan | $\Theta(n\log n)$ | $\Theta(\log n)$ | All prefixes |
| Work-efficient tree scan | $\Theta(n)$ | $\Theta(\log n)$ | All prefixes |

Associativity permits regrouping, commutativity permits operand permutation, and an identity supplies an empty prefix. Practical locality and numerical requirements can alter which valid implementation is preferable.

### Questions with short answers

1. **Why is associativity sufficient for an ordered reduction tree?** It changes parentheses while preserving the order of inputs.
2. **When does commutativity become necessary?** When the chosen algorithm permutes operands in ways not otherwise known to preserve the answer.
3. **What does a scan provide beyond reduce?** A summary for every prefix, rather than only the entire collection.
4. **What does the down-sweep carry represent?** The summary strictly before the interval being entered.
5. **Why scan tile totals exclusively?** A tile needs the sum or combination of previous tiles, excluding its own total.
6. **Does more processor activity mean less work?** No. The doubling scan can keep many processors active while performing asymptotically more operations than a work-efficient tree.

### Original practice

**1. Noncommutative operator.** For concatenation of `["A","B","C","D"]`, give the inclusive and exclusive scans with the empty string as identity. Which grouping changes are safe?

> [!example]- Worked solution
> Inclusive: `["A","AB","ABC","ABCD"]`. Exclusive: `["","A","AB","ABC"]`. Regrouping consecutive intervals is safe; swapping letters is not. For a right child, use `incoming + left-summary`, preserving order.

**2. Maximum identities.** Compute an inclusive and exclusive maximum scan of `[-5,-2,-9,-1]`.

> [!example]- Worked solution
> Inclusive: `[-5,-2,-2,-1]`. Exclusive: `[-infinity,-5,-2,-2]`, using a suitable lower identity. Starting with 0 would introduce an input value that was not present and give incorrect maxima.

**3. Tiled addition.** Partition `[3,1,4,1,5,9]` into tiles of two. Find local totals, exclusive tile offsets, and the inclusive scan.

> [!example]- Worked solution
> Totals are `[4,5,14]`; offsets are `[0,4,9]`. Local scans are `[3,4]`, `[4,5]`, and `[5,14]`. Adding the respective offsets gives `[3,4,8,9,14,23]`.

**4. Explain a numerical difference.** A serial and a tree-based floating-point dot product differ slightly. What should be checked before declaring one wrong?

> [!example]- Worked solution
> Check input equality, operation order, precision and rounding, use of fused multiply-add, and the application's error or reproducibility requirements. Also verify ordinary implementation correctness. A different valid rounding path can explain a difference, but does not establish that any observed error is acceptable.
