---
tags:
  - an2dl/index
---
# AN2DL Practical Study Collection

These notes bridge the course implementations and a reusable project-development method. Each practical integrates its notebook(s) with the corresponding lecture speech. Code excerpts explain the required shapes, API contracts and design choices; they are not a newly executed training experiment.

## Study order

Start with [[AN2DL - Deep Learning Project Workflow]] for the overall development process. Use the crash-course references where an implementation detail is unfamiliar:

1. [[AN2DL - Python Essentials]] — configuration, functions, inheritance, files and notebook state.
2. [[AN2DL - NumPy Arrays for Deep Learning]] — array shapes, indexing, reductions and broadcasting.
3. [[AN2DL - PyTorch Tensor Essentials]] — dtype/device, storage, tensor axes and gradient tracking.

Then study the practicals chronologically:

| Session | Study note | Implementation focus | Coverage |
|---|---|---|---|
| 1 | [[AN2DL Practical 01 - Feedforward Neural Networks\|Feedforward neural networks]] | Full supervised loop, scaling, batching, logits, saving/inference | Notebook + transcript |
| 2 | [[AN2DL Practical 02 - Overfitting and Regularisation\|Overfitting and regularisation]] | Metrics, checkpoint selection, dropout, L2 and AdamW | Notebook + severely corrupted transcript, explicitly qualified |
| 3 | [[AN2DL Practical 03 - Cross Validation and Tuning\|Cross-validation and tuning]] | Split-local preprocessing, search budgets and evaluation limits | Notebook + transcript + 14-slide PDF; 7 explanatory figures |
| 4 | [[AN2DL Practical 04 - Timeseries Classification\|Timeseries classification]] | Recording splits, windows, recurrent states and clipping | Notebook + transcript |
| 5 | [[AN2DL Practical 05 - Timeseries Forecasting\|Timeseries forecasting]] | Chronology, forecast strategies, AMP, scheduling and attention | Notebook + transcript |
| 6 | [[AN2DL Practical 06 - Convolutional Neural Networks\|Convolutional neural networks]] | Linear templates, CNN implementation and error analysis | Three notebooks + transcript |
| 7 | [[AN2DL Practical 07 - Augmentation and Transfer Learning\|Augmentation and transfer learning]] | Dynamic transforms, TTA, retrieval, freezing and fine-tuning | Two notebooks + transcript |
| 8 | [[AN2DL Practical 08 - Pending Sources\|Pending sources]] | Topic not yet established | No notebook or transcript present |

Return to [[AN2DL - Deep Learning Project Workflow]] after Sessions 3 and 7 to connect the examples into initial setup, an iterative experiment cycle and final assessment/inference. Read [[AN2DL - Galaxy Challenge Preparation]] separately for the user-supplied requirements, logbook advice, relevant techniques to understand and missing official specifications.

## How to use the notes

For each session, first follow its implementation roadmap, then trace an example through the relevant shapes and explain why each stage exists. Before reusing a block, identify its framework requirements, dataset assumptions and experimental choices. Use the key takeaways to check whether you could implement the pattern with a different dataset.

Lecture observations and supplementary clarifications are labelled. No timestamps have been invented for the plain-text recordings. The notes flag source discrepancies where copying a claim would mislead implementation or evaluation. Exact classroom scores are not represented as results reproduced by this collection.

## Current limits and future updates

The collection covers all ten supplied practical notebooks, three crash-course notebooks, seven transcripts, the Session 3 PDF and the supplied logbook. Session 2 speech needs a clearer replacement. Session 8 needs its notebook as well as its missing transcript. The challenge brief/rules, submission format and galaxy dataset are not present; challenge counts and permissions are attributed to the user's context.

When new speech or notebooks arrive, enrich the existing matching note and its workflow connections. Source mapping and preservation records are in [[University/Artificial Neural Networks & Deep Learning/Course Workflow|Course Workflow]]; course-specific writing rules are in [[University/Artificial Neural Networks & Deep Learning/Study Configuration|Study Configuration]].
