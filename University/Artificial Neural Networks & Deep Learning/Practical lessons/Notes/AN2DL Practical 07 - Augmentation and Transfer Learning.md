---
tags:
  - an2dl/practical
session: 7
status: source-reviewed
---
# Practical 7 — Augmentation and Transfer Learning

[[AN2DL Practical Index|Practical index]] · Previous: [[AN2DL Practical 06 - Convolutional Neural Networks]] · Next: [[AN2DL Practical 08 - Pending Sources]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 7/Image Augmentation and Image Retrieval.ipynb|augmentation/retrieval notebook]], [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 7/Transfer Learning and Fine-Tuning.ipynb|transfer-learning notebook]], and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 7/Roberto Basla's Personal Room-20261116 0857-1 (transcribed on 26-nov-2026 17-50-08).txt|Session 7 transcript]]. The transcript explicitly covers both notebooks, so they belong to this single practical. Cell indices are zero-based.

## 1. Overview and objectives

This session investigates two ways to learn more effectively from limited labelled images: transform the available training examples and reuse an already learned representation. It also shows how a classifier's features can support image retrieval and how multiple transformed inference views can be aggregated.

The first notebook deliberately trains on only 25 BloodMNIST images per class, 200 total, while retaining the official validation/test sets. The second predicts 37 Oxford-IIIT Pet breeds using EfficientNet-B0 from scratch, as a frozen feature extractor, and after fine-tuning. These are separate experiments on different datasets, not successive stages of one trained model.

## 2. General implementation workflow

| Stage | Purpose and dependencies |
|---|---|
| Inspect data and candidate transformations | Decide which changes preserve the task's labels |
| Define a custom `Dataset` | Generate fresh transformed examples during loading rather than overwriting originals |
| Compare augmentation policies | Keep the CNN and training procedure fixed while changing the data distribution |
| Select inference-view aggregation on validation | Distinguish training augmentation from test-time augmentation |
| Extract embeddings and retrieve neighbours | Inspect the representation independently of the classification head |
| Load pretrained architecture/weights and replace head | Adapt an existing representation to the new label space |
| Freeze, train head, then optionally fine-tune | Separate adaptation stages and their state/optimiser policies |
| Reload, evaluate and inspect examples | Preserve preprocessing, class map and inference policy |

Augmentation, retrieval, pretraining, fine-tuning and TTA are optional strategies. Their appropriateness depends on the task and permitted resources. Correct preprocessing and the distinction between frozen parameters and module behaviour are necessary when using a pretrained backbone.

## 3. Detailed explanation

### Augmentation changes the learning problem, not just its size

The augmentation notebook loads $64\times64$ RGB BloodMNIST images with eight labels. Its 200-image subset is balanced by construction, but the official validation/test sets are not. It monitors macro F1. Augmentation generates variants of the same observations; it does not create independent subjects or new source examples.

**Lecture advice:** inspect transformations before training. Their validity is domain-dependent: orientation may be irrelevant for this cell-classification example, while colour or texture can distinguish cell types. The notebook's rotated 6/9 example uses a **180-degree** rotation. Random erasing can hide the entire discriminative object, and aggressive colour changes can destroy information. More transformations do not automatically mean better generalisation.

| Family | Source examples | Important parameters |
|---|---|---|
| Geometric | Horizontal/vertical flips, affine rotation, translation, zoom | Application probability, degrees, fraction of image moved, scale range |
| Photometric | Brightness, contrast, saturation, hue | Magnitude/range; preserve useful appearance cues |
| Erasing | One rectangle or several smaller cutouts | Probability, area fraction, fill value/noise |

`RandomAffine(degrees=15)` samples a rotation in the specified symmetric range; `translate=(0.1,0.1)` bounds shifts relative to dimensions. Erasing's `scale=(0.02,0.15)` refers to the erased area fraction, not a side-length fraction. Transformation order and accepted dtype/range matter; the course imports `torchvision.transforms.v2`, whose [official guide](https://docs.pytorch.org/vision/stable/transforms.html) documents these contracts.

The lecturer also discusses segmentation/detection as an extension: geometric changes must transform masks/boxes consistently, while changing image brightness should not brighten a class mask. Those tasks are not implemented in these notebooks.

### Apply fresh transformations when retrieving an item

The custom dataset keeps unmodified 8-bit tensors and transforms the requested image when it is retrieved:

```python
def __getitem__(self, idx):
    image = self.images[idx].float() / 255
    if self.augmentation is not None:
        image = self.augmentation(image)
    return image, self.labels[idx]
```

`__len__` determines dataset length, and the loader repeatedly calls `__getitem__`. New random draws are therefore possible each epoch. Computing one augmentation once at dataset construction would instead train repeatedly on that fixed result. Labels stay unchanged because this is label-preserving image classification.

Ordinary validation/test loaders have no random augmentation. Their stable inputs allow comparisons. Training uses shuffle, batch size 32, two loader workers and pinned host memory. Workers can prepare CPU batches concurrently; pinned memory can support transfers to CUDA, but does not itself put the entire dataset on the GPU. Worker/RNG/platform settings belong in reproducibility and performance records.

The fixed CNN has four convolutions with 16/32/64/128 channels, pooling after the first three, then flatten/dropout/linear. A batch follows $(B,3,64,64)\rightarrow(B,128,8,8)\rightarrow(B,8)$. All six policies use the same model factory: none, flips, colour jitter, erasing, three families combined, and the broader “All” composition. Training uses Adam at $10^{-3}$, cross-entropy, up to 500 epochs and patience 100 on validation macro F1.

**Lecture observations:** simple geometry helps the displayed small-data experiment, while individual photometric/erasing policies are less helpful; combined transformations can behave differently from isolated ones. These are source-reported demonstrations, not a universal ranking. Training metrics with augmentation can look worse because training examples are harder than the fixed validation examples. That alone is not evidence of failure or leakage.

### Test-time augmentation averages predictions

For an image $x$, views $T_1(x),\ldots,T_m(x)$ and class probabilities $p$, TTA computes

$$
\bar p(c\mid x)=\frac{1}{m}\sum_{j=1}^{m}p(c\mid T_j(x)).
$$

The original image is one of the views. Average probabilities, then take argmax; averaging class IDs is meaningless and averaging logits is a different rule. The source evaluates candidate policies on **validation**, then applies a selected policy to test data without retraining. It also counts both wrong→right and right→wrong changes.

For cells, candidates include flips and right-angle rotations. For pets, candidates use horizontal mirroring, small shifts and zoom, reflecting a different label-preservation assumption. Increasing the number of views increases inference cost and memory/work; it may also degrade accuracy.

> [!note] Source behaviour to notice
> Both notebooks explicitly exclude “No TTA” when choosing `best_tta`. They therefore select the best *nonempty* candidate even if it loses to ordinary inference. A reusable selection rule should allow no TTA to win. Also, the cell “Flips and rotations” policy includes a 180-degree view twice (two flips and a rotation), so its average is not uniform over all unique orientations.

### Retrieval reuses the feature extractor

Augmentation cells 54–57 use training images as the gallery and validation images as queries. The baseline flattens RGB pixels into 12,288 values. The learned embedding runs `best_model.features`, then spatially averages its $(128,8,8)$ maps into 128 values.

```python
features = network(x).mean(dim=(2, 3))  # (B, 128)
vectors = F.normalize(features, dim=1)
similarity = query_vectors @ gallery_vectors.T
```

`F.normalize` makes each embedding unit length; it does not min-max scale its components to $[0,1]$. Dot products then equal cosine similarity for nonzero vectors. The similarity matrix has shape $(Q,G)$; descending row-wise order gives nearest gallery images for every query.

Precision@k is the fraction of the top $k$ neighbours with the same class as the query, averaged over queries. It is neither classification accuracy nor a guarantee of similarity for every intended use. The class labels define what counts as a relevant neighbour in this demonstration. Keep queries/gallery distinct so retrieving the identical image cannot trivialise the score.

### Pretrained preprocessing is part of the backbone contract

The pet notebook loads 3,680 official training images and splits the 3,669 official test images into a new validation half and test half, stratified by breed. Its reported test is consequently a custom subset, not the original public benchmark split. Images are resized by shorter side and centrally cropped to $128\times128$.

After dividing by 255, it uses channel means `[0.485, 0.456, 0.406]` and standard deviations `[0.229, 0.224, 0.225]`:

```python
image = self.images[idx].float() / 255
if self.augmentation is not None:
    image = self.augmentation(image)
return normalise(image), self.labels[idx]
```

Augmentation operates on the intended $[0,1]$ values **before** normalisation. The transfer TTA helper follows the same order and must not normalise an already normalised image again.

The chosen weights are `EfficientNet_B0_Weights.IMAGENET1K_V1`. Their official inference preset uses resize 256 and centre crop 224, followed by these means/stds. The notebook's 128 crop is a course computation/representation choice rather than the exact original preset. For another pretrained model, inspect its weight metadata/transforms instead of assuming all models expect the same resolution and statistics. See the [Torchvision EfficientNet-B0 reference](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.efficientnet_b0.html).

### Replace the head, then decide which parameters learn

The backbone's original ImageNet head predicts a different label space. Cell 15 replaces it:

```python
self.backbone.classifier = nn.Sequential(
    nn.Dropout(dropout_rate),
    nn.Linear(self.backbone.classifier[-1].in_features,
              num_classes),
)
```

The existing feature-vector width determines the head input. The new final dimension is 37. Replacing a head does not automatically freeze the backbone or train the new head. The course's main experiments explicitly pass dropout 0.1, overriding the wrapper constructor's 0.3 default.

| Experiment | Initial weights | Trainable part | Learning rate |
|---|---|---|---|
| From scratch | Random backbone and head | All parameters | $10^{-3}$ |
| Transfer learning | ImageNet backbone, new random head | Head only | $10^{-3}$ |
| Fine-tuning | Restored transfer-learning model, including its trained head | All nine feature stages and head | $10^{-5}$ |

All three use cross-entropy, batch size 64, up to 200 epochs per phase and patience 40 on validation accuracy. This feature-extractor versus fine-tuning distinction is also used in the [official transfer-learning tutorial](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html).

### Freezing gradients and freezing behaviour are separate

For frozen stages the wrapper calls `stage.requires_grad_(False)`. That prevents parameter gradients, but BatchNorm running means/variances are **buffers**, updated during a training forward independently of optimiser gradients. Stochastic layers can also behave differently in training mode. See the [BatchNorm state contract](https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm2d.html).

The source therefore overrides `train`:

```python
def train(self, mode=True):
    super().train(mode)
    for stage in self.frozen:
        stage.eval()
    if self.freeze_batch_norm:
        for module in self.modules():
            if isinstance(module, nn.BatchNorm2d):
                module.eval()
    return self
```

This policy is reapplied after every call to `model.train()`, including the shared training loop's call each epoch. Otherwise the general mode switch would undo a one-time `eval()` on frozen stages.

Fine-tuning loads the selected transfer checkpoint into a wrapper with all nine feature stages trainable, keeps BatchNorm statistics fixed using `freeze_batch_norm=True`, then constructs a **new** Adam optimiser over parameters with `requires_grad=True`. The low learning rate aims to adapt useful features without large destructive updates. The source does not simply restart from ImageNet, and it does not continue the head optimiser's old moments.

Keeping BatchNorm in evaluation mode freezes its running statistics, not automatically its affine scale/bias gradients. Whether to freeze those statistics or adapt them is a task/data/batch-size decision; the source chooses freezing here. Likewise, fine-tuning all stages versus only later stages is a choice. **Lecture reasoning:** early visual features can transfer, while later features may need more task-specific adaptation; no single freezing depth is appropriate for every dataset.

### Evaluate the complete staged procedure

The source reports trainable parameters, epoch counts, training time and validation accuracy. Fine-tuning's displayed time covers its own `fit`; a complete cost comparison must include the preceding head-training phase too. Pretraining reduces how many weights must be learned from the current small dataset; it does not remove forward computation or deployment memory for the frozen backbone.

The notebooks reload weights into matching architectures and inspect per-breed performance, common confusion pairs and sample predictions. Their displayed “accuracy per breed” is the fraction correct among examples truly belonging to that breed, i.e. per-class recall. The lecturer emphasises that deciding an apparent label error requires domain expertise, not confidence alone.

A new photograph must undergo the same RGB conversion, resize/crop, scaling and normalisation before a batch dimension is added. Its top scores are predictions in the learned 37-breed vocabulary, not an out-of-distribution detector. Reloading weights for inference needs no external pretrained download if the entire trained state is available; resuming training additionally needs the original freezing and optimiser policies.

## 4. Design decisions and practical considerations

Check that transformations preserve the label and resemble plausible variation. Artificial variety cannot compensate for missing real-world modes or guarantee robustness to distribution shift. The lecture's discussion of scarce data stresses holding out representative examples; treat this as evidence to test, not a promise that augmentation solves data scarcity.

Choose a backbone with resources, input requirements and permitted pretraining provenance in mind. Keep head training and fine-tuning as explicit phases. Check trainable parameter counts and gradient presence, but remember that gradient histograms do not measure whether a frozen buffer has changed.

The lecture ends with an exam-style layer-count example that differs from the supplied CNN constructor. For implementation, use the actual code and the formulas in [[AN2DL Practical 06 - Convolutional Neural Networks#Convolution learns reusable local computations]]. In particular, even-sized convolution kernels are supported by PyTorch; the lecturer's tentative aside does not impose an odd-kernel API restriction.

## 5. Reusable implementation patterns

Reuse a dataset with separate deterministic preprocessing and optional training transforms; inspect transformed samples before long runs. Compare augmentation changes under a fixed baseline, and allow ordinary inference to remain a candidate when testing TTA.

For pretraining: **load identified weights → replace task head → enforce a freezing/mode policy → train head → optionally unfreeze and rebuild optimiser at a chosen learning rate → save the full contract**. Keep feature extraction/retrieval separate from the head when useful. These patterns feed into [[AN2DL - Deep Learning Project Workflow]].

## 6. Key takeaways

You should be able to implement on-the-fly, label-preserving augmentation; distinguish it from validation-selected TTA; and build cosine-similarity retrieval from normalised embeddings. You should also be able to adapt a pretrained head, freeze parameters and state correctly, and warm-start fine-tuning without losing the trained head or preprocessing contract.
