---
tags:
  - an2dl/supplementary
---
# PyTorch Tensor Essentials

[[AN2DL Practical Index|Practical index]] · Prerequisite: [[AN2DL - NumPy Arrays for Deep Learning]] · Continue with [[AN2DL Practical 01 - Feedforward Neural Networks]]

Source: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Crash Course/PyTorch Tensors Crash Course.ipynb|PyTorch Tensors Crash Course notebook]]. No dedicated transcript is supplied. It demonstrates creation, NumPy conversion, arithmetic, indexing, reshaping, reductions, activations, comparisons and concatenation. Device/autograd details below are supplementary bridges to the practicals.

## Shape, dtype, device and gradient tracking are separate

Every tensor has shape, dtype and device. A scalar has shape `()`; a vector of five values has `(5,)`, not `(5,1)`. Integer literals normally create integer tensors unless a dtype is supplied; they do not automatically become model-compatible floating features.

```python
x = torch.tensor([[1, 2], [3, 4]], dtype=torch.float32)
x = x.to(device)
```

`to` may return a different tensor; keep its result. A CUDA model cannot directly operate on a CPU input. The course uses float32 inputs/parameters and long integer class targets, while forecasting targets are floating tensors matching prediction shape. These are different loss contracts.

Choosing float32 does **not** itself enable gradient tracking. The crash course's comment about proper gradients should be read with this qualification. Model parameters normally require gradients; ordinary data tensors need not. A supplementary minimal autograd example is:

```python
x = torch.tensor([2.0], requires_grad=True)
loss = (x * x).sum()
loss.backward()  # derivative in x.grad is 4 at x=2
```

Tracking a graph, differentiating it, and updating parameters are separate operations. See [[AN2DL Practical 01 - Feedforward Neural Networks#The training step and the evaluation step]].

## Interoperate with NumPy deliberately

`torch.from_numpy(array)` shares compatible CPU array storage; the source demonstrates converting back with `.numpy()`. Mutations can therefore affect both views of the data. `torch.tensor(array)` ordinarily makes a copy. GPU tensors must be moved to CPU before ordinary NumPy conversion, and tracked tensors need detaching when crossing into non-autograd numerical analysis.

```python
array_for_metrics = tensor.detach().cpu().numpy()
independent_snapshot = array_for_metrics.copy()
```

The first line does not promise an independent copy in every case. `detach()` disconnects from autograd; `.copy()` supplies independent NumPy storage. These distinctions are described in the [official tensor tutorial](https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html). The practicals rely on them for metrics and diagnostic snapshots.

## Arithmetic and reductions must name the intended axes

`a * b` multiplies corresponding elements; `torch.matmul(a,b)`/`a @ b` computes a matrix product. Broadcasting follows the shape logic in [[AN2DL - NumPy Arrays for Deep Learning#Reductions and broadcasting]]. Comparisons such as `x >= 2` produce Boolean tensors, useful for selecting errors or defining masks.

The source casts an integer matrix to floating point before `torch.mean`. For a tensor $(B,C)$ of class scores, `argmax(dim=1)` removes the class axis and returns $(B,)$ class indices; `softmax(dim=1)` preserves $(B,C)$ while normalising each example's class scores. Reducing dimension 0 instead would combine examples and answer a different question.

In the crash course, `F.relu(x)` zeros negative entries and `torch.sigmoid(x)` maps finite values into the logistic range. These functions do not register new parameters. `nn.ReLU()` packages the corresponding operation as a module. Do not add sigmoid/softmax automatically to a multiclass model: the practicals' cross-entropy takes logits, as explained in Session 1.

## Reshaping and axis permutation have different jobs

The source uses `view(3,2)` to regroup six values. `view` requires a compatible stride/layout as well as the same element count; a tensor produced by `permute` may not satisfy that requirement. `reshape` can make a copy when needed. Neither operation should replace a semantic axis permutation. The [PyTorch view documentation](https://docs.pytorch.org/docs/stable/tensor_view.html) distinguishes shared storage from copies.

| Operation | Practical meaning |
|---|---|
| `x.permute(0,3,1,2)` | Raw image batch $(B,H,W,C)$ → $(B,C,H,W)$ |
| `x.unsqueeze(0)` | One sample $(C,H,W)$ → one-item batch $(1,C,H,W)$ |
| `x.flatten(1)` | Flatten each example while preserving its batch axis |
| `x.squeeze(1)` | Remove axis 1 only if its length is one |

Avoid an unrestricted `squeeze()` when batch size can be 1: it can remove the batch axis unexpectedly. Inspect each named dimension rather than relying only on the product of sizes.

## Concatenate examples; stack model outputs

The notebook's `torch.cat` joins a $(2,2)$ tensor and a $(1,2)$ tensor along dimension 0 into $(3,2)$. Existing non-concatenated dimensions must agree.

The practical distinction is:

- Concatenate predictions from batches to obtain $(N,C)$, keeping the example order.
- Stack $K$ models' $(B,C)$ probabilities to obtain $(K,B,C)$, then average over model dimension 0.
- Concatenate forward/backward hidden summaries $(B,H)$ along dimension 1 to obtain $(B,2H)$.

The first reconstructs a dataset's outputs, the second forms an ensemble and the third combines features. Their axes are not interchangeable. See [[AN2DL Practical 03 - Cross Validation and Tuning#Reconstruct members and the probability ensemble]] and [[AN2DL Practical 04 - Timeseries Classification#Compare flattened and recurrent representations]].

## A useful debugging sequence

When an implementation fails, inspect `shape`, `dtype`, `device` and `requires_grad` at the boundary where it fails. Check loss-target compatibility, feature-axis order and whether a transformation shares storage. If evaluation behaves unexpectedly, check module mode and gradient recording separately. A tensor-operation fix should follow the meaning of the data, not merely silence a dimension error.
