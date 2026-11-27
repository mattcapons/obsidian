---
tags:
  - an2dl/supplementary
---
# NumPy Arrays for Deep Learning

[[AN2DL Practical Index|Practical index]] · Prerequisite: [[AN2DL - Python Essentials]] · Next: [[AN2DL - PyTorch Tensor Essentials]]

Source: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Crash Course/NumPy Crash Course.ipynb|NumPy Crash Course notebook]]. No dedicated transcript is supplied. Its 27 sections are grouped here by the operations used in preprocessing and evaluation. Examples labelled supplementary adapt those operations to the practicals.

## Read an array's contract first

`shape` describes axis lengths, `ndim` counts axes, `size` counts all elements, and `dtype` describes their representation. A list can contain arbitrary Python objects; a numerical array normally provides one common element dtype for efficient array operations.

| Typical array | Shape | Axis meanings |
|---|---|---|
| Tabular features | $(N,F)$ | Example, feature |
| Class labels | $(N,)$ | One integer per example |
| Sequence data | $(N,T,F)$ | Example, time, feature |
| Raw RGB images in the course loaders | $(N,H,W,3)$ | Example, height, width, colour |

These meanings are conventions established by the data pipeline, not information NumPy can infer from the numbers. Choose `float32` when handing features to the course's default PyTorch models, and `int64` for its class-index targets. Integer arithmetic can overflow; casting after an overflow cannot recover the original value.

## Indexing selects examples or coordinates

Basic slices use an exclusive stop. For `arr = np.array([10,20,30,40,50])`, `arr[1:4]` returns `[20,30,40]`. Some comments in the source phrase the endpoint loosely; the code's stop is 4, and indices 1–3 are included.

```python
X[indices]          # selected rows: keep corresponding y[indices]
X[:, 2]            # feature 2 from every row, shape (N,)
X[:, 2:3]          # same feature, retain axis: shape (N, 1)
```

The last two have different broadcasting behaviour. Boolean masks select where a condition is true; combine elementwise conditions with parenthesised `&`/`|`, not scalar Python `and`/`or`.

The source's fancy-indexing example uses:

```python
arr = np.array([[1,2,3], [4,5,6], [7,8,9]])
indices = np.array([[0,2], [1,1]])
selected = arr[indices]  # shape (2, 2, 3)
```

This selects **rows** using a $(2,2)$ index array and keeps the three columns. It does not select four scalar coordinate pairs. In contrast, `arr[row_indices, column_indices]` pairs the two index arrays under their broadcasting rules. A same-shape mask such as `arr[arr > 4]` returns a one-dimensional list of selected values, losing the original grid layout.

Basic slices usually share storage as views, whereas advanced integer/Boolean indexing produces a copy when reading. Mutating a view can change its original. Use `.copy()` for an independent snapshot when needed; see the [NumPy copies/views guide](https://numpy.org/doc/stable/user/basics.copies.html). Keep feature and target selections aligned during every split or filtering operation.

## Reductions and broadcasting

For $X$ of shape $(N,F)$, `X.min(axis=0)` reduces the example axis and returns $(F,)$: one statistic per feature. `X.mean(axis=1)` instead returns $(N,)$: one statistic per example. `axis=None` reduces all values; `keepdims=True` retains singleton reduced axes.

**Supplementary training-only scaling pattern**, following Practicals 1 and 3:

```python
low = X_train.min(axis=0)                 # (F,)
span = X_train.max(axis=0) - low           # (F,)
span = np.where(span > 0, span, 1.0)
X_train_scaled = (X_train - low) / span    # (N_train, F)
X_val_scaled = (X_val - low) / span        # (N_val, F)
```

Broadcasting compares shapes from the trailing axes: lengths must match or one must be 1, with missing leading axes treated as singleton dimensions. $(N,F)$ and $(F,)$ work because the final feature lengths agree. $(N,F)$ and $(N,)$ generally do not express row-wise centring; use $(N,1)$ for that intention. If $N=F$, the wrong operation may run without a shape error, making axis semantics especially important. See the [NumPy broadcasting rules](https://numpy.org/doc/stable/user/basics.broadcasting.html).

Broadcasting does not require physically repeating the smaller array first, but the result can still be huge. A supplementary pairwise-distance expression with shapes $(N,1,F)$ and $(1,M,F)$ produces $(N,M,F)$ intermediate values: vectorisation is not automatically memory-efficient.

## Reshaping, transposing and combining arrays

`reshape` preserves the element count and reinterprets grouping; it does not mean “swap channels and image axes.” Use `transpose` with the intended axis order for that. For a matrix, `.T` swaps its two axes; on higher-dimensional arrays it reverses all axes, which often is not the desired image conversion.

```python
a = np.arange(6).reshape(2, 3)
b = a.reshape(3, 2)   # regroup the same ordered elements
c = a.T              # swap row/column roles: different values by position
```

`np.concatenate` joins along an existing axis and requires the others to agree. `np.stack` adds a new axis and requires matching input shapes. Forecast windows use `stack` to make an example axis; batch predictions use `concatenate` to recover all examples. `np.split` divides an axis; its equal-size form requires divisibility. It does not randomise or stratify examples, so it is not a replacement for an evaluation-aware dataset split.

## Arithmetic, linear algebra and numerical summaries

`a * b` is elementwise multiplication. Matrix multiplication is `a @ b`/`np.matmul(a,b)`; the source's `np.dot` gives ordinary matrix multiplication for its two-dimensional example, but has different higher-rank conventions. For $(N,F)$ examples and $(F,C)$ weights, the matrix product is $(N,C)$.

Universal functions such as `sqrt`, `exp`, `sin` and `cos` operate elementwise. Reductions such as mean/sum/min/max then combine values along chosen axes. The source also demonstrates determinants/inverses; those require the relevant square/non-singular matrices and are not a routine step in the deep-learning training loop.

**Supplementary metric example:** `np.sqrt(np.mean((truth - prediction)**2))` computes one global RMSE when shapes agree. An accidental shape pair $(N,)$ and $(N,1)$ broadcasts to $(N,N)$ and computes a different problem. Assert shapes before applying a metric; mathematical-looking code can otherwise be wrong without raising an error.

## Randomness and vectorisation

The source uses the legacy global `np.random` functions. Later practicals also use an explicit `np.random.default_rng(SEED)`, which keeps a generator local to a sampling/search task. Setting `np.random.seed` does not reset a separate generator. Random integer APIs have an exclusive upper bound: `[1,11)` includes 1–10. Save seeds **and selected split/subset indices** to reconstruct a data assignment reliably.

The loop-versus-`np.sum(arr**2)` demonstration illustrates removing Python-level iteration. It does not establish a universal speedup factor. Dtype, memory allocation, array size and the operation determine performance; a single wall-clock measurement can be noisy. The useful habit is to reason about whole-array shapes first, then inspect numerical validity and memory use.

## What to implement independently

You should be able to inspect an array, select aligned examples/labels, fit feature statistics on training data, predict broadcasting output shapes, and distinguish a reshape from an axis permutation. These skills directly support [[AN2DL Practical 01 - Feedforward Neural Networks]], [[AN2DL Practical 04 - Timeseries Classification]] and [[AN2DL Practical 05 - Timeseries Forecasting]].
