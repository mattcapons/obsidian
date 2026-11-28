---
epoch: 1795859231537
mode: agent
backendId: codex
sessionId: "01a2217b-07ae-7e52-b164-b4119f12c9d1"
topic: "Now help me with this i will ask some questions"
model: '{"baseModelId":"gpt-6.1-sol","effort":"high"}'
tags:
  - copilot-conversation
usage: '{"usedTokens":35450,"contextWindow":828400,"updatedAt":1795882787650}'
---

**user**: Now help me with this i will ask some questions
<!-- copilot-message {"notes":["University/Advanced Algorithms and Parallel Programming/Notes/Designing Parallel Programs.md"]} -->
[Timestamp: 2026/11/28 10:47:11]

**ai**: Ready—ask your first question about [[Designing Parallel Programs]].
[Timestamp: 2026/11/28 10:47:11]

**user**: So about decomposition. If i understood it right a domain is on the data and functional is still on the data but based on something else? So domain is more regular? And how can i combine those?
<!-- copilot-message {"notes":["University/Advanced Algorithms and Parallel Programming/Notes/Designing Parallel Programs.md"]} -->
[Timestamp: 2026/11/28 10:48:18]

**ai**: I’ll check how your note defines the two kinds of decomposition, then explain how they fit together.You’re close: **both involve data, but they use different criteria to split the work**, as described in [[Designing Parallel Programs#Decompose the data or decompose the functions]].

| Approach | What determines the split? | Example |
|---|---|---|
| **Domain decomposition** | Which **portion of the data** a task processes | Split an image into tiles; each task blurs one tile |
| **Functional decomposition** | Which **operation** a task performs | One task blurs, another detects edges, another encodes the result |

In domain decomposition, you start with “How can I divide the data?” and associate computation with each piece. In functional decomposition, you start with “What different computations does this program perform?” and determine which data each needs.

**Domain decomposition often looks more regular, but it isn’t necessarily.** Equal-sized image tiles might require similar amounts of work. Equal-sized groups of graph vertices might require very different amounts, because some vertices have many more connections. Regularity depends on the data and computation, not just the decomposition type.

To **combine them**, imagine processing a stream of video frames:

```text
Frames → Blur → Detect edges → Encode
```

The stages form a **functional decomposition**: each performs a different operation.

Within the blur stage, split each frame into tiles and blur several tiles concurrently. That is **domain decomposition inside a functional stage**. You could also split the edge-detection stage this way.

There is still a dependency: edge detection must wait for the blurred data it needs. But the stages can overlap across frames: while one frame is being encoded, the next can undergo edge detection, and another can be blurred.

So the combined design answers both questions: **“Which operation?” and, within that operation, “Which portion of the data?”**
<!-- copilot-message {"tools":["Search for 'decompos|domain|functional' in Designing Parallel Programs.md (search)","\"rg -n -i -C 7 'decompos|domain|functional' 'University/Advanced Algorithms and Parallel Programming/Notes/Designing Parallel Programs.md'\" (execute)","Guardian Review (think)"]} -->
[Timestamp: 2026/11/28 10:48:18]

**user**: ok most of the lesson was clear now i am stuck at fusion for maps.

So for maps in general it means that simultaneous operations can be applied to all elements of an array for example. So they can be executed in parallel on many processor. I correctly understood that if the operations are too much at some point there is not enough internal register for a cpu to use and it must store something to memory
<!-- copilot-message {"notes":["University/Advanced Algorithms and Parallel Programming/Notes/Parallel Patterns - Dependencies and Map.md"]} -->
[Timestamp: 2026/11/28 17:15:32]

**ai**: I’ll check the map fusion section in your note, especially what it says about registers and memory.Yes, you have the main idea, with one important refinement: **register pressure depends on how many values must be kept at the same time, rather than simply how many operations are performed.** This is the warning in [[Parallel Patterns - Dependencies and Map#Code fusion retains intermediates locally]].

For **map**, you apply the same function independently to each element:

$$y_i=f(x_i)$$

Different elements can therefore be processed in parallel. They don’t all have to execute simultaneously: each processor can handle several elements in succession.

Now suppose you apply three maps:

```text
A[i] = f(X[i])     for every i
B[i] = g(A[i])     for every i
Y[i] = h(B[i])     for every i
```

Separate passes create intermediate arrays `A` and `B`, which must be written and read.

**Fusion combines the stages for each element:**

```text
for each i in parallel:
    a = f(X[i])
    b = g(a)
    Y[i] = h(b)
```

Here, `a` and `b` can stay in registers instead of becoming entries in full intermediate arrays. Once `g(a)` finishes, if `a` is never needed again, its register can be reused.

That means **even a long chain of operations can use few registers** if old values are consumed and discarded along the way.

But if the fused computation produces many temporary values that must all remain available for later operations, it may need more registers than are available. The compiler may then store some of those values in memory and load them again later. That is **register spilling**, and it can reduce fusion’s performance benefit.

So your understanding is right if you replace “too many operations” with **“too many values needed simultaneously.”**
<!-- copilot-message {"tools":["\"rg -n -i -C 9 'fusion|register|spill|map' 'University/Advanced Algorithms and Parallel Programming/Notes/Parallel Patterns - Dependencies and Map.md'\" (execute)","Guardian Review (think)"]} -->
[Timestamp: 2026/11/28 17:15:32]

**user**: So is that were cache fusion comes in?
<!-- copilot-message {"notes":["University/Advanced Algorithms and Parallel Programming/Notes/Parallel Patterns - Dependencies and Map.md"]} -->
[Timestamp: 2026/11/28 17:16:48]

**ai**: Yes—**cache fusion is an alternative when combining everything into one elemental function becomes impractical**, including because of register pressure.

Instead of keeping each element’s intermediates in registers, you **process a small block of elements through all the stages**, keeping its intermediate data in cache:

```text
For each small block:
    Apply f to the block → temporary A
    Apply g to A         → temporary B
    Apply h to B         → output
```

Then move to the next block.

The distinction in [[Parallel Patterns - Dependencies and Map#Cache fusion keeps intermediate blocks close]] is:

| Approach | What happens to intermediate results? |
|---|---|
| Separate full-array maps | Entire intermediate arrays are written and read between stages |
| Code fusion | Per-element intermediates can stay in registers |
| Cache fusion | Intermediate blocks are written and read, ideally while still in cache |

Cache fusion lets each stage execute separately, so their temporary register requirements don’t all have to be combined. Meanwhile, using a small block helps avoid repeatedly transferring intermediate data to and from main memory.

**It doesn’t guarantee that register spilling disappears:** an individual stage could still need too many registers. It offers a different compromise—keep the stages simpler while retaining intermediate data close to the processor.
[Timestamp: 2026/11/28 17:16:48]

**user**: See that is what i don't get. So in this map lets say you have 4 processors and 100 element array, every processor should do 25 maps right?. And they are all still doing one element at a time by themselves. Then in the image about cache fusion it looks like the array is just split and that are blocks
<!-- copilot-message {"notes":["University/Advanced Algorithms and Parallel Programming/Notes/Parallel Patterns - Dependencies and Map.md"]} -->
[Timestamp: 2026/11/28 17:19:19]

**ai**: I’ll look at the figure. The key distinction here is between assigning elements to processors and grouping elements into cache blocks.Yes: with an even split, **each processor handles 25 elements**. More precisely, that is 25 applications of the elemental function per map. In your simplified model, each processor handles those elements one at a time.

And **you’re right that the picture shows blocks of the array**. The missing piece is **when each processor switches from one map stage to the next**.

Suppose we apply three maps: $f$, then $g$, then $h$.

In a straightforward implementation with separate parallel maps:

```text
All processors apply f to their assigned elements.
Wait for the whole array to finish.

All processors apply g to their assigned elements.
Wait for the whole array to finish.

All processors apply h to their assigned elements.
```

For a large array, intermediate results might leave cache before the next stage reads them.

With **cache fusion**, each processor takes a block small enough for its working data to fit in cache and runs **all three stages on that block** before taking another block. For example:

```text
Processor 0:
    f on elements 0–4
    g on elements 0–4
    h on elements 0–4

    f on elements 5–9
    g on elements 5–9
    h on elements 5–9
    ...
```

It still processes elements individually within each stage. But when it starts `g`, the intermediate results for that small block were produced recently and can still be in cache.

For comparison, **code fusion** changes the order further:

```text
Processor 0:
    f → g → h on element 0
    f → g → h on element 1
    ...
```

**Your assigned 25 elements could themselves be one cache block**, if their working data fits. There is no requirement to split them further.

So splitting the array among processors gives you parallelism. **Choosing cache-sized blocks and carrying each block through the successive maps gives you cache fusion.** That is what the vertical groups in [[Parallel Patterns - Dependencies and Map#Cache fusion keeps intermediate blocks close]] represent.
<!-- copilot-message {"tools":["\"rg --files 'University/Advanced Algorithms and Parallel Programming' -g '*map-slide-055*' -g '*map-slide-054*'\" (execute)","Guardian Review (think)","View Image University/Advanced Algorithms and Parallel Programming/Attachments/Parallel Patterns - Dependencies and Map/aapp-h2-map-slide-055.png (read)"]} -->
[Timestamp: 2026/11/28 17:19:19]