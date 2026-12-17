---
tags:
  - aapp
  - recap
  - pseudocode
  - exam-prep
part: second-half
status: ready
created: 2026-12-17
related:
  - "[[AAPP Index]]"
  - "[[Second Part Recap]]"
  - "[[Second Half Exam Question Bank]]"
---
# AAPP — Second Part Exam Pseudocode Sheet (Ranked by Frequency)

[[AAPP Index|Course index]] · [[Second Part Recap|Concept Recap]] · [[Second Half Exam Question Bank|Exam Question Bank]]

Every pseudocode and OpenMP/MPI code pattern asked on 2022–2026 second-half exams, **ordered strictly from most-asked (#1) to least-asked (#9)**, with a brief explanation, PRAM complexity, and exam trap for each.

> [!tip] The 4-Pattern Scan Cheat (15+ Exam Appearances!)
> **Pack (#2), Split (#4), Unpack (#6), and Unsplit (#9a)** all use the **exact same exclusive-scan index trick**—you only flip whether the computed index sits on the **write** side (Scatter) or the **read** side (Gather):
>
> | Pattern | Scan input | Computed index goes on... | Pattern type | Lossy? |
> | --- | --- | --- | --- | --- |
> | **Pack** | `m[i]` (`1`s) | **Write:** `if (m[i]) out[p[i]] = in[i]` | Collision-free Scatter | Yes (drops `0`s) |
> | **Unpack** | `m[i]` (`1`s) | **Read:** `out[i] = m[i] ? packed[p[i]] : def` | Gather | Yes (fills `def`) |
> | **Split** | `1 - m[i]` (`0`s) | **Write:** `out[dest] = in[i]` | Permutation Scatter | No |
> | **Unsplit** | `1 - m[i]` (`0`s) | **Read:** `out[i] = split[dest]` | Gather | No (exact inverse) |

---

## #1 · Loop Parallelization & Rewriting (~20 exams — *Every Recent Exam!*)

Exam loop questions give you a C loop nest, ask for the dependence (`RAW` / `WAR` / `WAW`) and conditions (pure `f`, non-aliasing arrays, valid bounds), and ask you to **rewrite and decorate it with OpenMP pragmas**.

### 1a. Loop Interchange (Row/Column Recurrence + C Row-Major Locality)
When a 2D recurrence carries RAW along `j` (`a[i][j] = f(a[i][j-1])`), rows `i` are independent. Put the **parallel dimension `i` on the outside** (1 barrier total) and keep contiguous **`j` on the inside** (C stores rows contiguously!).

```c
// Original had j outer, i inner -> interchange so i is outer (parallel), j is inner (contiguous)
#pragma omp parallel for schedule(static)
for (int i = 0; i < 100; ++i) {
    for (int j = 1; j < 100; ++j) {
        a[i][j] = f(a[i][j - 1]);   // RAW along j stays sequential per row
    }
}
```

### 1b. Loop Fusion (Two Dependent Loops, Avoiding `nowait` Bugs)
If Loop 1 writes `b[j]` from `a[j]` and Loop 2 reads `b[j]` to update `a[j]` (even if Loop 2 runs backward `99..0`!), fusing them into one loop removes an intermediate memory pass and a barrier—whereas putting `nowait` between two separate loops with opposite directions causes a **data race**!

```c
#pragma omp parallel for
for (int j = 0; j < 100; ++j) {
    b[j] = f1(a[j]);
    a[j] = f2(b[j]);
}
```

### 1c. Removing a Loop-Carried Anti-Dependence (`WAR`)
In `for (i = 10; i < 100; ++i) a[i - 10] = a[i] + 100;`, iteration `i` reads old `a[i]` before iteration `i + 10` overwrites it (**WAR** of distance 10). Snapshot `a` into a separate buffer to turn it into a full DOALL loop—or vectorize in place with `safelen(10)`:

```c
// Option 1 (best): snapshot old array -> full DOALL
#pragma omp parallel for
for (int i = 10; i < 100; ++i)
    old_a[i] = a[i];

#pragma omp parallel for
for (int i = 10; i < 100; ++i)
    a[i - 10] = old_a[i] + 100;

// Option 2 (in-place SIMD only — NOT parallel for!):
#pragma omp simd safelen(10)
for (int i = 10; i < 100; ++i)
    a[i - 10] = a[i] + 100;
```

### 1d. Triangular Loop (Load Balancing)
When inner loop length depends on `i` (`for (j = i; j < 100; ++j)`), contiguous `schedule(static)` starves late threads. Use `dynamic`, `guided`, or cyclic `static, 1`:

```c
#pragma omp parallel for schedule(guided)   // or schedule(dynamic, 4) / schedule(static, 1)
for (int i = 1; i < 100; ++i)
    for (int j = i; j < 100; ++j)
        b[i][j] += f(a[i][j]);
```

### 1e. 2D Wavefront (RAW in Both `i` and `j` — Separating Hyperplanes)
For `x[i][j] = x[i-1][j] + x[i][j-1] + y[i][j]`, neither `i` nor `j` is DOALL. Parallelize along **anti-diagonals `d = i + j`** (all cells on diagonal `d` depend only on diagonal `d - 1`):

```c
#pragma omp parallel
{
    for (int d = 2; d <= n + m - 2; ++d) {
        #pragma omp for
        for (int i = 1; i < n; ++i) {
            int j = d - i;
            if (j >= 1 && j < m)
                x[i][j] = x[i - 1][j] + x[i][j - 1] + y[i][j];
        }   // implicit barrier before next diagonal
    }
}
```

### 1f. Scalar Reduction
Whenever iterations accumulate into a single scalar, use `reduction(op: var)` (zero lock contention, zero false sharing):

```c
#pragma omp parallel for collapse(2) reduction(+:sum)
for (int i = 0; i < 100; ++i)
    for (int j = 1; j < 100; ++j) {
        z[i][j] = z[i][j] + x[i][j] * w[i][j];
        sum += z[i][j];
    }
```

- **Exam traps:** Always flag printed bugs first (e.g., `j++` in a countdown loop, missing `;`, out-of-bounds `i - 5`). Check for **disjoint even/odd columns** (often zero dependence!). Never use `reduction(*:sum)` if `int sum = 0;` serially (private copies start at `1` $\implies$ signed-integer overflow UB!).

---

## #2 · Pack (6 exams — *4× in 2025–2026!*)

**Purpose:** Stably filter/compact elements where `predicate(in[i])` is true (`1`), preserving original relative order.

```text
// Input: in[0..n-1], predicate()
// Output: out[0..M-1], length M

parallel for i = 0 .. n-1:
    m[i] = predicate(in[i]) ? 1 : 0          // 1. Map booleans to 0/1  -> W = Θ(n), D = Θ(1)

p = exclusive_scan(m, +, 0)                  // 2. Exclusive prefix sum -> W = Θ(n), D = Θ(log n)
M = (n == 0) ? 0 : p[n - 1] + m[n - 1]       // Total number of kept elements

parallel for i = 0 .. n-1:                   // 3. Collision-free Scatter -> W = Θ(n), D = Θ(1)
    if m[i] == 1:
        out[p[i]] = in[i]
```

- **Why it works:** `m[i]` decides **whether** to write (`0` stays silent), while `p[i]` counts how many `1`s appeared strictly before `i`—giving every kept element a strictly increasing, unique destination slot (zero collisions!).
- **PRAM complexity (EREW, Blelloch scan):** Work $W = \Theta(n)$, Depth $D = \Theta(\log n)$ (dominated by Scan).
- **Exam trap:** Pack is a **collision-free Scatter** (computed *write* index), not a Gather.

---

## #3 · Task DAG → OpenMP Implementation (5 exams)

**Purpose:** Translate any weighted task dependency graph (including non-series-parallel graphs with cross-edges where `sections` fails) into OpenMP without unnecessary global barriers.

```c
// Example: T1 -> {T2, T3, T7}; {T2, T3} -> T4; T3 -> T5; {T4, T5} -> T6; {T6, T7} -> T8
int t[9];   // dummy dependency token array (must outlive taskgroup!)

#pragma omp parallel shared(t)
{
    #pragma omp single
    {
        #pragma omp taskgroup
        {
            #pragma omp task depend(out: t[1])
            Task1();

            #pragma omp task depend(in: t[1]) depend(out: t[2])
            Task2();

            #pragma omp task depend(in: t[1]) depend(out: t[3])
            Task3();

            #pragma omp task depend(in: t[1]) depend(out: t[7])
            Task7();

            #pragma omp task depend(in: t[2], t[3]) depend(out: t[4])
            Task4();

            #pragma omp task depend(in: t[3]) depend(out: t[5])
            Task5();

            #pragma omp task depend(in: t[4], t[5]) depend(out: t[6])
            Task6();

            #pragma omp task depend(in: t[6], t[7]) depend(out: t[8])
            Task8();
        }
    }
}
```

- **Why it works:** Every task `k` declares `depend(in: t[u1], t[u2], ...)` for all incoming edges `u -> k` and `depend(out: t[k])` for its own completion. Tasks must be **spawned in topological order** inside `single` (so every producer `out` is generated before its consumer `in`).
- **Exam traps:** (1) Declare `t[]` outside/shared so addresses stay alive until `taskgroup` exits. (2) `depend` tracks **memory addresses**, not values—you never need to initialize `t[]`. (3) Wrap in `taskgroup` (not bare `taskwait`) if tasks can spawn nested descendants.

---

## #4 · Split (5 exams — *3× in 2025–2026!*)

**Purpose:** Stably partition `in[0..n-1]` into **2 classes** using Boolean mask `m`: all `0`-items first in `[0, Z)`, followed by all `1`-items in `[Z, n)`, preserving relative order inside each group—using **only ONE exclusive scan**!

```text
// Convention: 0-class placed in [0, Z), 1-class placed in [Z, n)
// Input: in[0..n-1], mask m[0..n-1] in {0, 1}
// Output: out[0..n-1]

parallel for i = 0 .. n-1:
    z[i] = 1 - m[i]                          // 1 where mask is 0, else 0

q = exclusive_scan(z, +, 0)                  // q[i] = # of 0s strictly before index i
Z = (n == 0) ? 0 : q[n - 1] + z[n - 1]       // Exact total # of 0s (safe for ANY last mask bit!)

parallel for i = 0 .. n-1:                   // Permutation Scatter (bijection -> zero races!)
    if m[i] == 0:
        dest = q[i]                          // 0-class goes to [0, Z)
    else:
        dest = Z + (i - q[i])                // i - q[i] = # of earlier 1s -> goes to [Z, n)
    out[dest] = in[i]
```

- **Why it works:** Because every index before `i` is either a `0` or a `1`, knowing how many `0`s precede `i` ($q_i$) immediately gives how many `1`s precede `i` ($i - q_i$), avoiding a second scan!
- **PRAM complexity (EREW):** Work $W = \Theta(n)$, Depth $D = \Theta(\log n)$.
- **Exam traps:** (1) **Never write `Z = q[n-1] + 1`** (slide bug—fails whenever `m[n-1] == 1`!). Always write `Z = q[n-1] + (1 - m[n-1])`. (2) Split is a **permutation Scatter** (computed write index), NOT a Gather. Always state your convention (`0`s first then `1`s).

---

## #5 · DOALL / Map (4 exams)

**Purpose:** Apply an independent elemental function `f` to every element of an input collection (`y[i] = f(x[i])`).

```c
// Assumptions: pure/thread-safe f, non-aliasing x and y
#pragma omp parallel for default(none) shared(x, y, n) schedule(static)
for (int i = 0; i < n; ++i) {
    y[i] = f(x[i]);
}
```

- **Why it works:** Zero loop-carried dependences (**DOALL** loop): each thread reads immutable `x[i]` and writes exclusively to its own `y[i]`. Loop index `i` is automatically private.
- **PRAM complexity (EREW):** Work $W = \Theta(n)$, ideal Depth $D = \Theta(1)$ (note: fork/join dispatch adds $O(\log n)$ in practice; real hardware may plateau due to memory bandwidth as in SAXPY).

---

## #6 · Unpack (3 exams — *2× in 2025–2026!*)

**Purpose:** Inverse placement of Pack—spread a compacted array `packed` back into positions where `m[i] == 1`, filling `0`-masked positions with `defaultValue`.

```text
// Input: packed[0..M-1], original mask m[0..n-1], defaultValue
// Output: out[0..n-1]

p = exclusive_scan(m, +, 0)                  // Omit if prefix array p was saved from Pack!

parallel for i = 0 .. n-1:                   // EREW Gather (computed READ index!)
    if m[i] == 1:
        out[i] = packed[p[i]]
    else:
        out[i] = defaultValue
```

- **Why it works:** Moves Pack's exclusive prefix `p[i]` from the write side to the **read** side, so each output slot `out[i]` has one exclusive writer.
- **PRAM complexity (EREW):** Work $W = \Theta(n)$, Depth $D = \Theta(\log n)$ (or **$D = \Theta(1)$** if `p` is already supplied).
- **Exam trap:** Unpack is a **Gather** (not a Scatter) and is **lossy**—discarded `0`-elements were permanently lost by Pack and can only be replaced by `defaultValue`.

---

## #7 · Applied OpenMP Code Snippets (3 exams — *All in June 2026!*)

Recent 2026 exams increasingly ask you to add exact OpenMP pragmas to a given C/MPI snippet.

### 7a. Recursive Tree DFS Printing (`#pragma omp task` + `taskgroup`)
`sections` fails on arbitrary-depth trees; use dynamic tasks inside a single `parallel` + `single` + `taskgroup` region:

```c
void dfs(node *root) {
    if (root == NULL) return;
    printf("%d\n", root->value);         // order doesn't matter

    #pragma omp task firstprivate(root)  // capture pointer value at spawn time!
    dfs(root->left);

    #pragma omp task firstprivate(root)
    dfs(root->right);
}

int main(void) {
    node root;
    // initialize tree...
    #pragma omp parallel
    {
        #pragma omp single
        {
            #pragma omp taskgroup        // waits for ALL tasks AND nested descendants!
            dfs(&root);
        }
    }
    return 0;
}
```

### 7b. Multi-Core + 256-bit SIMD Scalar Reduction
Exploits both inter-core threads (`parallel for`) and intra-core 256-bit vector lanes (`simd`, 8 × `float` or 4 × `double`), eliminating false sharing (`reduction`) and misaligned scalar tails (`schedule(simd:static)`):

```c
float c = 0.0f;
#pragma omp parallel for simd reduction(+:c) schedule(simd:static)
for (int i = 0; i < N; ++i) {
    float t = a[i] + b[i];
    c += t * t + a[i] * 3.0f;
}
```

### 7c. Hybrid OpenMP + Non-Blocking MPI (`MPI_Irecv` + `MPI_Test`)
Dedicate thread `0` to MPI communication while other OpenMP threads execute independent chunks of local work:

```c
int provided;
MPI_Init_thread(&argc, &argv, MPI_THREAD_FUNNELED, &provided);
if (provided < MPI_THREAD_FUNNELED) { /* abort */ }

#pragma omp parallel shared(request)
{
    #pragma omp master                   // MUST be master (thread 0), NEVER single, under FUNNELED!
    {
        MPI_Irecv_c(recv_buf, count, MPI_DOUBLE, src, tag, MPI_COMM_WORLD, &request);
        MPI_Wait(&request, MPI_STATUS_IGNORE);
    }
    if (omp_get_thread_num() != 0) {
        do_independent_work_chunk();     // must NOT touch recv_buf!
    }
}   // implicit barrier guarantees recv_buf is completely ready before use afterward
```

- **Exam trap:** Under `MPI_THREAD_FUNNELED`, only the main thread may call MPI—using `#pragma omp single` instead of `#pragma omp master` can run MPI on a non-main thread and violate `FUNNELED`!

---

## #8 · Zip & Unzip (2 exams)

**Purpose:** Regular stride-2 interleaving (**Zip**: SoA $\to$ AoS) and de-interleaving (**Unzip**: AoS $\to$ SoA) over equal-length arrays `a[0..n-1]`, `b[0..n-1]` and paired array `z[0..2n-1]`.

```text
// Zip: interleave a and b into z (separate buffers)
parallel for i = 0 .. n-1:
    z[2 * i]     = a[i]
    z[2 * i + 1] = b[i]
// (Equivalent output-owned Gather over k = 0 .. 2n-1: z[k] = (k % 2 == 0) ? a[k/2] : b[k/2])

// Unzip: de-interleave z back into separate arrays a and b
parallel for i = 0 .. n-1:
    a[i] = z[2 * i]
    b[i] = z[2 * i + 1]
```

- **Why it works:** Every input cell is read once and every output cell is written once (disjoint indices).
- **PRAM complexity (EREW):** Work $W = \Theta(n)$, Depth $D = \Theta(1)$ with $n$ processors.

---

## #9 (Tie) · Single-Appearance Patterns (1 exam each)

### 9a. Unsplit (`2026-02`)
**Exact lossless inverse** of Split—uses Split's exact `dest` formula on the **read** side (requires the original mask `m`):

```text
parallel for i = 0 .. n-1:
    z[i] = 1 - m[i]

q = exclusive_scan(z, +, 0)
Z = (n == 0) ? 0 : q[n - 1] + z[n - 1]

parallel for i = 0 .. n-1:                   // EREW Gather (bijection -> lossless!)
    src = (m[i] == 0) ? q[i] : Z + (i - q[i])
    out[i] = split_arr[src]
```

- **PRAM complexity (EREW):** $W = \Theta(n)$, $D = \Theta(\log n)$ (or $D = \Theta(1)$ if `q` and `Z` were saved from Split).

### 9b. Shift (`2024-09`)
Moves every element by fixed displacement $d$ into a **separate output buffer `b`** (never in place in parallel—that causes a WAR race!):

```text
// Right shift by d >= 0 with default padding (or wrap-around: a[(i - d + n) % n])
parallel for i = 0 .. n-1:
    if i >= d:
        b[i] = a[i - d]
    else:
        b[i] = default_val                   // clamp policy: a[0]; rotate: a[(i - d + n) % n]
```

- **PRAM complexity:** Work $W = \Theta(n)$, Depth $D = \Theta(1)$ (**EREW** for default/rotate; **CREW** for clamped edge duplication).

### 9c. Scatter (`2026-06`)
Input-owned indexed write—undefined if index map `I` contains duplicates unless paired with a collision rule (**Permutation**, **Atomic**, **Merge**, or **Priority**):

```text
// Input: a[0..n-1], destination map I[0..n-1]
parallel for i = 0 .. n-1:
    b[I[i]] = a[i]                           // requires collision rule if I has duplicates!
```

- **PRAM complexity:** $W = \Theta(n)$, $D = \Theta(1)$ on **EREW** if `I` is injective (**Permutation scatter**); otherwise cost depends on CRCW / atomic collision resolution (plus hardware false sharing).

### 9d. MPI Point-to-Point Scatter (`2026-02`)
Implements uniform `MPI_Scatter` (chunk size `k` elements of type `T` per rank) using only blocking `MPI_Send` / `MPI_Recv`:

```c
// All ranks know: rank, size, root, chunk size k
if (rank == root) {
    // 1. Copy root's own slice locally (avoids blocking self-send deadlock!)
    memcpy(recvbuf, sendbuf + root * k, k * sizeof(T));

    // 2. Send each other rank its contiguous slice
    for (int r = 0; r < size; ++r) {
        if (r != root) {
            MPI_Send(sendbuf + r * k, k, MPI_T, r, SCATTER_TAG, comm);
        }
    }
} else {
    // Non-root ranks receive their slice from root
    MPI_Recv(recvbuf, k, MPI_T, root, SCATTER_TAG, comm, MPI_STATUS_IGNORE);
}
```

- **Why `memcpy` on `root` matters:** Having `root` call blocking `MPI_Send` to itself before calling `MPI_Recv` can **deadlock** if the payload exceeds eager buffering! Also note that this manual loop takes $\Theta(P)$ sequential root startups, whereas built-in `MPI_Scatter` uses an $O(\log P)$ tree.
