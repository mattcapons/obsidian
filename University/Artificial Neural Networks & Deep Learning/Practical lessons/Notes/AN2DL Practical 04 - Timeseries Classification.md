---
tags:
  - an2dl/practical
session: 4
status: source-reviewed
---
# Practical 4 — Timeseries Classification

[[AN2DL Practical Index|Practical index]] · Previous: [[AN2DL Practical 03 - Cross Validation and Tuning]] · Next: [[AN2DL Practical 05 - Timeseries Forecasting]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 4/Timeseries Classification.ipynb|Timeseries Classification notebook]] and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 4/Sala riunioni personale di Carlo Sgaravatti-20261026 0904-1 (transcribed on 26-nov-2026 17-53-17).txt|Session 4 transcript]]. Cell indices are zero-based.

## 1. Overview and objectives

The task is to assign an activity to a window of smartphone accelerometer readings from WISDM. A reading has three sensor values; a window has an ordered sequence of readings. The six labels are walking, jogging, upstairs, downstairs, sitting and standing.

This session introduces a crucial data-engineering responsibility: decide what constitutes an independent example **before** constructing many overlapping windows. It then compares a flattened MLP with RNN, LSTM and GRU classifiers, including bidirectional variants. The reusable lessons are sequence shapes, hidden-state selection, gradient clipping and evaluating architecture together with data representation.

## 2. General implementation workflow

| Stage | Purpose and dependency |
|---|---|
| Inspect readings, activities and users | Identify imbalance, recording lengths and invalid timestamps |
| Split recordings | Keep correlated readings/windows of one recording in one partition |
| Fit training sensor statistics | Standardise each axis without using held-out recordings |
| Cut continuous stretches into windows | Build fixed-size tensors without crossing users, activities or long gaps |
| Train a flattened baseline | Establish whether recurrent processing adds enough benefit for its cost |
| Train recurrent alternatives | Compare cell types/directions with a common training procedure |
| Tune window size and stride | Change temporal context and overlap, rebuilding windows inside every split |
| Save members and reconstruct inference | Preserve sensor order, window definition, label map and each member's scaler |

Standardisation and window length are data/model choices. The separation of correlated groups and agreement on tensor contracts are necessary. Cross-validation, gradient histograms and ensembling are optional additions.

## 3. Detailed explanation

### Split the recording before making windows

Cell 6 reads user ID, activity, timestamp and three axes, drops missing rows and removes records with timestamp zero. This is a dataset-specific quality rule, not a general instruction to delete every zero-valued observation.

The notebook defines a recording by `user_id + activity`. Cell 13 splits this recording table, stratified by activity, then selects the associated rows. With successive 15% holds, nominal recording proportions are 72.25% training, 12.75% validation and 15% test. Readings and window counts need not follow those proportions because recordings have different lengths.

**Lecture advice:** some people contribute substantially more readings than others and can dominate the learned behaviour. The lecturer explicitly distinguishes the current recording-based split from a user-based evaluation. The same person can appear in different partitions while performing different activities. Consequently, this experiment does not establish performance on unseen users. For that target, use disjoint user groups as a supplementary evaluation design.

Creating windows first and randomly splitting them would allow neighbouring, nearly identical windows into both training and validation/test. Shuffling their row order would not remove that dependence.

### Standardise sensors, then build valid windows

Cell 16 computes one training mean and standard deviation per axis:

```python
mean, std = df_train[SENSORS].mean(), df_train[SENSORS].std()
part[SENSORS] = (part[SENSORS] - mean) / std
```

The same three statistics transform every partition. This centres/scales the inputs; it does not make an arbitrary distribution Gaussian. The course motivates it as helpful for recurrent optimisation. A reusable implementation should handle a zero standard deviation explicitly and save the statistics with the model.

Cell 18 groups each recording into continuous stretches before slicing:

```python
stretch = (recording['timestamp'].diff().abs() > 1e9).cumsum()
for _, part in recording.groupby(stretch, sort=False):
    values = part[SENSORS].values.astype(np.float32)
    for start in range(0, len(values) - window + 1, stride):
        X.append(values[start:start + window])
        y.append(part['label'].iloc[0])
```

The timestamp unit is nanoseconds; a jump greater than a second starts a new stretch. The code assumes rows have an appropriate temporal order: it detects large jumps but does not sort timestamps or validate uniform sampling. These are useful checks when adapting the pattern.

For a stretch of $T$ readings, window length $W$ and positive stride $S$, the number of complete windows is

$$
n=\max\left(0,\left\lfloor\frac{T-W}{S}\right\rfloor+1\right).
$$

At 20 Hz, `WINDOW_SIZE=200` gives ten seconds and `STRIDE=50` starts a new window every 2.5 seconds. A 1,000-reading stretch produces 17 windows; consecutive ones share 150 readings. Incomplete tails are discarded. A window inherits its recording's activity; there is one target per window, not per timestep.

The resulting arrays are $(N_{\mathrm{windows}},200,3)$ and $(N_{\mathrm{windows}},)$. A batch is $(B,200,3)$, with batch size 512 in the main experiments. More overlapping windows increase training work, not the number of independent recordings.

### Compare flattened and recurrent representations

The baseline uses `nn.Flatten()` to turn $(B,200,3)$ into $(B,600)$, followed by two 128-unit hidden layers and six logits. It can learn position-specific temporal relationships, but has no recurrent parameter sharing or explicit sequential state. Increasing window length increases its first-layer parameter count.

The recurrent factory chooses `nn.RNN`, `nn.LSTM` or `nn.GRU` with `batch_first=True`, two recurrent layers, hidden width 128 and optional bidirectionality. The recurrent weights are shared across timesteps: parameter count depends on feature/hidden sizes, layers and directions, not on the number of timesteps.

The forward method in cell 24 is the important API pattern:

```python
_, hidden = self.rnn(x)
if self.rnn_type == 'LSTM':
    hidden = hidden[0]  # keep h_n from (h_n, c_n)
if self.bidirectional:
    hidden = hidden.view(self.num_layers, 2, -1,
                         self.hidden_size)
    last = torch.cat([hidden[-1, 0], hidden[-1, 1]], dim=1)
else:
    last = hidden[-1]
return self.classifier(last)
```

Let $L$ be recurrent layers, $D$ directions and $H$ hidden width. The returned final hidden tensor is $(LD,B,H)$ even with `batch_first=True`. The full sequence output is $(B,T,DH)$ for this configuration. The code discards that sequence output and classifies the last layer's final states: $(B,128)$ for one direction, $(B,256)$ for two. A final linear layer maps that summary to $(B,6)$ logits. See the [PyTorch recurrent-state contract](https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html).

For a bidirectional model, `output[:, -1]` is not generally the pair of final forward/backward summaries: the reverse direction finishes at the beginning of the original sequence. The explicit `h_n` indexing avoids that mistake. LSTM returns both hidden and cell states; the classifier here uses hidden state only. Without supplied initial states, the layer starts with zeros for each independent forward call; this notebook does not carry hidden state between shuffled windows.

Built-in recurrent `dropout=0.2` acts between stacked recurrent layers, excluding the last recurrent output. It needs more than one recurrent layer. It is not an instruction to drop the recurrent hidden state at every transition, and differs from the standalone dropout modules in the MLP.

### Stabilise the training step

The training setup uses cross-entropy, Adam at $10^{-3}$, at most 300 epochs and patience 50 on validation macro F1. Cell 31 adds:

```python
optimizer.zero_grad()
loss.backward()
nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
optimizer.step()
```

Clipping happens **after gradients exist and before the update**. It rescales the combined parameter gradients if their total norm is too large; it does not clip each weight or each gradient component independently. It preserves the gradient direction under common rescaling, while an adaptive optimiser can further transform the actual parameter update. The operation and its in-place behaviour are described in the [PyTorch reference](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html).

**Lecture reasoning:** long recurrent computations can produce unstable gradients. Norm clipping controls an excessive gradient but does not cure vanishing gradients. LSTM's additive cell path and GRU's gated state update provide more controllable information flow than a plain recurrence. They mitigate training difficulties rather than guaranteeing that gradients can never vanish or explode; [Pascanu et al.](https://proceedings.mlr.press/v28/pascanu13.html) distinguish the two problems and motivate norm clipping.

### Read the comparison and tune the window definition

The seven experiments are the MLP, RNN/BiRNN, LSTM/BiLSTM and GRU/BiGRU. Cells 64–66 compare restored validation F1, parameter count and recorded training time. Equal hidden width does not mean equal capacity: LSTM and GRU have more internal transformations, and stacked bidirectional layers can grow by more than a simple factor of two because later layers receive both directions.

**Lecture observations, not reproduced measurements:** the demonstrated bidirectional LSTM performs well on the initial split, but the lecturer warns that a GRU can be unlucky on that split and can be useful on other problems. The numerical rankings are not general architecture recommendations.

The lecture also distinguishes gradients of **parameters** from gradients of the loss with respect to hidden states at different times. The supplied notebook records parameter histograms; its cells do not contain the separate hidden-state-gradient visualisation discussed in speech. Do not interpret these histograms as that missing temporal plot.

The notebook first re-evaluates the selected architecture on five recording splits. It then searches window sizes 50/100/200 and strides 25/50 on three splits: six configurations and 18 training runs. Each split refits standardisation and rebuilds windows. Smaller windows reduce context and recurrent work; smaller strides create more correlated examples. Neither should be chosen from the test score.

The final five-member ensemble standardises raw windows inside each member and averages class probabilities, preserving the patterns from [[AN2DL Practical 03 - Cross Validation and Tuning#Reconstruct members and the probability ensemble]]. Its mean member-test F1 is not a measured ensemble F1. The repeated-split/global-selection assessment limitation from that session also applies here.

## 4. Design decisions and practical considerations

Use bidirectionality when the complete input window is available before its label is needed. It is suitable for the notebook's offline classification setting; a causal prediction task has a different information boundary. Bidirectionality is not itself leakage within an already observed classification window.

Select window duration in physical time, then convert to samples using the sampling frequency. Verify gaps, recording boundaries, sensor order and the labels assigned to windows. If no recording is long enough, the window builder can produce an empty/misshaped array; check counts and shapes before constructing loaders.

**Lecture advice:** choose architectures using repeated evaluation too, if resources allow. Selecting an architecture on one split and cross-validating only the winner does not retrospectively make the architecture comparison robust. This is why the general workflow separates inexpensive screening from stronger confirmation.

## 5. Reusable implementation patterns

The transferable sequence pipeline is **split independent groups → fit sensor statistics → window within each group/stretch → batch as $(B,T,F)$ → summarise with a model → predict one class**. Recording grouping, 20 Hz, the one-second gap rule and six activities are dataset-specific. Hidden-state shapes and the order of backward/clipping/step are framework contracts.

Save the group/split policy, sensor names/order, sampling assumptions, window/stride, label map, model configuration and standardisation. Feeding already standardised windows into the final source ensemble would standardise them twice. For a new project, use [[AN2DL - Deep Learning Project Workflow]] to keep the representation and checkpoint coupled.

## 6. Key takeaways

You should be able to prevent overlapping-window leakage, compute the number and shape of windows, extract the correct recurrent summary and explain why a separate classifier head is required. You should also be able to place gradient clipping correctly and compare representation, accuracy, parameter count and cost together.
