---
tags:
  - an2dl/workflow
---
# AN2DL Course Workflow

Active practical collection: [[AN2DL Practical Index]]. Course configuration: [[University/Artificial Neural Networks & Deep Learning/Study Configuration|Study Configuration]]. Source review: 2026-11-26.

## Source mapping

All sources below are the supplied course materials. Sources remain in `Practical lessons/Lectures/`. The student-facing chapters are in `Practical lessons/Notes/`; crash-course references are in `Practical lessons/Supplementary/`. One note represents one session, overriding the reusable skill's normal one-note-per-slide-deck default.

| Folder | Notebook(s) and supplementary material | Speech coverage | Note |
|---|---|---|---|
| `Lecture 1/` | Feedforward Neural Networks | Supplied 20261006-named transcript: Iris inspection through evaluation and homework | [[AN2DL Practical 01 - Feedforward Neural Networks\|Practical 1]] |
| `Lecture 2/` | Overfitting and Regularisation | Supplied 20261012-named transcript; severe repeated/corrupted passages, notebook controls precision | [[AN2DL Practical 02 - Overfitting and Regularisation\|Practical 2]] |
| `Lecture 3/` | Cross Validation and Tuning; 14-page PDF | Supplied 20261013-named transcript: evaluation strategies, searches and ensemble discussion | [[AN2DL Practical 03 - Cross Validation and Tuning\|Practical 3]] |
| `Lecture 4/` | Timeseries Classification | Supplied 20261026-named transcript: grouped windows, recurrent models, clipping and tuning | [[AN2DL Practical 04 - Timeseries Classification\|Practical 4]] |
| `Lecture 5/` | Timeseries Forecasting | Supplied 20261027-named transcript: temporal setup, forecast strategies, AMP, scheduler and attention | [[AN2DL Practical 05 - Timeseries Forecasting\|Practical 5]] |
| `Lecture 6/` | CNN; Template Matching MNIST; Template Matching CIFAR-10 | Supplied 20261109-named transcript explicitly covers all three notebooks | [[AN2DL Practical 06 - Convolutional Neural Networks\|Practical 6]] |
| `Lecture 7/` | Image Augmentation and Image Retrieval; Transfer Learning and Fine-Tuning | Supplied 20261116-named transcript explicitly covers both notebooks | [[AN2DL Practical 07 - Augmentation and Transfer Learning\|Practical 7]] |
| Session 8 | No separate materials found | User reports missing transcript; notebook also absent | [[AN2DL Practical 08 - Pending Sources\|Pending note]] |
| `Crash Course/` | Python, NumPy and PyTorch Tensors | No dedicated transcripts; Python setup path names an earlier academic year | Three supplementary references linked from the index |
| `Lectures/Logbook.docx` | Dated advice on data inspection and AI-assisted learning; decorative/media content | No associated transcript needed | [[AN2DL - Galaxy Challenge Preparation]] |
| User context, 2026-11-26 | Galaxy challenge dataset counts, metric and restrictions | Official description/rules not supplied locally | [[AN2DL - Galaxy Challenge Preparation]] |

Each substantive note links the exact original source files. Notebook cell indices are zero-based. The transcript exports contain no timestamps: source references identify their actual files and discussion topics without fabricated timing. A source statement mentioned in speech can differ from the delivered notebook; the note records that distinction where it affects implementation.

## Figures, fingerprints and run artifacts

Run records live under `outputs/an2dl-practical-notes-2026-11-26/`: the original-source SHA-256 manifest, extracted notebook cells/transcripts, initial dependency outline, coverage/evidence records and final verification. Generated extraction files are not new lecture sources.

The Session 3 PDF fingerprint is `0d5e95ce216b8b62c4beb56f4c3b6530f89fad8f0d6892b8096618063317ff33`. All 14 pages were extracted and visually reviewed in contact sheets. Seven finished source-page figures cover pages 3–7, 11 and 13 under `Practical lessons/Attachments/AN2DL Practical 03/`; their export manifest records source/output fingerprints. They explain the five split policies and batch-size/learning-rate trajectories. Title/cover pages, the repeated split collage and textual tradeoff slides are handled in the page coverage record.

The notebooks have no saved raster image outputs. Their plotting/graph code is explained without claiming that training figures or experiment scores were reproduced. The five DOCX media objects were inspected: logos, decorative illustrations and a validation meme add no unique technical diagram, so they are omitted from the study-note attachments.

The source notebooks and external training datasets were not executed/downloaded for this writing run. A temporary extraction/validation environment is outside the vault. Source preservation and structural/arithmetic checks are reported in the final run verification record, not as deep-learning benchmarks.

Verification passed for the 17 created/updated Markdown files: 165 internal references, including 28 heading targets; 42 Python excerpts checked for syntax in their excerpt context; 22 tables; and all seven figure files checked for decoding, source fingerprints and physical page bounds. The 800-pixel reading proofs were also visually inspected. All 22 original source files and the pre-existing theory note are unchanged. The coverage record assigns all 695 cells across 13 notebooks, all 14 PDF pages and the seven transcripts, with the documented speech/coverage limits. These checks do not execute PyTorch training or establish benchmark accuracy.

## Important source qualifications

- Session 2's speech is substantially corrupted. Use only intelligible, notebook-supported fragments; replace/enrich from a clearer transcript later.
- Session 3's sequential 20% splits give 64/16/20, while the slide's 60/20/20 is illustrative. Random/Optuna searches request 20 trials in code, despite one markdown comparison saying 30. Per-split tests and ensemble-score claims have evaluation limitations documented in the note.
- Session 4 groups recordings by user/activity, not users. It does not establish unseen-user performance. The hidden-state-gradient plot discussed in speech is absent from the supplied notebook, whose recorded histograms concern parameter gradients. Its repeated-split ensemble has the same assessment caveat as Session 3.
- Session 5 scores scaled-variable RMSE. The final ±test-RMSE band is a descriptive error scale, not a calibrated prediction interval. Autoregression is a rollout policy; the sequence-to-sequence architecture is also autoregressive.
- Session 6 combines all three sources. The template criterion includes weight regularisation; mosaic maps omit biases. Main CNN model selection uses validation, and test-error inspection should not become an undeclared iterative tuning loop.
- Session 7's source TTA selection excludes no-TTA and its combined cell-view policy repeats the 180-degree view. EfficientNet's 128-pixel course crop differs from the published weight preset. Parameter freezing, module mode and BatchNorm statistics are distinct. A tentative spoken restriction to odd convolution kernels is not a PyTorch restriction.

## Outstanding materials and update policy

Session 8 has no notebook/transcript/slide source; preserve its stable pending filename and add the normal six-section chapter when materials arrive. Both Lecture 7 notebooks remain together. The official galaxy challenge specification, class IDs/submission format and actual data are still needed to verify the user-supplied brief. The logbook currently supplies only the dated advice extracted from the available DOCX.

Enrich existing notes when new evidence arrives rather than making duplicate transcript summaries. Recheck source fingerprints, code/shape explanations and affected links; revise the general workflow only where new material adds a supported pattern. Preserve originals and existing personal annotations. The pre-existing theory note is outside this production scope.
