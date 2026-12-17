---
tags:
  - aapp
  - lecture
part: second-half
lecture: "18"
source: "[[lecture 18 - MPI 1.pdf]]"
transcripts:
  - "[[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt]]"
  - "[[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt]]"
transcript_status: full-deck-covered
---
# MPI - Distributed Memory and Point-to-Point Communication

[[AAPP Index|Course index]] · Previous: [[OpenMP - Runtime, Tasks and SIMD]] · Next: [[MPI - Communicators and Collective Communication]]

## Overview

Every parallel program we have written so far—from POSIX threads to OpenMP tasks, SIMD lanes, and GPU offloading—assumed threads cooperate inside a single node's memory. This chapter asks what changes when a problem outgrows one machine: **how do separate processes with no shared memory launch together, discover their identities, exchange messages safely without deadlocks or buffer overflows, and hide network latency while data is in flight?**

Read the chapter as a single chain of design problems: hardware scaling forces distributed memory ($\S1$), distributed nodes require a cluster launcher and process model ($\S2$), launching identical processes demands initialization, thread-level negotiation, and communicator ranks ($\S3$), ranks communicate via blocking point-to-point messages whose modes, sizing, and ordering rules matter ($\S4$), concrete protocols expose where blocking stalls waste CPU time ($\S5$), and non-blocking split-phase communication resolves those stalls ($\S6$).

Sources: [[lecture 18 - MPI 1.pdf|53-page source deck]], [[Davide Gadioli's Personal Room-20261201 1459-1 (transcribed on 03-dic-2026 13-54-39).txt|1 December lecture]] (physical pages 1–41), and [[Davide Gadioli's Personal Room-20261203 1701-1 (transcribed on 14-dic-2026 20-26-57).txt|3 December lecture]] (physical pages 41–53; no passage timestamps), cross-checked against the official [MPI 4.1 Standard](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/mpi41-report.htm).

## 1. Why distributed memory requires explicit message passing

### The hardware wall of shared memory

In [[OpenMP - Foundations and POSIX Threads]], threads were convenient because every core could read and write the same virtual address space—sharing the `Text`, `Data`, and `Heap` segments while keeping private thread stacks. The figure below recalls this single-node layout, which even extends to non-uniform memory access (NUMA) boards where memory banks sit closer to some sockets than others while remaining globally addressable.

![[aapp-h2-mpi1-slide-003.png|850]]

*A shared-memory node connects all cores through private caches, a shared cache, and a memory bus to a common RAM holding one process address space (`MyApp`).* [[lecture 18 - MPI 1.pdf#page=3|PDF pages 3–4]].

Because every thread can dereference the same pointers, shared-memory hardware is **easy to program** (with OpenMP, C++ `std::thread`, Boost threads, oneTBB, or SYCL), **but hard to build at extreme scale**. As the June 2023 TOP500 supercomputer snapshot illustrates, leading machines assemble millions of cores—Frontier with $8{,}699{,}904$ cores (plus GPUs), Fugaku with $7{,}630{,}848$ SIMD cores, LUMI with $2{,}220{,}288$ cores, and Leonardo with $1{,}824{,}768$ cores ([[lecture 18 - MPI 1.pdf#page=5|PDF page 5]]). You cannot wire eight million cache-coherent cores onto one motherboard.

To scale past one node, supercomputers connect many independent computation nodes—each with its own CPU cores, caches, GPUs, and local RAM—over a high-speed **interconnect**. The diagram below highlights the programming consequence of that physical boundary:

![[aapp-h2-mpi1-slide-006.png|850]]

*Each computation node is its own shared-memory machine. Because nodes do not share physical RAM, crossing the red interconnect line requires explicit communication.* [[lecture 18 - MPI 1.pdf#page=6|PDF pages 6–7]].

Shared-memory frameworks therefore hit two fundamental limits on a cluster: they cannot spawn execution across multiple nodes, and they provide no mechanism to send/receive data or synchronize across separate address spaces.

### Why MPI exists—and why standard compliance matters

Once nodes must communicate over a network, an immediate question arises: *we already have network protocols like HTTP or raw TCP sockets, so why invent a separate interface for HPC?* In the 1 December lecture, the lecturer contrasts general-purpose protocols with HPC requirements. Internet protocols assume an unpredictable, hostile network where nodes drop out constantly, so they invest heavily in error checking, resilience, and fault recovery. **MPI (Message Passing Interface)** targets HPC clusters whose hardware environment is tightly controlled and predictable: if a node fails, a job can be restarted from a checkpoint, so MPI strips away general-purpose resilience overhead to optimize for one overriding metric—**communication performance** (low latency and high bandwidth).

Crucially, "MPI" is not a single software download: the MPI Forum publishes a **PDF specification** defining function signatures, datatypes, and behavioral guarantees ([[lecture 18 - MPI 1.pdf#page=8|PDF page 8]]). Concrete libraries implement that specification:

- **Open-source implementations:** OpenMPI and MPICH.
- **Vendor-tuned implementations:** Intel MPI, Cray MPICH, IBM Spectrum MPI—customized to exploit specific interconnects and CPU topologies.

Every concrete library inevitably defines behavior even for corner cases left unspecified by the standard (simply because code has to do *something* when executed). If your program accidentally relies on one library's quirk—say, a generous internal message buffer in OpenMPI—it can hang or break when moved to another supercomputer or even after an upgrade on the same machine (for example, switching stacks at CINECA). Writing **implementation-agnostic code** means relying *only* on guarantees explicitly stated in the standard ([[lecture 18 - MPI 1.pdf#page=9|PDF page 9]]).

> **Bridge to execution:** Knowing that MPI is a standard library for explicit cross-node communication, how do we compile an application against it and launch cooperating processes across physical cluster nodes?

## 2. From cluster hardware to running MPI processes

### What an MPI implementation gives you

Installing an MPI library provides three core pieces that turn ordinary C/C++/Fortran source code into a distributed program ([[lecture 18 - MPI 1.pdf#page=10|PDF page 10]]):

1. **The runtime library (`libmpi.so`):** contains the compiled implementation of the MPI routines.
2. **Compiler wrappers (`mpicc`, `mpicxx`, `mpifort`):** because C/C++ have no universal convention for header and library search paths, these wrappers invoke the underlying compiler with the exact include directories and link flags needed for `libmpi`.
3. **The process launcher (`mpiexec` / `mpirun`):** spawns $n$ separate **OS processes** (not threads!) running your executable across one or more nodes, wiring up their network channels so they can exchange MPI messages.

Notice the strict terminology distinction emphasized in class: **threads** share one virtual address space inside a process, whereas **MPI processes** each own a completely separate address space. Nothing stops a single MPI process from spawning OpenMP threads internally—in fact, hybrid **MPI + OpenMP** is the standard HPC pattern.

### Launching on a supercomputer versus locally

On a real supercomputer like LUMI, you never log directly into compute nodes to run jobs interactively. The architecture below separates **login nodes** (where you edit and compile code) from **computation nodes** connected by the high-speed Slingshot-11 fabric:

![[aapp-h2-mpi1-slide-011.png|850]]

*Users connect to login nodes and submit batch scripts; the resource manager schedules the job onto dedicated computation nodes linked by the Slingshot-11 interconnect.* [[lecture 18 - MPI 1.pdf#page=11|PDF pages 11–12]].

To run on compute nodes, you submit a batch script to a resource manager such as **SLURM** or **PBS**. The example below shows a hybrid SLURM job script that requests one node, one MPI process on that node, and 64 CPU cores for that process's threads, loads the exact modules used during compilation, and invokes `mpirun` ([[lecture 18 - MPI 1.pdf#page=13|PDF page 13]]):

```bash
#!/usr/bin/env bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=64
#SBATCH --time=00:30:00
#SBATCH ... (accounting and partition details)

# Load the same toolchain used to build the binary
module load gcc/12.2.0 mpich/4.1.1 boost/1.83.0_gcc_12.2.0 ...

# Launch the MPI application across the allocated nodes
mpirun ./my_app.exe [options]
```

Reading those three `#SBATCH` lines together reveals the hybrid scaling philosophy: **`--nodes`** scales *out* across machines, **`--ntasks-per-node`** sets how many MPI processes run on each node (often 1 per node or 1 per socket), and **`--cpus-per-task`** allocates cores inside each node for OpenMP threads. Billing depends on the facility: some clusters charge whole node-hours, while others bill per requested CPU core.

When `mpirun` executes on the allocated nodes, it performs three jobs ([[lecture 18 - MPI 1.pdf#page=14|PDF page 14]]):

1. **Forks** the requested number of processes across the allocated nodes.
2. **Execs** your binary in each process, optionally **injecting MPI-specific command-line arguments** (or environment variables) so processes can discover peers and set up the network.
3. **Optionally pins** processes to specific CPU cores or sockets so tightly cooperating processes stay physically close for locality.

Because MPI predates widespread multithreading and was originally tested on single machines, you do not need a cluster to develop or debug MPI code. Locally, you bypass the resource manager and pass `-np <n>` directly ([[lecture 18 - MPI 1.pdf#page=15|PDF page 15]]):

```bash
mpirun -np 4 ./my_app.exe [options]
```

This spawns 4 independent processes on your own machine; functionally they behave identically to 4 processes on separate cluster nodes.

> **Bridge to the program itself:** Once `mpirun` forks and execs $P$ copies of our binary, every process enters `main()` with its own isolated memory. How does each process bootstrap the MPI runtime, declare whether it will also use threads, and figure out *which* of the $P$ copies it is?

## 3. Process lifecycle, thread safety, and communicators

### Initializing MPI and negotiating thread safety

The current standard covered by the slides is **MPI 4.1**, defined for **C and Fortran** (native C++ bindings were deprecated in MPI 2.2 and removed in MPI 3.0; C++ programs simply call the C API, [[lecture 18 - MPI 1.pdf#page=17|PDF page 17]]). Almost every MPI routine returns an `int` status code equal to `MPI_SUCCESS` when everything succeeds, or an error code otherwise.

> [!tip] Exam focus from the 1 December lecture
> The lecturer explicitly noted that you will **not** be asked to memorize exact MPI function signatures or parameter ordering by heart. What matters is understanding **what each mechanism does, why its parameters exist, and how to use it correctly** (for instance, why `&argc`/`&argv` are passed by pointer, and why thread support must be checked).

Because MPI was originally designed for single-threaded processes, combining MPI with threads (such as OpenMP) requires negotiating what degree of concurrent MPI calls the library supports. MPI defines four strictly ordered thread-support levels ([[lecture 18 - MPI 1.pdf#page=19|PDF pages 19–21]]):

| Constant | Meaning |
|---|---|
| `MPI_THREAD_SINGLE` | Only the main thread exists in the process. |
| `MPI_THREAD_FUNNELED` | Process is multithreaded, but only the main thread calls MPI functions. |
| `MPI_THREAD_SERIALIZED` | Multiple threads may call MPI, but never concurrently (user serializes calls). |
| `MPI_THREAD_MULTIPLE` | Multiple threads may call MPI freely at the same time; MPI guarantees thread safety and independent progress. |

These constants satisfy the ordering `MPI_THREAD_SINGLE < MPI_THREAD_FUNNELED < MPI_THREAD_SERIALIZED < MPI_THREAD_MULTIPLE`, allowing a simple `<` check against what the runtime provides. You initialize MPI and negotiate this level with `MPI_Init_thread`, and shut it down cleanly once no operations remain pending with `MPI_Finalize` ([[lecture 18 - MPI 1.pdf#page=21|PDF pages 21–22]]; [MPI 4.1: MPI and Threads](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node281.htm#Node281), [Finalizing MPI](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node268.htm#Node268)):

```c
int MPI_Init_thread(int *argc, char ***argv, int required, int *provided);
int MPI_Finalize(void);
```

Notice *why* `argc` and `argv` are passed **by pointer** (`&argc`, `&argv`): directly connecting back to Section 2, `mpirun` may have appended setup flags to your process's command line, so `MPI_Init_thread` strips those MPI-internal flags out before your own argument parser sees `argv`. Before relying on multithreaded MPI calls, always check `provided >= required`; after `MPI_Finalize()`, MPI cannot be re-initialized and no further MPI calls (with a few query exceptions) may run.

Putting lifecycle calls into a minimal program gives Hello World ([[lecture 18 - MPI 1.pdf#page=23|PDF page 23]]):

```c
int main(int argc, char *argv[]) {
    int provided_thread_level;
    const int rc_init = MPI_Init_thread(&argc, &argv,
                                        MPI_THREAD_SINGLE,
                                        &provided_thread_level);
    exit_on_fail(rc_init);
    if (provided_thread_level < MPI_THREAD_SINGLE) {
        printf("Minimum thread level not available!\n");
        return EXIT_FAILURE;
    }

    printf("Hello world!\n");

    const int rc_finalize = MPI_Finalize();
    exit_on_fail(rc_finalize);
    return EXIT_SUCCESS;
}
```

### Giving processes an identity: communicators, size, and rank

If you run Hello World with `mpirun -np 4`, four processes print `"Hello world!"`—every copy executes the exact same code on the exact same data. To do useful parallel work, each process needs to know **who it is** and **who it can talk to**.

MPI provides that context through a **communicator** (`MPI_Comm`): a group of processes that share a communication context ([[lecture 18 - MPI 1.pdf#page=24|PDF page 24]]; [MPI 4.1: Predefined Intra-Communicators](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node181.htm#Node181)). Initialization automatically creates two predefined communicators:

- **`MPI_COMM_WORLD`**: contains *all* MPI processes launched for this run.
- **`MPI_COMM_SELF`**: contains *only* the calling process (so a 4-process run has four distinct `MPI_COMM_SELF` communicators).

Given any communicator, a process queries two integers via output pointers ([[lecture 18 - MPI 1.pdf#page=25|PDF page 25]]):

```c
int MPI_Comm_size(MPI_Comm comm, int *size); // total processes in comm
int MPI_Comm_rank(MPI_Comm comm, int *rank); // unique ID in [0, size)
```

A process's **rank** is its unique address inside `comm`, ranging from $0$ to $\text{size}-1$. If a process belongs to multiple communicators (a topic we develop fully in [[MPI - Communicators and Collective Communication]]), it can hold different ranks in each. Ranks serve three immediate purposes ([[lecture 18 - MPI 1.pdf#page=26|PDF pages 26–27]]):

1. **Addressing:** naming the sender or destination of a message.
2. **Work partitioning:** e.g., rank 0 processes the first half of a matrix and rank 1 processes the second half.
3. **Role assignment:** e.g., producer vs. consumer, or restricting summary prints to `world_rank == 0`. For `stdout`, restricting printing to rank 0 is mostly a matter of clean output; for **`stdin`**, however, most MPI implementations route standard input **only to rank 0 in `MPI_COMM_WORLD`**, so interactive or piped input must be read by rank 0 and distributed.

The World Info program extends Hello World by querying `world_size` and `world_rank`, having only rank 0 print the world size while every rank announces its own ID ([[lecture 18 - MPI 1.pdf#page=27|PDF page 27]]):

```c
int world_size = 0, world_rank = 0;
exit_on_fail(MPI_Comm_size(MPI_COMM_WORLD, &world_size));
exit_on_fail(MPI_Comm_rank(MPI_COMM_WORLD, &world_rank));

if (world_rank == 0) {
    printf("World size: %i\n", world_size);
}
printf("MPI process %i on duty!\n", world_rank);
```

> **Bridge to communication:** Each process now has a unique rank in `MPI_COMM_WORLD`, but its memory is still completely isolated from every other rank. To cooperate on a computation, two processes need a way to ship typed data across the interconnect—starting with **blocking point-to-point communication**.

## 4. Blocking point-to-point communication

### Message anatomy, `MPI_Send`, large counts, and datatypes

Point-to-point communication sends one message from one sender process to one receiver process ([[lecture 18 - MPI 1.pdf#page=29|PDF page 29]]). Every MPI message consists of two parts:

- **Envelope:** the communicator, the sender's rank, the receiver's rank, and an integer **tag**—an application-defined "subject line" that lets two processes distinguish different conversation topics (e.g., data rows vs. termination signals).
- **Payload (optional):** zero or more typed elements (a zero-count message acts as a pure notification signal).

To send a message in blocking standard mode, MPI provides two signatures ([[lecture 18 - MPI 1.pdf#page=30|PDF page 30]]):

```c
int MPI_Send(const void *buf, int count, MPI_Datatype datatype,
             int dest, int tag, MPI_Comm comm);

int MPI_Send_c(const void *buf, MPI_Count count, MPI_Datatype datatype,
               int dest, int tag, MPI_Comm comm); // MPI 4.0+ large-count
```

Two details here are critical for real HPC code:

1. **`count` is the number of elements, not bytes.** Together with `datatype`, MPI computes the exact byte length and handles representation details across heterogeneous machines.
2. **Why the `_c` variant exists:** when MPI was first standardized, machines had far less than 4 GiB of RAM, so a 32-bit signed `int` (maxing out at $2^{31}-1 \approx 2.14 \times 10^9$ elements) was plenty. On modern HPC nodes, sending a single array with more than two billion elements is realistic; `MPI_Send_c` replaces `int` with `MPI_Count` (wide enough for 64-bit counts) to remove that ceiling.

MPI provides predefined `MPI_Datatype` constants for C Plain Old Data (POD) types—and also supports building derived datatypes for custom `struct` layouts ([[lecture 18 - MPI 1.pdf#page=33|PDF pages 33–34]]):

| C type | `MPI_Datatype` | C type | `MPI_Datatype` |
|---|---|---|---|
| `char` | `MPI_CHAR` | `float` | `MPI_FLOAT` |
| `int` | `MPI_INT` | `double` | `MPI_DOUBLE` |
| `unsigned int` | `MPI_UNSIGNED` | `long double` | `MPI_LONG_DOUBLE` |
| `long int` | `MPI_LONG` | `unsigned long int` | `MPI_UNSIGNED_LONG` |

### Send communication modes and what "blocking" actually guarantees

Suppose rank 0 calls `MPI_Send(buf, ...)` and immediately calls `free(buf)` or overwrites `buf` on the next line. If `MPI_Send` returned before the runtime copied `buf` away, the receiver would read corrupted memory or the program would crash. That is the exact meaning of **blocking send semantics** ([[lecture 18 - MPI 1.pdf#page=32|PDF page 32]]; [MPI 4.1: Communication Modes](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node67.htm#Node67)):

1. A blocking send does **not** return until MPI has placed the contents of `buf` into **safe storage** (either copied into an internal/user buffer or delivered to the receiver), so the caller may safely modify or free `buf` immediately after the call returns.
2. In **synchronous mode**, it *also* blocks until a matching receive has been started at the destination (matching communicator, source, destination, tag, and compatible type).

Because buffering costs memory and an extra copy while handshaking costs synchronization wait time, MPI exposes four explicit **communication modes** on the send side ([[lecture 18 - MPI 1.pdf#page=31|PDF page 31]]):

| Mode | Function | Behavior and tradeoff |
|---|---|---|
| **Standard** | `MPI_Send` | Implementation chooses whether to buffer (return locally) or wait synchronously for a matching receive. |
| **Synchronous** | `MPI_Ssend` | Always waits for a matching receive handshake before completing; zero ambiguity about synchronization. |
| **Buffered** | `MPI_Bsend` | Copies into buffer space so the send completes locally without waiting for a receiver; decouples sender from receiver at the cost of copying and buffer memory. |
| **Ready** | `MPI_Rsend` | Skips the handshake completely for maximum speed, **assuming by construction** that the matching receive is *already* posted; if not, behavior is erroneous/undefined. |

> [!warning] Clarification on `MPI_Bsend` and the portable deadlock trap
> - **Buffered mode:** Slide 31 summarizes buffered mode as "bundle messages together before sending," and the lecture frames it as deferring transmission in a buffer to avoid overhead. In the [MPI 4.1 specification](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node67.htm#Node67), `MPI_Bsend` specifically copies the outgoing message into a user-attached buffer (`MPI_Buffer_attach`) so the send completes locally even if no receive is posted yet.
> - **Why standard `MPI_Send` can deadlock:** Because `MPI_Send` is *allowed* to behave synchronously (especially for large messages or on a different MPI library), the symmetric pattern below is **not portable**:
>   - Rank 0 calls `MPI_Send(to 1)` then `MPI_Recv(from 1)`.
>   - Rank 1 calls `MPI_Send(to 0)` then `MPI_Recv(from 0)`.
>   If the library chooses eager buffering for small payloads, this appears to work; switch to a larger payload or another cluster, and both ranks wait forever for the other's receive! To remain implementation-agnostic, order one rank to receive first (or use non-blocking communication in $\S6$).

### Receiving data, wildcards, and dynamic buffer sizing with `MPI_Probe`

The matching receive call mirrors `MPI_Send`, adding an output `MPI_Status *status` parameter to inspect what actually arrived ([[lecture 18 - MPI 1.pdf#page=35|PDF pages 35–36]]):

```c
int MPI_Recv(void *buf, int count, MPI_Datatype datatype,
             int source, int tag, MPI_Comm comm, MPI_Status *status);

int MPI_Recv_c(void *buf, MPI_Count count, MPI_Datatype datatype,
               int source, int tag, MPI_Comm comm, MPI_Status *status);
```

Unlike `MPI_Send`, where waiting for the peer is optional under buffering, **`MPI_Recv` always blocks** until *both* conditions hold: (1) a matching send exists, and (2) MPI has finished transferring the payload into `buf` and metadata into `status`, so the receiver can read `buf` immediately upon return.

Two practical features make `MPI_Recv` flexible when communication is dynamic:

- **Wildcards:** pass `MPI_ANY_SOURCE` to accept a message from any rank in `comm`, and/or `MPI_ANY_TAG` to accept any topic tag. If you do not need metadata afterward, pass `MPI_STATUS_IGNORE`.
- **Inspecting `MPI_Status`:** when wildcards are used (or when the incoming message may contain *fewer* elements than `count`), `status` reveals who actually sent the message (`status.MPI_SOURCE`), what tag it carried (`status.MPI_TAG`), and—via `MPI_Get_count(&status, datatype, &actual_count)` (or `MPI_Get_count_c`)—how many elements arrived ([[lecture 18 - MPI 1.pdf#page=37|PDF page 37]]).

Notice a subtle asymmetry in `count`: on the receive side, `count` is the **capacity** of `buf`, not an exact length requirement. Receiving *fewer* elements than `count` is completely valid; receiving *more* elements than `buf` can hold triggers a **buffer overflow error** (truncation / undefined behavior, [[lecture 18 - MPI 1.pdf#page=36|PDF page 36]]).

That immediately creates a real design problem: **how do you allocate `buf` when you do not know the incoming message's size beforehand?** You have two clean strategies ([[lecture 18 - MPI 1.pdf#page=38|PDF pages 38–39]]):

1. **Static worst-case allocation:** when a tight upper bound on message size is known and affordable, allocate once for the worst case and read the actual count from `MPI_Get_count` afterward.
2. **Dynamic sizing via `MPI_Probe`:** when message sizes are unbounded or the worst case would waste too much RAM, call `MPI_Probe` first ([MPI 4.1: Probe and Cancel](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node78.htm#Node78)):

```c
int MPI_Probe(int source, int tag, MPI_Comm comm, MPI_Status *status);
```

`MPI_Probe` uses the exact same matching and blocking semantics as `MPI_Recv`, waiting until a matching message arrives—**without receiving or consuming it**. It populates `status`, letting you follow a clean three-step dynamic receive pattern:

```c
MPI_Status status;
MPI_Probe(MPI_ANY_SOURCE, MPI_ANY_TAG, MPI_COMM_WORLD, &status);

int msg_len = 0;
MPI_Get_count(&status, MPI_CHAR, &msg_len);

char *buf = malloc((size_t)msg_len * sizeof(char));
MPI_Recv(buf, msg_len, MPI_CHAR,
         status.MPI_SOURCE, status.MPI_TAG, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
```

Notice how the final `MPI_Recv` pins `status.MPI_SOURCE` and `status.MPI_TAG` instead of repeating `MPI_ANY_SOURCE` / `MPI_ANY_TAG`: that ensures you receive the *exact* message you just measured, rather than accidentally matching a different sender's message that arrived in the meantime.

### Message ordering guarantees

Before building multi-process protocols on top of `MPI_Send` and `MPI_Recv`, you must know which arrival orders MPI promises—and which it does **not** ([[lecture 18 - MPI 1.pdf#page=40|PDF page 40]]; [MPI 4.1: Semantics of Point-to-Point Communication](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node68.htm#Node68)):

- **Non-overtaking (same sender $\to$ same receiver):** if rank $A$ sends messages $M_1$ then $M_2$ to rank $B$ (and both match a posted receive), $M_1$ will be matched before $M_2$.
- **No ordering or fairness across different senders:** if ranks $A$ and $C$ both send to $B$ (which listens with `MPI_ANY_SOURCE`), $C$'s message can overtake $A$'s even if $A$ started earlier—and MPI does not guarantee fairness (a busy peer can starve another).
- **Process-level only under multithreading:** even with `MPI_THREAD_MULTIPLE`, ordering applies only to the serialized sequence of sends as issued by the OS process, not across uncoordinated thread schedules inside that process.

> **Bridge to applications:** We now have every piece needed to write real distributed programs—initialization, ranks, blocking sends/receives, and `MPI_Probe`. Let's put them together in two concrete applications, and watch where blocking communication begins to show its limits.

## 5. Putting blocking communication to work: Spike on Seven and Farfallino

### Example 1 — Spike on Seven

*(Problem setup and skeleton introduced on 1 December; live-coded and debugged on 3 December.)*

The lecturer introduces **Spike on Seven** (a volleyball-style circle game) as a minimal protocol for dynamic peer-to-peer message passing among $P \ge 2$ MPI processes ([[lecture 18 - MPI 1.pdf#page=41|PDF page 41]]):

1. All processes wait to receive an integer representing the "ball."
2. **Rank 0** starts the round by initializing `ball = 1` and sending it to a randomly chosen peer (other than itself).
3. Whenever any process receives `ball`:
   - If `ball < 7`, it increments `ball` by 1 and sends it to another randomly chosen peer.
   - If `ball == 7`, that process gets "spiked" and **loses the round**.

**Tracing a 3-process round ($P = 3$, ranks 0, 1, 2):**
Suppose random selections choose the sequence $0 \to 2 \to 1 \to 2 \to 0 \to 1 \to 2$:

| Step | Sender $\to$ Receiver | Value sent | Receiver's action |
|---|---|---|---|
| 0 | Rank 0 starts | `ball = 1` $\to$ Rank 2 | Rank 2 receives 1 ($<7$), increments to 2 |
| 1 | Rank 2 $\to$ Rank 1 | `ball = 2` | Rank 1 receives 2 ($<7$), increments to 3 |
| 2 | Rank 1 $\to$ Rank 2 | `ball = 3` | Rank 2 receives 3 ($<7$), increments to 4 |
| 3 | Rank 2 $\to$ Rank 0 | `ball = 4` | Rank 0 receives 4 ($<7$), increments to 5 |
| 4 | Rank 0 $\to$ Rank 1 | `ball = 5` | Rank 1 receives 5 ($<7$), increments to 6 |
| 5 | Rank 1 $\to$ Rank 2 | `ball = 6` | Rank 2 receives 6 ($<7$), increments to 7 |
| 6 | Rank 2 $\to$ Rank 0 | `ball = 7` | Rank 0 receives 7 — **Rank 0 loses!** |

In the 1 December and 3 December lectures, the lecturer builds this project using his reusable CMake skeleton (`cmake -S <src> -B build` and `cmake --build build`):

- An error-checking helper (`exit_on_fail`) wrapping `MPI_Error_string` so any return value $\ne$ `MPI_SUCCESS` prints a diagnostic and aborts cleanly.
- A lightweight **communication context `struct`** bundling `{ rank, size, comm }` (initialized defensively to `{ 0, 1, MPI_COMM_WORLD }`, then populated via `MPI_Comm_size` / `MPI_Comm_rank`), with an early guard checking `size < 2` so the game refuses to start with only one player.
- `MPI_Init_thread` requesting `MPI_THREAD_SINGLE` (pure MPI, no threads) and `_c` routines (`MPI_Send_c` / `MPI_Recv_c`).

**Live-coding lesson — isolated stacks and clean round termination (3 December):**
Even though every rank executes the exact same `main()` containing a local loop flag `int in_game = 1;`, each OS process holds its own `in_game` on its own private stack in separate physical RAM. When the lecturer first ran his single-tag version (`TAG_BALL = 42`) with `mpirun -np 2`, **Rank 1 received `7`, printed that it lost, set its local `in_game = 0`, and exited—while the program hung forever!** Why? Because Rank 0's local `in_game` was still `1`, leaving Rank 0 blocked indefinitely inside `MPI_Recv_c(&ball, 1, MPI_INT, MPI_ANY_SOURCE, TAG_BALL, ...)`.

To fix single-round termination cleanly with point-to-point messages, the lecturer added a second protocol tag (`TAG_GAME_OVER = 23`):

1. **Zero-payload notification:** when the losing rank receives `ball == 7`, it loops over every peer `r != my_rank` and sends a payload-free message (`MPI_Send_c(NULL, 0, MPI_INT, r, TAG_GAME_OVER, ctx.comm)`), proving that an MPI message's payload is optional. *(Performance coding tip from class: in hot numerical loops, avoid putting `if (r != my_rank)` inside the loop—split it into two branchless loops `0 .. my_rank - 1` and `my_rank + 1 .. size - 1` instead.)*
2. **Wildcard tag + status inspection:** the main receive switches from `TAG_BALL` + `MPI_STATUS_IGNORE` to **`MPI_ANY_TAG`** + a real **`MPI_Status status`**, then inspects `status.MPI_TAG`:
   - If `status.MPI_TAG == TAG_BALL`, handle the pass or loss.
   - Otherwise (defensively asserting `status.MPI_TAG == TAG_GAME_OVER`), set local `in_game = 0` and announce victory.

Extending this single-round game to a full multi-round tournament (dropping the eliminated player each round and cleanly separating round logs) uses `MPI_Comm_split` and `MPI_Barrier` in [[MPI - Communicators and Collective Communication#Completing the Spike on Seven tournament]].

### Example 2 — Farfallino alphabet

*(Walked through from the completed producer–consumer code in the 3 December lecture.)*

The second application applies the **Farfallino** vowel-doubling cipher (`a -> afa`, `e -> efe`, `i -> ifi`, `o -> ofo`, `u -> ufu`, all other characters unchanged) to a stream of names read from `stdin`, writing transformed names to `stdout` in any order ([[lecture 18 - MPI 1.pdf#page=42|PDF pages 42–43]]).

Instead of blindly pushing lines round-robin, the 3 December solution implements a **dynamic pull-based producer–consumer protocol** (requiring `size >= 2`) using three tags—`TAG_REQUEST`, `TAG_LINE`, and `TAG_EXIT`—which ties together nearly every concept from Sections 3 and 4:

- **Producer (`world_rank == 0`):** must be Rank 0 because most MPI implementations route `stdin` *only* to Rank 0 (any other rank sees an empty stream). Rank 0 reads lines from `stdin` one by one; for each non-empty line, it blocks on `MPI_Recv(NULL, 0, ..., MPI_ANY_SOURCE, TAG_REQUEST, comm, &status)` to accept whichever worker is currently idle, reads that worker's ID from **`status.MPI_SOURCE`**, and sends the character array with `TAG_LINE`. Once `stdin` hits `EOF`, Rank 0 sends a zero-byte `TAG_EXIT` message to every worker (`1 .. size - 1`).
- **Consumers (`world_rank != 0`):** each worker maintains a **reusable dynamic buffer** (starting empty with `buf_size = 0`) and loops until `TAG_EXIT`:
  1. **Signal readiness:** sends a zero-payload `TAG_REQUEST` message to Rank 0.
  2. **Probe without consuming:** calls `MPI_Probe(0, MPI_ANY_TAG, MPI_COMM_WORLD, &status_probe)`—using `MPI_ANY_TAG` so it catches both `TAG_LINE` and `TAG_EXIT`, and `MPI_Probe` so it never overflows `buf` on an unexpectedly long name.
  3. **Measure and grow-only reuse:** calls `MPI_Get_count(&status_probe, MPI_CHAR, &line_len)`. If `line_len` fits inside the existing buffer, it reuses it (ensuring the trailing `'\0'` terminator for C string routines); otherwise it frees the old buffer and allocates a larger one.
  4. **Always consume the probed message:** calls `MPI_Recv` to complete the transfer—**even when `status_probe.MPI_TAG == TAG_EXIT`**—then either applies Farfallino and prints the line (`TAG_LINE`) or sets its local loop flag to `0` (`TAG_EXIT`).

> **Bridge to non-blocking communication:** Look closely at what happens to the CPU in both examples. Whenever a process enters a blocking `MPI_Send` or `MPI_Recv`, its execution freezes completely until the transfer finishes—and if a process needs to hear from whichever of several peers responds first under an unpredictable runtime pattern, rigid blocking calls either sit idle or risk deadlock. How do we let a process keep computing *while* messages travel across the interconnect?

## 6. Hiding latency with non-blocking communication

### Why blocking falls short—and the split-phase solution

Blocking operations create two structural bottlenecks emphasized in the 3 December lecture ([[lecture 18 - MPI 1.pdf#page=44|PDF pages 44–45]]):

1. **Idle wait time:** while a synchronous send or a receive waits on the network, the calling thread enters a waiting state and does zero useful work. Because complete elimination of synchronization is rarely possible in real applications, the practical goal is **overlapping computation with communication**.
2. **Runtime-determined communication patterns:** as seen in Spike on Seven and Farfallino, message arrivals often depend on runtime input data rather than compile-time schedules—and because MPI was designed before widespread multithreading, MPI had to support overlapping work *without* requiring multiple threads per process.

MPI resolves both problems by **splitting every communication into two calls** ([[lecture 18 - MPI 1.pdf#page=46|PDF page 46]]; [MPI 4.1: Nonblocking Communication](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node71.htm#Node71)):

- **Initiation (`MPI_Isend` / `MPI_Irecv`):** posts the operation to the MPI runtime and **returns immediately** with an `MPI_Request` handle (the `I` stands for *immediate*).
- **Completion (`MPI_Wait` or `MPI_Test`):** checks, drives network progress, and finalizes the transfer using that `MPI_Request` handle.

Two essential compatibility and safety rules govern split-phase calls:

- **Interoperability:** blocking and non-blocking calls match freely—an `MPI_Isend` can match a blocking `MPI_Recv`, and a blocking `MPI_Send` can match an `MPI_Irecv`.
- **Buffer-ownership rule (critical!):** between calling `MPI_Isend` / `MPI_Irecv` and confirming completion via `MPI_Wait` or a true `MPI_Test`, **the user must not modify a send buffer or read/write a receive buffer**. Touching `buf` while MPI is still moving it across the interconnect causes a data race and undefined behavior ([MPI 4.1: Semantics of Nonblocking Communication](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node75.htm#Node75)).

### Initiating, waiting, and polling (`MPI_Isend`, `MPI_Irecv`, `MPI_Wait`, `MPI_Test`)

The initiation signatures match their blocking counterparts except that `MPI_Recv`'s `status` is deferred to completion, and both calls take an output `MPI_Request *request` ([[lecture 18 - MPI 1.pdf#page=47|PDF page 47]]):

```c
int MPI_Isend(const void *buf, int count, MPI_Datatype datatype, int dest,
              int tag, MPI_Comm comm, MPI_Request *request);
int MPI_Isend_c(const void *buf, MPI_Count count, MPI_Datatype datatype,
                int dest, int tag, MPI_Comm comm, MPI_Request *request);

int MPI_Irecv(void *buf, int count, MPI_Datatype datatype, int source,
              int tag, MPI_Comm comm, MPI_Request *request);
int MPI_Irecv_c(void *buf, MPI_Count count, MPI_Datatype datatype,
                int source, int tag, MPI_Comm comm, MPI_Request *request);
```

To complete a request, MPI provides a blocking and a non-blocking finish call—both request-type agnostic (working identically for sends or receives) and both actively **contributing to MPI's internal progress engine** so the transfer advances ([[lecture 18 - MPI 1.pdf#page=48|PDF pages 48, 50]]):

```c
int MPI_Wait(MPI_Request *request, MPI_Status *status);            // blocks until complete
int MPI_Test(MPI_Request *request, int *flag, MPI_Status *status); // returns immediately; flag!=0 if done
```

These two completion primitives unlock the two classic latency-hiding idioms shown in the slides:

**Idiom A — Receiving multiple messages concurrently to lower latency** ([[lecture 18 - MPI 1.pdf#page=49|PDF page 49]]):

```c
MPI_Request request;
MPI_Status status1, status2;

MPI_Irecv_c(/* recv 1 args */, &request); // post recv 1 without waiting
MPI_Recv_c(/* recv 2 args */, &status2);  // receive message 2 while recv 1 progresses
MPI_Wait(&request, &status1);             // now ensure recv 1 has landed before using buf 1
```

If message 1 and message 2 travel over the network simultaneously, their latencies overlap instead of adding back-to-back. As the lecturer stresses on 3 December, while non-blocking calls can *incidentally* help prevent ordering deadlocks, **their primary purpose is performance (hiding communication latency)—not deadlock avoidance**.

**Idiom B — Overlapping local computation with an in-flight transfer** ([[lecture 18 - MPI 1.pdf#page=51|PDF page 51]]):

```c
MPI_Request request;
MPI_Status status;
MPI_Irecv_c(/* recv 1 args */, &request);

int request_is_complete = 0;
while (request_is_complete == 0) {
    // Perform one chunk of independent local work (not touching recv 1's buffer)
    MPI_Test(&request, &request_is_complete, &status);
}
```

Calling `MPI_Test` periodically inside the work loop serves two roles at once: it checks whether the buffer is ready (`request_is_complete != 0`) and gives the MPI runtime CPU cycles to drive message progress if hardware lacks a dedicated progress thread. *(MPI 4.1 clarification: the 3 December spoken walkthrough informally mentions calling `MPI_Wait` after `MPI_Test` reports completion, but in [MPI 4.1](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node73.htm#Node73) a true `MPI_Test` **already completes and frees** `request`—setting it to `MPI_REQUEST_NULL`—so no trailing `MPI_Wait` is needed.)*

### Canceling pending requests and comparing non-blocking vs. multithreading

What if a process speculatively posts an `MPI_Irecv` (for example, listening for a peer in a dynamic search), and later discovers the message will never arrive? Leaving an uncompleted request dangling leaks MPI resources and violates `MPI_Finalize`'s requirement that no operations remain pending. MPI lets you abort a pending request via `MPI_Cancel` ([[lecture 18 - MPI 1.pdf#page=52|PDF page 52]]):

```c
int MPI_Cancel(MPI_Request *request);
```

Two rules from the slides and the [MPI 4.1 Probe and Cancel specification](https://www.mpi-forum.org/docs/mpi-4.1/mpi41-report/node78.htm#Node78) are essential:

1. **Always follow `MPI_Cancel` with `MPI_Wait` or `MPI_Test`** (and optionally inspect `MPI_Test_cancelled` on the resulting status). `MPI_Cancel` only requests cancellation; the completion call is still required to finalize the handle and **deallocate MPI's internal memory**.
2. **MPI 4.1 deprecation note:** canceling a pending **receive** request (`MPI_Irecv`) is fully supported, whereas **canceling a send request (`MPI_Isend`) is deprecated** in MPI 4.1 because packets may already be in flight.

This brings our chapter full circle back to the thread-level negotiation in Section 3. You might wonder: *why write split-phase `MPI_Irecv`/`MPI_Test` loops at all if `MPI_THREAD_MULTIPLE` lets me spawn a dedicated helper thread that simply calls blocking `MPI_Recv`?* On 3 December, the lecturer explicitly shares his engineering view: **multithreading is usually easier to write and more readable**, whereas non-blocking MPI remains essential to understand for legacy and performance-critical HPC codes—and holds one decisive semantic advantage: **canceling a pending MPI request is clean and supported, whereas forcefully killing an OS thread is unsafe and strongly discouraged** ([[lecture 18 - MPI 1.pdf#page=53|PDF page 53]]):

| Criterion | Non-blocking MPI (`MPI_Isend` / `MPI_Irecv`) | Multithreaded MPI (`MPI_THREAD_MULTIPLE`) |
|---|---|---|
| **Code clarity** | Manual request handles and buffer-lifetime tracking | Often cleaner control flow (ordinary blocking calls in a worker thread) |
| **Graceful cancellation** | Cleanly supported for pending receives via `MPI_Cancel` + `MPI_Wait` | Forcefully killing an OS thread is unsafe and frowned upon |
| **HPC ecosystem** | Ubiquitous in legacy and single-threaded HPC codes; avoids thread-safety lock contention inside MPI | Requires `MPI_THREAD_MULTIPLE` support and careful synchronization |

## Synthesis and revision

### Key takeaways

- **Architecture drives the programming model:** single-node shared memory hits a physical core-count ceiling; scaling across cluster nodes separates address spaces and forces explicit message passing via MPI (often paired with OpenMP inside each node).
- **Portability means trusting only the standard:** MPI is a specification implemented by many libraries; portable code avoids assuming eager buffering in `MPI_Send` or relying on implementation quirks.
- **Identity precedes communication:** `MPI_Init_thread` consumes launcher flags and negotiates thread safety (`SINGLE` through `MULTIPLE`); `MPI_COMM_WORLD`, `MPI_Comm_size`, and `MPI_Comm_rank` give each isolated process its address and role (with `stdin` routed to rank 0).
- **Blocking semantics protect buffers, not always progress:** `MPI_Send` returns once `buf` is safe (synchronously or via buffering depending on mode), while `MPI_Recv` always waits for a matching send and full transfer; use `MPI_Probe` + `MPI_Get_count` when incoming sizes are unknown, and rely on non-overtaking only per sender–receiver pair.
- **Non-blocking splits initiation from completion:** `MPI_Isend`/`MPI_Irecv` return immediately so computation or other transfers can overlap latency, provided user code never touches `buf` until `MPI_Wait` or a successful `MPI_Test` completes the `MPI_Request` (and `MPI_Cancel` still requires a completion call to free resources).

### Questions with short answers

1. **Why does `MPI_Init_thread` take `int *argc, char ***argv` instead of plain `argc, argv`?** Because `mpirun` may append MPI-internal network setup flags to the process's command line; passing pointers lets MPI inspect and strip those arguments before application code parses `argv`.
2. **In `MPI_Send(buf, count, MPI_DOUBLE, ...)`, what does `count = 10` mean?** Ten `double` elements (80 bytes on standard 64-bit platforms), not 10 bytes.
3. **Why does the two-rank pattern where both rank 0 and rank 1 call `MPI_Send` before `MPI_Recv` fail on some systems even if it works on small tests?** Because `MPI_Send` uses *standard mode*, where MPI may eagerly buffer small messages (allowing both sends to return) but switch to synchronous rendezvous for larger messages or on another implementation, causing deadlock.
4. **Why is `MPI_Probe` followed by `MPI_Recv` using `status.MPI_SOURCE` and `status.MPI_TAG` instead of repeating wildcards?** To guarantee that `MPI_Recv` pulls the exact message whose length was just queried via `MPI_Get_count`, rather than a different message from another sender that arrived concurrently.
5. **Can a blocking `MPI_Send` match a non-blocking `MPI_Irecv`?** Yes; blocking and non-blocking point-to-point operations are fully interoperable.
6. **Why must you still call `MPI_Wait` or `MPI_Test` after `MPI_Cancel(&req)`?** Because `MPI_Cancel` only marks the request for cancellation; the completion call is required to finalize the operation and free the request's internal resources.

### Original practice

**1. Diagnosing a non-portable deadlock.** Two MPI processes execute the following snippet to swap arrays of length $N$ of `double`:

```c
int peer = (rank == 0) ? 1 : 0;
MPI_Send(send_buf, N, MPI_DOUBLE, peer, 0, MPI_COMM_WORLD);
MPI_Recv(recv_buf, N, MPI_DOUBLE, peer, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
```

When tested with $N = 10$, the program finishes immediately. When run on a cluster with $N = 10^6$, it hangs forever. Explain *why* this happens using MPI send modes, and give two portable fixes (one using only blocking calls, one using a non-blocking call).

> [!example]- Worked solution
> `MPI_Send` uses **standard mode**: for $N = 10$ (80 bytes), the implementation chooses eager buffering, copies the payload into an internal buffer, and returns immediately so both ranks reach `MPI_Recv`. For $N = 10^6$ (8 MB), the payload exceeds the eager buffer threshold, so MPI switches to synchronous transfer and waits for a matching `MPI_Recv` that neither rank can reach—producing deadlock.
>
> **Blocking fix (break symmetry):** have rank 0 send then receive, and rank 1 receive then send:
> ```c
> if (rank == 0) {
>     MPI_Send(send_buf, N, MPI_DOUBLE, 1, 0, MPI_COMM_WORLD);
>     MPI_Recv(recv_buf, N, MPI_DOUBLE, 1, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
> } else {
>     MPI_Recv(recv_buf, N, MPI_DOUBLE, 0, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
>     MPI_Send(send_buf, N, MPI_DOUBLE, 0, 0, MPI_COMM_WORLD);
> }
> ```
>
> **Non-blocking fix:** both ranks post `MPI_Irecv` (or `MPI_Isend`) first, execute the blocking partner call, and finish with `MPI_Wait`:
> ```c
> MPI_Request req;
> MPI_Irecv(recv_buf, N, MPI_DOUBLE, peer, 0, MPI_COMM_WORLD, &req);
> MPI_Send(send_buf, N, MPI_DOUBLE, peer, 0, MPI_COMM_WORLD);
> MPI_Wait(&req, MPI_STATUS_IGNORE);
> ```

**2. Message ordering across senders.** Rank 0 sends tag-`1` message $A_1$ followed by tag-`1` message $A_2$ to Rank 2. Concurrently, Rank 1 sends tag-`1` message $B_1$ to Rank 2. Rank 2 calls `MPI_Recv` three times with `MPI_ANY_SOURCE` and tag `1`. List all valid arrival orders at Rank 2 and explain which orders are forbidden.

> [!example]- Worked solution
> By MPI's **non-overtaking rule**, messages from the same sender (Rank 0) to the same destination (Rank 2) matching the same receive cannot overtake each other, so $A_1$ **must** be received before $A_2$. However, MPI gives **no ordering guarantee** between distinct senders (Rank 0 vs. Rank 1), so $B_1$ can interleave anywhere.
>
> The **3 valid orders** are: $(A_1, A_2, B_1)$, $(A_1, B_1, A_2)$, and $(B_1, A_1, A_2)$. Any order placing $A_2$ before $A_1$—namely $(A_2, A_1, B_1)$, $(A_2, B_1, A_1)$, and $(B_1, A_2, A_1)$—is forbidden.

**3. Safe dynamic reception in Farfallino.** A worker rank in the Farfallino example does not know the length of the next string rank 0 will send. Write the minimal C sequence using `MPI_Probe` and `MPI_Get_count` to receive a null-terminated string safely from rank 0 on tag `0`, and explain what happens if you forget to check the buffer size and allocate only 16 bytes for a 40-byte string.

> [!example]- Worked solution
> ```c
> MPI_Status st;
> MPI_Probe(0, 0, MPI_COMM_WORLD, &st);
>
> int nchars = 0;
> MPI_Get_count(&st, MPI_CHAR, &nchars);
>
> char *str = malloc((size_t)nchars * sizeof(char));
> MPI_Recv(str, nchars, MPI_CHAR, 0, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
> /* ... process str, then free(str) ... */
> ```
> (Assuming rank 0 includes the terminating `'\0'` byte in its sent count; otherwise allocate `nchars + 1` and append `str[nchars] = '\0'`.) If a 40-byte message is received into a 16-byte buffer (`count = 16`), MPI raises a message truncation / overflow error (default error handler aborts the job, or leaves undefined/truncated state).

**4. Spot the non-blocking bug.** Find the race condition in this attempt to overlap computation with sending a tile `tile[M]` to rank `next`:

```c
MPI_Request req;
MPI_Isend(tile, M, MPI_DOUBLE, next, 0, MPI_COMM_WORLD, &req);
for (int i = 0; i < M; ++i) {
    tile[i] = compute_next_step(i);
}
MPI_Wait(&req, MPI_STATUS_IGNORE);
```

> [!example]- Worked solution
> The loop overwrites `tile[i]` **before** `MPI_Wait(&req, ...)` confirms that `MPI_Isend` has finished reading `tile`. Because `MPI_Isend` returns immediately, the MPI runtime may still be transmitting `tile` over the network while the loop mutates it, sending a corrupted mixture of old and new values.
>
> **Fix:** write the new step into a separate buffer (`next_tile[i]`, i.e., double buffering) during the in-flight send, and swap pointers only *after* `MPI_Wait` returns.
