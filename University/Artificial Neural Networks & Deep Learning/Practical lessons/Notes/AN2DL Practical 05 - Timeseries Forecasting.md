---
tags:
  - an2dl/practical
session: 5
status: source-reviewed
---
# Practical 5 — Timeseries Forecasting

[[AN2DL Practical Index|Practical index]] · Previous: [[AN2DL Practical 04 - Timeseries Classification]] · Next: [[AN2DL Practical 06 - Convolutional Neural Networks]]

Sources: [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 5/Timeseries Forecasting.ipynb|Timeseries Forecasting notebook]] and [[University/Artificial Neural Networks & Deep Learning/Practical lessons/Lectures/Lecture 5/Roberto Basla's Personal Room-20261027 1047-1 (transcribed on 26-nov-2026 17-56-01).txt|Session 5 transcript]]. Cell indices are zero-based.

## 1. Overview and objectives

Forecasting predicts future numerical values rather than a class for an observed window. The source contains five years of hourly dew point, temperature and pressure, described as 43,800 rows. From 800 observed hours, predict the next 50 hours of all three variables.

The session contrasts direct multi-step prediction, repeated short-horizon prediction, and an encoder-decoder with attention. It also introduces automatic mixed precision and validation-driven learning-rate scheduling. Its engineering lesson is to make training targets, rollout behaviour and evaluation horizon agree with the real prediction problem.

## 2. General implementation workflow

| Stage | Purpose and connection |
|---|---|
| Inspect long/short timescales | Identify yearly/daily structure and different variable scales |
| Split chronologically | Ensure evaluation asks about later observations |
| Fit training-only min-max statistics | Make variables comparable without using the future |
| Create input/target windows | Convert one long signal into supervised examples |
| Evaluate persistence/seasonal baselines | Establish what a neural model must improve upon |
| Train three strategies | Compare forecast generation under common data and metrics |
| Examine error by horizon | Reveal errors concealed by an overall average |
| Reload and assess; forecast beyond the data | Distinguish known held-out outcomes from an unobserved future |

Chronology and horizon definition are necessary. Daily seasonality, 800/50-hour windows, AMP, scheduling and attention are problem/hardware/design choices.

## 3. Detailed explanation

### Chronological splitting and supervised windows

Cell 12 reserves the last 2,850 hours for test and the preceding 2,850 for validation. Everything earlier is training. **Lecture reasoning:** training on later portions while testing earlier portions would answer a different question from forecasting a future period. Random stratified splitting from the classification sessions is inappropriate here.

The three scaling minima/maxima are computed on the training period only. The window builder in cell 15 is:

```python
starts = range(0, len(data) - window - telescope + 1, stride)
X = np.stack([data[s:s + window] for s in starts])
y = np.stack([data[s + window:s + window + telescope]
              for s in starts])
```

`telescope` is the course's term for forecast horizon. With $W=800$, $H=50$ and $F=3$, inputs are $(N,W,F)$ and targets $(N,H,F)$. Training starts a new example every five hours; validation/test start one every hour. For the stated row count, this gives 7,451 training and 2,001 validation/test windows each. These counts follow the slicing formula, not an executed training experiment.

Each partition is windowed separately, so neither an input nor its target crosses its boundary. This deliberately leaves the beginning of a held-out period as history rather than a scored target. A rolling-origin evaluation that carries already observed history across a boundary is another valid design if target information remains unavailable at prediction time. It is not what this notebook implements.

The training loader may shuffle completed windows: that changes optimisation order without changing which timestamps the model was allowed to learn from. Overlapping evaluation windows remain correlated, so their count is not the number of independent forecasting episodes.

### Baselines and the metric's units

Persistence repeats the last observed $(1,3)$ row 50 times. Seasonal naive repeats the last 24 hourly rows until all 50 positions are filled. Neither fits parameters. **Lecture explanation:** visual inspection suggests a daily cycle for temperature/dew point, so yesterday's trajectory is a meaningful benchmark. Pressure has slower structure and need not benefit in the same way.

The notebook minimises `nn.MSELoss()` and reports its square root:

$$
\mathrm{RMSE}=\sqrt{\frac{1}{NHF}\sum_{n,t,f}(y_{ntf}-\hat y_{ntf})^2}.
$$

This is an RMSE on **scaled variables**, aggregated over windows, forecast hours and channels. It is not directly degrees Celsius or hPa. Taking the square root after aggregating squared errors differs from averaging individual-window RMSE values.

**Supplementary interpretation:** to report physical-unit errors, invert each variable's training transform, $\hat y_f^{\mathrm{raw}}=\hat y_f^{\mathrm{scaled}}(\max_f-\min_f)+\min_f$, then report errors separately for temperature, dew point and pressure. Mixing their different physical units into one raw RMSE needs an explicitly chosen meaning. The original comparison and plots remain in scaled units.

### Direct forecasting: one summary, all future values

Cell 33's `RecurrentForecaster` runs an LSTM over $(B,800,3)$, selects its final hidden state $(B,256)$, then applies:

```python
self.forecaster = nn.Linear(hidden_size,
                            output_steps * output_features)
# In forward, after extracting the last hidden state:
forecast = self.forecaster(hidden[-1])
return forecast.view(-1, self.output_steps, self.output_features)
```

For direct forecasting the linear layer returns 150 numbers, reshaped to $(B,50,3)$. These are regression outputs: no class argmax or softmax belongs at this output. The encoder is recurrent; the whole 50-hour forecast is emitted at once.

The common setup is one 256-unit LSTM layer, Adam at $10^{-3}$, batch size 128, up to 400 epochs and stopping patience 50. These are the source's demonstration settings, not a universal forecasting configuration.

### AMP and a scheduler serve different purposes

Cell 26 wraps only forward/loss computation in autocast and uses a gradient scaler for backward/update:

```python
with torch.autocast(device_type=device.type,
                    enabled=device.type == 'cuda'):
    predictions = model(x)
    loss = criterion(predictions, y)
optimizer.zero_grad()
scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()
```

Autocast selects operation-appropriate precision; it does not convert the entire training state to half precision. The scaler reduces float16 gradient underflow and can skip unsafe updates when non-finite gradients are found. Both are disabled on CPU in this notebook. Benefits depend on the hardware and workload; see [PyTorch AMP](https://docs.pytorch.org/docs/stable/amp.html).

**Supplementary integration detail:** if adding Session 4's gradient clipping to a scaled backward pass, call `scaler.unscale_(optimizer)` before inspecting/clipping gradients. Otherwise the threshold applies to artificially scaled values. The supplied Session 5 loop does not include gradient clipping; the [official AMP examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html) show how to combine them.

`ReduceLROnPlateau` is separate from AMP. Its scheduler receives `val_rmse` after validation, reduces learning rate by a factor of 0.1 after its patience, and has a floor of $10^{-6}$. The source uses scheduler patience 25 and stopping patience 50, allowing smaller steps before abandoning a run. Both monitor a quantity to **minimise**, unlike classification F1. See the [scheduler contract](https://docs.pytorch.org/docs/stable/generated/torch.optim.lr_scheduler.ReduceLROnPlateau.html). Neither the scheduler nor early stopping guarantees a global optimum.

### Short forecasts become a longer autoregressive rollout

The second model has the same recurrent architecture but a ten-hour output. It is trained on $(B,800,3)\rightarrow(B,10,3)$. The 50-hour inference helper repeatedly performs:

```python
step = model(window)                  # (B, 10, 3)
steps.append(step)
window = torch.cat([window[:, step.shape[1]:], step], dim=1)
```

Dropping the oldest ten rows and appending ten predictions preserves the 800-hour input length. Five calls cover the 50-hour horizon. Later calls see earlier model errors as input; no true future values are injected during evaluation. A final slice handles horizons that are not an exact multiple of the output block.

**Lecture clarification:** autoregression describes a prediction strategy, not a mutually exclusive neural architecture. The direct model can be used in a block-autoregressive strategy, and the following sequence-to-sequence model is also autoregressive.

The source selects the ten-hour model's checkpoint using ten-hour validation RMSE, then compares its **50-hour rollout** with the other methods on common 50-hour windows. That is useful to demonstrate the strategy, but a reusable system should consider selecting with the actual deployment-horizon rollout metric too. A good short forecast need not give the best long rollout.

### Sequence-to-sequence: attention and teacher forcing

Cells 43–49 use a separate recurrent encoder and decoder. The encoder returns all 800 hidden outputs, $(B,800,256)$, plus the state that initialises the decoder. Each of the 50 decoder steps:

1. Scores encoder positions against the current decoder state using additive attention.
2. Softmaxes scores over the **800 input times**, not over output variables.
3. Computes a weighted context vector $(B,1,256)$.
4. Concatenates context with the previous three values, giving $(B,1,259)$.
5. Runs a decoder step and maps its hidden output to $(B,1,3)$.

The attention keys have shape $(B,800,64)$; the transformed decoder query broadcasts from $(B,1,64)$. The score and attention tensors are $(B,800,1)$. Concatenating 50 predictions produces $(B,50,3)$. This is recurrent additive attention, not a Transformer. The original [Bahdanau et al. paper](https://arxiv.org/abs/1409.0473) explains the motivation for reading relevant encoder positions instead of relying only on one fixed summary; the notebook adapts that mechanism to numerical forecasting.

The first decoder input is the last observed row. During training, `teacher_forcing=0.5` sometimes supplies the true value at the current step as the **next** decoder input. The source draws one scalar random decision per decoder step, shared by the batch. During validation/inference, `model(x)` receives no target and uses the default ratio 0: all feedback comes from predictions.

**Lecture reasoning:** always using truth makes training easier but differs from deployment, while always using predictions exposes the decoder to its own early mistakes. The lecturer mentions decreasing teacher forcing over training as an alternative; the code uses a fixed 0.5. That ratio is a compromise to investigate, not a proven best value. Receiving a training target for teacher forcing is not permission to use future truth during evaluation.

### Evaluate complete forecasts and label uncertainty honestly

`rmse_by_hour` reduces squared errors over windows and variables (`axis=(0,2)`), leaving one value per forecast hour. This makes accumulated rollout error and long-horizon difficulty visible even when overall RMSE is similar. Inspect per-variable traces too: an aggregate can hide a failure in one channel.

**Lecture observations:** model rankings and exact scores can change between runs; the lecturer explicitly reports that rerunning the recorded examples changed some numbers. The source comparisons motivate checking cost and the full error profile, not automatically choosing the largest model.

The final block reloads the three models, evaluates test windows, and forecasts after the dataset ends. There is no ground truth for that last future. Its shaded band is **prediction ± historical test RMSE** by horizon/channel. It is a descriptive error scale, not a calibrated prediction interval or an asserted confidence level. Turning an assessment set into an uncertainty-calibration source also changes its role; reserve appropriate data if calibrated uncertainty itself is a deliverable.

## 4. Design decisions and practical considerations

Choose lookback duration, horizon and sampling frequency together. More history increases recurrent computation and may add irrelevant context. More distant targets are usually harder, but error need not rise monotonically at every individual horizon.

A direct model avoids feeding prediction errors back; a block rollout reuses a short-horizon model; an attention decoder can revisit encoded history but adds parameters and sequential work. Compare on identical target windows and the same metric, and record wall time. A selected training checkpoint and all scaling statistics must remain coupled.

For multiple rolling evaluation origins, define exactly which observations are available at each origin and whether the model is refitted. The notebook uses fixed trained weights and later observed input windows, not a separate retraining for every forecast. Chronology is part of the experiment specification.

## 5. Reusable implementation patterns

Reuse **chronological periods → training-fitted transform → input/target windows → naive baselines → learned forecast → common-horizon evaluation → inverse transform where needed**. Keep forecasting architecture separate from rollout policy.

Record variable order, sampling interval, lookback, horizon, stride, scaler, model configuration and feedback policy with the checkpoint. AMP and scheduling can be reused outside forecasting, while daily repetition and the three weather variables are dataset-specific. See [[AN2DL - Deep Learning Project Workflow#9. Configure training and its controls]].

## 6. Key takeaways

You should be able to build leakage-conscious forecasting examples, distinguish model output shape from rollout horizon, and implement direct and block-autoregressive prediction. You should also be able to trace additive attention, restrict teacher forcing to training, use AMP/scheduling correctly, and interpret scaled errors and descriptive uncertainty bands without overstating them.
