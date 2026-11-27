---
tags:
  - an2dl/challenge
status: awaiting-official-brief
---
# Galaxy Challenge — Requirements and Preparation

[[AN2DL Practical Index|Practical index]] · General method: [[AN2DL - Deep Learning Project Workflow]]

This note records the user's challenge context supplied on 2026-11-26 and the advice in [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Logbook.docx|Logbook.docx]]. It supports preparation and understanding; it does not select an architecture or implement a challenge solution.

> [!info] Source boundary
> The available local materials contain the practicals and logbook, but no separate official challenge description, rules/submission document or galaxy image dataset. The requirements below are the **user-supplied brief**, not independently checked competition rules or measured dataset statistics. Keep this distinction when later adding official documents.

## Requirements and constraints supplied by the user

| Item | Supplied requirement |
|---|---|
| Task | Galaxy image classification |
| Training set | 4,328 images |
| Test set | 14,736 images |
| Image format | $256\times256$ RGB |
| Classes | 10, imbalanced |
| Evaluation | Weighted F1-score |
| Permitted pretraining | General-purpose pretrained models |
| Prohibited data | External datasets |
| Prohibited pretraining | Astronomy-specific pretrained models |

The distinction between permitted pretrained **weights** and prohibited external **datasets** matters. The stated permission does not mean that the source images used for pretraining may be downloaded as additional challenge training data. Likewise, the practicals' educational MNIST/CIFAR/BloodMNIST/Pet downloads are course examples, not additional galaxy-challenge data.

Record the identity and provenance of any checkpoint later considered. A general-purpose architecture name alone does not establish the provenance of a particular weight file. Specific edge cases need the official wording; this note does not infer permissions for unlisted methods.

## What the evaluation means

For class $c$, compute its one-versus-rest F1 and weight it by its number of **true evaluation examples** $n_c$:

$$
F1_{\mathrm{weighted}}=\sum_{c=1}^{10}\frac{n_c}{N}F1_c.
$$

Weighted F1 therefore is not accuracy and not macro F1. It gives frequent classes more influence; it does not automatically compensate rare classes with inverse-frequency weights. It is also different from class weighting inside a training loss. See [[AN2DL Practical 02 - Overfitting and Regularisation#Select a metric that answers the intended question]] and the [scikit-learn metric definition](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html).

A preparation exercise is to understand how a weighted score, per-class F1 and class support can tell different stories about the same predictions. Aggregate predictions over the whole evaluation set before computing F1. The official evaluator's exact label handling and zero-division convention still need checking.

## Recommendations in the supplied logbook

### 26/11 — Look at Your Data

The advice explicitly puts visual inspection before immediately fitting a model. It describes useful or strange observations that aggregate tables may fail to reveal. **Practical implication:** inspect representative images and unexpected examples, relating appearance to label, size/range and source metadata where available. Record what is actually observed before deciding how to handle it.

The text hints that some examples may merit special attention, but it does not establish which anomalies exist in this dataset, their number, or an authorised filtering rule. No galaxy images have been inspected in this note-production run. Connections: [[AN2DL Practical 01 - Feedforward Neural Networks#Inspect and split before fitting transformations]] and [[AN2DL Practical 06 - Convolutional Neural Networks#Keep architecture comparison and diagnostics separate]].

### 25/11 — AI Assistants

The advice encourages using assistants to learn, ask and check while retaining the ability to explain why each part of the implementation exists. **Practical implication:** maintain a decision log and be able to explain preprocessing, split design, loss, training controls and inference. Code that runs without understanding does not meet that learning objective.

This is an educational recommendation from the logbook, not a substitute for a formal AI-use policy. The Session 1 transcript also discusses presenting and explaining a solution, but current grading, discussion and submission rules need the official brief. Connections: [[AN2DL - Python Essentials]] and [[AN2DL - Deep Learning Project Workflow#15. Manage experiments and reproducibility throughout]].

The logbook also contains social/cultural links, decorative illustrations and a meme about local validation versus a public leaderboard. The latter reinforces that local and external scores can differ; it does not specify the competition's actual leaderboard protocol. These items add no technical rule and are not reproduced as study figures.

## Technical questions worth investigating

These are preparation questions, not selected solution components or claims about the unseen galaxy data.

| Question | Why it matters | Practical reference |
|---|---|---|
| What constitutes an independent example? | Related observations or duplicates can invalidate a convenient random split | [[AN2DL Practical 03 - Cross Validation and Tuning\|Session 3]], [[AN2DL Practical 04 - Timeseries Classification\|Session 4]] |
| How much support does each class have after splitting? | Rare classes make validation estimates unstable and constrain stratification | [[AN2DL Practical 02 - Overfitting and Regularisation\|Session 2]] |
| What image ranges, channels and quality issues are actually present? | A wrong scaling or channel assumption can corrupt a pipeline before learning begins | [[AN2DL Practical 06 - Convolutional Neural Networks\|Session 6]] |
| Which transformations preserve the supplied class definitions? | Orientation, cropping and colour changes must be justified for this specific taxonomy | [[AN2DL Practical 07 - Augmentation and Transfer Learning\|Session 7]] |
| How does a permitted general-purpose representation transfer? | Preprocessing, head adaptation and the freeze/fine-tune policy are separate decisions | [[AN2DL Practical 07 - Augmentation and Transfer Learning\|Session 7]] |
| How should imbalance interventions be assessed? | Loss weighting or changed sampling need evidence under the actual weighted metric and per-class diagnostics | [[AN2DL Practical 02 - Overfitting and Regularisation\|Session 2]], [[AN2DL - Deep Learning Project Workflow\|workflow]] |
| What is the memory/time cost at the actual image resolution? | Batch size, activations, AMP and experiment budget interact | [[AN2DL Practical 05 - Timeseries Forecasting\|Session 5]], [[AN2DL Practical 06 - Convolutional Neural Networks\|Session 6]] |
| Would TTA or an ensemble justify its inference cost, if allowed? | Their effectiveness must be validated as complete prediction procedures | [[AN2DL Practical 03 - Cross Validation and Tuning\|Session 3]], [[AN2DL Practical 07 - Augmentation and Transfer Learning\|Session 7]] |

The 4,328 training images describe a limited labelled pool, but independent source diversity and effective class support must be established from the delivered data. Augmentation creates related variants; it does not demonstrate that missing real-world cases have been covered.

## Information still needed from official materials

The class names/IDs, dataset structure, prediction-file schema and required ordering are not supplied here. Neither are deadlines, submission limits, leaderboard split/protocol, allowed ensemble/TTA details, exact checkpoint/data restrictions, report requirements or grading/AI-use rules. Do not fill those gaps from earlier course remarks or another year's challenge.

When the official brief arrives, reconcile its exact requirements with the table above, link each requirement to its source and retain any superseded context as such. When the data arrive, replace assumptions with inspection results. Continue adding dated logbook advice as it appears. Session 8 should enrich [[AN2DL Practical 08 - Pending Sources]] rather than being guessed from the current practicals.
