---
tags:
  - an2dl/supplementary
---
# Python Essentials for the Practicals

[[AN2DL Practical Index|Practical index]] · Continue with [[AN2DL - NumPy Arrays for Deep Learning]]

Source: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Crash Course/Python Crash Course.ipynb|Python Crash Course notebook]]. No dedicated transcript is supplied. This reference groups its 26 introductory sections around their roles in the practicals; basic arithmetic and printing examples are intentionally compressed. The source's Colab path names 2025–2026, so it should not be used to infer current course logistics.

## Data, configuration and control flow

Lists hold ordered objects, dictionaries associate names with values, and tuples often communicate a fixed collection of results. In the practicals these become layer lists, named experiment configurations, and `(model, history, scores)` returns. An assignment names an object; it does not generally make an independent copy.

```python
config = {"batch_size": 32, "learning_rate": 1e-3}
trial_config = {**config, "batch_size": 64}  # supplementary adaptation
```

The new dictionary lets one trial override a field without changing `config` at the top level. Nested mutable objects still need attention: a shallow container copy does not duplicate every contained object. This matters for checkpoint snapshots in [[AN2DL Practical 02 - Overfitting and Regularisation#Early stopping is selection plus restoration]].

Use `for` when traversing batches, layers or candidate values; use `while` when the stopping condition is a state, such as “the forecast horizon is covered.” `break` exits the current loop, while `continue` skips to its next iteration. The source's `range` examples use an exclusive stop, the same convention that determines window counts later. `if`/`elif` selects a branch; a condition does not change the associated data unless the branch executes an assignment or mutation.

`len`, `sum`, `min`, `max` and `sorted` are useful container operations. NumPy/PyTorch arrays require their numerical equivalents and explicit axes when the intended operation is vectorised; do not treat a nested Python loop as the default image-processing strategy.

## Functions define implementation boundaries

The notebook's `calculate_area_perimeter` returns two values, unpacked by its caller. Training helpers use the same idea: return measurements instead of relying on whichever global variable the notebook last modified.

**Supplementary project adaptation:** separate a split/preprocessing function, a model factory, a single-epoch update and an evaluation function. Parameters should reveal dependencies: a helper that receives a loader and device is easier to reuse than one that silently reads mutable globals. A default value is a convenient choice, not evidence that it is appropriate for every dataset.

An f-string such as `f"loss {loss:.4f}"` controls presentation, not the precision used in optimisation. Rounded logs can conceal small differences; preserve full measurements in the experiment record.

## Classes explain `Dataset` and `nn.Module`

The notebook's `Animal`/`Dog` example introduces inheritance, instance attributes, method overriding and `super().__init__()`. PyTorch uses those mechanisms for a concrete purpose:

```python
# Pattern used in the practicals; layer details omitted here.
class MyModel(nn.Module):
    def __init__(self):
        super().__init__()
        # Assign registered layers to self here.

    def forward(self, x):
        return x  # placeholder, not a trained model
```

The parent initialisation establishes PyTorch's module machinery; assigning layer modules to attributes registers them. `self` is the current instance. Defining `forward` specifies a computation, while a separate optimiser/training loop determines how its parameters change. A custom dataset similarly implements a length and item-retrieval interface. See [[AN2DL Practical 01 - Feedforward Neural Networks#Define the function the model computes]] and [[AN2DL Practical 07 - Augmentation and Transfer Learning#Apply fresh transformations when retrieving an item]].

## Imports, files and notebook state

`import numpy as np` imports a module under a short name; `from torch import nn` imports a particular object into the current namespace. Importing a library does not mount storage, download data, configure a GPU or seed all randomness.

The source contrasts explicit `open`/`close` with `with open(...)`: a context manager closes its file when leaving the block, including through exceptions. Write mode `"w"` overwrites an existing file; reading and writing are different operations. In a deep-learning project, keep raw data separate from checkpoints, predictions and logs so a rerun does not overwrite the evidence used to define the experiment.

Exception handlers should address a known condition. Printing a message and returning `None`, as in `safe_divide`, is a teaching example: in training code, silently continuing after invalid data or a failed checkpoint load can make later results meaningless. Handle the problem or stop with enough context to diagnose it.

Colab's `%cd`, `!pip` and `%%time` are notebook magics/shell facilities, not ordinary Python syntax. Mounting Google Drive provides persistent files but does not preserve live Python objects after a runtime restart. Recreating an experiment requires its source/configuration and saved state, not just its currently displayed cells. Restart and execute in dependency order when checking that a notebook is self-contained.

## What to retain

Be comfortable reading configurations, unpacking function returns, subclassing a framework interface, and distinguishing objects from copies. The practical study objective is to identify responsibilities and hidden state, not memorise the crash course's toy output strings. Use [[AN2DL - Deep Learning Project Workflow]] when organising these language mechanisms into a project.
