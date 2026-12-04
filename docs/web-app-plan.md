# Web app plan

The structure and behaviour of the GUI. Styling comes last.

## Requirements

The brief: a deployed page where anyone can record their voice, see its spectrogram and get a prediction.

| Graded in the brief | Weight | Where in the app |
|---|---|---|
| Working live demo: record → prediction | 30 % | The record button and the verdict |
| Model quality, speaker-independent evaluation | 25 % | Models tab in the results; Evaluation page |
| Spectrogram / signal visualisation | 15 % | The live tape; the model's input spectrogram; pitch and loudness |
| README: method, results, who did what | 10 % | Linked from How it works |

## Design principles

- **Record first.** The record button is the one big thing on the page; everything else is quieter.
- **Nothing empty.** A panel appears only when it has something to show.
- **Answer, then detail.** One verdict first; charts wait under "Look closer", one at a time.
- **One model, one mark.** Each model keeps the same colour and marker in every chart.
- **Plain words.** Terms like UAR are explained where they appear.
- **Charts** are SVG drawn by Svelte components, with no chart library; spectrograms are canvases with one colour map.

## Pages

```
┌──────────────────────────────────────────────────────────────┐
│ Voice Emotion Recognition      Evaluation   How it works   ⌥ │
├──────────────────────────────────────────────────────────────┤
│  /               the app: record → verdict → look closer     │
│  /evaluation     how well each model does on unseen speakers │
│  /how-it-works   pipeline, models, emotion cues, privacy     │
├──────────────────────────────────────────────────────────────┤
│ Recordings are analysed and never stored.                    │
└──────────────────────────────────────────────────────────────┘
```

- The title links home; ⌥ is the repo link.
- Pages are prerendered static HTML. `GET /models` runs once per visit, and the pages share it.
- While it is pending, one quiet line under the header says "Waking up the server… up to a minute". If it fails: "Can't reach the server. **Retry**".

## The app `/`

### Before the first take

```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│                      How do you sound?                       │
│     Say one short sentence with feeling, about 3 seconds.    │
│          Try: "The train leaves at nine."   ↻ another        │
│                                                              │
│                            ( ● )                             │
│                   Record · or press Space                    │
│                       or upload a file                       │
│                                                              │
│          Listening with 3 English models · change            │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

- **change** opens a small panel: the languages, and one checkbox per model (name, from scratch or transfer, UAR).
- Default: the browser's language if a model supports it, else the first; all its models chosen.
- The suggested sentences are in the chosen language, and each one works in any emotion.

### Recording

```
│                            ( ■ )                             │
│                      Stop · 4.2 of 10 s                      │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │▓▓▒░▓▓▓▒▒▓▓▓▒░                                            │ │
│ └──────────────────────────────────────────────────────────┘ │
│  0 s             3 s ✓                                  10 s │
```

- The ring around the button follows the voice's loudness.
- **The tape:** a spectrogram (0–8 kHz) that grows from left to right as you speak, across a fixed 10-s width. The 3-s mark ticks once there is enough speech.
- Recording stops itself at 10 s, and the take is sent as soon as it stops.

### After a take

The intro shrinks to one line, so the button, tape and verdict fit on one screen.

```
┌──────────────────────────────────────────────────────────────┐
│ How do you sound?              ( ● ) Record again · Space    │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │▓▓▒░[▓▓▓▒▒▓▓▓▒▓▓]░░                                ▶ 0:04 │ │
│ └──────────────────────────────────────────────────────────┘ │
│                                                              │
│   ANGER                                                      │
│   3 of 3 models agree                                        │
│                                                              │
│   How each model heard you    0 %        50 %        100 %   │
│   anger                        ·      ○       ●  ◆           │
│   happiness                   ◆○●                            │
│   neutral                     ●◆○                            │
│   sadness                     ○●◆                            │
│   ● CNN, from scratch  ○ ResNet-18, transfer  ◆ Dilated CNN  │
│                                                              │
│   Look closer   [Spectrogram]  [Pitch & loudness]  [Models]  │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ one view at a time (table below)                         │ │
│ └──────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

- **Verdict:** the emotion most models put first; a tie goes to the higher average probability. If they disagree: "Mixed: anger (2), fear (1)". With one model: its emotion and probability.
- **Dot plot:** one row per emotion, one mark per model at its probability; hover a mark for the exact value. A model that doesn't know an emotion has no mark in its row.
- `[ ]` on the tape marks the 3 s the models heard (optional, step 13).
- Changing the models after a take shows **Analyse again**: it reuses the take.
- The verdict is announced to screen readers.

### Look closer

| Tab | Shows | From |
|---|---|---|
| Spectrogram | What the models heard: 3 s × 64 mel bands, time and Hz axes, dB colour bar, hover readout (time · Hz · dB) | `spectrogram` in `POST /predict`; dB = value × `std` + `mean` |
| Pitch & loudness | Pitch (Hz) and loudness (dB) over the take; median pitch, pitch range, speaking time. One line on how the verdict's emotion usually sounds, e.g. "Anger: loud, fast, high and varied pitch" | Computed in the browser from the take, for display only |
| Models | Per model: its top 3 emotions; "When it says anger, it is right 64 % of the time on unseen voices"; UAR vs chance | Predictions and manifest metrics |

### Messages

Each is shown next to the control it concerns.

| When | Message |
|---|---|
| Server waking | Waking up the server… up to a minute. |
| Server unreachable | Can't reach the server. **Retry** |
| No models | The server has no models loaded. |
| No model chosen | Choose at least one model to record. |
| Microphone blocked | Microphone access is blocked. Allow it in the browser, or upload a file. |
| No microphone | No microphone was found. Upload a file instead. |
| Browser processing left on | This browser kept its noise suppression on, which can make the results less reliable. |
| API error | The server's own message, e.g. "The audio is 12.3 s; the limit is 10 s." |

## Evaluation `/evaluation`

```
┌──────────────────────────────────────────────────────────────┐
│ How well do the models work?                                 │
│ Every number comes from speakers the models never heard.     │
│                                                              │
│ UAR      CNN (RAVDESS)        ▇▇▇▇▇▇▇▇▇▇▇▇ 61 %              │
│          ResNet-18 (RAVDESS)  ▇▇▇▇▇▇▇▇▇▇ 55 %                │
│                               ¦ chance 13 %                  │
│                                                              │
│ Model            Training  Language  Corpora  Emotions  UAR  │
│ CNN (RAVDESS)    scratch   English   ravdess  8         61 % │
│ ResNet-18 (RAV…) transfer  English   ravdess  8         55 % │
│                                                              │
│ ▾ CNN (RAVDESS)                       (click a row or bar)   │
│   Tested with: leave-speakers-out, 5 folds, 24 speakers      │
│   Accuracy 63 % · macro-F1 0.60                              │
│   Confusion matrix (heatmap, row %)  ·  recall per emotion   │
└──────────────────────────────────────────────────────────────┘
```

- UAR is explained once: "the average of each emotion's hit rate, so rare emotions count as much as common ones".
- Bars are grouped by language; a missing metric shows "–".

## How it works `/how-it-works`

```
( ● ) → 16 kHz mono → trim silence, middle 3 s → log-mel 64 × 301 → CNN → anger 72 %
```

- **Pipeline:** the steps above, each with a small figure and a one-line caption.
- **The models:** from scratch, transfer learning (ResNet-18), any others.
- **Honest testing:** no speaker is in both the training and the test data.
- **Emotion cues:** each emotion and how the voice tends to change.
- **Privacy and ethics:** audio is analysed in memory and never stored; ask before recording someone.
- **Limits:** acted speech, microphones and rooms, accents; the server sleeps when idle.
- **Team:** names; links to the README (who did what) and the repo.

## Components

```
src/routes/
  +layout.svelte              header, footer, server status
  +page.svelte                the app: holds the choice of models, the take, the predictions
  evaluation/+page.svelte
  how-it-works/+page.svelte
src/lib/
  models.svelte.ts            new: GET /models once, shared; each model's colour and marker
  analysis.ts                 new: spectrogram columns, loudness, pitch (live and for uploads)
  sentences.ts                new: suggested sentences per language
  api.ts, wav.ts,             exist
  capture-worklet.ts
  microphone.ts               exists → also hands each block of samples to the page
  ServerStatus.svelte         new
  ModelSettings.svelte        replaces ModelPicker: summary line + panel
  RecordButton.svelte         replaces Recorder: button, level ring, Space key
  Tape.svelte                 new
  Verdict.svelte              new
  DotPlot.svelte              new
  LookCloser.svelte           new: the three tabs
  Spectrogram.svelte          exists → axes, colour bar, hover readout
  PitchLoudness.svelte        new
  ModelNotes.svelte           new: the Models tab
  UarChart.svelte             new (Evaluation)
  ConfusionMatrix.svelte      new (Evaluation)
```

`Results.svelte` goes; `Verdict`, `DotPlot` and `LookCloser` replace it.

## Changes outside the frontend

| Change | Needed for | Note |
|---|---|---|
| Optional manifest fields: `training` (`scratch` or `transfer`), `accuracy`, `macro_f1`, `confusion` (counts, true × predicted, in label order), `evaluation` (text), `test_speakers` | Models tab, Evaluation page | Document in `docs/pipeline.md` §5; check types in `check_manifest`. `GET /models` already passes extra fields through. |
| *Optional:* each prediction gives `window_s: [start, end]`, where its 3 s sit in the take | `[ ]` on the tape | Small change to `core.features` with the same outputs: needs team agreement |

## Nice-to-haves

- **Example files:** one per emotion, from held-out speakers; the results show the true emotion too. Check each corpus's licence.
- **Compare takes:** say the same sentence two ways, and see the verdicts and pitch contours side by side.
- **Target emotion:** choose the emotion to act before recording; the results mark which models got it.
- **Stop on silence:** recording stops by itself after about 1.5 s of quiet following speech.
- **Estimated laryngogram:** only if time allows.

## Steps

All on `feature/web-app`, one commit per step, one pull request at the end.

1. Routes and layout: header, footer, three pages, shared `GET /models`, server status line.
2. The app's skeleton: before, recording and after a take, with every message; today's components inside.
3. Model settings: summary line and panel; default language from the browser.
4. Record button: level ring, Space key, timer; suggested sentences.
5. `analysis.ts` and the tape: the live, growing spectrogram.
6. Upload a file: picker and drag-and-drop, decoded in the browser for the tape.
7. Verdict and dot plot; Analyse again.
8. Look closer: the tabs, and the spectrogram with axes, colour bar and hover readout.
9. Look closer: pitch and loudness.
10. Manifest metrics (pipeline rules, `check_manifest`, dummy model), then the Models tab.
11. Evaluation page.
12. How it works page.
13. *Optional:* `window_s` in predictions, shown on the tape.
14. Styling.

Nice-to-haves after that, if time allows.
