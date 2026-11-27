---
tags:
  - an2dl/practical
session: 1
status: source-reviewed
---
# Practical 1 — Feedforward Neural Networks

[[AN2DL Practical Index|Practical index]] · Next: [[AN2DL Practical 02 - Overfitting and Regularisation]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 1/Feedforward Neural Networks.ipynb|Feedforward Neural Networks notebook]] and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 1/Roberto Basla's Personal Room-20261006 1002-1 (transcribed on 26-nov-2026 17-58-48).txt|Session 1 transcript]]. Cell numbers below are zero-based. Code excerpts are shortened from the notebook unless labelled supplementary.

## 1. Overview and objectives

This session builds a complete supervised classifier on Iris: four numerical measurements become one of three species. Its main lesson is the division of responsibilities between data preparation, the model, the loss, the optimiser and evaluation. Later sessions change the representation or architecture while preserving this basic loop.

The notebook loads 150 examples, splits them into 110 training, 20 validation and 20 test examples, fits a small multilayer perceptron, monitors its behaviour, then saves and reloads its weights. It introduces Pandas for inspection, scikit-learn for splitting and metrics, and PyTorch for tensors, batching and optimisation. Google Drive mounting is a Colab storage choice; it is not part of the learning algorithm.

## 2. General implementation workflow

| Stage | Purpose and dependency | Status |
|---|---|---|
| Configure seeds, device and storage | Establish where computations and persistent artifacts live | Necessary; Colab is optional |
| Inspect features and labels | Check shape, missing values, class balance and feature relationships before modelling | Necessary |
| Split examples | Separate fitting, model selection and final assessment | Necessary |
| Fit scaling on training data | Put features on compatible scales without learning from held-out sets | Dataset-dependent transform; training-only fitting is necessary |
| Build datasets and loaders | Pair each row with its target and provide minibatches | PyTorch implementation requirement |
| Define model and training configuration | Set the input/output contract, capacity, loss and optimiser | Necessary |
| Train and validate repeatedly | Update on training batches, observe generalisation on validation | Necessary |
| Inspect diagnostics | Plot curves, a PCA boundary slice, weights and gradients | Optional diagnostics |
| Save, reload and test | Reconstruct the trained predictor and measure held-out performance | Necessary for a reusable artifact |

Do not start from the architecture. Establish the input representation and target encoding first; these determine the first and final layers.

## 3. Detailed explanation

### Inspect and split before fitting transformations

The feature DataFrame has shape $(150,4)$ and the target array has shape $(150,)$. `describe()` and class counts check different properties: numerical ranges and non-null counts versus target balance. A pairplot shows whether classes overlap in pairs of features; it does not prove that the full four-dimensional task is separable.

**Lecture advice:** the passage on public dataset descriptions explicitly recommends checking the actual contents even when the dataset is familiar. Dataset documentation can disagree with the delivered data.

The two calls in cell 15 have different roles:

```python
X_train_val, X_test, y_train_val, y_test = train_test_split(
    X, y, test_size=20, random_state=SEED, stratify=y
)
X_train, X_val, y_train, y_val = train_test_split(
    X_train_val, y_train_val, test_size=20,
    random_state=SEED, stratify=y_train_val
)
```

`test_size=20` is an absolute number of samples, not 20%. `stratify` approximately preserves class proportions; it does not create equal class sizes in an imbalanced dataset. `random_state` reproduces the split. The test partition is reserved for the end; validation supports decisions during development.

Cell 16 fits min-max statistics using training rows only:

```python
min_df = X_train.min(axis=0)   # shape (4,)
max_df = X_train.max(axis=0)   # shape (4,)
X_train = (X_train - min_df) / (max_df - min_df)
X_val = (X_val - min_df) / (max_df - min_df)
X_test = (X_test - min_df) / (max_df - min_df)
```

`axis=0` reduces the example dimension, leaving one minimum and maximum per feature. Broadcasting applies those four statistics to every row. Held-out values can legitimately fall outside $[0,1]$ when they exceed the training range. **Supplementary guard:** for a constant feature, replace a zero denominator by 1 or remove the feature; the notebook's direct division assumes nonzero ranges. See [[AN2DL - NumPy Arrays for Deep Learning#Reductions and broadcasting]].

### Tensor and minibatch contracts

Cell 15 chooses `float32` features and `int64` class indices. `float32` matches the model's default floating parameters; it is a precision choice rather than the only floating type PyTorch supports. Integer class-index targets for the notebook's `CrossEntropyLoss` use `torch.long`/`int64`.

```python
train_ds = TensorDataset(torch.from_numpy(X_train),
                         torch.from_numpy(y_train))
train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
```

`TensorDataset` aligns tensors along their first dimension. `DataLoader` selects and stacks examples; its iterator yields a feature tensor and a target tensor. Ordinary batches have shapes $(16,4)$ and $(16,)$, not $(16,1)$. The last batch contains 14 examples, so one epoch makes seven updates. The training loader shuffles; validation/test keep a stable order, which also simplifies associating outputs with examples.

### Define the function the model computes

Cell 20 registers the layers inside `nn.Module`:

```python
class FeedForwardNet(nn.Module):
    def __init__(self, in_features, hidden_size, num_classes):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_features, hidden_size), nn.ReLU(),
            nn.Linear(hidden_size, num_classes)
        )

    def forward(self, x):
        return self.net(x)
```

The contract is $(B,4)\rightarrow(B,32)\rightarrow(B,3)$. `nn.Linear(a,b)` learns a $(b,a)$ weight matrix and a $(b,)$ bias. `ReLU` introduces a nonlinearity and has no trainable parameters. The parameter count is $4\cdot32+32+32\cdot3+3=259$; batch size does not change it.

The three outputs are **logits**, unrestricted scores. `argmax(dim=1)` chooses one class per example. Do not insert softmax before the notebook's `nn.CrossEntropyLoss`: that loss accepts logits and performs the relevant log-normalisation internally. Apply `softmax(logits, dim=1)` when probabilities are explicitly needed; their calibration is a separate question. This API contract is confirmed by the [PyTorch loss reference](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html).

The hidden width, ReLU and Adam at learning rate $10^{-3}$ are design choices. Matching four input features, three output classes and valid target types is required by this task's representation.

### The training step and the evaluation step

The essential part of cell 27 is:

```python
model.train()
for x, y in train_loader:
    x, y = x.to(device), y.to(device)
    logits = model(x)
    loss = criterion(logits, y)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

`model.train()` controls layers whose behaviour depends on mode. It does not itself fit the model or activate gradients. `model(x)` calls the registered forward computation. The loss compares $(B,3)$ logits with $(B,)$ labels and returns a scalar. `backward()` populates parameter gradients; `step()` changes the parameters using those gradients and the optimiser's state. `zero_grad()` prevents accidental accumulation from preceding batches. Model parameters and batch tensors must be on the same device. The sequence is also explained in the [official optimisation tutorial](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html).

Evaluation changes both mode and gradient recording:

```python
model.eval()
with torch.no_grad():
    logits = model(x.to(device))
    predicted = logits.argmax(dim=1)
```

`eval()` changes layer behaviour; `no_grad()` avoids building an autograd graph. Neither replaces the other. No optimiser step occurs on validation or test data. Training must call `train()` again after validation, as the source helper does.

For unweighted mean cross-entropy, the notebook accumulates `loss.item() * x.size(0)` and divides by the dataset size. This correctly weights the smaller last batch. A simple mean of batch means would give that batch too much influence. Classification metrics are computed after concatenating all labels/predictions.

### Read diagnostics and reconstruct inference

Cell 34's `fit` runs training then validation once per epoch and records loss and accuracy. The 500 epochs are a demonstration budget, not an independently justified stopping rule. **Lecture explanation:** accuracy can remain constant while cross-entropy improves because confidence can change without changing the winning class. With only 20 validation examples, changing one prediction moves accuracy by five percentage points.

The `DecisionBoundary2D` class fits PCA on training data and classifies a grid reconstructed into four features. This is a two-dimensional slice/view used for plotting; the classifier still consumes four inputs. Parameter/gradient histograms are optional debugging aids. Recorded gradients come from the final minibatch of an epoch; small values alone do not prove that the entire optimisation problem has converged.

Cells 36 and 43 save and reload a `state_dict`, the named tensors of the model:

```python
torch.save(model.state_dict(), weights_path('model'))
best_model = FeedForwardNet(input_features, HIDDEN_SIZE,
                            num_classes).to(device)
best_model.load_state_dict(torch.load(weights_path('model'),
                                      map_location=device))
best_model.eval()
```

Despite the variable name `best_model`, Session 1 saves the **last trained state**, with no early-stopping selection. Recreating the same architecture is necessary before loading its tensor state. `map_location` maps saved tensors to the chosen device; it is not a general solution for changing a distributed architecture. New raw examples still need the original feature order and saved training scaling statistics.

The final helper reports accuracy and **macro** precision, recall and F1. The confusion matrix has true classes in rows and predicted classes in columns. A wrong prediction contributes a false negative to its true class and a false positive to its predicted class. These metrics are independent of the loss used for gradient updates.

## 4. Design decisions and practical considerations

- **Restart experiments completely.** The lecture's passage on rerunning training resets both the model and optimiser; executing `fit` again on the existing objects continues training.
- **Choose the split for the data-generating process.** Stratification helps Iris, but correlated subjects or temporal records need the alternatives discussed in [[AN2DL Practical 03 - Cross Validation and Tuning]] and [[AN2DL Practical 05 - Timeseries Forecasting]].
- **Treat seeds as part of a reproducibility record.** Record versions, split indices and configuration too. Setting Python, NumPy and PyTorch seeds does not guarantee identical results across every device or release; see the [PyTorch reproducibility notes](https://docs.pytorch.org/docs/stable/notes/randomness.html).
- **Do not diagnose overfitting from a gap alone.** Look for worsening validation behaviour while training improves. Session 2 develops this distinction and adds regularisation.
- **Keep deployment preprocessing.** Saving only weights loses feature order, scaling, class names and architecture settings. Session 1's homework on Penguins also highlights missing-value handling, which the clean Iris data does not require.

## 5. Reusable implementation patterns

The durable pattern is **inspect → split → fit transformations on training → construct loaders → train/validate → reconstruct and evaluate**. The exact Iris split sizes and min-max scaling are dataset choices. A tensor's device/dtype and the model/loss shape agreement are framework contracts.

**Supplementary artifact pattern**, extending the notebook's weight-only save:

```python
torch.save({
    "model_state": model.state_dict(),
    "architecture": {"in_features": 4, "hidden_size": 32,
                     "num_classes": 3},
    "feature_order": list(iris_dataset.columns),
    "class_names": class_names,
    "minimum": min_df.tolist(), "maximum": max_df.tolist(),
}, "classifier.pt")
```

This is sufficient to document the inference contract; resuming training additionally requires optimiser state and a training-position/reproducibility record. The larger method is developed in [[AN2DL - Deep Learning Project Workflow]].

## 6. Key takeaways

You should be able to create disjoint partitions, fit a numerical transform without leakage, trace a minibatch through an MLP, and explain every step from logits to a weight update. You should also be able to switch correctly between training and inference, interpret curves without confusing loss with accuracy, and reconstruct a predictor with the same preprocessing used during training.
