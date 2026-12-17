---
tags:
  - aapp
  - recap
  - exam-prep
part: second-half
status: complete
created: 2026-12-07
updated: 2026-12-10
related:
  - "[[AAPP Index]]"
  - "[[Second Half Exam Question Bank]]"
---
# AAPP — Second Part Recap (Patterns, Pthreads, OpenMP & MPI)

[[AAPP Index|Course index]] · [[Second Part Pseudocode|Exam Pseudocode Sheet]] · [[Second Half Exam Question Bank|Exam Question Bank]]

Exam-ready reference for **Parallel Patterns**, **Pthreads & Task DAGs**, **OpenMP**, and **MPI**. Each section starts with a **compressed dictionary**, followed by a **1-paragraph breakdown + recognition visual + exam caveats** for every individual mechanism.

**Contents:** [[#1. Parallel Patterns (Dependences, Compute, Data Movement & Layout)]] · [[#2. Pthreads & Shared-Memory Synchronization (plus Task DAGs)]] · [[#3. OpenMP]] · [[#4. MPI (Distributed Memory, Point-to-Point & Collectives)]]

---

## 1. Parallel Patterns (Dependences, Compute, Data Movement & Layout)

*Full notes:* [[Parallel Patterns - Dependencies and Map]] · [[Parallel Patterns - Reduce and Scan]] · [[Parallel Patterns - Data Movement and Layout]]

### Pattern Dictionary

| Pattern               | What it does / Formula                                                                                       | Gather or Scatter?         | PRAM Work / Depth                                                                                  | Core Requirement / Notes                                                                                                                |
| --------------------- | ------------------------------------------------------------------------------------------------------------ | -------------------------- | -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| **Map**               | $y_i = f(x_i)$ (or $n$-ary, e.g., SAXPY $y_i = a x_i + y_i$)                                                 | Neither (1-to-1)           | $\Theta(n)$ / $\Theta(1)$ *(EREW)*                                                                 | Independent iterations, non-aliasing, "pure-ish" $f$; **DOALL** loop                                                                    |
| **Stencil**           | $y_i = f(x_{i-1}, x_i, x_{i+1})$ (fixed neighborhood)                                                        | Regular Gather             | $\Theta(n)$ / $\Theta(1)$ *(CREW)*                                                                 | Separate output buffer (double buffering) + boundary/halo policy                                                                        |
| **Reduce**            | $x_0 \oplus x_1 \oplus \cdots \oplus x_{n-1}$ (single scalar)                                                | Tree combine               | $\Theta(n)$ / $\Theta(\log n)$ *(EREW)*                                                            | **Associative** $\oplus$ + identity $e$ (`0` for `+`, `1` for `*`, $-\infty$ for `max`). Commutativity *not* needed if tree keeps order |
| **Scan (Prefix Sum)** | **Inclusive:** $y_i = \bigoplus_{j \le i} x_j$<br>**Exclusive:** $z_0 = e,\; z_i = \bigoplus_{j < i} x_j$    | Prefix tree                | **Blelloch:** $\Theta(n)$ / $\Theta(\log n)$<br>**Doubling:** $\Theta(n\log n)$ / $\Theta(\log n)$ | Associative $\oplus$ (+ identity $e$ for exclusive). Work-efficient = Up-sweep + Down-sweep; tiled on $p$ workers = $O(n/p + \log p)$   |
| **Gather**            | `b[i] = a[I[i]]` (output-owned indexed read)                                                                 | **Gather**                 | $\Theta(m)$ / $\Theta(1)$ *(CREW)*                                                                 | Output length $= \lvert I \rvert$. **Inherently race-free** (duplicate indices = safe concurrent reads)                                 |
| **Shift**             | `b[i] = a[i ± d]` (regular offset)                                                                           | Special **Gather**         | $\Theta(n)$ / $\Theta(1)$ *(EREW)*                                                                 | **Cannot run in place** in parallel (WAR race!). Needs boundary rule: zero/default, clamp, or rotate                                    |
| **Zip / Unzip**       | **Zip:** `z[2i]=a[i], z[2i+1]=b[i]` (SoA $\to$ AoS)<br>**Unzip:** `a[i]=z[2i], b[i]=z[2i+1]` (AoS $\to$ SoA) | Special **Gather**         | $\Theta(n)$ / $\Theta(1)$ *(EREW)*                                                                 | Stride-2 (generalizes to $k$-field AoS $\leftrightarrow$ SoA conversion); exclusive reads & writes                                      |
| **Scatter**           | `b[I[i]] = a[i]` (input-owned indexed write)                                                                 | **Scatter**                | $\Theta(n)$ / $\Theta(1)$ *(EREW if injective)*                                                    | Duplicate indices cause **write races**! Needs explicit collision rule + suffers false sharing                                          |
| **Pack**              | Filter/compact elements where `mask[i] == 1` (stable)                                                        | **Collision-free Scatter** | $\Theta(n)$ / $\Theta(\log n)$ *(EREW)*                                                            | `p = ex_scan(m)`; if `m[i] == 1`, `out[p[i]] = in[i]`. Length $M = p_{n-1} + m_{n-1}$                                                   |
| **Unpack**            | Spread `packed` back using original `mask` + `default`                                                       | **Gather**                 | $\Theta(n)$ / $\Theta(\log n)$ *($\Theta(1)$ if `p` saved)*                                        | **Lossy** (cannot recover dropped `0`s): `out[i] = m[i] ? packed[p[i]] : def`                                                           |
| **Split**             | Stable 2-way partition (`0`s in `[0,Z)`, `1`s in `[Z,n)`)                                                    | **Permutation Scatter**    | $\Theta(n)$ / $\Theta(\log n)$ *(EREW)*                                                            | **1 scan** of zeros $q_i$: `dest = (m[i]==0) ? q[i] : Z + (i - q[i])`                                                                   |
| **Unsplit**           | Exact lossless inverse of Split (requires mask `m`)                                                          | **Gather**                 | $\Theta(n)$ / $\Theta(\log n)$ *($\Theta(1)$ if `q` saved)*                                        | Same `dest` formula on the **read** side: `out[i] = split[dest]`                                                                        |
| **Bin**               | Stable $K$-way partition (**parallel counting sort**)                                                        | **Permutation Scatter**    | $\Theta(Kn)$ / $\Theta(\log n)$ *(multi-scan)*                                                     | $K$ indicator scans + bin-offset scan; good for small $K$, switch to **stable sort** for large $K$                                      |
| **Expand**            | Variable output $c_i \ge 0$ items per producer                                                               | **Collision-free Scatter** | $\Theta(n + M)$ / $\Theta(\log n + \max c_i)$                                                      | `o = ex_scan(c)` reserves disjoint slices `[o[i], o[i]+c[i])`, total $M = \sum c_i$                                                     |
| **Pipeline**          | Ordered stages $P_1 \to \cdots \to P_k$ overlapped across stream items                                       | Stage handoff              | Latency $kt$, $m$ items in $(m+k-1)t$                                                              | Flow (RAW) deps *inside* an item do **not** block pipelining! Needs $m \gg k$ & balanced stages                                         |
| **Workpile**          | Dynamic shared queue/pool; tasks can spawn new tasks                                                         | Dynamic pool               | Irregular / workload-dependent                                                                     | Fits unknown/recursive work (trees, search). Done only when `queue_empty && active_workers == 0`                                        |
| **Fork–Join**         | Parent spawns concurrent branches, waits until all finish                                                    | Hierarchical               | Span $= S$, Work $= W$                                                                             | Resumes **one** enclosing flow (unlike a **barrier**, where all peers continue together)                                                |

### Quick Sub-Dictionaries: Dependences, Scatter Rules & Memory Layout

| Dependence (`S1; S2;`) | Intersection | True / False? | Removable by Renaming? |
| --- | --- | --- | --- |
| **Flow (RAW)** `a=1; b=a;` | $OUT(S_1) \cap IN(S_2) \neq \varnothing$ | **True** (value flow) | **No** (only algorithmic rewrite if associative, e.g., Scan) |
| **Anti (WAR)** `b=a; a=1;` | $IN(S_1) \cap OUT(S_2) \neq \varnothing$ | **False** (name reuse) | **Yes** (copy/snapshot input or write separate output buffer) |
| **Output (WAW)** `a=f(x); a=b;` | $OUT(S_1) \cap OUT(S_2) \neq \varnothing$ | **False** (name reuse) | **Yes** (rename versions; keep final live version) |

| Scatter Collision Rule | Behavior on Colliding Cell | Cost / Synchronization |
| --- | --- | --- |
| **Permutation** | No duplicates in `I` (injective / bijection) | **Zero sync** (collision-free by construction) |
| **Atomic** | One intact contender survives (nondeterministic winner) | Serializes colliding threads via atomic stores |
| **Merge** | Combines all contenders with associative/commutative op (`+`) | Atomic RMW or local reduction (e.g., histograms, push PageRank) |
| **Priority** | Highest-priority contender wins deterministically (e.g., z-buffer) | Must compare-and-update `(priority, value)` in **one atomic action** (CAS/lock) |

| Memory Layout | Memory Order (`x, y, z`) | Wins When | SIMD Behavior |
| --- | --- | --- | --- |
| **AoS** (`Point p[n]`) | `x0 y0 z0 x1 y1 z1 ...` | Scalar thread touches all fields of one random object | **Bad:** strided gathers/scatters; per-record padding wastes space on *every* element |
| **SoA** (`float x[n], y[n], z[n]`) | `x0 x1 ...`, `y0 y1 ...` | Vector/SIMD loops or single-field sweeps | **Best:** contiguous unit-stride vector loads/stores; align each array once |

---

### Mechanism-by-Mechanism Breakdown (Parallel Patterns)

#### Dependences (`RAW`, `WAR`, `WAW`) & Loop Analysis
Two operations are independent if reordering them leaves the exact same observable result. Only **Flow (RAW)** is a true value dependence that cannot be renamed away; **Anti (WAR)** and **Output (WAW)** are false name conflicts removable via variable versioning or separate buffers. In loops, distinguish **loop-independent** (same iteration) from **loop-carried** (across iterations) dependences: a **DOALL** loop has zero loop-carried dependences, whereas a distance-$d$ RAW splits into $d$ independent residue chains, and a 2D recurrence along both `i` and `j` (`x[i][j] = x[i-1][j] + x[i][j-1]`) parallelizes along **anti-diagonal wavefronts** ($i + j = k$, separating hyperplanes).

![[aapp-h2-map-slide-018.png|650]]

- **Exam caveats:** Always follow the actual subscript—`a[i-5] = a[i] + 100` is **WAR** (removable by copying `a`), not RAW! Check for **disjoint even/odd columns** (often zero dependence despite `i-3`), and **interchange 2D loops** so the parallel loop is outer and inner C row-major accesses stay contiguous. Hidden mutable state inside `f` (e.g., a `static` counter or `rand()`) breaks parallelism even when array indices look disjoint.

#### Map & Fusion (Code / Cache Fusion)
**Map** applies an elemental function independently to each position ($y_i = f(x_i)$, or $n$-ary like SAXPY $y_i = a x_i + y_i$), giving $\Theta(n)$ work and $\Theta(1)$ ideal PRAM depth. Because simple map chains (`f` $\to$ `g` $\to$ `h`) are usually memory-bandwidth bound, **code fusion** collapses them into `h(g(f(x[i])))` so intermediates stay in registers (cutting 3-stage traffic from $6ns$ to $2ns$), while **cache fusion** processes small blocks of size $B$ through all stages so intermediates stay hot in L1/L2 cache.

![[aapp-h2-map-slide-039.png|650]]

![[aapp-h2-map-slide-054.png|650]]

- **Exam caveats:** Map requires non-aliasing arrays and a "pure-ish" $f$ (shared mutable state either races or serializes under locks). Even a pure DOALL loop rarely hits linear Amdahl speedup on real hardware because of memory-bandwidth saturation (SAXPY) and fork/join launch overhead ($O(\log n)$ dispatch depth vs. $\Theta(1)$ ideal PRAM). Code fusion is illegal if an intermediate array is needed later, and excessive fusion can cause register spilling.

#### Stencil
**Stencil** generalizes Map so each output cell reads a fixed relative neighborhood of inputs (e.g., 1D 3-point average $y_i = (x_{i-1} + x_i + x_{i+1})/3$ or 2D 5-point blur). Overlapping reads of an immutable input array are completely safe in parallel (CREW PRAM: $\Theta(n)$ work, $\Theta(1)$ depth for constant neighborhood size $k$), and tiling with **halo/ghost cells** maximizes cache reuse.

![[aapp-h2-map-slide-057.png|650]]

- **Exam caveats:** Never update a stencil **in place** in parallel (it creates WAR/RAW races with neighbors)—always use **double (ping-pong) buffering** (`in` $\to$ `out`, barrier, swap) and specify a boundary policy (zero padding, clamping, wrap-around, or halo).

#### Reduce & Map–Reduce Fusion
**Reduce** combines a collection into one summary $x_0 \oplus \cdots \oplus x_{n-1}$ using a balanced binary tree, cutting depth from $\Theta(n)$ to $\Theta(\log n)$ while keeping the **exact same total work** ($n - 1$ ops = $\Theta(n)$, work-efficient). On $p$ workers, each thread reduces a contiguous tile locally before combining $p$ summaries ($T_p = \Theta(n/p + \log p)$). **Map–Reduce fusion** (e.g., dot product $\sum a_i b_i$) feeds each mapped element straight into a local accumulator without materializing the intermediate product array.

![[aapp-h2-scan-slide-013.png|650]]

- **Exam caveats:** **Associativity** + identity $e$ are mandatory (`max` needs $-\infty$, never `0`!), whereas **commutativity is NOT required** as long as the tree preserves left-to-right operand order (e.g., string concatenation). IEEE floating-point addition is *not* strictly associative, so parallel tree sums can differ slightly (or catastrophically under cancellation) from serial order.

#### Scan (Inclusive / Exclusive & Blelloch vs. Doubling)
**Scan** returns every prefix summary: **inclusive** includes $x_i$, while **exclusive** starts at identity $e$ and combines only elements strictly before $i$. Naive **doubling (Hillis–Steele)** takes $\Theta(\log n)$ depth but wastes $\Theta(n \log n)$ work; the **work-efficient Blelloch tree scan** uses an **up-sweep** (computing interval totals) and a **down-sweep** (passing incoming left prefixes $P$ left, and $P \oplus L$ right) to hit $\Theta(n)$ work and $\Theta(\log n)$ depth. On $p$ workers, a **3-phase tiled scan** (local scan $\to$ exclusive scan of $p$ tile totals $\to$ add incoming offset to each tile) runs in $O(n/p + \log p)$.

![[aapp-h2-scan-slide-021.png|650]]

- **Exam caveats:** Exclusive scan is the master building block behind **Pack, Unpack, Split, Unsplit, Bin, Expand, and PageRank CSR inversion**. Keeping more processors busy (doubling) does *not* mean better efficiency when total work jumps from $\Theta(n)$ to $\Theta(n \log n)$. For non-commutative operators, always combine the incoming prefix on the **left** (`incoming + local`).

#### Gather (plus Shift, Zip & Unzip)
**Gather** assigns one worker per **output** cell (`b[i] = a[I[i]]`), so every thread writes exclusively to its own contiguous `b[i]` while reading indirectly from `a`. Duplicate indices in `I` only cause safe concurrent reads (CREW PRAM: $\Theta(m)$ work, $\Theta(1)$ depth, output length $= \lvert I \rvert$). **Shift** (`b[i] = a[i ± d]`) and **Zip/Unzip** (stride-2 interleaving/de-interleaving) are specialized regular gathers whose index map is a closed-form formula instead of an array.

![[aapp-h2-data-slide-010.png|650]]

- **Exam caveats:** Input of 100 + index array of 10 $\implies$ **Gather** (output size = 10). Gather is **always write-race-free** (merge collision resolution is *never* about Gather), though arbitrary indices still cause cache misses. **Shift** cannot run in place in parallel (WAR race—use a separate buffer + zero/clamp/rotate boundary rule).

#### Scatter & the 4 Collision Rules
**Scatter** flips ownership to the **input** side (`b[I[i]] = a[i]`), making writes indirect and creating **write collisions** whenever `I` has duplicates. Parallel scatter is undefined until you specify a collision rule: **Permutation** (injective `I`, zero sync), **Atomic** (one intact winner, nondeterministic), **Merge** (combine contenders with associative/commutative op like `+`), or **Priority** (highest-priority contender wins deterministically).

![[aapp-h2-data-slide-040.png|650]]

- **Exam caveats:** Even a collision-free **Permutation scatter** suffers **false sharing** (distinct destinations landing on the same 64-byte cache line) and poor write locality. In **Priority scatter**, reading old priority and writing value in two separate steps races—the compare-and-update of `(priority, value)` must be **one atomic action** (lock or CAS loop). Rule of thumb: whenever an algorithm repeatedly scatters onto the same structure, try to invert it into a Gather.

#### PageRank: Push (Scatter) $\to$ Pull (Gather) Inversion
PageRank iteratively computes $r_{\text{next}}[v] = \frac{1-d}{N} + d \sum_{u \to v} \frac{r[u]}{\operatorname{outdeg}(u)}$. **Push** loops over outgoing edges and adds shares into `r_next[v]`—a contended **merge scatter** hammering popular hubs with atomics every iteration. **Pull** inverts the graph **once** into incoming CSR format in 4 steps—(1) **histogram** destinations (`hist`), (2) **exclusive scan** (`inPtr` slice dividers), (3) copy to mutable `cursor`, (4) atomic scatter into flat `inNbr`—so every iteration becomes an atomic-free **gather** per vertex $v$.

![[aapp-h2-data-slide-058.png|700]]

- **Exam caveats:** The **base jump probability** $\frac{1-d}{N}$ models random teleportation so the surfer escapes closed link traps and guarantees unique convergence. Scatter does *not* vanish—it moves **once** into preprocessing, so Pull beats Push only when $T_{\text{scatter}} > T_{\text{gather}}$ and $K > \frac{T_{\text{build}}}{T_{\text{scatter}} - T_{\text{gather}}}$.

#### Pack & Unpack
**Pack** stably compacts elements where `mask[i] == 1` by computing `p = exclusive_scan(mask)` and conditionally writing `if (mask[i] == 1) out[p[i]] = in[i]` ($\Theta(n)$ work, $\Theta(\log n)$ depth). **Unpack** is its read-side dual: given `packed` and the original `mask`, it spreads values back via `out[i] = mask[i] ? packed[p[i]] : defaultValue`.

![[aapp-h2-data-slide-065.png|650]]

- **Exam caveats:** Keep the two checks straight: **`mask[i]` decides *whether* to write, while `p[i]` only decides *where***—so even when `A` and `B` both see `p = 0` (or `D, E, F` see `2`), `mask == 0` stays silent and only `mask == 1` writes (zero collisions!). Exam duality: **Pack = collision-free Scatter** (computed write index); **Unpack = lossy Gather** (computed read index, cannot recover discarded `0`s; drops to $\Theta(1)$ depth if `p` was saved).

#### Split, Unsplit & Bin
**Split** stably partitions into **2 classes** (`0`s in `[0, Z)`, then `1`s in `[Z, n)`) using just **one** exclusive scan of zeros $q_i$: since `#earlier 1s = i - q_i`, every destination is $d_i = q_i$ (if $m_i=0$) or $Z + (i - q_i)$ (if $m_i=1$), making Split a **permutation scatter** ($\Theta(n)$ work, $\Theta(\log n)$ depth). **Unsplit** uses the exact same $d_i$ on the read side (`out[i] = split[d[i]]`), making it a **lossless Gather**. **Bin** generalizes Split to **$K$ classes** (**parallel counting sort** for radix sort) via $K$ indicator scans + a bin-offset scan ($\Theta(Kn)$ work, $O(\log n)$ depth).

![[aapp-h2-data-slide-071.png|650]]

![[aapp-h2-data-slide-076.png|650]]

- **Exam caveats:** **Fix the slide's `LastOf0` bug!** Never compute $Z = q_{n-1} + 1$ (it overcounts by 1 whenever the last mask bit is `1`); always use **$Z = q_{n-1} + (1 - m_{n-1})$**. Don't call Split a gather just because it uses scan—it computes the **write** index, so it is a **permutation scatter**. For **Bin**, multi-scan dominates for small $K$, but blows up work/memory ($O(Kn)$, OOM) for large $K$, where **stable sorting** by bin key takes over.

#### Expand (Variable Output) & Map–Pack Fusion
**Expand** generalizes Pack from `0/1` masks to arbitrary non-negative output counts $c_i \ge 0$ per producer: a single exclusive scan `o = exclusive_scan(c)` reserves strictly disjoint slices `[o[i], o[i] + c[i])` so every producer scatters its variable-length block concurrently without conflicts (total work $\Theta(n + M)$, time also depends on $\max_i c_i$). **Map–Pack fusion** evaluates a filter predicate and compacts hits together without materializing rejected candidates to RAM.

![[aapp-h2-data-slide-084.png|650]]

- **Exam caveats:** Zero-count producers reserve empty intervals (`[2, 2)`) that write nothing, so shared endpoints never conflict. Map–Pack fusion cuts **output memory bandwidth** (scaling with hits, not candidates), not the $O(n)$ compute cost of testing every candidate.

#### Pipeline, Workpile, Fork–Join & Divide-and-Conquer
- **Pipeline:** splits processing into $k$ ordered stages ($P_1 \to \cdots \to P_k$) and overlaps *different* stream items concurrently (total time $(m+k-1)t$ vs. $mkt$). **Flow (RAW) dependences *within* one item do NOT block pipelining**—they define the stages! Scales well only when $m \gg k$ (amortize fill/drain) and stage costs are balanced (throughput is capped by the slowest stage).
- **Workpile:** a dynamic shared pool/queue of tasks serviced by workers where executing a task can spawn *more* tasks (ideal for trees, irregular search, unknown sizes—unlike static Map). **Caveat:** an empty queue alone does *not* mean done—terminate only when `queue_empty && active_workers == 0`.
- **Fork–Join vs. Barrier & Quicksort:** Fork–Join spawns concurrent branches and returns to **one** parent flow, whereas a **barrier** synchronizes existing peers so **all** continue together. In **Parallel Quicksort** (divide-and-conquer), spawning recursive subproblems is easy, but a **serial partition** leaves Span $\Theta(n) \implies \mathcal{P} = \Theta(\log n)$! Fix by parallelizing partition with **Split** ($O(\log^2 n)$ span) and adding a sequential cutoff for small subarrays.

#### Partitions, Segments & Memory Layout (AoS vs. SoA)
**Partitions** divide an array/grid into equal-sized tiles, while **Segments** split a flat array into variable-length contiguous slices via boundary offsets (exactly like PageRank's `inPtr` and Expand's `o[i]`). For multi-field records like 3D points `(x, y, z)`, **Array of Structures (AoS)** stores each object's fields side-by-side (`x0 y0 z0 x1 y1 z1`), whereas **Structure of Arrays (SoA)** groups each field contiguously (`x0 x1 ...`, `y0 y1 ...`)—and **Zip/Unzip** converts between them.

![[aapp-h2-data-slide-096.png|700]]

- **Exam caveats:** Even when all three fields `(x, y, z)` are read (same total payload bytes), **SoA beats AoS on SIMD** because loading 16 `x` values is one contiguous **unit-stride vector load** instead of a costly strided gather across 16 structs—and aligning each array in SoA pads once per array instead of padding *every* record in AoS. AoS still wins when scalar threads randomly access all fields of sparse objects.

---

## 2. Pthreads & Shared-Memory Synchronization (plus Task DAGs)

*Full notes:* [[OpenMP - Foundations and POSIX Threads]]

### Pthreads & DAG Dictionary

| Concept / API | Role & Signature / Formula | Critical Rule / Detail |
| --- | --- | --- |
| **Task DAG Metrics** | **Work** $W = \sum w_v$; **Span** $S =$ critical path; **Avg Parallelism** $\mathcal{P} = W/S$ | Lower bound: $T_p \ge \max(W/p, S)$; Speedup $\le \min(p, W/S)$; Utilization $= W/(p T_p)$ |
| **Process vs. Thread** | Threads live in **1 process**: **share** `Text`, `Data`, `Heap`, open FDs; **private** `Stack` & registers | Shared FDs mean thread I/O (`printf`) is *not* ordered/atomic across calls. Private stack is by convention, not hardware protection |
| **`pthread_create`** | `pthread_create(&tid, attr, fn, void *arg)` | Flat creation (any thread spawns any). Passes **one `void *` pointer** (no copy!) |
| **`pthread_join`** | `pthread_join(tid, void **result)` | Blocks until `tid` **terminates**, reclaims OS resources, fetches `void *` return |
| **`pthread_exit`** | `pthread_exit(void *retval)` | Ends *only* calling thread. In **`main()`**, keeps process alive until sibling threads finish (unlike `return`/`exit()`) |
| **`pthread_detach`** | `PTHREAD_CREATE_DETACHED` or `pthread_detach(tid)` | Auto-reclaims resources on exit; **cannot be joined**, but **can** still sync via mutex/condvar/barrier |
| **Mutex** | `pthread_mutex_lock` / `unlock` / `trylock` | **Mutual exclusion only** (does *not* enforce thread order or wait for completion!). Lock multiple mutexes in one global order to prevent deadlock |
| **Barrier** | `pthread_barrier_init(&b, NULL, K)` / `pthread_barrier_wait(&b)` | Reusable phase rendezvous for $K$ continuing threads. Returns `PTHREAD_BARRIER_SERIAL_THREAD` to 1 thread and `0` to the rest (neither is an error) |
| **Condition Variable** | `pthread_cond_wait(&cv, &m)` / `signal` / `broadcast` | Sleep without spinning until a shared predicate is true. Atomically unlocks `m` & sleeps; re-locks `m` on wake |

---

### Mechanism-by-Mechanism Breakdown (Pthreads & DAGs)

#### Task DAGs: Work ($W$), Span ($S$) & Average Parallelism ($\mathcal{P}$)
A Task DAG models each unit of work as a weighted node and each precedence/data dependency as a directed edge. **Work ($W$)** sums all node weights (serial time); **Span ($S$)** is the longest weighted source-to-sink chain (**critical path**, fastest possible time even with $\infty$ cores); **average parallelism** is $\mathcal{P} = W / S$, with lower bound $T_p \ge \max(W/p, S)$.

![[aapp-h2-omp1-slide-005.png|650]]

- **Exam caveats:** (1) $\mathcal{P}$ is an **average**, not a peak—a DAG with $\mathcal{P} = 1.67$ can still need **3 threads** to achieve Span $S$ (if peak width is 3). (2) If some DAG nodes represent **thread-management overhead**, sequential execution doesn't pay them, so max speedup over serial is $W_{\text{useful}} / S < W / S$. (3) If **two critical paths tie**, optimizing a node on only *one* path gives zero span gain—you must optimize a node shared by **both** paths!

#### Processes, Threads & Shared-Memory Data Races
Unlike isolated OS processes (MPI), **threads** execute inside **one process** and share `Text` (code), global/static `Data`, `Heap`, and open file descriptors—each thread only gets private registers (PC/SP) and a private `Stack`. Any unsynchronized concurrent access to the same location where at least one thread writes is a **data race** (e.g., two threads doing `s += 3` and `s += 4` suffer lost updates, and in C/C++ it is undefined behavior).

![[aapp-h2-omp1-slide-016.png|650]]

- **Exam caveats:** Thread I/O is **not** automatically correct just because threads share one process—shared file descriptors mean concurrent output calls interleave arbitrarily. A thread's stack is "private" only by convention, not hardware protection: passing `&local_var` to another thread lets it access (and race on or dangle into) that stack memory.

#### Pthreads Lifecycle (`pthread_create`, `join`, `exit`, `detach`)
Pthreads uses a **flat** creation model (any thread can spawn peers via `pthread_create`) and explicit synchronization. A **joinable** thread (the default) holds its exit status and OS resources until another thread calls `pthread_join(tid, &res)` to wait for termination and collect its `void *` result; a **detached** thread automatically reclaims resources on exit and can never be joined.

![[aapp-h2-omp1-slide-027.png|650]]

- **Exam caveats:** (1) **Never pass `&i`** of a loop counter to `pthread_create` (parent increments `i` before worker reads it—use a persistent `ids[i]` array or per-thread `struct`). (2) **Never return `&local_var`** from a worker (its stack disappears on exit—return heap or caller-owned memory). (3) Calling `return` in `main()` kills the **entire process** (including detached threads); call **`pthread_exit(NULL)`** in `main()` to let sibling threads finish. (4) **Detached threads CAN still be synchronized** using mutexes, barriers, and condition variables!

#### Mutexes (`pthread_mutex_lock` / `unlock` / `trylock`)
A **mutex** enforces **mutual exclusion** so at most one thread enters a critical section protecting shared state at a time. To keep parallelism scalable (as in Monte Carlo $\pi$), accumulate into a **private local variable** during the hot loop and lock the mutex only **once per thread** at the end to update the global total.

- **Exam caveats:** A mutex guarantees **neither arrival order nor completion**—locking `global_hits += local_hits` still needs a barrier or `pthread_join` before `main` reads `global_hits`, and locking `"Hello"` and `"World"` stops garbled characters but still lets `"World"` print first. Acquiring two locks in opposite orders (`A→B` vs. `B→A`) causes **deadlock**—always enforce one global lock order.

#### Barriers (`pthread_barrier_init` / `wait`)
A **barrier** is a reusable mid-computation **rendezvous** for $K$ continuing threads: every participant calling `pthread_barrier_wait(&bar)` blocks until all $K$ arrive, then all $K$ proceed together and the barrier resets for the next phase—ideal for **double-buffered (ping-pong) pipelines** where stages swap read/write buffers between windows without per-sample locks.

![[aapp-h2-omp1-slide-041.png|650]]

- **Exam caveats:** If `main` waits alongside $p$ workers, initialize the barrier with count **$p + 1$** (not $p$, or the last thread hangs forever!). A **barrier $\ne$ `pthread_join`**: barriers keep threads alive and never reclaim joinable OS resources. Exactly one thread receives `PTHREAD_BARRIER_SERIAL_THREAD` instead of `0`—do not treat that return value as an error.

#### Condition Variables (`pthread_cond_wait` / `signal` / `broadcast`)
A **condition variable** paired with a mutex lets threads **sleep without busy-waiting** until a shared-state Boolean predicate becomes true (used for ordering events like `"Hello"` before `"World"`, bounded producer–consumer queues, and **fixed-size Pthreads worker pools / workpiles**). `pthread_cond_wait(&cv, &m)` atomically releases `m` and sleeps, then reacquires `m` before returning when woken by `signal` (one waiter) or `broadcast` (all waiters).

![[aapp-h2-omp1-slide-034.png|650]]

- **Exam caveats:** **Always check the predicate in a `while (!pred)` loop, NEVER an `if`** (POSIX allows spurious wakeups, and another woken thread can steal the resource before you reacquire `m`). Signals are **not queued/remembered**—if nobody is waiting when signaled, the signal disappears, which is why the persistent shared predicate protected by `m` is mandatory.

---

## 3. OpenMP

*Full notes:* [[OpenMP - Foundations and POSIX Threads]] · [[OpenMP - Runtime, Tasks and SIMD]]

### OpenMP Construct & Clause Dictionary

#### A. Teams & Work-Sharing

| Construct / Clause | What it does | Barrier / Key Rule |
| --- | --- | --- |
| `#pragma omp parallel [clauses]` | Forks a team of threads (fork–join); **replicates** the entire `{ ... }` block on every thread | Implicit exit barrier (+ `flush`). **Encountering thread (`main`) IS thread `0`** (`num_threads(4)` = 4 total, not $1+4$) |
| `if(cond)` *(clause on `parallel`)* | If `false`, serializes team to **1 thread** (overrides `num_threads`) | **Never skips** the block—it still executes once serially |
| `#pragma omp for` / `parallel for` | Splits canonical `for` iterations across an existing team (or forks + splits) | No entry barrier; **implicit exit barrier** unless `nowait`. Doesn't fix loop-carried deps! |
| `collapse(k)` | Fuses $k$ tightly nested canonical loops into one iteration space | Only legal if all $k$ loops are independent (no loop-carried deps) |
| `#pragma omp sections` / `section` | `sections` (plural container) distributes `section` (singular) blocks; each runs **once** on some thread | Runtime chooses which thread runs which section (`main` doesn't run all!). Implicit exit barrier unless `nowait` |
| `#pragma omp single` | Runs block **once** on **any 1 thread** (whichever arrives first) | **Implicit exit barrier** (unless `nowait`) — waiting threads actively execute spawned tasks! |
| `#pragma omp master` *(or `masked`)* | Runs block **once** on **thread `0` only** | **NO implicit barrier** and **NO implied `flush`** |
| `nowait` | Strips the implicit exit barrier of `for`, `sections`, or `single` | Only legal when subsequent code has **zero dependence** on that construct's outputs |

#### B. Loop Scheduling (`schedule(kind[, chunk])`)

| Policy | Assignment Strategy | Pros / Cons / Best Fit |
| --- | --- | --- |
| `static` *(default)* | ~Equal contiguous blocks assigned upfront (`static, c` = round-robin chunks of $c$) | Lowest overhead, best cache locality; fails on uneven loops (use `static, c` for predictable skew like triangular loops) |
| `dynamic, c` | Runtime queue hands out chunks of size $c$ (default `1`) as threads finish | Great load balance for irregular costs; higher queue sync overhead & worse locality |
| `guided, c` | **Dynamic** request-based with exponentially shrinking chunks down to min $c$ | Low early sync overhead + fine tail balancing (note: *dynamic*, not static!) |
| `runtime` / `auto` | `runtime` reads `OMP_SCHEDULE` env var; `auto` delegates to compiler/runtime | `OMP_SCHEDULE` *only* affects `schedule(runtime)` loops |
| `schedule(simd:static, c)` | Rounds interior chunk sizes up to multiples of SIMD width $L$: $\lceil c/L \rceil L$ | Prevents misaligned scalar prologue/epilogue leftovers on each thread |

#### C. Data Scoping, Synchronization & Memory Model

| Construct / Clause | Exact Semantics | Critical Gotcha |
| --- | --- | --- |
| `shared(x)` | All threads access the **single original** `x` (default for outer & heap vars) | Does **not** protect against races or guarantee immediate visibility! |
| `private(x)` | Each thread gets an **uninitialized** local copy; original `x` is untouched | Reading before writing = UB (classic `private(offset)` exam bug!). Loop index & inner locals are already private |
| `firstprivate(x)` | Like `private(x)`, **initialized** from `x`'s incoming value at entry/task creation | **Shallow copy on pointers:** copies the *address*, not the pointed-to buffer! |
| `default(none)` | Compiler forces explicit scoping for every non-predetermined variable | Best practice; catches accidental sharing at compile time (`default(shared)` shares outer vars) |
| `reduction(op: var)` | Private identity-initialized copy per thread, combined with original `var` at exit | **Beats `atomic`/`critical`** (zero lock contention, **zero false sharing**). Watch FP rounding & `sum=0` with `*` |
| `#pragma omp critical[(name)]` | Mutual exclusion across blocks sharing `name` (unnamed blocks share 1 global lock) | Protects multi-statement updates; write `critical(foo)`, not literal `[foo]`. No ordering guarantee |
| `#pragma omp atomic [update\|read\|write\|capture]` | Hardware-atomic single scalar operation (e.g., `x += v`) | Only 1 simple memory op; heavy contention on one variable still ping-pongs its cache line |
| `#pragma omp barrier` | Explicit rendezvous for **all** threads in the team (+ implied `flush`) | Every team member must hit it or **deadlock**; also waits for all tasks to complete |
| `#pragma omp flush` | Synchronizes a thread's temporary view with shared memory | Implied at `barrier`, `parallel`/`critical` entry+exit, `for`/`sections`/`single` exit (no `nowait`). **Not** a barrier or lock; `volatile` is *not* sync |

#### D. Tasks & Cooperative Cancellation

| Construct / Clause | Exact Semantics | Critical Gotcha |
| --- | --- | --- |
| `#pragma omp task [clauses]` | Packages work into the runtime task pool (spawned inside `parallel` + `single`) | Runtime may defer *or* run immediately. Always use `firstprivate(p)` for loop/list pointers! |
| `#pragma omp taskwait` | Pauses current task until its **direct child tasks** finish | Does **not** wait for grandchildren! |
| `#pragma omp taskgroup { ... }` | Waits at closing `}` for **all** tasks created inside **and all descendants** | Preferred for recursive trees/DAGs and required target for `cancel taskgroup` |
| `depend(in\|out\|inout: addr)` | Orders **sibling tasks** via data-flow edges on **memory address `addr`** | Matches the *address* token (never inspects the *value*!). Enables pipelines & arbitrary DAGs without global barriers |
| `#pragma omp taskloop` | Converts a canonical loop into tasks; tune coarseness via `grainsize` or `num_tasks` | `grainsize` and `num_tasks` are **mutually exclusive** |
| `#pragma omp cancel <type>` | Raises construct's cancel flag and immediately jumps caller to construct end `}` | `<type>` $\in$ `{parallel, for, sections, taskgroup}` **must match innermost construct**; requires `OMP_CANCELLATION=true` |
| `#pragma omp cancellation point <type>` | Checks cancel flag: if `false`, skipped; if `true`, jumps straight to end `}` | Also checked implicitly at barriers. Flag is auto-scoped/reset per construct instance |

#### E. Intra-Core SIMD & GPU Offloading

| Construct / Clause | Exact Semantics | Critical Gotcha |
| --- | --- | --- |
| `#pragma omp simd` | Vectorizes loop across intra-core SIMD lanes (does **not** spawn threads) | Programmer guarantees no aliasing/unsafe deps; supports `reduction`, `private` |
| `safelen(k)` / `simdlen(L)` | `safelen(k)` = mandatory max concurrent lane distance; `simdlen(L)` = preferred width ($L \le k$) | Allows vectorizing ascending WAR loops (e.g., `a[i] = b[i] + a[i+17]` with `safelen(16)`) where `parallel for` fails! |
| `#pragma omp parallel for simd` | Combines **multi-core threads** (outer) + **intra-core SIMD** (inner) | Pair with `schedule(simd:static)` to avoid unaligned scalar tails |
| `#pragma omp declare simd` | Generates vector-callable versions of a helper function (`uniform`, `linear`, `inbranch`) | Needed when a SIMD loop calls a user function |
| `#pragma omp target` | Moves execution to an accelerator (GPU) — **1 thread only by itself!** | Falls back to CPU if no GPU or `if(false)`. Always pair with device parallelism! |
| `teams distribute parallel for` | `teams` (GPU thread blocks) + `distribute` (split across blocks) + `parallel for` (split within each block) | Two-level GPU hierarchy needed to saturate all GPU compute units |
| `map(to \| from \| tofrom \| alloc: arr[0:n])` | Explicit host $\leftrightarrow$ device data movement (`to`=in, `from`=out, `tofrom`=both/default, `alloc`=scratch) | Use minimal direction (`from` for write-only outputs) and amortize transfer cost $T_{\text{in}} + T_{\text{launch}} + T_{\text{compute}} + T_{\text{out}}$ |

#### F. Runtime Control & Precedence

- **Thread count precedence (when `if(cond)` is true):** `num_threads(k)` clause $>$ `omp_set_num_threads(k)` $>$ `OMP_NUM_THREADS` env var $>$ system default (usually logical core count). *(Query actual size inside a region with `omp_get_num_threads()`, ID with `omp_get_thread_num()`.)*
- **Key env vars:** `OMP_NUM_THREADS` (supports `3,2` for nested levels), `OMP_MAX_ACTIVE_LEVELS` (replaces deprecated `OMP_NESTED`), `OMP_THREAD_LIMIT`, `OMP_SCHEDULE`, `OMP_CANCELLATION=true`, `OMP_PROC_BIND`.

---

### Mechanism-by-Mechanism Breakdown (OpenMP)

#### `#pragma omp parallel`, Team Sizing & `if(cond)`
OpenMP executes in a **fork–join** model over an internal thread pool (OS threads are reused across regions, and without `-fopenmp` pragmas are silently ignored for incremental serial compilation). `#pragma omp parallel` forks a team and **replicates** its entire `{ ... }` body on every thread; the **dynamic extent** includes every helper function called from inside the region. When `if(cond)` is `true`, thread count follows `num_threads(k)` $>$ `omp_set_num_threads(k)` $>$ `OMP_NUM_THREADS` $>$ system default (and can oversubscribe physical cores).

![[aapp-h2-omp1-slide-046.png|650]]

- **Exam caveats:** (1) The encountering thread (`main`) **IS thread `0`**—`num_threads(4)` runs 4 threads total, never $1 + 4$. (2) A plain `for` loop inside `parallel` without `omp for` runs all iterations on *every* thread (duplicated work + races!). (3) A false `if(cond)` overrides `num_threads` and **serializes to 1 thread**—it **never skips** the block. (4) Functions in the dynamic extent run concurrently on all threads and must be thread-safe.

#### Nested Parallelism
Placing a `#pragma omp parallel` inside an already active `parallel` region lets every outer thread become **inner thread `0`** of its own sub-team (useful for coarse branches whose internals are also parallel, or giving 2 of 4 threads to `foo()`). Enable with `OMP_MAX_ACTIVE_LEVELS` / `omp_set_max_active_levels(k)` (and comma-separated `OMP_NUM_THREADS=3,2`), since `OMP_NESTED` / `omp_set_nested` are deprecated in OpenMP 5.2.

![[aapp-h2-omp2-slide-005.png|650]]

- **Exam caveats:** Outer `num_threads(A)` + inner `num_threads(B)` creates **$A \times B$ active threads** (e.g., $3 \times 2 = 6$, never $4 \times 3 = 12$ or $3 + 6 = 9$!). `omp_get_thread_num()` **resets to `0`** in every inner team (use `omp_get_level()` and `omp_get_ancestor_thread_num(level)` to distinguish threads). Usually avoid deep nesting in favor of a single flat team with `#pragma omp task` or `collapse(2)` to prevent oversubscription.

#### Work-Sharing: `for`, `sections`, `single`, `master` & `nowait`
Work-sharing constructs divide work across an **already existing team** (never creating threads on their own unless merged as `parallel for` / `parallel sections`). `for` splits canonical loop iterations; `sections` (plural container) distributes `section` (singular) blocks so each runs once on some runtime-chosen thread; `single` runs a block once on **any 1 thread**; `master` runs a block once on **thread `0` only**. All work-sharing constructs (`for`, `sections`, `single`) have an **implicit exit barrier** unless stripped with `nowait`.

![[aapp-h2-omp1-slide-053.png|650]]

- **Exam caveats:** (1) Inside `sections`, the runtime assigns threads dynamically (`main` does *not* run everything, and each `section` uses only 1 thread). (2) **`single` vs. `master`:** `single` = any 1 thread + implicit exit barrier (+ `flush`); `master` = thread `0` only + **NO barrier and NO flush**. (3) Adding `nowait` between two loops with RAW/WAR on the same array (especially if one runs forward and one runs backward) causes data races! (4) Never put a work-sharing construct inside an `if (tid < 2)` branch—every team member must encounter it.

#### Loop Scheduling (`static`, `dynamic`, `guided`, `runtime`)
`schedule(kind[, chunk])` controls how `#pragma omp for` assigns iterations to balance **coordination overhead** against **uneven iteration cost**. `static` assigns contiguous equal blocks upfront (zero queue overhead, best cache locality); `static, c` deals chunks round-robin (great for predictable skew like triangular loops); `dynamic, c` pulls chunks from a runtime queue on demand (best for unpredictable costs); `guided, c` dynamically shrinks chunks exponentially down to minimum `c`.

![[aapp-h2-omp1-slide-057.png|650]]

- **Exam caveats:** **`guided` is dynamic, NOT static** (ignore the slide typo on p. 58). `OMP_SCHEDULE` *only* controls loops declared `schedule(runtime)`. Scheduling never repairs loop-carried dependences!

#### Data Scoping (`shared`, `private`, `firstprivate`, `default(none)`)
Outer variables and heap buffers default to **`shared`** (one copy for all threads); loop induction variables of `omp for` and local variables declared *inside* `parallel` are predetermined **`private`**. `private(x)` gives each thread an **uninitialized** local copy; `firstprivate(x)` copies the incoming value of `x` into each thread's local copy; `default(none)` forces you to declare every variable explicitly so the compiler catches accidental sharing.

- **Exam caveats (top debugging questions!):** (1) `private(offset)` on `int offset = 5;` leaves `offset` **uninitialized** (UB—fix with `firstprivate(offset)` or leave read-only `offset` `shared`). (2) `firstprivate(ptr)` is a **shallow copy** of the pointer address, not the array contents! (3) Under `default(none)`, forgetting read-only scalars like `step` or `num_steps` is a **compile error**. (4) Listing a variable declared *inside* `parallel` in `firstprivate(...)` on a nested `omp for` is illegal. (5) In Monte Carlo $\pi$, initializing `unsigned int seed = 0;` per thread makes every thread generate identical random numbers—seed per thread with `omp_get_thread_num()`.

#### Synchronization, False Sharing & `reduction`
`#pragma omp critical(name)` enforces mutual exclusion on multi-statement shared updates (unnamed blocks share one global lock); `#pragma omp atomic` uses hardware atomics for one simple scalar update; **`reduction(op: var)`** gives every thread a private identity-initialized copy and combines them cleanly at exit. Replacing manual per-thread arrays (`sum[tid] += ...`) or per-iteration `atomic` updates with `reduction` eliminates **false sharing**—where threads writing *different* array slots fight over the **same 64-byte cache line**.

![[aapp-h2-omp2-slide-018.png|650]]

- **Exam caveats:** `sum[omp_get_thread_num()] += ...` has **zero data races** yet scales terribly due to 64-byte cache-line ping-pong. Using `atomic` per iteration on one shared `res` serializes execution for the same cache-line contention reason. Watch the **`sum = 0` product-reduction trap**: `int sum = 0; sum *= z[i];` stays `0` serially, whereas `reduction(*:sum)` initializes private copies to `1` and can trigger signed-integer overflow UB!

#### Relaxed Memory Model & `flush`
Under OpenMP's **relaxed memory model**, threads keep temporary views of shared memory (registers, store buffers, compiler reordering), so writing `shared(x)` does **not** make updates immediately visible to peer threads (e.g., `x=1; if(y==0)` vs. `y=1; if(x==0)` can see both zeros!). Visibility is guaranteed only at synchronization points that carry an **implied `flush`**: `barrier`, entry/exit of `parallel` and `critical`, and exit of `for`/`sections`/`single` (unless `nowait`).

![[aapp-h2-omp1-slide-070.png|650]]

- **Exam caveats:** `flush` is **NOT** implied at the entry of work-sharing constructs or at entry/exit of `master`. Neither a bare `#pragma omp flush` nor C's **`volatile`** keyword fixes a data race, provides mutual exclusion, or waits for other threads—always use structured barriers, locks/critical, atomics, reductions, or task `depend`.

#### Cooperative Cancellation (`cancel` & `cancellation point`)
OpenMP uses **cooperative ("best-effort") cancellation** (never violently killing OS threads mid-instruction) to exit parallel searches early once a target is found. One thread executes `#pragma omp cancel <type>` to raise that construct's internal stop flag and immediately jump to the construct's closing `}`; peer threads only exit early when they later hit an explicit `#pragma omp cancellation point <type>` (or any barrier)—otherwise the checkpoint is skipped and they continue normally.

![[aapp-h2-omp2-slide-030.png|650]]

- **Exam caveats:** (1) Requires **`OMP_CANCELLATION=true`** at runtime (off by default—silently ignored if false!). (2) Only 4 keywords exist (`parallel`, `for`, `sections`, `taskgroup`) and **must match the innermost enclosing construct** (`cancel parallel` inside `omp for` is illegal!). (3) The cancel flag is **auto-scoped and auto-reset** per construct instance (canceling Loop 1 never affects Loop 2). (4) Putting `cancellation point for` at the **head of a `for` loop** checks once *every iteration*; putting it only at the head of a one-shot `parallel` block only catches threads that haven't started yet. (5) `reduction` and `lastprivate` values are **undefined** if a construct is canceled.

#### Tasks (`task`, `taskwait`, `taskgroup`, `taskloop`)
When work is dynamic, irregular, or recursive (linked lists of unknown length, unbalanced binary trees, recursive DFS—where static `for` and `sections` fail), `#pragma omp parallel` + `#pragma omp single` lets one thread generate lightweight `#pragma omp task` "tickets" into the runtime pool. Peer threads waiting at `single`'s implicit exit barrier **do not sit idle**—they immediately pull and execute tasks while `T0` is still spawning! Use `#pragma omp taskloop` (with mutually exclusive `grainsize` or `num_tasks`) to batch loop iterations into coarser tasks.

- **Exam caveats:** (1) **Barrier behavior:** without `nowait`, peer threads wait at `single`'s exit barrier until `single` *and* all tasks finish; with `single nowait`, they can immediately proceed to independent statements after `single` (still synchronizing at the end of `parallel`). (2) Always capture loop/list pointers with **`firstprivate(p)`** (remember it is shallow—keep the nodes alive!). (3) **`taskwait` vs. `taskgroup`:** `taskwait` waits only for **direct children**; **`taskgroup`** waits for all spawned tasks **and all nested descendants** (essential for recursive trees!). (4) On an *ordered BST*, searching both subtrees with tasks wastes work; on **BFS**, use level-synchronous `omp for schedule(dynamic)` with a barrier per level (recursive tasks without barriers become DFS!).

#### Task Dependencies (`depend`) & Pipelines / Arbitrary DAGs
To express multi-stage **pipelines** (`I/O read → compute → post-process` overlapped across chunks) or **non-series-parallel DAGs** (where cross-edges break `sections`), attach `depend(in: ...)`, `depend(out: ...)`, or `depend(inout: ...)` to sibling tasks inside `parallel` + `single` + `taskgroup`. An `in` task waits until all previously generated sibling `out`/`inout` tasks on that same token complete, while multiple `in` readers can run concurrently.

![[aapp-h2-omp2-slide-041.png|650]]

- **Exam caveats:** `depend(in: status[i])` tracks the **memory address** of `status[i]` as a synchronization token—it **never inspects its numerical value**! Matching tasks must be siblings in the same scope, token storage must outlive the tasks, and `priority` is only a scheduling hint (never enforces correctness—use `depend` for ordering).

#### Intra-Core SIMD (`simd`, `safelen`, `parallel for simd`, `declare simd`)
`#pragma omp simd` tells the compiler to execute loop iterations across intra-core vector lanes (e.g., 256-bit AVX = 8 `float`s or 4 `double`s) without creating OS threads, shifting aliasing/dependence responsibility onto the programmer. Combining **`#pragma omp parallel for simd`** exploits both multi-core MIMD and intra-core SIMD simultaneously, while `#pragma omp declare simd` generates vector-callable variants of helper functions called inside SIMD loops.

![[aapp-h2-omp2-slide-051.png|650]]

- **Exam caveats:** (1) **Bounded ascending WAR (`a[i] = b[i] + a[i+17]`):** illegal under `parallel for` (arbitrary thread order can overwrite `a[i+17]` early), yet **legal under `#pragma omp simd safelen(16)`** because ascending chunks of width $\le 16$ finish reading before later chunks overwrite! (`safelen` is the mandatory correctness ceiling; `simdlen` is only a preference $\le \text{safelen}$.) (2) **`schedule(simd:static, 5)`** rounds interior chunk sizes up to multiples of SIMD width $L$ ($\lceil 5/L \rceil L$, e.g., 8 for $L=4$) to eliminate misaligned scalar tails.

#### GPU Offloading (`target`, `teams distribute`, `map`)
`#pragma omp target` portably offloads a region from host CPU to an accelerator (NVIDIA/AMD GPU) without vendor lock-in (falling back to CPU if no GPU or `if(false)`). Because GPUs have a two-level hardware hierarchy (many independent compute units/blocks $\times$ threads inside each block) and separate physical RAM, full GPU offloading combines `#pragma omp target teams distribute parallel for` with explicit **`map`** clauses (`to`, `from`, `tofrom`, `alloc`).

![[aapp-h2-omp2-slide-063.png|650]]

- **Exam caveats:** (1) **`target` alone runs only 1 thread on the GPU**—you need **`teams`** (create independent GPU thread blocks), **`distribute`** (split loop chunks across blocks), and **`parallel for`** (split each block's chunk across its threads) to saturate the GPU. (2) Minimize host $\leftrightarrow$ device copies (`map(from: y[0:n])` instead of `tofrom` for write-only outputs, `alloc` for device scratchpads), and make sure heavy compute or persistent device mappings amortize $T_{\text{in}} + T_{\text{launch}} + T_{\text{compute}} + T_{\text{out}}$.

---

## 4. MPI (Distributed Memory, Point-to-Point & Collectives)

*Full notes:* [[MPI - Distributed Memory and Point-to-Point Communication]] · [[MPI - Communicators and Collective Communication]]

### MPI Dictionary

#### A. Architecture, Lifecycle & Identity

| Concept / Routine | What it does / Role | Critical Rule / Detail |
| --- | --- | --- |
| **MPI vs. Open MPI / MPICH** | **MPI** = open PDF standard (MPI 4.1); **Open MPI / MPICH / Intel MPI** = concrete implementations | Rely *only* on standard guarantees (never local eager-buffer quirks!) |
| **Implementation Stack** | `libmpi.so` (runtime), `mpicc`/`mpicxx` (wrappers), `mpirun`/`mpiexec` (process launcher) | `mpirun -np P ./app` spawns $P$ **separate OS processes** (isolated RAM!) |
| `MPI_Init_thread(&argc, &argv, req, &prov)` | Initializes MPI, strips launcher CLI flags, negotiates thread-safety level | Check `prov >= req`: `SINGLE < FUNNELED < SERIALIZED < MULTIPLE` |
| `MPI_Finalize()` | Shuts down MPI cleanly | All pending requests must finish first; cannot re-initialize afterward |
| `MPI_COMM_WORLD` / `MPI_COMM_SELF` | Predefined communicators (**opaque handles**): all $P$ ranks vs. solo 1-rank communicator | Each communicator = **process group + isolated message context** |
| `MPI_Comm_size` / `MPI_Comm_rank` | Queries total processes in `comm` (`size`) and local ID (`0 .. size-1`) | Takes output pointers (`&size`, `&rank`); return value is error code (`MPI_SUCCESS`) |

#### B. Point-to-Point Communication (Blocking & Non-Blocking)

| Routine | Mode / Behavior | Critical Rule / Detail |
| --- | --- | --- |
| `MPI_Send` *(+ `_c`)* | **Standard blocking send:** returns once `buf` is safe (MPI chooses eager buffer OR rendezvous) | `count` = **elements, not bytes** (`_c` uses 64-bit `MPI_Count`). Symmetric `Send`/`Send` can deadlock! |
| `MPI_Ssend` / `MPI_Bsend` / `MPI_Rsend` | **Synchronous** (waits for Recv), **Buffered** (`MPI_Buffer_attach`), **Ready** (assumes Recv already posted) | All four are **blocking** (buffer safe on return); `Rsend` without posted Recv = UB |
| `MPI_Recv` *(+ `_c`)* | **Blocking receive:** waits for matching send + full transfer into `buf` + `status` | `count` = **max capacity** (fewer OK via `MPI_Get_count`; more = overflow/truncation!). Supports `MPI_ANY_SOURCE`/`MPI_ANY_TAG` |
| `MPI_Probe` | **Blocking peek BEFORE `MPI_Recv`:** waits for matching message without consuming payload | Inspect `status` + `MPI_Get_count` $\to$ `malloc` exact buffer $\to$ `MPI_Recv` pinning `status.MPI_SOURCE`/`MPI_TAG` |
| `MPI_Isend` / `MPI_Irecv` *(+ `_c`)* | **Non-blocking ("Immediate"):** posts transfer & returns immediately with `MPI_Request req` | **Golden rule:** never modify send `buf` or read/write recv `buf` until completion! Interoperable with blocking calls |
| `MPI_Wait` / `MPI_Test` | Completes an `MPI_Request` (**blocking** vs. **non-blocking poll** setting `flag != 0`) | Both drive MPI's progress engine; works for both `Isend` and `Irecv` |
| `MPI_Cancel(&req)` | Requests cancellation of a pending receive (`MPI_Irecv`) | **Must still call `MPI_Wait`/`MPI_Test` afterward** to free internal handle! Send-cancel is deprecated in MPI 4.1 |

#### C. Communicators & Collective Operations *(Every rank in `comm` must participate!)*

| Routine | Shape / Role | Critical Rule / Detail |
| --- | --- | --- |
| `MPI_Comm_dup(comm, &new)` | Clones `comm` (same group & ranks, fresh isolated context) | Library safety & safe freeing in loops (never free `MPI_COMM_WORLD`!) |
| `MPI_Comm_split(comm, color, key, &new)` | Partitions `comm` into disjoint subgroups by `color`, ranked by ascending `key` | `color = MPI_UNDEFINED` excludes rank (`new = MPI_COMM_NULL`); ties broken by old rank |
| `MPI_Group_incl`/`excl` + `Comm_create[_group]` | Builds arbitrary or **overlapping** rank subsets locally, then creates communicator | `MPI_Comm_create` collective over old `comm`; `MPI_Comm_create_group` collective *only* over included ranks |
| `MPI_Comm_free(&comm)` | Collective release of derived communicator (`*comm = MPI_COMM_NULL`) | Never call on `MPI_COMM_WORLD`, `MPI_COMM_SELF`, or `MPI_COMM_NULL` |
| `MPI_Barrier(comm)` | Explicit global rendezvous: no rank returns until **all** enter | Only basic collective guaranteeing global synchronization; use deliberately (adds idle wait) |
| `MPI_Bcast(buf, count, type, root, comm)` | **One $\to$ all identical copy** from `root` to every rank ($O(\log P)$ tree) | Single `buf` arg (input on `root`, pre-allocated output on non-roots) |
| `MPI_Gather` / `Gatherv` / `Allgather` | **All $\to$ one** (or all) rank-ordered concatenation into `recvbuf` | **`recvcount` is PER PROCESS, NOT total!** `recvbuf` ignored on non-roots; `v` = variable counts + `displs` |
| `MPI_Scatter` / `Scatterv` | **One $\to$ all** distinct contiguous slices dispatched from `root` | **`sendcount` is PER PROCESS, NOT total!** `sendbuf` ignored on non-roots; `v` = leftovers / uneven slices |
| `MPI_Reduce` / `MPI_Allreduce` | **Element-wise** associative reduction across ranks (`MPI_SUM`, `MPI_MAX`, `MPI_LAND`, `MPI_MAXLOC`) | `count = k` gives **$k$ independent per-index reductions** (output size = $k$, NOT 1 scalar!). `MAXLOC` uses paired types (`MPI_FLOAT_INT`, `MPI_DOUBLE_INT`) |

---

### Mechanism-by-Mechanism Breakdown (MPI)

#### Distributed Memory, Standard vs. Implementations & `mpirun`
Cache-coherent shared memory hits a physical hardware wall well below millions of cores, so supercomputers connect thousands of independent shared-memory nodes over a high-speed interconnect (making **hybrid MPI + OpenMP** standard: `--nodes` across machines, `--ntasks-per-node` for MPI ranks, `--cpus-per-task` for OpenMP threads). **MPI** is an open PDF specification (MPI 4.1) optimized for HPC communication performance rather than internet fault tolerance, while **Open MPI**, **MPICH**, and **Intel MPI** are concrete implementations supplying `libmpi`, compiler wrappers (`mpicc`), and the launcher (`mpirun` / `mpiexec`).

![[aapp-h2-mpi1-slide-006.png|650]]

- **Exam caveats:** (1) `mpirun -np 4 echo hello world` prints `hello world` **4 times** (in unspecified order)—`mpirun` spawns 4 independent OS processes for *any* binary, even non-MPI programs! (2) **Do you need a mutex in pure single-threaded MPI? No!** Each MPI process has an isolated virtual address space, so thread-level shared-memory races don't exist (only hybrid MPI+threads or shared files/RMA windows need synchronization). (3) Always rely on the **MPI standard**, never local library quirks.

#### Lifecycle, Thread-Safety Levels & Identity (`COMM_WORLD`, `COMM_SELF`, `size`, `rank`)
Because `mpirun -np P ./app` launches $P$ identical copies of `main()` (SPMD), every process bootstraps with `MPI_Init_thread(&argc, &argv, required, &provided)` (passing `&argc`/`&argv` by pointer so MPI can strip launcher-injected CLI flags) and cleans up with `MPI_Finalize()`. Initialization creates two opaque communicator handles: **`MPI_COMM_WORLD`** (all $P$ processes) and **`MPI_COMM_SELF`** (a solo 1-rank communicator containing only the calling process, handy for local MPI calls). Processes query `MPI_Comm_size(comm, &size)` and `MPI_Comm_rank(comm, &rank)` (MPI's equivalents of `omp_get_num_threads` / `omp_get_thread_num`) to address messages, slice data, and assign roles.

- **Exam caveats:** (1) Most MPI implementations route **`stdin` only to Rank 0** in `MPI_COMM_WORLD`—Rank 0 must read input and distribute it. (2) Always verify `provided >= required` (`SINGLE < FUNNELED < SERIALIZED < MULTIPLE`). (3) **Hybrid OpenMP trap:** under **`MPI_THREAD_FUNNELED`**, only the main thread may call MPI—so use **`#pragma omp master`** (guaranteed thread `0`), **NEVER `#pragma omp single`** (which can run on any thread and violate `FUNNELED`, requiring `SERIALIZED` or `MULTIPLE`)!

#### Blocking Point-to-Point (`MPI_Send` Modes, `MPI_Recv`, Tags & Ordering)
Point-to-point transfers ship a typed payload (`count` **elements**, never bytes; `_c` variants accept 64-bit `MPI_Count` for $> 2^{31}-1$ elements) wrapped in an envelope `(comm, source, dest, tag)`. **All four blocking sends** (`MPI_Send` standard, `MPI_Ssend` synchronous, `MPI_Bsend` user-buffered, `MPI_Rsend` ready) guarantee that **`buf` is safe to overwrite/free when the call returns**, while `MPI_Recv` always blocks until a matching send arrives and fills `buf` and `status`. Tags (`int`, plus receive-only wildcard `MPI_ANY_TAG`) separate distinct message types between the same two ranks (e.g., `TAG_WORK` vs. 0-byte `TAG_STOP` in Farfallino).

- **Exam caveats:** (1) **`MPI_Recv` `count` is max capacity:** receiving *fewer* elements is valid (inspect actual count with `MPI_Get_count`), receiving *more* causes buffer overflow/truncation! (2) **Ordering:** MPI guarantees **non-overtaking only per single sender $\to$ receiver pair** ($A_1$ before $A_2$), with **no ordering or fairness across different senders** ($B_1$ can interleave anywhere). (3) **Deadlocks:** both ranks calling `MPI_Recv` first *always* deadlocks; both calling standard `MPI_Send` first is **non-portable** (works on small buffered tests, deadlocks on large messages!). Fix via opposite order (Rank 0 Send→Recv, Rank 1 Recv→Send), `MPI_Sendrecv`, or proper non-blocking calls.

#### Dynamic Buffer Sizing (`MPI_Probe` vs. `MPI_Test`)
When a receiver has no affordable upper bound on incoming message length (like variable-length strings in **Farfallino**'s pull-based producer–consumer loop, where workers send 0-byte `TAG_REQUEST` to Rank 0 and reuse/grow one dynamic buffer), **`MPI_Probe(src, tag, comm, &status)`** blocks *before* `MPI_Recv` until a matching message arrives—**without receiving or consuming it**—so you can read `MPI_Get_count(&status, type, &len)`, grow `buf` if needed (keeping `'\0'` termination), and then call `MPI_Recv` (**even for `TAG_EXIT`** so the message is consumed!). By contrast, **`MPI_Test(&req, &flag, &status)`** is called *after* starting a non-blocking `MPI_Isend`/`MPI_Irecv` and returns immediately with `flag != 0` once that in-flight transfer finishes.

- **Exam caveats:** (1) In the `MPI_Recv` right after `MPI_Probe`, **pin `status.MPI_SOURCE` and `status.MPI_TAG`** instead of repeating `MPI_ANY_SOURCE` / `MPI_ANY_TAG`—otherwise you can accidentally receive a *different* concurrent message whose size doesn't match your `malloc`! (2) Keep `Probe` vs. `Test` straight: **`Probe` = blocking peek *before* `Recv`** (receives only); **`Test` = non-blocking poll *after* `Isend`/`Irecv`** (both sends and receives).

#### Non-Blocking Communication (`MPI_Isend`, `MPI_Irecv`, `MPI_Wait`, `MPI_Test`, `MPI_Cancel`)
Non-blocking ("Immediate") calls hide network latency by splitting every transfer into **initiation** (`MPI_Isend` / `MPI_Irecv`, returning immediately with an `MPI_Request` tracking handle) and **completion** (`MPI_Wait` blocking, or `MPI_Test` polling inside a local work loop while driving MPI's progress engine). Blocking and non-blocking calls are completely interoperable, and posting `MPI_Irecv` first on both peers before `MPI_Send` + `MPI_Wait` breaks pairwise deadlocks cleanly (e.g., overlapping stencil halo exchanges with interior-cell computation)—though as stressed in class, **performance (latency hiding) is their main purpose, not deadlock avoidance**.

- **Exam caveats:** (1) **Buffer-ownership rule:** never overwrite/free a send buffer or read/write a receive buffer between `Isend`/`Irecv` and `Wait`/true `Test` (classic race bug—use double buffering!; note a true `MPI_Test` already completes and frees `req`, so no trailing `MPI_Wait` is needed). (2) **Non-blocking deadlock counterexample:** calling `MPI_Wait(&req)` *immediately* after `MPI_Irecv` before `MPI_Send` still deadlocks (it's just blocking `MPI_Recv` in disguise!). (3) **`MPI_Cancel(&req)`** only marks a pending receive for cancellation—you **must still call `MPI_Wait` or `MPI_Test`** to free MPI's internal memory (and canceling `MPI_Isend` is deprecated in MPI 4.1). (4) **Non-blocking vs. multithreading:** multithreading is often cleaner/more readable, while non-blocking survives in legacy/high-perf codes and cleanly supports `MPI_Cancel` (unlike killing OS threads).

#### Communicators (`MPI_Comm_dup`, `MPI_Comm_split`, `Group_incl/excl`, `MPI_Comm_free`)
Custom communicators carve out independent communication universes for **library isolation** (`MPI_Comm_dup` — **never hardcode `MPI_COMM_WORLD` in a library**, since process-level non-overtaking calls interleave with caller messages!), **2D row/column grids**, or **shrinking active groups** like the *Spike on Seven* tournament (`MPI_Comm_split`), lowering collective overhead by excluding idle ranks. In `MPI_Comm_split(comm, color, key, &new)`, every rank with the same non-negative `color` joins the same disjoint `new` communicator (holding two simultaneous ranks: old `world_rank` and new local rank), ordered by ascending `key` (ties broken by old rank), while `color = MPI_UNDEFINED` drops out (`new = MPI_COMM_NULL`). For arbitrary or **overlapping** subsets, extract a local group (`MPI_Comm_group`), filter with `MPI_Group_incl`/`excl`, and materialize via `MPI_Comm_create` or `MPI_Comm_create_group`.

![[aapp-h2-mpi2-slide-007.png|650]]

- **Exam caveats:** (1) **`MPI_Comm_split` is collective over ALL ranks in `comm`**—every single MPI process must call it once together (even excluded ranks, passing `color = MPI_UNDEFINED`), or the rest deadlock! (2) **`MPI_Comm_create` vs. `MPI_Comm_create_group`:** `create` is collective over all of old `comm`, whereas `create_group` is collective *only* over ranks inside `new_group`. (3) Always call `MPI_Comm_free(&new)` when done (never on `MPI_COMM_WORLD`, `MPI_COMM_SELF`, or `MPI_COMM_NULL`—that's why *Spike on Seven* `dup`s `MPI_COMM_WORLD` before its loop!).

#### The Collective Contract & `MPI_Barrier`
All MPI collectives replace slow $O(P)$ root-bottlenecked point-to-point loops with topology-aware $O(\log P)$ tree/ring algorithms, matched strictly by call order (no tags!). Every blocking collective obeys **three contract rules**: (1) **universal participation** (every rank in `comm` calls it in the same order—skipping on one rank deadlocks!), (2) **local buffer safety** upon return, and (3) **return does NOT imply global synchronization**—a fast rank may return while peers are still inside the call. **`MPI_Barrier(comm)`** is the explicit exception: no rank returns until every rank in `comm` has entered (useful for `MPI_Wtime()` benchmarking and separating round logs in *Spike on Seven*).

![[aapp-h2-mpi2-slide-012.png|650]]

- **Exam caveats:** Calling `MPI_Barrier(MPI_COMM_WORLD)` inside `if (rank % 2 == 0)` **deadlocks immediately**—split into an `even_comm` first, then call `MPI_Barrier(even_comm)`. Don't sprinkle unnecessary barriers around collectives: load imbalance wastes CPU time in red `Wait` gaps.

#### Broadcast, Gather & Scatter (`Bcast`, `Gather`/`Gatherv`/`Allgather`, `Scatter`/`Scatterv`)
- **`MPI_Bcast`:** copies the **same** `count` elements from `root`'s `buffer` to every rank's `buffer` (single buffer argument: source on `root`, pre-allocated destination on non-roots).
- **`MPI_Gather`:** concatenates each rank's `sendbuf` in **rank order** into `root`'s `recvbuf` (`MPI_Gatherv` allows unequal sizes via `recvcounts[]`/`displs[]`; `MPI_Allgather` delivers the full assembled array to *every* rank).
- **`MPI_Scatter`:** splits `root`'s `sendbuf` into equal contiguous chunks and deals chunk $i$ to rank $i$'s `recvbuf` (`MPI_Scatterv` handles **leftovers** $N \not\equiv 0 \pmod P$ or custom distributions via `sendcounts[]`/`displs[]`).

![[aapp-h2-mpi2-slide-017.png|600]]

![[aapp-h2-mpi2-slide-019.png|600]]

![[aapp-h2-mpi2-slide-022.png|600]]

- **Exam caveats:** (1) **#1 parameter bug:** in `MPI_Gather`, `recvcount` is the count **per sending process** (NOT total—for 4 ranks sending 10 each, `recvcount = 10` and `root` allocates 40!); symmetrically, in `MPI_Scatter`, `sendcount` is the count **per receiving process**! *(MPI repeats both send & recv counts/types because the standard formally defines collectives as equivalent to P2P pairs.)* (2) `recvbuf` in `Gather` and `sendbuf` in `Scatter` are ignored on non-root ranks (`NULL` is valid). (3) **Generality costs overhead:** prefer plain `Gather`/`Scatter` over `v`/`All` variants whenever equal counts or single-root output suffice. (4) If asked to implement `Scatter` via P2P, have `root` **`memcpy` its own slice locally** instead of blocking self-`MPI_Send` (which can deadlock!).

#### Element-Wise Reductions (`MPI_Reduce`, `MPI_Allreduce`, `MPI_MAXLOC`)
`MPI_Reduce(sendbuf, recvbuf, count, type, op, root, comm)` combines distributed arrays up an $O(\log P)$ tree using an **associative** operator (`MPI_SUM`, `MPI_MAX`, `MPI_LAND`, `MPI_MAXLOC`, or custom `MPI_Op_create`)—far faster and leaner than `MPI_Gather` + serial sum on Rank 0 (e.g., summing $M$-bin radial histograms in the **Monte Carlo light-scattering** simulation). When **every** rank needs the combined result (e.g., global convergence check), use **`MPI_Allreduce`** (no `root` argument; faster than `Reduce` + `Bcast`).

![[aapp-h2-mpi2-slide-027.png|650]]

- **Exam caveats:** (1) **Critical multi-element rule:** `MPI_Reduce` with `count = k > 1` does **NOT** collapse all $k$ elements into 1 scalar—it performs **$k$ independent element-wise reductions across processes**, writing `count = k` elements into `root`'s `recvbuf`! (2) **`MPI_MAXLOC` / `MPI_MINLOC`** must use paired datatypes like `MPI_FLOAT_INT` or `MPI_DOUBLE_INT` (`struct { float val; int rank; }`), breaking ties deterministically in favor of the **smallest rank**. (3) Tree reassociation can shift the last floating-point bits across rank counts.