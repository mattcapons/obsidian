---
tags:
  - an2dl/workflow
  - deep-learning
status: source-reviewed
---
# Deep Learning Project Workflow

[[AN2DL Practical Index|Practical index]] · Challenge constraints: [[AN2DL - Galaxy Challenge Preparation]]

This reference synthesises [[AN2DL Practical 01 - Feedforward Neural Networks|Session 1]] through [[AN2DL Practical 07 - Augmentation and Transfer Learning|Session 7]]. It explains the decisions surrounding the code, so a new project can be organised without copying an entire notebook. Session 8 has no supplied sources yet. Suggested record structures and diagnostic checks are supplementary engineering practices, distinguished from specific classroom implementations.

## The project has a setup phase and an experiment cycle

Initial setup establishes **what is being predicted, what evidence may be used, and how success will be measured**. The experiment cycle proposes a change, trains on the permitted training partition, analyses validation behaviour, and decides what to try next. Final assessment and artifact construction use the selected procedure.

```mermaid
flowchart TD
    A[Define task and metric] --> B[Inspect data and independent units]
    B --> C[Fix evaluation protocol]
    C --> D[Build preprocessing and a baseline]
    D --> E[Choose one experimental change]
    E --> F[Train and monitor validation]
    F --> G[Analyse errors, cost and uncertainty]
    G --> E
    G --> H[Select the complete procedure]
    H --> I[Assess on reserved data]
    I --> J[Package and verify inference]
```

This is a decision flow, not a requirement to train every architecture or apply every technique. If source data or the target population changes, version the protocol and revisit setup; do not silently move difficult validation examples into training to improve a score.

## Initial setup — define the evidence and a working pipeline

### 1. Define the problem, outputs and evaluation metric

Before coding a model, state the prediction unit, information available at prediction time, target encoding and required output. Is a label assigned to an image, a complete observed sequence or each future timestep? This determines both model output shape and what can count as leakage.

Choose the metric from the problem requirements and the cost of mistakes. Accuracy, macro F1 and support-weighted F1 answer different questions; a score can hide classes with poor recall. Regression additionally requires specifying target units and aggregation across variables/horizons. This step is always necessary; the particular metric is problem-dependent. **Output:** a written input/output and scoring contract, linked to the implementation that computes it. Examples: [[AN2DL Practical 02 - Overfitting and Regularisation#Select a metric that answers the intended question]] and [[AN2DL Practical 05 - Timeseries Forecasting#Baselines and the metric's units]].

Do not choose the evaluation metric by looking for whichever one makes the current model appear strongest. Distinguish it from the differentiable loss: cross-entropy can train a model whose checkpoint is selected by F1.

### 2. Inspect examples and data quality

Do this before splitting or investing in architecture work. Inspect shapes, dtypes, value ranges, missingness, label counts and several actual examples from each relevant category. For sequences, inspect timestamps, recording lengths and gaps; for images, inspect channels, size and whether preprocessing could erase useful content.

**Course examples:** Session 1 checks a dataset's description against its actual structure; Session 4 examines users/activities and removes source-specific timestamp glitches; Session 6 inspects confident errors and possible annotation problems. The logbook's data-inspection advice reinforces this stage in [[AN2DL - Galaxy Challenge Preparation#Recommendations in the supplied logbook]].

**Supplementary project practice:** check duplicates/near-duplicates, correlated sources and inconsistent identifiers. Record exclusions or corrections in a derived-data manifest with their rationale; preserve the originals. The objective is a defensible data model, not automatic deletion of anything unusual. **Output:** an inventory, class map, quality questions and a definition of the independent unit to split.

### 3. Fix training, validation and final assessment

Perform this before fitting statistics or creating correlated augmented/windowed variants. Training examples drive parameter updates. Validation supports stopping, architecture/transform selection and tuning. A final held-out assessment measures the **selected procedure** without having chosen it.

The splitter follows the independence assumptions:

| Data setting | Appropriate boundary to investigate | Course anchor |
|---|---|---|
| Approximately independent labelled examples | Random split, often stratified when classes are imbalanced | Sessions 1–3 |
| Windows from a recording | Split recordings before windowing | Session 4 |
| Generalisation to new subjects/devices/sources | Keep those groups disjoint | Supplementary extension of Session 4's limitation |
| Forecasting later observations | Chronological periods or a specified rolling-origin protocol | Session 5 |
| Multiple views/duplicates of one item | Keep related items together | Supplementary application of the same principle |

A single validation split is a reasonable initial budget choice. Repeated evaluation can reveal sensitivity when the dataset is small, but a high number of windows or trials does not create independent evidence. Rare classes constrain feasible split sizes; inspect the actual class support after splitting.

Session 3's per-split tests can overlap other splits' development data. For a new project, reserve a **global final assessment set once**, then conduct inner selection on the remaining development data, or use a suitable outer/nested evaluation. The [scikit-learn evaluation guidance](https://scikit-learn.org/stable/modules/cross_validation.html) distinguishes model selection from final testing. Save partition IDs/indices, not only the random seed. **Output:** fixed selection/assessment rules and a reproducible partition manifest.

### 4. Define preprocessing and the data interface

Fit data-dependent transformations only on the permitted training portion, including within repeated evaluation. Reuse those fitted statistics on held-out examples. Min-max scaling, standardisation and a text vocabulary solve different representation problems; they are not interchangeable defaults. A predetermined pretrained model's transform is an external input contract rather than statistics to refit on test data.

Document feature/channel order, label mapping, ranges, shape and dtype. The course's common contracts are:

| Task | Model input | Output/target |
|---|---|---|
| Tabular/text classification | $(B,F)$ floats | $(B,C)$ logits / $(B,)$ integer targets |
| Sequence classification | $(B,T,F)$ floats | $(B,C)$ logits / $(B,)$ integer targets |
| Image classification | $(B,C_{\mathrm{in}},H,W)$ floats | $(B,C)$ logits / $(B,)$ integer targets |
| Multivariate forecasting | $(B,W,F)$ floats | Prediction and target both $(B,H_{\mathrm{forecast}},F_{\mathrm{out}})$ |

Keep sample identifiers outside the network so predictions can be associated with the correct records. `Dataset` defines an example; `DataLoader` defines batching/iteration. Shuffling the training loader does not itself constitute a random data split. **Output:** a few inspected batches with the expected semantic axes and ranges. Examples: [[AN2DL Practical 01 - Feedforward Neural Networks#Tensor and minibatch contracts]], [[AN2DL Practical 04 - Timeseries Classification#Standardise sensors, then build valid windows]] and [[AN2DL Practical 06 - Convolutional Neural Networks#Images are arrays with an explicit channel axis]].

### 5. Establish a baseline and a small correctness check

Build the least expensive meaningful comparison before a large search. The course uses a majority-class predictor, persistence/seasonal forecasts, MLPs and simpler CNNs. A learned model should justify its improvement over a baseline on the same target examples and metric; a sophisticated architecture is not evidence by itself.

**Supplementary debugging practice:** run one batch through model, loss, backward and update; verify finite outputs/loss and sensible shapes. A temporary training-only tiny-subset overfit check can reveal broken label alignment or updates. This is a pipeline diagnostic, not a reported generalisation score and not permission to train on validation. **Output:** a reproducible end-to-end baseline with saved configuration and predictions. Only then start expensive experiments.

## Iterative development — change, measure and interpret

### 6. Choose architecture and representation together

At the start of each experiment, state a hypothesis and its expected benefit/cost. Examples from the course are spatial filters instead of whole-image weights, recurrence instead of flattening a sequence, and a shorter/longer input window. The representation determines what information the architecture can exploit.

Compare capacity, receptive field/context, activation memory, trainable parameter count, elapsed time and inference cost. A frozen pretrained network still performs its feature computation. A larger model can overfit or lose fine spatial information through pooling; a small model may be insufficient. Examples: [[AN2DL Practical 04 - Timeseries Classification#Compare flattened and recurrent representations]] and [[AN2DL Practical 06 - Convolutional Neural Networks#Build feature blocks, then the classifier head]].

Architecture selection is always a decision, but an extensive architecture search is optional. Begin with one defensible baseline and alter a small, stated set of factors. Reuse the same evaluation rules to make the comparison meaningful.

### 7. Configure loss, optimiser and metric aggregation

Select a loss whose input/target contract matches the task. The practical classification models usually emit logits for cross-entropy; the template notebooks instead use a multiclass hinge objective. Forecasting uses MSE with matching floating output/target arrays. Regularisation can be part of the criterion, a separately added term or optimiser decay; name which quantity is logged.

Choose optimiser and learning rate together with batch size and the training budget. Smaller batches generally make more updates per epoch and alter gradient noise. Equal epochs do not mean equal updates or elapsed time. AdamW decay is not the same as adding an identically numbered L2 coefficient to Adam's loss.

Aggregate the metric over the intended population. Concatenate classification predictions before computing F1; do not average batch F1 values. For unweighted mean losses with equal per-example output size, weight batch means by their example counts. A weighted loss may need its own denominator accounting: do not copy the unweighted aggregation without checking its reduction definition. These responsibilities are necessary even when using library helpers. Examples: Sessions [[AN2DL Practical 01 - Feedforward Neural Networks|1]], [[AN2DL Practical 02 - Overfitting and Regularisation|2]] and [[AN2DL Practical 05 - Timeseries Forecasting|5]].

### 8. Decide preprocessing augmentation and sampling policies

Introduce augmentation when its transformations are plausible for the task and preserve the target meaning. Preview several draws. Apply random training transformations through the training dataset; keep ordinary validation preprocessing fixed. More views of the same source do not resolve a lack of independent coverage or make an invalid split safe.

The balance of a sampled training subset is separate from the target evaluation distribution. Session 7's balanced 200-image subset still uses imbalanced validation/test sets. If trying class weighting or altered sampling as a supplementary imbalance experiment, treat it as a named hypothesis and evaluate per-class behaviour; it does not change the scoring definition automatically.

Augmentation and altered sampling are optional. Correct label alignment and keeping related examples in one partition are necessary. Example: [[AN2DL Practical 07 - Augmentation and Transfer Learning#Augmentation changes the learning problem, not just its size]].

### 9. Configure training and its controls

Use a fresh model and optimiser for an independent run unless the experiment explicitly continues a checkpoint. Within each epoch, update only on training batches, then evaluate with the correct module mode and gradient recording. `train()`/`eval()` control layers; `no_grad()` controls autograd recording.

Set an epoch/compute budget and a checkpoint-selection rule. F1/accuracy are maximised, RMSE is minimised. Early stopping observes no improvement for a specified patience and restores the selected state; stopping at a later epoch does not itself recover earlier weights.

| Control | When to use it | What it changes |
|---|---|---|
| Early stopping/checkpointing | When validation supports selecting training duration | Which state is retained; not the loss's gradient |
| Learning-rate scheduler | When a specified schedule or plateau policy is worth testing | Future optimiser step sizes |
| Gradient norm clipping | When excessive gradients destabilise updates | Gradient magnitude before the update |
| Automatic mixed precision | When supported hardware/workload benefits | Numerical execution precision and scaling |
| Callbacks/diagnostic hooks | When extra observations are useful | Logging/inspection unless explicitly coded otherwise |

These are optional controls around a necessary correct loop. Do not switch all of them on without understanding their order. For AMP plus clipping, unscale before clipping and use `scaler.step`/`update`, as shown in the [official AMP examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html). See Sessions [[AN2DL Practical 02 - Overfitting and Regularisation|2]], [[AN2DL Practical 04 - Timeseries Classification|4]] and [[AN2DL Practical 05 - Timeseries Forecasting|5]] for implemented examples.

### 10. Monitor behaviour and analyse errors

During and after a run, inspect both predictive loss and the actual selection metric. Improving training with worsening validation suggests a generalisation problem; both poor can indicate insufficient fitting, a mismatched representation or a pipeline bug. A gap alone is not a diagnosis, especially with dropout or augmentation active only during training.

For classification, inspect a confusion matrix, per-class precision/recall/F1 and support, plus selected correct/incorrect examples. For regression, inspect trajectories and errors per variable/horizon. High-confidence wrong predictions can reveal ambiguity, preprocessing issues or labels that deserve expert review; they do not prove the annotation is wrong. Parameter histograms and activation maps are diagnostic observations, not complete explanations.

**Output:** a concrete reason for the next experiment, or a reason to stop iterating. Prefer validation examples for this cycle; learning repeatedly from the final test changes it into development data. Examples: [[AN2DL Practical 06 - Convolutional Neural Networks#Keep architecture comparison and diagnostics separate]] and [[AN2DL Practical 05 - Timeseries Forecasting#Evaluate complete forecasts and label uncertainty honestly]].

### 11. Tune within an explicit budget

After establishing correctness and a useful baseline, explore the few decisions suggested by evidence. One-factor experiments aid understanding; joint searches reveal interactions. Grid, random and Optuna searches differ in how they propose configurations, not in whether they need a valid evaluation protocol.

Compare runs on common partitions and retain full scores, not just the best number. Inspect sensitivity across seeds/splits where resources allow. Report the budget in trials, completed training runs and elapsed time; pruning can stop a trial before all split evaluations finish. Avoid declaring a robust improvement from a small difference within observed variability.

Tuning is optional in extent; disciplined selection is necessary. Use an outer assessment or fixed final holdout to evaluate the selected procedure. Example: [[AN2DL Practical 03 - Cross Validation and Tuning#Search the decisions that interact]].

### 12. Treat transfer learning and fine-tuning as explicit phases

If permitted and appropriate, identify the pretrained weights and their expected input transform, replace the task head, and define a freezing policy. Freezing parameter gradients does not freeze BatchNorm running state or stochastic behaviour. Train the head, then optionally unfreeze a chosen part of the backbone and construct an optimiser with a deliberately chosen learning rate.

Specify whether fine-tuning starts from the selected head-trained checkpoint or from a different initialisation. Preserve the trained head. Record BatchNorm policy and trainable layers as configuration: they are not fully described by weight tensors alone. Count the head-training cost as part of the complete fine-tuning procedure.

Transfer learning is an optional strategy, not a default permission to use any dataset or checkpoint. Example: [[AN2DL Practical 07 - Augmentation and Transfer Learning#Freezing gradients and freezing behaviour are separate]].

## Finalisation — assess and reconstruct the selected system

### 13. Select the complete inference procedure

Before final assessment, fix the preprocessing, checkpoint(s), class order and prediction rule. A probability ensemble must apply each member's own transform and align output classes. Its score must be measured as an ensemble; mean member scores do not establish it. TTA also needs a validation-selected policy, including ordinary no-TTA inference as a valid candidate.

If refitting on additional development data, specify the new transformation statistics and training-duration policy. A previous validation checkpoint or a previous epoch count is not automatically optimal after changing the training population. The course demonstrates split-model ensembling; it does not establish that ensembling is necessary for every project.

Run final assessment after these choices, under the protocol fixed in setup. Report the metric, relevant class/horizon detail, resource cost and limits of the available population. If further changes are made using those assessment results, document the changed role of that data. Examples: Sessions [[AN2DL Practical 03 - Cross Validation and Tuning|3]] and [[AN2DL Practical 07 - Augmentation and Transfer Learning|7]].

### 14. Package inference and prediction generation

Recreate the architecture, load the selected tensor state on the intended device, apply exactly the recorded deterministic preprocessing, call `eval()`, and predict without gradients. Convert outputs into the required labels/probabilities/numerical units. Keep sample IDs and their original order when exporting a prediction file; a well-trained model can still produce an invalid deliverable if records or class IDs are swapped.

**Supplementary artifact structure:** save model state, architecture settings, preprocessing state, label map, input/output schema and the selected prediction policy together. To resume training, also retain optimiser, scheduler, AMP scaler, epoch/progress and RNG/sampling state as applicable. The [PyTorch saving/loading guide](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html) distinguishes inference weights from general training checkpoints.

Verify a fresh reconstruction on a small fixed set of examples against the original predictor, with a suitable numerical tolerance and the same evaluation mode. Then check output shape, finite values, row count, ID alignment and the actual required schema. This is a general release check; the galaxy challenge's specific submission format is still awaiting its official brief.

### 15. Manage experiments and reproducibility throughout

This is an ongoing responsibility from the first run. A seed is only one part of the record. Store source-data fingerprints/versions, split indices, transform settings, model/pretraining identity, optimiser and training controls, library/hardware environment, selected checkpoint, validation results and run rationale. GPU algorithms, loader workers and software changes can affect repeatability; see the [PyTorch reproducibility notes](https://docs.pytorch.org/docs/stable/notes/randomness.html).

An illustrative run record could answer:

| Question | Record |
|---|---|
| What changed? | One hypothesis and changed configuration fields |
| Compared with what? | Baseline/run identifier and common partition version |
| What was actually run? | Source/code version, seeds, resources, completed budget |
| Which artifact was selected? | Checkpoint path, selection metric/direction and epoch |
| What did the evidence show? | Full validation metrics, error observations and cost |
| What follows? | Keep, reject, confirm on more runs, or investigate a specific failure |

The practicals already use named model/history dictionaries, checkpoint files and comparison tables. Turning these into stable run records is the supplementary organisational step that makes the work understandable after the notebook state is gone.

## Starting a new project independently

The first useful milestone is a documented task and metric, an inspected/versioned dataset, a defensible split, and a baseline that can be saved and reconstructed. The next experiment should address an observed limitation of that baseline. More elaborate architectures, augmentation, tuning and ensembling enter when their expected benefit and validation evidence justify their cost.

Use the linked practicals for code patterns at the stage where they are needed. Keep challenge requirements in [[AN2DL - Galaxy Challenge Preparation]] so the general procedure remains reusable.
