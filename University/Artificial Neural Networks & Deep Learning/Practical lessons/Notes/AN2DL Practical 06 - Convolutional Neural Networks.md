---
tags:
  - an2dl/practical
session: 6
status: source-reviewed
---
# Practical 6 — Convolutional Neural Networks

[[AN2DL Practical Index|Practical index]] · Previous: [[AN2DL Practical 05 - Timeseries Forecasting]] · Next: [[AN2DL Practical 07 - Augmentation and Transfer Learning]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 6/Template Matching MNIST.ipynb|Template Matching MNIST]], [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 6/Template Matching CIFAR-10.ipynb|Template Matching CIFAR-10]], [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 6/Convolutional Neural Networks.ipynb|CNN notebook]], and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 6/Roberto Basla's Personal Room-20261109 0901-1 (transcribed on 26-nov-2026 17-46-54).txt|Session 6 transcript]]. Cell indices below refer to the named notebook and are zero-based.

## 1. Overview and objectives

This session asks how image structure should change the implementation of a classifier. A linear model compares an entire image with a class template; an MLP adds nonlinear processing; a CNN learns small spatial filters reused throughout the image. The lecture follows that progression using handwritten digits and natural images.

The practical goal is to trace images through channel conversion, spatial layers and a classifier head, and to compare performance against parameter count and compute. The source also demonstrates custom hinge loss, training callbacks, forward hooks and inspection of confident mistakes.

## 2. General implementation workflow

| Stage | Purpose and dependency |
|---|---|
| Inspect examples and class counts | Verify pixel representation, labels, dimensions and the evaluation metric |
| Split training/validation; preserve supplied test | Establish selection versus assessment before fitting statistics |
| Prepare channel-first tensors | Satisfy PyTorch image-layer input contracts |
| Learn linear templates | Understand what a whole-image weight vector can represent |
| Check convolution shapes/parameters | Design a valid spatial feature extractor |
| Compare MLP and three CNNs | Measure the value and cost of spatial processing and greater depth |
| Inspect filters, activations and errors | Investigate behaviour beyond the aggregate score |
| Reload the selected model and assess | Verify the saved architecture/preprocessing contract |

The template experiment is an educational baseline; it is not a prerequisite module inside the CNN. Hooks and mosaics are optional diagnostics. Correct image layout, scaling, target encoding and selection boundaries are necessary.

## 3. Detailed explanation

### Images are arrays with an explicit channel axis

The source MNIST images are $28\times28$ with one channel; CIFAR-10 images are $32\times32$ RGB. Source arrays use $(N,H,W,C)$; PyTorch convolutions use $(B,C,H,W)$:

```python
def to_tensor(X):
    return torch.from_numpy(X).permute(0, 3, 1, 2).float() / 255
```

`permute` changes axis interpretation/order; reshaping to the same sizes would mix which values belong to which channel. Casting to floating point permits differentiable numerical operations. Division by 255 maps the supplied 8-bit pixels into $[0,1]$. **Supplementary qualification:** this assumes the actual data use 0–255 integers; images can have other storage ranges and bit depths. Inspect them rather than copying the divisor blindly.

The CNN notebook holds out 10% of the 50,000 supplied training images for validation, leaving 45,000/5,000/10,000 training/validation/test images. That dataset is balanced, so it monitors accuracy. Balance alone does not define the right metric for every task.

The template notebooks additionally subtract a **training mean image**, shape $(1,C,H,W)$, before dividing by 255. This is a mean at each channel/pixel location, not one global scalar or the channelwise ImageNet normalisation used in Session 7. The CNN notebook instead uses division by 255 alone. Preserve the preprocessing belonging to each model when comparing/reconstructing it.

### Linear templates and the custom multiclass margin loss

The template classifier flattens an image and applies one `nn.Linear(D, 10)`. Its score is $s_c=w_c^Tx+b_c$. Reshaping row $w_c$ to $(C,H,W)$ makes its spatial preferences visible. MNIST uses $D=784$ and 7,850 parameters; CIFAR uses $D=3072$ and 30,730 parameters, including biases.

**Lecture reasoning:** one whole-image template can combine incompatible appearances, such as animals facing opposite directions, and can favour a common background. The lecturer uses this to explain why a useful MNIST baseline may struggle on natural images. A learned template is neither a literal representative photograph nor proof of what the model “understands.” Pairwise linear decision boundaries depend on the difference between two templates/biases, not simply on a displayed row in isolation.

Template cell 14 implements multiclass SVM-style hinge loss:

```python
true = scores.gather(1, targets[:, None])        # (B, 1)
margins = torch.clamp(scores - true + self.delta, min=0)
margins = margins.masked_fill(
    nn.functional.one_hot(targets, scores.shape[1]).bool(), 0)
return margins.sum(dim=1).mean()
```

The true-class score broadcasts across $(B,10)$ scores. Every wrong class contributes when it is within margin $\Delta=1$ of the correct score; masking removes the correct class's otherwise constant margin. The sum over classes is then averaged over examples. These are unrestricted **scores**, not probabilities.

`RegularisedLoss` adds $\lambda\sum W_{cd}^2$ on the template weights only, excluding biases. The source uses SGD at $5\cdot10^{-3}$ for 20 epochs, with $\lambda=0.01$ on MNIST and $0.4$ on CIFAR. Unlike Session 2's predictive-loss-only logging, this wrapper is passed as the criterion during both training and validation, so its reported loss includes the penalty. See the course-compatible [Stanford linear-classifier explanation](https://cs231n.github.io/linear-classify/) for the distinction between score function, margin loss and regularisation.

An optional `callback(model, epoch)` copies weights at epochs 1/5/10/20. `detach().cpu().clone()` preserves diagnostic snapshots independently of later updates. No early-stopping patience is passed in these runs, so they retain the last state. Their mosaic then reshapes templates into convolution filters and slides them over centred tiles. It visualises **weight responses**, omits the learned biases, and crops the extra border created by padding an even-sized kernel. It is not the complete classifier score at every point or a trained object detector.

### Convolution learns reusable local computations

The CNN notebook first applies hand-written blur, sharpening, Sobel and Laplacian kernels with `F.conv2d`. A grayscale image has shape $(1,1,160,240)$, and a $3\times3$ kernel becomes $(1,1,3,3)$. Without padding, its map is $(1,1,158,238)$. The learned convolution uses the same operation, but the kernel values are optimised for the final task instead of fixed manually.

For the notebook's ordinary convolution (`groups=1`, dilation 1),

$$
H_{\mathrm{out}}=\left\lfloor\frac{H+2p_h-k_h}{s_h}\right\rfloor+1,
\qquad
P=C_{\mathrm{out}}(C_{\mathrm{in}}k_hk_w+\mathbb{1}_{\mathrm{bias}}),
$$

with the analogous width formula. $C_{\mathrm{out}}$ is the number of output feature maps. Each output filter covers **all input channels** and sums their contributions; filters are not assigned one output map per RGB channel. The operation is cross-correlation, with no kernel flip, as the [PyTorch Conv2d reference](https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html) specifies. The source's simplified formulas do not cover every grouped/dilated configuration.

For `nn.Conv2d(3, 32, 3, padding=1)`, a $32\times32$ image keeps its spatial size and the layer learns $32(3\cdot3\cdot3+1)=896$ parameters. Enlarging the image does not add convolution weights, but increases activation memory and computation. A later convolution's `in_channels` must match the previous feature-map count.

### Build feature blocks, then the classifier head

The source factory creates blocks of convolution/ReLU, followed by `nn.MaxPool2d(2)`:

```python
layers += [nn.Conv2d(channels, output_channels,
                     kernel_size=3, padding=1), nn.ReLU()]
# After all convolutions of this block:
layers.append(nn.MaxPool2d(2))
```

Convolution changes the learned representation; ReLU adds nonlinearity; $2\times2$ pooling reduces height/width and has no learnable parameters. Pooling discards information and can improve tolerance to some local changes; it is not a guarantee of complete translation invariance. Flatten/dropout/linear map the final representation to ten logits.

The simple CNN's shape trace is:

| Point | Shape excluding batch |
|---|---|
| Input | $(3,32,32)$ |
| Conv/ReLU, then pool | $(32,16,16)$ |
| Conv/ReLU, then pool | $(64,8,8)$ |
| Flatten | $(4096,)$ |
| Linear output | $(10,)$ |

The three CNNs use 2 blocks × 1 convolution, 3 blocks × 2 convolutions, and 4 blocks × 2 convolutions. Output channels grow from 32 by powers of two. The final feature maps are respectively $64\times8\times8$, $128\times4\times4$, and $256\times2\times2$.

The resulting parameter counts are 60,362, 307,498 and 1,182,506. The 100-unit MLP has 308,310 parameters, deliberately close to the middle CNN's count. These are architecture calculations, not measured timings or accuracy claims. The relative sizes explain why “CNN” does not automatically mean “larger model.”

**Lecture explanation:** stacking local filters and downsampling grows the receptive field of deeper features. A small deep feature map can respond to a large portion of the original image. Larger kernels are possible, but change parameter cost and the spatial patterns being combined.

### Keep architecture comparison and diagnostics separate

The main CNN runs use Adam at $10^{-3}$, batch size 256, dropout 0.2, at most 150 epochs and patience 20 on validation accuracy. They use the AMP classification loop. The source also compares the epoch of best accuracy with the epoch of minimum validation loss; those need not coincide.

**Lecture observations:** the displayed simple CNN improves on the MLP with fewer parameters, while making the CNN even deeper does not give the best validation result. The lecturer relates model size and compute to deployment resources. These observations motivate an experiment; they do not guarantee the same ordering for another dataset or seed.

The notebook visualises the best **CNN** even if a different architecture were the overall winner. Its first filters are tiny $(3,3,3)$ RGB arrays, rescaled individually for display. These colours are visualisation choices, not raw image pixel values.

Forward hooks capture the last ReLU before each pooling layer:

```python
handle = relu.register_forward_hook(hook)
# Forward pass captures activations; the source stores detached CPU tensors.
handle.remove()
```

The actual callback binds the block index with `i=i`, avoiding a loop-variable closure bug. Removing handles prevents later forwards from continuing to capture data. A feature map is an activation for a particular input; a filter is a learned parameter tensor. The first eight maps of each block share a colour scale within that block, but different blocks can use different maxima. A dark map for one image does not prove its filter is useless. **Lecture advice:** visual interpretation is a hypothesis; explaining a deep network requires more than naming a pattern in one map.

Finally, `predict_proba` runs evaluation without gradients, softmaxes logits, and keeps test order. The error block selects wrong examples with the largest **predicted-class probability**. A high softmax value can accompany a mistake and is not a calibration guarantee. The lecturer highlights ambiguous images and a possible annotation error; this is a reason to inspect labels, not authority to relabel every disagreement with the model.

## 4. Design decisions and practical considerations

Choose depth, channels and pooling together with input resolution. Repeated pooling can discard fine structure or produce an invalid zero-sized map on smaller inputs. The source computes flattened size from fixed input dimensions; changing resolution requires a compatible head or a different pooling design.

`torch.backends.cudnn.benchmark=True` permits selecting efficient convolution algorithms for fixed shapes. It is a performance choice and not a promise of deterministic repeated results. Save library versions and the experiment configuration alongside seeds.

Use validation errors during the iterative development cycle. The notebook's final test-error inspection is educational; repeatedly changing the model in response to those errors would turn that test into development data. Reserve a further assessment if doing so.

## 5. Reusable implementation patterns

Reuse **explicit channel conversion → sensible image baseline → shape/parameter trace → spatial feature extractor → task head → validation selection → error inspection**. A custom criterion must document whether regularisation is included in logged losses. A callback observes training; a forward hook observes a layer computation. Neither is inherently required for optimisation.

When adopting these patterns, replace dataset paths, image size, class map and metric. Preserve the selected model's exact preprocessing and head dimensions. The next session adds [[AN2DL Practical 07 - Augmentation and Transfer Learning|augmentation and pretrained representations]], while [[AN2DL - Deep Learning Project Workflow]] organises the whole experiment cycle.

## 6. Key takeaways

You should be able to distinguish a linear template from a convolution filter and its activation map, compute convolution shapes and parameter counts, and construct a channel-compatible CNN. You should also be able to compare capacity with cost, capture diagnostics safely, and investigate confident mistakes without confusing probability with correctness.
