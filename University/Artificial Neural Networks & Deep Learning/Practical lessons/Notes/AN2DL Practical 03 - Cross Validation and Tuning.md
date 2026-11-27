---
tags:
  - an2dl/practical
session: 3
status: source-reviewed
---
# Practical 3 — Cross Validation and Tuning

[[AN2DL Practical Index|Practical index]] · Previous: [[AN2DL Practical 02 - Overfitting and Regularisation]] · Next: [[AN2DL Practical 04 - Timeseries Classification]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 3/Cross Validation and Tuning.ipynb|notebook]], [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 3/Lecture 3 - Cross Validation and Hyperparameters Tuning (Basla, Sgaravatti).pdf|14-page slide deck]], and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 3/Sala riunioni personale di Carlo Sgaravatti-20261013 1007-3 (transcribed on 26-nov-2026 18-01-47).txt|Session 3 transcript]]. Cell indices are zero-based; slide pages are physical PDF pages.

## 1. Overview and objectives

This session moves from training one model to evaluating a **development procedure**. On the Yeast dataset, eight numerical features predict one of ten protein-localisation sites. The notebook describes 1,484 examples and a smallest class of five examples, making a single validation score particularly unstable.

You learn to construct repeatable splits, fit preprocessing separately within each split, compare hyperparameter configurations, search under a budget, and assemble an ensemble. The important practical distinction is between selecting a configuration and obtaining an independent assessment of the resulting procedure.

## 2. General implementation workflow

| Stage | Dependency and purpose |
|---|---|
| Inspect class counts and feature ranges | Identify rare-class constraints and the representation $(N,8)$ |
| Define `make_split` and `make_model` | Make data preparation and fresh initialisation reusable |
| Establish a single-split baseline | Check that the complete training pipeline runs |
| Repeat a fixed configuration on three splits | Observe variation due to sampled partitions |
| Search configurations | Compare mean validation macro F1 under common split rules |
| Reconstruct selected members and evaluate | Load saved weights and use each member's corresponding test partition |
| Build probability ensemble | Associate each member with its own scaling statistics |

Repeated evaluation and ensembling are optional investments. Correct preprocessing boundaries and distinguishing selection from assessment are necessary. The source's final assessment has an important limitation explained below.

## 3. Detailed explanation

### What information does a split reserve?

The slides compare three starting policies. Their colours consistently mean blue training, orange validation and purple test.

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-003.png|800]]
*Source: PDF page 3. The entirely blue bar leaves no independent examples for measuring generalisation. Fitting all available development data can be a final training decision, after the evaluation procedure has already been established.*

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-004.png|800]]
*Source: PDF page 4. A blue/purple split permits assessment of a fixed model-building procedure, but provides no separate partition for choosing configurations or an early-stopping epoch.*

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-005.png|800]]
*Source: PDF page 5. The orange partition supports model selection while the purple partition remains for assessment. The illustrated 60/20/20 proportions are examples, not the notebook's actual proportions.*

**Lecture reasoning:** splitting is a resource tradeoff. More evaluation examples improve the stability of the estimate but leave fewer examples for learning. Large datasets can make repeated training prohibitively expensive; small ones make one fortunate split particularly misleading. These are practical considerations, not a universal rule that one splitting method always wins.

### K-fold and repeated random splits are different

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-006.png|800]]
*Source: PDF page 6. The test block rotates across folds, with a validation block also shown. Conventional K-fold holds out each fold once; a validation subset for neural-network stopping must be arranged within each training portion.*

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-007.png|800]]
*Source: PDF page 7. Each row redraws the three assignments. Held-out examples can recur across rows. The number of repetitions is independent of the held-out proportion.*

The notebook implements **K-shuffle-split**, also called repeated random holdout/Monte Carlo splitting, using `train_test_split`, rather than calling `KFold`. With `K=3`, it performs three random draws; it does not create three disjoint folds that cover the dataset once. Stratification approximately maintains class proportions. Inspect the resulting counts, especially when the smallest class contains only five examples; stratification is not an unconditional guarantee for every requested set size.

### Preprocessing belongs inside each split

Cell 15 first reserves 20% of all examples, then 20% of the remaining 80%:

```python
X_train_val, X_test, y_train_val, y_test = train_test_split(
    X, y, test_size=test_size,
    random_state=seed + split, stratify=y
)
X_train, X_val, y_train, y_val = train_test_split(
    X_train_val, y_train_val, test_size=test_size,
    random_state=seed + split, stratify=y_train_val
)
low, high = X_train.min(axis=0), X_train.max(axis=0)
span = np.where(high > low, high - low, 1.0)
```

The nominal proportions are **64/16/20**, with 949/238/297 examples for the stated dataset size. Both `low` and `span` have shape $(8,)$. Every partition uses `(part - low) / span`; the constant-feature guard avoids division by zero. Unlike refitting on the full dataset, this does not use held-out values to determine the training scale.

The training loader uses the configuration's batch size and shuffles. Validation/test use batches of 256 for efficiency: ordinary evaluation has no weight updates, so its batch size need not equal the training batch size. Inputs remain $(B,8)$ and class-index targets $(B,)$; the output has ten logits per example.

### A configuration is evaluated by fresh runs

`train_on_split` constructs new loaders, a new MLP and a new AdamW optimiser, trains with validation-based stopping, and returns the maximum validation macro F1. `cross_validate` repeats that procedure and returns the scores, histories and models.

The initial configuration is batch size 32, learning rate $10^{-3}$, two hidden layers of 128 units, no dropout and zero AdamW decay. PyTorch reseeding controls the initialisation; the split number changes `seed + split`. These choices make comparisons interpretable, but a three-score mean and standard deviation are descriptive summaries, not a confidence interval or formal significance test. Overlapping partitions also make the estimates dependent.

**Lecture observation:** a model may rank well on one partition and poorly on another. Inspect the spread and the broad shape of a search landscape rather than treating a tiny advantage as a reliable improvement. The notebook's actual boxplot uses conventional medians/quartiles and overlays a mean diamond; the spoken shorthand about a line meaning “mean minus standard deviation” should not replace the plotting code.

### Search the decisions that interact

The source varies six configuration fields: batch size, learning rate, hidden depth, hidden width, dropout and weight decay. The metric is part of the problem definition: changing it merely to obtain a better number would change the question being evaluated.

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-011.png|800]]
*Source: PDF page 11. The coloured trajectories show how sampling changes gradient noise. They illustrate a mechanism, not a guarantee that a particular batch size reaches an optimum or generalises better.*

At fixed epoch count, batch size also changes the number of updates: with 949 training examples, sizes 4 and 128 produce 238 and 8 updates per epoch respectively. A comparison over 100 epochs is not a comparison with equal optimiser steps, memory use or elapsed time.

![[University/Artificial Neural Networks & Deep Learning/Practical lessons/Attachments/AN2DL Practical 03/an2dl-practical03-slide-013.png|800]]
*Source: PDF page 13. The two step coefficients illustrate the speed/stability tradeoff and overshooting. The lecturer also discusses reducing the learning rate later in training; this notebook does not implement a scheduler.*

Small steps may fail to progress within the budget; large steps can oscillate or diverge. Width/depth determine capacity and cost, while regularisation changes how that capacity is used. Batch size and learning rate interact, so the notebook eventually searches them jointly.

| Search | Implementation | Budget in the supplied code |
|---|---|---|
| Staged grids | Cartesian products using `itertools.product`; later grids build on earlier winners | $5+5+9+9+12=40$ configurations, 120 split trainings |
| Random search | A dedicated NumPy generator samples all six fields | 20 configurations, 60 split trainings |
| Optuna | TPE suggestions plus a median pruner | 20 trial requests; completed split trainings can be fewer than 60 |

Cell 61's prose says 30 configurations for random search and Optuna, but `N_TRIALS=20` in cell 57 controls the actual calls. The staged grid also revisits some settings. These budgets exclude initial demonstrations and final retraining, and equal trial counts do not imply equal elapsed time.

Random search draws learning rate and decay on logarithmic scales:

```python
learning_rate = float(10 ** rng.uniform(-4, -2))
weight_decay = float(10 ** rng.uniform(-4, 0))
```

This distributes attention across orders of magnitude. `rng.integers(1, 4)` yields depths 1–3 because its upper bound is exclusive. The random/Optuna spaces exclude exactly zero decay while the grids include it; their spaces are therefore similar rather than identical.

Optuna's objective receives a `trial`, suggests a configuration, trains it split by split and returns the completed mean:

```python
lr = trial.suggest_float("learning_rate", 1e-4, 1e-2,
                         log=True)
# After assembling config, evaluate it one split at a time:
scores = []
for split in range(K):
    scores.append(train_on_split(X, y, config, split,
                                  **TRAIN_SETTINGS)[0])
    trial.report(np.mean(scores), split)
    if trial.should_prune():
        break
```

The actual helper raises `optuna.TrialPruned()` if fewer than all three scores were obtained. **Pruning here happens between split trainings**, while early stopping happens between epochs inside one training. The median pruner waits for startup trials and the first reporting step. TPE uses prior trials to favour promising parameter regions; it does not certify an optimum or eliminate selection overfitting. See the official [trial API](https://optuna.readthedocs.io/en/stable/reference/generated/optuna.trial.Trial.html), [TPE sampler](https://optuna.readthedocs.io/en/stable/reference/samplers/generated/optuna.samplers.TPESampler.html) and [median-pruner reference](https://optuna.readthedocs.io/en/stable/reference/generated/optuna.pruners.MedianPruner.html).

### Reconstruct members and the probability ensemble

Cells 65–70 train and save each selected strategy's members, reload them, and evaluate each on its own split's test examples. The final ensemble applies **each member's own** scaler:

```python
probabilities = [
    torch.softmax(member((x - shift) / scale), dim=1)
    for member, shift, scale
    in zip(self.members, self.shifts, self.scales)
]
return torch.stack(probabilities).mean(dim=0)
```

Each tensor in the list has shape $(B,10)$; stacking produces $(K,B,10)$ and averaging over dimension 0 produces $(B,10)$ probabilities. Do not average class IDs. `nn.ModuleList` registers member networks; `register_buffer` stores non-learned shifts/scales in the module state and moves them with the model. The ensemble expects **raw, unscaled** features because scaling is inside its forward method.

**Lecture reasoning:** retraining on all development data raises a new question about epoch count because no validation set remains for stopping. The lecturer presents ensembling selected split models as one alternative. This is a design option, not a mandatory final-training procedure.

> [!warning] Supplementary evaluation correction
> A member's own test set was excluded from that member's training/stopping, but the notebook redraws tests for each split and chooses a global configuration using all validation scores. A sample held out in one split can influence tuning through another split. These tests therefore do not provide a globally untouched assessment of the complete search procedure. Reserve a final test set **once before all tuning**, search only on the development pool, or use an outer/nested evaluation design. This distinction follows the [scikit-learn model-selection guidance](https://scikit-learn.org/stable/modules/cross_validation.html).

The concatenated split-test predictions can contain the same protein several times; pooled F1 and mean split F1 are different summaries. Also, the mean of individual members' test F1 scores is **not** a measured F1 score for their probability ensemble. Cell 69's claim that every protein was used for training is not guaranteed by three random draws, and does not create an independent ensemble test. Keep these source statements separate from verified properties of the code.

## 4. Design decisions and practical considerations

Choose the evaluation unit before choosing a splitter. For correlated subjects, groups must remain together; for future forecasting, preserve time order. Those are supplementary generalisations of the session's central principle, not behaviours implemented by its random splitting helper.

Fix split indices across candidate configurations, fit transformations within each training portion, and report both scores and computational budget. More trials can adapt choices to validation noise; changing from a grid to Optuna does not remove that risk. A larger number of repetitions improves information about sensitivity but is not a substitute for a valid assessment boundary.

The notes preserve the notebook's architecture and search demonstrations while distinguishing them from a production evaluation recommendation. No training scores from this collection are claimed as reproduced experiments.

## 5. Reusable implementation patterns

Keep three functions separate: **prepare one split**, **train one fresh configuration**, and **aggregate comparable runs**. Give search an explicit space, direction, trial/compute budget and selection rule. Save preprocessing with each checkpoint.

For a reusable project, establish `development` and `final_test` partitions first. Inner training/validation runs use only development data. After choosing the procedure, create the final artifact using a documented stopping/refit policy and evaluate it under the reserved assessment protocol. [[AN2DL - Deep Learning Project Workflow]] shows how this fits into the full experiment cycle.

## 6. Key takeaways

You should be able to distinguish K-fold from repeated random holdout, compute the actual fractions produced by sequential splits, and keep scaling local to training. You should be able to compare configurations with uncertainty and compute in mind, explain Optuna suggestions versus pruning, and recognise why member scores do not evaluate an ensemble or the whole tuning procedure automatically.
