---
tags:
  - aapp
  - lecture
part: second-half
lecture: "19"
source: "[[lecture 19 - MPI 2.pdf]]"
transcripts:
  - "[[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt]]"
transcript_status: full-deck-covered
---
# MPI - Communicators and Collective Communication

[[AAPP Index|Course index]] · Previous: [[MPI - Distributed Memory and Point-to-Point Communication]]

## Overview

In [[MPI - Distributed Memory and Point-to-Point Communication]], every transfer involved exactly two processes: one sender and one receiver. That works well for irregular pairwise exchanges, but distributed algorithms constantly need **group-wide operations**—carving out subgroups of ranks, waiting for everyone to finish a phase, broadcasting configuration data, scattering input chunks, gathering results, or summing partial arrays across all nodes. Writing those patterns by hand with `MPI_Send`/`MPI_Recv` loops is verbose, deadlock-prone, and slow.

This chapter builds MPI's **collective** layer in four linked steps: first we establish the blocking contract shared by all collectives ($\S0$), then we learn to reshape who participates by creating and freeing communicators ($\S1$), use explicit barriers to align execution and finish the multi-round Spike on Seven game ($\S2$), move structured data across groups with broadcast/gather/scatter ($\S3$), and finally combine distributed arrays directly in transit with element-wise reductions and a Monte Carlo light-scattering case study ($\S4$).

Sources: [[lecture 19 - MPI 2.pdf|32-page source deck]], [[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt|3 December lecture]] (physical pages 1–32; no passage timestamps), and the official [MPI 4.1 Collective Communication specification](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node113.htm#Node113).

## The collective contract

A **collective operation** is an MPI function that requires the participation of **every process** in a given communicator ([[lecture 19 - MPI 2.pdf#page=2|PDF pages 2–3]]). Before using any specific collective, internalize the three rules of MPI's blocking collective contract:

1. **Universal participation (no selective skipping):** every rank in `comm` must invoke the matching collective call in the same logical sequence. If even one process takes a different branch and skips the call, the remaining processes deadlock waiting for it.
2. **Local buffer safety on return:** just like blocking point-to-point calls, a blocking collective returns only when the calling process is safe to read or overwrite its own buffers (if any).
3. **Return does *not* imply global synchronization:** unless explicitly stated otherwise, a process may return from a collective as soon as its *own* contribution is finished—even while slower peers are still inside the same collective call. (For example, a non-root rank in a gather may hand its data off and return before the root finishes assembling every rank's buffer.)

Notice the tension baked right into Rule 1: *every* process in `comm` must participate. What if only half your processes belong to a sub-problem, or you are writing a reusable library whose internal collectives must never collide with the host application's messages? Before running collectives, we need control over **communicators** themselves.

## 1. Shaping communication universes: communicator management

### Why split or duplicate `MPI_COMM_WORLD`?

Think of each `MPI_Comm` as an **independent universe**: messages and collectives inside one communicator are completely isolated from traffic in any other communicator, even if both contain the same OS processes ([[lecture 19 - MPI 2.pdf#page=5|PDF page 5]]). Deriving new communicators from `MPI_COMM_WORLD` solves three recurring engineering problems:

1. **Isolation for library developers (never hardcode `MPI_COMM_WORLD`!):** as emphasized on 3 December, MPI matching operates at the **process level** (even under multithreading), and messages are non-overtaking—so if a reusable library hardcodes `MPI_COMM_WORLD`, its calls can interleave with user calls and wildcards (`MPI_ANY_SOURCE` / `MPI_ANY_TAG`), causing subtle, hard-to-debug side effects. Duplicating into a private communicator guarantees exclusive control over your library's message space.
2. **Lower synchronization overhead:** collectives scale with the number of participating ranks; restricting a collective to only the $k$ ranks that need it avoids dragging idle processes across the interconnect.
3. **Algorithmic fit:** a 2D matrix algorithm naturally wants one communicator per row and one per column, and an elimination game wants a shrinking communicator holding only surviving players.

Because creating or destroying a communicator changes shared group state, all communicator constructors and destructors below are themselves **collective** over the source communicator ([MPI 4.1: Communicator Constructors](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node188.htm#Node188)).

### Duplicating, splitting, and fine-grained group construction

MPI gives you three tools ranging from simplest cloning to arbitrary subset algebra:

**1. Exact isolation via `MPI_Comm_dup`** ([[lecture 19 - MPI 2.pdf#page=6|PDF page 6]]):

```c
int MPI_Comm_dup(MPI_Comm comm, MPI_Comm *newcomm);
```

This keeps the exact same process group and rank ordering as `comm`, but allocates a fresh communication context—the standard idiom at the entry of an MPI library.

**2. Partitioning into $n$ disjoint communicators via `MPI_Comm_split`** ([[lecture 19 - MPI 2.pdf#page=7|PDF pages 7–8]]):

Often you want to partition all ranks of `comm` into several disjoint subgroups at once. The figure below shows how 8 ranks in `MPI_COMM_WORLD` each supply a local `color` value (`1`, `2`, or `3`), and MPI groups all processes with the same color into their own new communicator with fresh zero-based ranks:

![[aapp-h2-mpi2-slide-007.png|850]]

*Ranks `{0, 1, 3}` share color `1` and become ranks `0, 1, 2` in the green communicator; `{2, 4, 5}` share color `2` (blue, ranks `0, 1, 2`); `{6, 7}` share color `3` (red, ranks `0, 1`).* [[lecture 19 - MPI 2.pdf#page=7|PDF page 7]].

The signature is collective over `comm`, with each process passing its own local `color` and `key` integers:

```c
int MPI_Comm_split(MPI_Comm comm, int color, int key, MPI_Comm *newcomm);
```

- **`color` (non-negative integer or `MPI_UNDEFINED`):** determines *which* new communicator the calling process joins. Every rank passing the same non-negative `color` lands in the same `newcomm`. Passing `color = MPI_UNDEFINED` excludes the process from all new communicators and sets its `newcomm` to `MPI_COMM_NULL` (essential for dropping eliminated processes cleanly!).
- **`key` (integer):** controls *rank ordering* inside the new communicator—ranks are assigned in ascending order of `key`, with ties broken by the processes' original ranks in `comm`. (In the diagram above, passing equal keys or `key = world_rank` preserves original relative order within each color.)

Notice two concrete SPMD points highlighted in the 3 December walkthrough of this diagram:
- **Dual rank identity:** after the split, process `5` simultaneously holds **rank `5`** in `MPI_COMM_WORLD` and **rank `2`** inside the blue (`color = 2`) communicator.
- **Same variable name, different communicator handles:** every process stores the output in the same C variable name `newcomm`, yet its runtime value points to a *different* communicator depending on that process's `color`.

**3. Fine-grained control via process groups** ([[lecture 19 - MPI 2.pdf#page=9|PDF page 9]]):

When a partition cannot be expressed by a single color per process, MPI lets you manipulate the underlying process group explicitly in three steps:

1. Extract the group from an existing communicator with `MPI_Comm_group`.
2. Transform the group using set operations (such as `MPI_Group_incl`, `MPI_Group_excl`, union, or intersection).
3. Build a new communicator from that group via `MPI_Comm_create` (or `MPI_Comm_create_group`).

### Releasing obsolete communicators

Communicators consume internal runtime handles and memory. Whenever a derived communicator is no longer needed (for instance, at the end of a round or library call), every member must release it with `MPI_Comm_free` ([[lecture 19 - MPI 2.pdf#page=10|PDF page 10]]; [MPI 4.1: Communicator Destructors](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node189.htm#Node189)):

```c
int MPI_Comm_free(MPI_Comm *comm);
```

After the call, `*comm` is set to `MPI_COMM_NULL`, and MPI reclaims the underlying resources once any pending operations on it complete.

> **Bridge to synchronization:** Now that we can sculpt communicators down to the exact set of active processes, how do we make all members of a communicator align at a single point in time—and how does that resolve the multi-round Spike on Seven game left unfinished in MPI 1?

## 2. Explicit group synchronization: `MPI_Barrier` and full Spike on Seven

### How `MPI_Barrier` works—and how it differs from other collectives

Sometimes an algorithm needs every rank in a communicator to finish Phase A before *any* rank enters Phase B (for example, flushing log output before starting a new round, or starting a clean wall-clock timing measurement). The timeline below illustrates the synchronization behavior across four ranks:

![[aapp-h2-mpi2-slide-012.png|850]]

*`MPI 3`, `MPI 1`, and `MPI 2` reach the synchronization point early and sit in `Wait` until the slowest rank (`MPI 0`) arrives; only then can all four processes enter the next `Exec` phase together.* [[lecture 19 - MPI 2.pdf#page=12|PDF page 12]].

MPI expresses this with a single call ([[lecture 19 - MPI 2.pdf#page=13|PDF page 13]]; [MPI 4.1: Barrier Synchronization](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node119.htm#Node119)):

```c
int MPI_Barrier(MPI_Comm comm);
```

Compare `MPI_Barrier` directly against Rule 3 of our collective contract: working just like Pthreads' `pthread_barrier_wait`, **differently from other collectives, returning from `MPI_Barrier` *does* guarantee that every other process in `comm` has entered the barrier.**

That guarantee comes at a performance cost clearly visible in the red `Wait` regions of the diagram: any load imbalance forces fast ranks to sit idle waiting for the slowest rank. Therefore, use `MPI_Barrier` deliberately (for phase ordering, clean logging, or benchmarking), not as defensive "just-in-case" padding around collectives that already enforce data dependencies.

### Completing the Spike on Seven tournament

Recall the open problem from [[MPI - Distributed Memory and Point-to-Point Communication#Example 1 — Spike on Seven|MPI 1's single-round Spike on Seven]]: one process received `ball == 7` and lost, and we used `TAG_GAME_OVER` to finish that single round cleanly. To play a full multi-round elimination tournament (described conceptually on 3 December without live coding due to time), Slide 14 combines **Section 1 (`MPI_Comm_split` + `MPI_Comm_free`)** and **Section 2 (`MPI_Barrier`)** ([[lecture 19 - MPI 2.pdf#page=14|PDF page 14]]):

1. Start with `active_comm` duplicated from `MPI_COMM_WORLD` (so `MPI_COMM_WORLD` itself is never freed).
2. Loop while `active_size > 1`:
   - Play one round inside `active_comm`: rank 0 starts with `ball = 1`; whoever receives `7` loses the round and notifies peers (or broadcasts the round-over signal) so all active ranks exit the receive loop cleanly.
   - Call `MPI_Barrier(active_comm)` before and/or after round announcements so log messages from round $r$ do not interleave with round $r+1$.
   - Call `MPI_Comm_split(active_comm, is_loser ? MPI_UNDEFINED : 0, active_rank, &next_comm)`. The eliminated rank receives `MPI_COMM_NULL` and leaves the tournament loop; every surviving rank joins `next_comm` with dense ranks `0 .. active_size - 2`.
   - Call `MPI_Comm_free(&active_comm)` and set `active_comm = next_comm`.
3. When `active_size == 1`, the lone surviving rank announces victory and frees its final communicator before `MPI_Finalize()`.

> **Bridge to collective data movement:** `MPI_Barrier` coordinates *when* processes run without transferring any application payload. Next, what happens when every rank in a communicator needs to send or receive structured arrays—sharing inputs, splitting datasets, or gathering outputs?

## 3. Collective data movement: broadcast, gather, and scatter

### Why collective transfers beat hand-written point-to-point loops

Whenever a group shares one of the standard communication shapes—one-to-all broadcast, all-to-one gather, or one-to-all scatter—MPI provides a single collective routine covering both sending and receiving roles ([[lecture 19 - MPI 2.pdf#page=16|PDF page 16]]).

Why is a collective strictly better than writing a `for (int r = 1; r < P; ++r) MPI_Send(...)` loop on rank 0? Recall the latency/bandwidth cost model $T_{\mathrm{message}} \approx \alpha + \beta m$ from [[Designing Parallel Programs]]:

- A naive root loop sends $P - 1$ messages sequentially from one node, paying $\Theta(P)$ message startups ($\alpha$) and saturating the root's single network link.
- A collective lets the MPI implementation use topology-aware **binomial/binary trees or ring algorithms**, reducing latency steps from $O(P)$ to $O(\log P)$ while presenting a far simpler, less bug-prone interface.

### One-to-all identical copy: `MPI_Bcast`

When a single `root` process holds data (such as simulation parameters read from a config file or `stdin`) and every other process in `comm` needs an identical copy, use **broadcast**. In the collective diagrams below (as noted on 3 December), **solid colored cells** hold meaningful data, while **striped/hatched cells** represent allocated buffer memory whose contents we do not care about. The figure shows `MPI 0` broadcasting its first three elements into the matching prefix of `MPI 1` and `MPI 2`'s buffers while leaving the fourth slot untouched:

![[aapp-h2-mpi2-slide-017.png|850]]

*Before the call, only `MPI 0` holds the 3 solid green values (`count = 3`). After `MPI_Bcast`, `MPI 1` and `MPI 2` hold exact copies in slots 0–2, while slot 3 (hatched) is not overwritten.* [[lecture 19 - MPI 2.pdf#page=17|PDF page 17]].

Notice that the signature uses a **single `buffer` argument** rather than separate send and receive buffers—on `root`, `buffer` is the source; on every non-root rank, `buffer` is the destination ([[lecture 19 - MPI 2.pdf#page=18|PDF page 18]]; [MPI 4.1: Broadcast](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node120.htm#Node120)):

```c
int MPI_Bcast(void *buffer, int count, MPI_Datatype datatype,
              int root, MPI_Comm comm);
int MPI_Bcast_c(void *buffer, MPI_Count count, MPI_Datatype datatype,
                int root, MPI_Comm comm);
```

All ranks must agree on `root`, `comm`, and matching message size (`count` elements of `datatype`).

### All-to-one collection: `MPI_Gather` and its generalizations

Broadcast sends the same data outward. Conversely, after each rank computes its own local piece of a result, you often want to collect every rank's piece into one concatenated array on `root`. The figure below shows three ranks each contributing one element from `sbuf`, which land in **rank order** in `MPI 0`'s `rbuf`:

![[aapp-h2-mpi2-slide-019.png|850]]

*Each process (`MPI 0`, `1`, `2`) sends its `sbuf` element; `MPI 0` receives them contiguously in rank order (green, blue, red) inside `rbuf`, while `MPI 1` and `MPI 2`'s `rbuf` are unused.* [[lecture 19 - MPI 2.pdf#page=19|PDF page 19]].

```c
int MPI_Gather(const void *sendbuf, int sendcount, MPI_Datatype sendtype,
               void *recvbuf, int recvcount, MPI_Datatype recvtype,
               int root, MPI_Comm comm);
int MPI_Gather_c(const void *sendbuf, MPI_Count sendcount, MPI_Datatype sendtype,
                 void *recvbuf, MPI_Count recvcount, MPI_Datatype recvtype,
                 int root, MPI_Comm comm);
```

> [!warning] Classic bug: `recvcount` is **per process**, not total!
> In `MPI_Gather`, `recvcount` specifies how many elements `root` receives **from each single process**—NOT the total capacity of `recvbuf` ([[lecture 19 - MPI 2.pdf#page=20|PDF page 20]]; [MPI 4.1: Gather](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node122.htm#Node122)).
>
> For example, if $P = 4$ processes each send 10 `double`s, then `sendcount = 10`, **`recvcount = 10`** (so typically `recvcount == sendcount` and `recvtype == sendtype`), and `root` must allocate `recvbuf` for $P \times 10 = 40$ `double`s. On non-root ranks, `recvbuf`, `recvcount`, and `recvtype` are ignored (you may pass `NULL` for `recvbuf`). *(Why does MPI repeat both `sendcount`/`sendtype` and `recvcount`/`recvtype` in the signature? As explained on 3 December, the MPI standard formally defines collectives as equivalent to sets of point-to-point `Send`/`Recv` pairs, so the collective signature mirrors both sides explicitly!)*

Standard `MPI_Gather` has two built-in restrictions, and MPI supplies targeted generalizations for relaxing either or both ([[lecture 19 - MPI 2.pdf#page=21|PDF page 21]]):

- **Unequal contribution sizes $\to$ `MPI_Gatherv` / `MPI_Gatherv_c`:** adds a `recvcounts[]` array and a `displs[]` offset array on `root` so each rank can contribute a different number of elements (e.g., variable-length filtered results).
- **Every process needs the assembled result (not just `root`) $\to$ `MPI_Allgather` / `MPI_Allgather_c`:** functionally equivalent to `MPI_Gather` followed by `MPI_Bcast`, leaving every rank with the full collected array ([MPI 4.1: Gather-to-all](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node126.htm#Node126)).
- **Both variable sizes and all-rank output $\to$ `MPI_Allgatherv` / `MPI_Allgatherv_c`.**

Keep the generality-vs-overhead rule from slide 21 and the 3 December lecture in mind: **more general flavors incur higher communication overhead** (approaching an expensive all-to-all exchange). Always pick the *most restrictive* collective that matches your algorithm's assumptions (for example, use plain `MPI_Gather` whenever counts are equal and only `root` needs the result).

### One-to-all chunk dispatch: `MPI_Scatter`

`MPI_Scatter` is the exact dual of `MPI_Gather`: instead of sending the *same* data to everyone (like `MPI_Bcast`), `root` splits its `sbuf` into equal contiguous chunks—one per rank—and dispatches chunk $i$ to rank $i$'s `rbuf`. The figure below shows `MPI 0` dispatching slots `0`, `1`, and `2` to `MPI 0`, `MPI 1`, and `MPI 2`:

![[aapp-h2-mpi2-slide-022.png|850]]

*`MPI 0` holds the full input array (`0, 1, 2` plus an unused 4th slot) in `sbuf`; `MPI_Scatter` delivers element `i` into rank `i`'s `rbuf` (including `MPI 0` itself). `sbuf` is ignored on non-root ranks.* [[lecture 19 - MPI 2.pdf#page=22|PDF page 22]].

```c
int MPI_Scatter(const void *sendbuf, int sendcount, MPI_Datatype sendtype,
                void *recvbuf, int recvcount, MPI_Datatype recvtype,
                int root, MPI_Comm comm);
int MPI_Scatter_c(const void *sendbuf, MPI_Count sendcount, MPI_Datatype sendtype,
                  void *recvbuf, MPI_Count recvcount, MPI_Datatype recvtype,
                  int root, MPI_Comm comm);
```

Mirroring gather, **`sendcount` is the number of elements sent to *each* process** (not the total length of `sendbuf`), so `root`'s `sendbuf` must hold at least $P \times \text{sendcount}$ elements while `sendcount == recvcount` in the standard case ([[lecture 19 - MPI 2.pdf#page=23|PDF page 23]]; [MPI 4.1: Scatter](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node124.htm#Node124)). When the total dataset size $N$ is not divisible by $P$ (or workloads require unequal slices), **`MPI_Scatterv` / `MPI_Scatterv_c`** relaxes the equal-size constraint via per-rank `sendcounts[]` and `displs[]` arrays ([[lecture 19 - MPI 2.pdf#page=24|PDF page 24]]).

### Comparing the data-movement collectives

The table below unifies all four shapes and their buffer contracts so you can pick the right collective immediately:

| Collective | Shape | What moves? | Per-rank count parameter | Variable-size / all-receive variants |
|---|---|---|---|---|
| `MPI_Bcast` | One $\to$ all | Same `count` elements from `root` to every rank | `count` (same buffer arg) | — |
| `MPI_Scatter` | One $\to$ all | Distinct slice $i$ of `root`'s `sendbuf` to rank $i$ | `sendcount` = per receiver | `MPI_Scatterv` |
| `MPI_Gather` | All $\to$ one | Each rank's `sendbuf` concatenated onto `root`'s `recvbuf` | `recvcount` = per sender | `MPI_Gatherv`, `MPI_Allgather`, `MPI_Allgatherv` |

> **Bridge to reductions:** Suppose every rank holds an array of partial statistics and you need the **element-wise sum** across all $P$ ranks. You *could* `MPI_Gather` all $P$ arrays onto rank 0 and sum them in a serial loop—but that ships $P \times \text{count}$ elements onto one node's memory and leaves $P-1$ nodes idle while rank 0 sums. Whenever you want to **combine** distributed values rather than keep every individual copy, MPI fuses computation into the communication tree with **reductions**.

## 4. Combining distributed data: reductions and Monte Carlo light scattering

### Element-wise reduction across processes (`MPI_Reduce`)

A reduction applies a binary associative operator $\circ$ across all processes' contributions: $r = e_0 \circ e_1 \circ \dots \circ e_{P-1}$ ([[lecture 19 - MPI 2.pdf#page=26|PDF page 26]]). Look carefully at the figure below to avoid the most common misconception about `MPI_Reduce`:

![[aapp-h2-mpi2-slide-027.png|850]]

*Each rank supplies a 3-element vector `sbuf[0..2]`. `MPI_Reduce` combines index 0 across all three ranks into `MPI 0`'s `rbuf[0]`, index 1 into `rbuf[1]`, and index 2 into `rbuf[2]`.* [[lecture 19 - MPI 2.pdf#page=27|PDF page 27]].

`MPI_Reduce` does **not** collapse a single rank's array into one scalar; it performs **`count` independent element-wise reductions across processes**. For every index $k \in \{0, \dots, \text{count}-1\}$, the root receives:

$$
\text{recvbuf}[k] = \text{sendbuf}_0[k] \;\circ\; \text{sendbuf}_1[k] \;\circ\; \dots \;\circ\; \text{sendbuf}_{P-1}[k].
$$

```c
int MPI_Reduce(const void *sendbuf, void *recvbuf, int count,
               MPI_Datatype datatype, MPI_Op op, int root, MPI_Comm comm);
int MPI_Reduce_c(const void *sendbuf, void *recvbuf, MPI_Count count,
                 MPI_Datatype datatype, MPI_Op op, int root, MPI_Comm comm);
```

Here `count` is the length of both `sendbuf` and (on `root`) `recvbuf`, while `recvbuf` is ignored on non-root ranks ([[lecture 19 - MPI 2.pdf#page=28|PDF page 28]]; [MPI 4.1: Reduce](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node130.htm#Node130)).

Why must `op` be **associative**? Exactly as we established in [[Parallel Patterns - Reduce and Scan]], MPI evaluates the reduction in a parallel tree (combining partial results in hardware-dependent groupings) to run in $O(\log P)$ communication steps instead of $O(P)$. Associativity guarantees that regrouping operands preserves the mathematical result—and, just as in OpenMP reductions, floating-point addition is only approximately associative, so bitwise reproducibility across different rank counts or tree shapes is not guaranteed.

### Predefined operations and locating extrema with `MPI_MAXLOC`

In addition to user-defined custom operations (`MPI_Op_create`), MPI provides predefined `MPI_Op` constants covering arithmetic, bitwise, logical, and location-tracking reductions ([[lecture 19 - MPI 2.pdf#page=29|PDF page 29]]; [MPI 4.1: Predefined Reduction Operations](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node131.htm#Node131) — note that slide 29 cites Section 6.9.2 from an older edition; in MPI 4.1 this is Section 7.9.2):

| `MPI_Op` | Meaning |
|---|---|
| `MPI_MAX` | Maximum value across ranks (per index) |
| `MPI_SUM` | Arithmetic sum across ranks (per index) |
| `MPI_LAND` | Logical AND across ranks (per index) |
| `MPI_MAXLOC` | Maximum value **and** the rank (index) of the first process holding that maximum |

Standard operations like `MPI_SUM` and `MPI_MAX` accept ordinary numeric datatypes (`MPI_INT`, `MPI_FLOAT`, `MPI_DOUBLE`, etc.). By contrast, `MPI_MAXLOC` (and `MPI_MINLOC`) must carry **two values per element**—the data value and its associated integer location/rank—so MPI defines paired datatypes such as `MPI_FLOAT_INT` and `MPI_DOUBLE_INT` ([[lecture 19 - MPI 2.pdf#page=30|PDF page 30]]; [MPI 4.1: MINLOC and MAXLOC](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node133.htm#Node133)):

```c
struct loc_value_type {
    float return_value;
    int   process_rank;
};

struct loc_value_type local = { my_score, world_rank };
struct loc_value_type global;
MPI_Reduce(&local, &global, 1, MPI_FLOAT_INT, MPI_MAXLOC, 0, MPI_COMM_WORLD);
```

Under [MPI 4.1 Section 7.9.4](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node133.htm#Node133), ties in `return_value` are broken deterministically in favor of the **smallest `process_rank`**, which makes `MPI_MAXLOC` both associative and commutative so tree reduction always yields the same winner.

### Giving every rank the result: `MPI_Allreduce`

Just as `MPI_Gather` leaves the result only on `root`, `MPI_Reduce` writes `recvbuf` only on `root`. When **every** process needs the combined value—for example, checking whether a global residual norm $\sum_i \|r_i\|^2 < \varepsilon$ has converged before deciding whether to exit an iterative solver loop—use **`MPI_Allreduce` / `MPI_Allreduce_c`** ([[lecture 19 - MPI 2.pdf#page=31|PDF page 31]]; [MPI 4.1: All-Reduce](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node136.htm#Node136)), which drops the `root` parameter and delivers the reduced vector to every process's `recvbuf` in one optimized collective (typically faster than `MPI_Reduce` + `MPI_Bcast`).

### Case study: Monte Carlo light scattering

The closing slide illustrates why element-wise `MPI_Reduce` is the workhorse of scientific HPC ([[lecture 19 - MPI 2.pdf#page=32|PDF page 32]]). Scott Prahl's Monte Carlo simulation (`omlc.org/software/mc/`) models light propagation from a point source inside an infinite medium, producing a radial profile of deposited heat ($\text{W/cm}^3$) across concentric spherical shells:

![[aapp-h2-mpi2-slide-032.png|850]]

*Deposited heat (log scale, $\text{W/cm}^3$) versus radial shell distance ($10\,\mu\text{m}$ bins) produced by accumulating many independent photon random walks.* [[lecture 19 - MPI 2.pdf#page=32|PDF page 32]].

Think through how this maps cleanly onto MPI collectives:

1. **Setup (`MPI_Bcast`):** Rank 0 reads the medium parameters and total photon budget $N_{\text{photons}}$, then broadcasts them (if needed) to all $P$ ranks.
2. **Embarrassingly parallel simulation (zero communication):** Each rank seeds an independent random stream, simulates $N_{\text{photons}} / P$ photon histories, and accumulates energy absorption locally into its own array `double local_heat[M]` (one slot per radial shell).
3. **Single element-wise reduction (`MPI_Reduce`):** At the end of the simulation, all $P$ ranks execute one call:
   ```c
   MPI_Reduce(local_heat, global_heat, M, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);
   ```
   Every radial shell `global_heat[k]` becomes the exact sum across all $P$ ranks, after which rank 0 normalizes by $N_{\text{photons}}$ and writes the curve.

Compare that against point-to-point or `MPI_Gather`: instead of transferring $P \times M$ doubles to rank 0 and summing serially, MPI sums the $M$-element histograms on the fly up a $\log_2 P$-depth tree—one line of code, minimal memory, and maximal parallel efficiency.

## Synthesis and revision

### Key takeaways

- **All members participate, few synchronize globally:** every rank in `comm` must call the matching collective, and returning guarantees only local buffer safety—**not** that other ranks have finished, with `MPI_Barrier` as the explicit synchronization exception.
- **Shape the communicator before running collectives:** use `MPI_Comm_dup` for library isolation, `MPI_Comm_split` (`color`, `key`, and `MPI_UNDEFINED` $\to$ `MPI_COMM_NULL`) to partition or shrink active groups, `MPI_Comm_group`/`MPI_Comm_create` for custom subsets, and `MPI_Comm_free` to release obsolete communicators.
- **Match the collective to the data pattern—and watch per-rank counts:** use `MPI_Bcast` (one-to-all copy), `MPI_Scatter`/`Scatterv` (one-to-all slices, `sendcount` per receiver), and `MPI_Gather`/`Gatherv`/`Allgather` (all-to-one/all concatenation, `recvcount` per sender).
- **Reduce instead of gather-then-sum:** `MPI_Reduce` and `MPI_Allreduce` combine `count` elements **element-wise across processes** using an associative `MPI_Op` (with paired types like `MPI_FLOAT_INT` for `MPI_MAXLOC`), turning distributed histograms like Monte Carlo light scattering into a single tree-structured collective.

### Questions with short answers

1. **If Rank 0 returns from `MPI_Bcast`, is it guaranteed that Rank 3 has already received the broadcast data?** No. Returning from `MPI_Bcast` guarantees only that Rank 0's own buffer is safe to modify; Rank 3 may still be finishing its receive. Among basic collectives, only `MPI_Barrier` guarantees that all members have reached the call before any returns.
2. **In `MPI_Comm_split`, what happens if two processes pass the same `color` and the same `key`?** They join the same new communicator, and the tie in `key` is broken by preserving their relative rank order from the parent communicator `comm`.
3. **How do you exclude a process from all newly created communicators during `MPI_Comm_split`?** Have that process pass `color = MPI_UNDEFINED`; it still participates in the collective call, and receives `newcomm = MPI_COMM_NULL`.
4. **In `MPI_Gather` across $P = 8$ processes where each process sends 5 integers, what should `sendcount`, `recvcount`, and the size of `root`'s `recvbuf` be?** `sendcount = 5`, **`recvcount = 5`** (per sender, not 40!), and `root` must allocate `recvbuf` for $8 \times 5 = 40$ integers.
5. **Does `MPI_Reduce(sbuf, rbuf, 100, MPI_DOUBLE, MPI_SUM, 0, comm)` sum the 100 elements of `sbuf` into a single scalar?** No. It performs 100 independent sums *across processes*, producing `rbuf[k] = sum_p sbuf_p[k]` for each $k = 0, \dots, 99$ on rank 0.
6. **Why does `MPI_MAXLOC` require a paired datatype like `MPI_FLOAT_INT`?** Because each process must transmit both the numeric value being compared and the integer rank/index attached to it, so the reduction can return both the maximum and the lowest rank that achieved it.

### Original practice

**1. Tracing `MPI_Comm_split`.** Six processes (`world_rank` $0 \dots 5$) call `MPI_Comm_split(MPI_COMM_WORLD, color, key, &sub)` with:

| `world_rank` | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| `color` | 0 | 1 | 0 | `MPI_UNDEFINED` | 1 | 0 |
| `key` | 10 | 5 | 2 | 0 | 5 | 2 |

Determine how many new communicators are created, which original ranks belong to each, what new rank each process receives, and what Rank 3 gets in `sub`.

> [!example]- Worked solution
> Two non-null communicators are created (for `color = 0` and `color = 1`), and Rank 3 receives `sub = MPI_COMM_NULL`.
>
> - **`color = 0` (original ranks 0, 2, 5):** sorted by ascending `key`, we have `(key=2, world=2)`, `(key=2, world=5)` (tie broken by original rank: $2 < 5$), and `(key=10, world=0)`. New ranks: **world 2 $\to$ rank 0**, **world 5 $\to$ rank 1**, **world 0 $\to$ rank 2**.
> - **`color = 1` (original ranks 1, 4):** both have `key = 5`; tie broken by original rank ($1 < 4$). New ranks: **world 1 $\to$ rank 0**, **world 4 $\to$ rank 1**.
> - **Rank 3:** `color = MPI_UNDEFINED`, so `sub == MPI_COMM_NULL` (must not pass `sub` to `MPI_Comm_rank` or `MPI_Comm_free`).

**2. Spot the collective deadlock.** A developer writes the following code on 4 processes:

```c
if (world_rank % 2 == 0) {
    MPI_Barrier(MPI_COMM_WORLD);
    /* even-rank work */
} else {
    /* odd-rank work */
}
```

Why does this deadlock, and how do you fix it if only even ranks should synchronize with one another?

> [!example]- Worked solution
> `MPI_Barrier(MPI_COMM_WORLD)` is collective over **all 4 ranks**, but ranks 1 and 3 never call it, so ranks 0 and 2 block forever waiting for them.
>
> **Fix:** split `MPI_COMM_WORLD` once beforehand (collectively across all 4 ranks!) using `color = (world_rank % 2 == 0) ? 0 : MPI_UNDEFINED`, then call `MPI_Barrier(even_comm)` only on the even ranks (and `MPI_Comm_free(&even_comm)` when done).

**3. Choosing `Scatter`/`Gather` vs. `Scatterv`/`Gatherv` vs. `Allreduce`.** For each scenario across $P = 4$ ranks, name the best MPI collective and state the required `count` argument(s):
(a) Rank 0 reads an array of 103 `double`s and wants to distribute slices of sizes 26, 26, 26, and 25 to ranks 0–3.
(b) Each rank computes a local 50-bin histogram (`int hist[50]`), and *every* rank needs the global summed histogram before starting the next iteration.
(c) Each rank generates a single local error score (`double err`), and Rank 0 needs both the maximum error and the rank that produced it.

> [!example]- Worked solution
> - **(a) `MPI_Scatterv`:** slices have unequal sizes (`103` is not divisible by `4`), so `MPI_Scatter` cannot express it; pass `sendcounts = {26, 26, 26, 25}` and `displs = {0, 26, 52, 78}` on rank 0, with each rank's `recvcount` equal to its slice size.
> - **(b) `MPI_Allreduce`:** every rank needs the element-wise sum across processes; call `MPI_Allreduce(local_hist, global_hist, 50, MPI_INT, MPI_SUM, MPI_COMM_WORLD)`.
> - **(c) `MPI_Reduce` with `MPI_MAXLOC` and `MPI_DOUBLE_INT`:** pack `{ err, world_rank }` into a `struct { double val; int rank; }` and call `MPI_Reduce(&local, &global, 1, MPI_DOUBLE_INT, MPI_MAXLOC, 0, MPI_COMM_WORLD)`.

**4. Comparing bandwidth cost of `Gather` + serial sum vs. `Reduce`.** In the light-scattering simulation with $P = 64$ ranks and $M = 500$ `double` bins (8 bytes each), how many bytes must arrive at Rank 0 if you gather all local histograms onto Rank 0 versus using a binary-tree `MPI_Reduce` where Rank 0 receives only from its $\log_2 P$ tree children?

> [!example]- Worked solution
> Each local histogram is $500 \times 8 = 4{,}000\text{ bytes}$.
> - With **`MPI_Gather`**, Rank 0 receives 63 distinct remote histograms: $63 \times 4{,}000 = 252{,}000\text{ bytes}$ arriving at Rank 0, plus $63 \times 500 = 31{,}500$ serial additions on Rank 0 alone.
> - With a binomial-tree **`MPI_Reduce`**, Rank 0 receives from only $\log_2(64) = 6$ children: $6 \times 4{,}000 = 24{,}000\text{ bytes}$ arriving at Rank 0 (a $10.5\times$ reduction in root incoming traffic!), and the additions happen in parallel across the tree in 6 stages rather than 63 sequential steps.
