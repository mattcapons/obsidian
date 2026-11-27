---
tags:
  - an2dl/practical
session: 2
status: source-reviewed-with-transcript-limitations
---
# Practical 2 — Overfitting and Regularisation

[[AN2DL Practical Index|Practical index]] · Previous: [[AN2DL Practical 01 - Feedforward Neural Networks]] · Next: [[AN2DL Practical 03 - Cross Validation and Tuning]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 2/Overfitting and Regularisation.ipynb|Overfitting and Regularisation notebook]] and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 2/Sala riunioni personale di Carlo Sgaravatti-20261012 0802-1 (transcribed on 26-nov-2026 18-09-04).txt|Session 2 transcript]]. Notebook cell indices are zero-based.

> [!warning] Speech-source quality
> The supplied transcription contains extensive repeated fragments and corrupted terminology. The notebook establishes the precise implementation. Only intelligible, notebook-consistent speech is used below; numerical comparisons or recommendations cannot safely be reconstructed from the damaged passages. A clearer transcript can enrich this same note later.

## 1. Overview and objectives

The task is Reuters topic classification: encode a news article as 2,000 binary word-presence features and predict one of 46 topics. The deliberately large MLP makes it possible to study the difference between fitting training data and generalising.

This session adds a monitored metric, best-weight restoration, dropout, explicit loss penalties and AdamW to Session 1's training loop. Its practical goal is to make controlled comparisons, select a model using validation, and evaluate the selected model on test data once.

## 2. General implementation workflow

| Stage | What it produces and why it comes here |
|---|---|
| Inspect articles and topic frequencies | Understand representation and imbalance before choosing an evaluation metric |
| Evaluate a majority-class baseline | Establish what a classifier can achieve without reading articles |
| Multi-hot encode and stratify the split | Produce fixed-width inputs and separate training/validation/test responsibilities |
| Build fresh models and optimisers | Ensure each experiment starts a new training run |
| Run six configurations | Compare a common baseline with stopping and regularisation changes |
| Compare validation scores and diagnostics | Select an experiment; inspect confusion patterns and weight distributions |
| Test the selected model | Obtain an assessment that did not choose the configuration |
| Reconstruct inference | Apply the same vocabulary/encoding to new text and inspect probabilities |

The majority baseline and weight histograms are diagnostic choices. Preserving the evaluation boundary and inference representation is necessary. The exact vocabulary size, MLP size and regularisation strengths are tunable design decisions.

## 3. Detailed explanation

### Convert variable-length text into fixed-width inputs

The notebook describes 11,228 articles. Each source sequence contains positive word-frequency ranks, not raw text. In cell 15:

```python
VOCAB_SIZE = 2000
X = np.zeros((len(sequences), VOCAB_SIZE), dtype=np.float32)
for i, sequence in enumerate(sequences):
    ranks = np.array(sequence)
    X[i, ranks[ranks <= VOCAB_SIZE] - 1] = 1.0
y = labels.astype(np.int64)
```

Column $j$ means “the article contains the word of rank $j+1$.” Repeated occurrences still produce 1; word order and counts disappear. An article becomes $(2000,)$, and a batch becomes $(B,2000)$ with labels $(B,)$. This is **multi-hot feature encoding**, not one-hot target encoding. Rank-to-column subtraction assumes the delivered positive rank convention; a reusable encoder should validate rank bounds.

No fitted numerical scaler is needed for these already-binary features. That does not make fitting all possible preprocessing before splitting safe: the supplied rank dictionary is part of this prepared dataset, whereas learning a new vocabulary from raw project data should use training examples only. See the [scikit-learn leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html).

Cell 16 holds out 15% for test, then the same number of examples for validation: approximately a 70/15/15 split. The second call uses an absolute count, not another 15% of the reduced pool. Stratification preserves topic proportions approximately; it cannot manufacture enough examples for tiny classes.

### Select a metric that answers the intended question

Cells 9–13 compare topic counts and a classifier that always outputs the most frequent topic. It can receive substantial accuracy while never recognising 45 topics.

For class $c$, let $TP_c$, $FP_c$, $FN_c$ be its one-versus-rest counts and $n_c$ its number of true examples. Then

$$
F1_c=\frac{2TP_c}{2TP_c+FP_c+FN_c},\qquad
F1_{\mathrm{macro}}=\frac{1}{C}\sum_c F1_c,\qquad
F1_{\mathrm{weighted}}=\sum_c\frac{n_c}{N}F1_c.
$$

Macro averaging gives each class equal weight; support-weighted averaging gives larger classes more influence. Neither average is guaranteed always to be numerically larger. The notebook monitors macro F1 because minority-topic performance matters. `zero_division=0` defines the result when a per-class denominator vanishes; it is a reporting convention, not a model improvement. These averaging meanings match the [scikit-learn F1 reference](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html).

Cell 26 computes F1 after concatenating the **entire epoch's** labels and predictions. Averaging minibatch F1 scores generally gives a different result because F1 is nonlinear in the counts. Training still minimises differentiable cross-entropy; macro F1 chooses checkpoints and experiments. Loss and selection metric have different jobs.

### Create the controlled baseline

Cells 20–23 build three hidden layers of 512 ReLU units and a 46-logit output: $(B,2000)\rightarrow(B,512)\rightarrow(B,512)\rightarrow(B,512)\rightarrow(B,46)$. The roughly 1.57 million parameters are deliberately generous for this exercise. They are not a recommended model size for every small dataset.

`make_model()` reseeds PyTorch and constructs a new network. Each experiment also constructs a new optimiser. This controls initial weights, but does not make every stochastic detail identical: dropout consumes randomness and the loader's shuffle stream can advance across runs. For stricter comparisons, save split indices and control data-loader seeds separately.

The shared configuration is Adam at $10^{-3}$, up to 100 epochs, and macro F1 monitoring. The baseline uses no dropout, explicit penalty or early stopping and retains its last epoch.

### Early stopping is selection plus restoration

The central logic of cell 29 is:

```python
if val_score > best_score:
    best_score, wait = val_score, 0
    best_state = copy.deepcopy(model.state_dict())
else:
    wait += 1
stop = patience > 0 and wait >= patience
```

With `patience=20`, 20 consecutive epochs without a strictly higher validation score stop training. Ties count as no improvement. `copy.deepcopy` preserves a snapshot rather than references that subsequent updates can change. The helper restores `best_state` whenever patience is enabled, including when the epoch budget ends before the patience threshold is reached. With `patience=0`, it logs the best epoch but retains the last state.

The intelligible transcript passage about copying the best state agrees with this distinction: stopping after an unproductive interval is useful only if the desired checkpoint is retained. The detailed behaviour above comes directly from the code.

### Dropout changes training behaviour

The model inserts `nn.Dropout(dropout_rate)` after each hidden ReLU. With `p=0.5`, each hidden activation is independently zeroed with that probability during training. Surviving values are scaled by $1/(1-p)$; at evaluation, dropout acts as the identity. It adds no trainable parameters. The scaling/mode contract is documented in [PyTorch Dropout](https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout.html).

The clear transcript fragment about no additional learnable parameters agrees with the notebook. Its corrupted claims about typical dropout percentages are not treated as recommendations. The supplied $0.5$ is an experimental setting. Too much dropout can prevent useful fitting, and failing to call `eval()` makes ordinary validation/inference stochastic.

### Explicit L2 and AdamW change different parts of the update

Cell 27 separates the predictive loss from penalties:

```python
loss = criterion(logits, y)
penalty = 0.0
if l2_lambda > 0:
    penalty += l2_lambda * sum(p.pow(2).sum()
                               for p in model.parameters())
optimizer.zero_grad()
(loss + penalty).backward()
optimizer.step()
```

The L2 experiment uses $\lambda=10^{-4}$ and differentiates $L+\lambda\sum_jw_j^2$. The additional gradient is $2\lambda w_j$. **All parameters, including biases, are penalised by this implementation.** The helper also supports L1 through an absolute-value sum, but the six main experiments do not include a separate L1 run.

AdamW instead receives decay as an optimiser parameter:

```python
optimizer = torch.optim.AdamW(model.parameters(),
                              lr=1e-3, weight_decay=1e-1)
```

It shrinks parameters separately from Adam's adaptive moment calculation; it does not add that decay term to the differentiated predictive loss. For the stated learning rate and decay, the direct multiplicative factor per update is $1-10^{-3}\cdot10^{-1}=0.9999$, before considering the adaptive update. Explicit L2 with Adam and AdamW decay are not interchangeable, and $10^{-4}$ versus $10^{-1}$ are not directly comparable strengths. See the [AdamW algorithm reference](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html).

The source logs `loss.item()`, excluding explicit L1/L2 penalties, even though backpropagation uses the sum. Thus its plotted training loss is predictive cross-entropy, not the full optimised objective. Dropout can also make training loss exceed validation loss because the training task includes noise.

### Compare experiments, then perform inference

| Experiment | Early stopping | Change relative to its comparison |
|---|---|---|
| Baseline | No | Adam, no regularisation, retain last epoch |
| Early stopping | Yes | Select and restore best validation macro F1 |
| Dropout | Yes | Add dropout at 0.5 |
| L2 | Yes | Add explicit squared-parameter penalty |
| AdamW | Yes | Use decoupled weight decay |
| AdamW + dropout | Yes | Combine decay and activation noise |

Cells 54–59 compare **validation** performance, then test only the selected experiment. The five-epoch moving average is a plotting aid; raw epoch scores select checkpoints. Very small topics make macro F1 sensitive to individual predictions. The note therefore explains the comparison without declaring a winning configuration from unexecuted training.

The optional top-10 confusion matrix merges all remaining labels into “Other.” Its Other/Other cell includes mistakes between distinct merged topics; it is not evidence that those original classes were correctly recognised. Per-layer histograms/RMS values illustrate weight magnitudes, but magnitude alone does not establish generalisation or probability calibration.

Cells 61–63 rebuild the selected architecture, including dropout modules, load its weights, and apply the same word dictionary to new texts. `unsqueeze(0)` changes a $(2000,)$ feature vector into a $(1,2000)$ batch. Softmax then provides one probability per topic. Inspect ignored words: a plausible prediction for a text with little retained vocabulary may be uninformative.

## 4. Design decisions and practical considerations

Regularisation strength, dropout probability, architecture and stopping patience should be selected with validation data, not copied as universal defaults. Strong regularisation can underfit. A growing validation loss with stable class predictions can reflect increasing confidence in wrong answers; an unchanged F1 does not mean training is harmless.

A single split and seed are useful for a first controlled comparison, but cannot establish that a tiny score difference is robust. Reusing validation repeatedly also adapts decisions to it; [[AN2DL Practical 03 - Cross Validation and Tuning]] addresses repeated evaluation and final assessment.

For very rare classes, inspect whether stratification is feasible and whether validation contains meaningful support. In the Yeast homework, this issue matters as much as adding another regulariser. Do not delete a class merely to make splitting convenient.

## 5. Reusable implementation patterns

Use a **fresh model factory**, a fresh optimiser, an explicitly named selection metric, and a checkpoint copy with a clear stopping direction. Keep training loss, regularised objective and evaluation metrics separately named. Select configuration and checkpoint on validation, then use the held-out test as an assessment.

For another text dataset, replace the vocabulary/encoding and output class map; for another modality, replace the input pipeline. The best-state logic, full-epoch metric aggregation, training/evaluation mode changes and artifact reconstruction remain reusable. These responsibilities reappear in [[AN2DL - Deep Learning Project Workflow]].

## 6. Key takeaways

You should be able to explain why high accuracy can hide failed minority classes, calculate the intended F1 averaging, implement best-weight restoration, and distinguish dropout, explicit L2 and AdamW. You should be able to compare experiments without using the test set to choose a winner and reproduce inference using the exact training representation.
