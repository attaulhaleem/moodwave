# Web app plan

The structure and behaviour of the GUI, as built on `feature/web-app`.

## Requirements

The brief: a deployed page where anyone can record their voice, see its spectrogram and get a prediction.

| Graded in the brief | Weight | Where in the app |
|---|---|---|
| Working live demo: record → prediction | 30 % | The record button and the verdict |
| Model quality, speaker-independent evaluation | 25 % | Models section in the results; Evaluation page |
| Spectrogram / signal visualisation | 15 % | The live tape; the model's input spectrogram; pitch and loudness |
| README: method, results, who did what | 10 % | The README itself; About links to the repo |

## Design principles

- **Record first.** The record button is the one big thing on the page; everything else is quieter.
- **Nothing empty.** A panel appears only when it has something to show.
- **Answer, then detail.** One verdict first; charts follow under "Details", in sections that can be closed.
- **One model, one mark.** Each model keeps the same colour and marker in every chart.
- **Plain words.** Terms like UAR are explained where they appear.
- **Charts** are Svelte components in HTML, CSS and SVG, with no chart library; spectrograms are canvases with one colour map.

## Pages

```
┌──────────────────────────────────────────────────────────────┐
│ Moodwave                    Demo  Evaluation  About  GitHub↗ │
├──────────────────────────────────────────────────────────────┤
│  /               the demo: record → verdict → the details    │
│  /evaluation     each model and how it does on new voices    │
│  /about          pipeline, models, emotion cues, privacy     │
├──────────────────────────────────────────────────────────────┤
│ Made by Atta, Guo & Zhaofeng · 2026            Back to top ↑ │
└──────────────────────────────────────────────────────────────┘
```

- The app is called **Moodwave**. The name is the header's wordmark and is in every page title, e.g. "About · Moodwave"; the demo's title adds "Speech emotion recognition".
- The header and footer are the same bar. The header stays at the top as the page scrolls.
- The logo, a round speech bubble with a winking face, is also the favicon. It and the title link home; the current page is underlined.
- External links (GitHub, and a team member's website in the footer and on About) open in a new tab, marked ↗. GitHub has its mark before the name.
- The footer's Back to top jumps to the top of the page.
- Pages are prerendered static HTML. `GET /models` runs once per visit, and the pages share it.
- Every page works down to a 320 px phone. Rows wrap instead of overflowing; wide tables and the confusion matrix scroll sideways on their own.
- While it is pending, one quiet line under the header says "Waking up the server… up to a minute". If it fails: "Can't reach the server. **Retry**".

## The app `/`

### Before the first take

```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│                      How do you sound?                       │
│      Say anything with feeling, and Moodwave will guess      │
│                  the emotion in your voice.                  │
│                       Need an idea? ↻                        │
│                     Try sounding angry 😡                    │
│             "I told you not to touch my things!"             │
│                                                              │
│                            ( ● )                             │
│                   Record · or press Space                    │
│                       or upload a file                       │
│                                                              │
│       Language  (English) (German) (All languages)           │
│       Models  (● CNN) (■ ResNet-18) (◆ Dilated CNN)          │
└──────────────────────────────────────────────────────────────┘
```

- The languages and models are always in view, as pills that toggle: a chosen one has a dark outline. Hovering a model shows its facts (from scratch or transfer, UAR).
- Default: the browser's language if a model supports it, else the first; all its models chosen.
- The intro says what the app does. "Say anything" and "Need an idea?" make the sentence a suggestion, not a script.
- ↻ sits beside "Need an idea?", which never changes, so it stays put while the sentence changes.
- The suggested sentences are in the chosen language, one per emotion, each written to invite it. They keep to the emotions the chosen models know; ↻ shows another.
- On a touch screen, the button says only "Record": there is no Space key to press.

### Recording

```
│                            ( ■ )                             │
│                     Stop · 4.2 s of 10 s                     │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │▓▓▒░▓▓▓▒▒▓▓▓▒░                                            │ │
│ └──────────────────────────────────────────────────────────┘ │
│  0 s             3 s ✓                                  10 s │
```

- The ring around the button follows the voice's loudness.
- **The tape:** a spectrogram (0–8 kHz) that grows from left to right as you speak, across a fixed 10-s width. The 3-s mark ticks once there is enough speech.
- Recording stops itself at 10 s, and the take is sent as soon as it stops.
- The take has no holes: a short run of pure digital silence (up to 0.2 s) is the browser filling in when its audio thread runs short, not sound, so it is skipped. Longer silence, as from a muted microphone, is kept. The audio runs at the browser's own rate, which makes that rarer.

### After a take

The intro shrinks to one line, so the button, tape and verdict fit on one screen.

```
┌──────────────────────────────────────────────────────────────┐
│ How do you sound?              ( ● ) Record again · Space    │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │▓▓▒░[▓▓▓▒▒▓▓▓▒▓▓]░░                                ▶ 0:04 │ │
│ └──────────────────────────────────────────────────────────┘ │
│                                                              │
│   😡 Anger                                                   │
│   All 3 models agree                                         │
│                                                              │
│   All emotions                                               │
│   Anger       ████████▓▓▓▓▓▓▒▒▒▒▒▒▒ 61 %                     │
│   Happiness   ███▓▓▓▒▒ 17 %                                  │
│   Neutral     ██▓▒ 9 %                                       │
│   ● CNN (RAVDESS)  ■ ResNet-18 (RAVDESS)  ◆ Dilated CNN      │
│                                                              │
│   Details                                                    │
│   Spectrogram                                              ˄ │
│   What the models heard, from 0.4 s to 3.4 s                 │
│   (spectrogram)                                              │
│   ────────────────────────────────────────────────────────   │
│   Pitch and loudness                                       ˅ │
│   How high and how strongly you spoke                        │
│   ────────────────────────────────────────────────────────   │
│   Models                                                   ˅ │
│   Each model's answer, and how far to trust it               │
└──────────────────────────────────────────────────────────────┘
```

- **Verdict:** the emotion most models put first; a tie goes to the higher average probability. If they disagree: "2 of 3 models · 1 hears fear". With one model: its emotion and probability. A face for the emotion stands beside it.
- **Bars:** "All emotions": one row per emotion, its bar the models' average. Each colour is one model's part of it (its probability over the number of models); hover a part for that model's own probability. The longest bar fills the row. A model that doesn't know an emotion has no part in its row.
- `[ ]` on the tape outlines what the models heard, and the rest of the take fades. It comes from `window_s` in each prediction.
- Changing the models after a take shows **Analyse again**: it reuses the take.
- The verdict is announced to screen readers.

### Details

Three sections under the verdict, each a title and a one-line summary. All start open; a round ˄ button closes one. A closed section draws nothing.

| Section | Shows | From |
|---|---|---|
| Spectrogram | 3 s × 64 mel bands, time and Hz axes, dB colour bar, hover readout (time · Hz · dB) | `spectrogram` in `POST /predict`; dB = value × `std` + `mean` |
| Pitch and loudness | Pitch (Hz) and loudness (dB) over the take; median pitch, pitch range, speaking time. One line on how the verdict's emotion usually sounds, e.g. "Anger: loud, fast, high and varied pitch" | Computed in the browser from the take, for display only |
| Models | Per model: its facts, its top 3 emotions, "When it says anger, it is right 64 % of the time on voices it never heard. Otherwise, the voice was most often fear.", and a UAR bar with a dashed tick at chance | Predictions and manifest metrics |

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
│ Evaluation                                                   │
│ Each model was tested on voices it never heard in training.  │
│ Click a model's name to see its details below.               │
│                                                              │
│ Model  Training  Languages  Emotions  UAR  Accuracy  Macro-F1│
│ CNN (RAVDESS)   …one row per model; names underlined as links│
│                                                              │
│ The main score is UAR, unweighted average recall: …          │
│ UAR by language                               ¦ Random guess │
│                               0 %       50 %       100 %     │
│ English                                                      │
│ ● CNN (RAVDESS)               ▇▇▇▇▇¦▇▇▇▇▇▇░░░░░░░░   61 %    │
│ ◆ ResNet-18 (RAVDESS)         ▇▇▇▇▇¦▇▇▇▇░░░░░░░░░░   55 %    │
│                                                              │
│ ● CNN (RAVDESS)                                              │
│   How it was tested · N test speakers                        │
│   UAR 61 %  Accuracy 64 %  Macro-F1 59 %  Random guess 13 %  │
│   Confusion matrix: heatmap, rows add up to 1                │
└──────────────────────────────────────────────────────────────┘
```

- The table of every model comes first. A model's name looks like a link; a click shows its details below and scrolls to them if they are out of sight. The chosen row is marked by a bar at its left edge and a bold name; rows are not tinted, so it can't be mistaken for striping.
- The table fits the page; corpora are in each model's details.
- UAR is explained once, in plain words: "the share of clips a model got right for each emotion, averaged over its emotions". The chart's key names the dashed mark on each bar: "Random guess".
- Bars are grouped by language, best first; a missing metric shows "–".
- The heatmap's outlined diagonal is each emotion's hit rate, so it needs no separate recall chart. Hovering a cell reads out the counts.

## About `/about`

```
(Your voice) → (16 kHz mono) → (Middle 3 s) → (64 × 301) → (CNN) → (Verdict)
```

- **Pipeline:** the steps above, then one numbered line on each.
- **Models:** the server's models, grouped by training: from scratch, transfer learning, other.
- **Testing:** no speaker is in both the training and the test data. UAR (unweighted average recall) is named in full.
- **Emotions:** a table of each emotion and how the voice tends to change.
- **Limits:** acted speech, microphones and rooms, accents; the server sleeps when idle.
- **Privacy:** audio is analysed in memory and never stored; ask before recording someone; never use it to make decisions about people.
- **Team:** who made it and when, and a link to the code on GitHub.

## Components

```
src/app.css                   colours, type and buttons for the whole site
src/routes/
  +layout.svelte              header, footer, server status; GET /models once
  +page.svelte                the app: record, take, verdict, details
  evaluation/+page.svelte     the models' test results: table, UAR chart, one model's report
  about/+page.svelte
src/lib/
  api.ts                      GET /models, POST /predict, and their types
  models.svelte.ts            the server's models, shared; each model's colour and marker
  session.svelte.ts           the take: recording, upload, analysis, messages
  audio/                      microphone, capture worklet, WAV, decoding uploads, Sound
  analysis/                   FFT, mel scale, spectrogram columns, loudness, pitch, voice summary
  charts/                     Marker, EmotionBars, Spectrogram, LineChart, ScoreBar, UarChart,
                              ConfusionMatrix, colormap
  components/                 ExternalLink, GitHubMark, Team, RecordButton, UploadButton, FileDrop,
                              SentencePrompt, Tape, TakePlayer, ModelSettings, ServerStatus,
                              Verdict, Expander, Details, PitchLoudness, ModelNotes, ModelTable,
                              ModelReport
  verdict.ts, metrics.ts,     the logic behind the charts, each with unit tests
  inputs.ts, languages.ts,
  modelFacts.ts, format.ts
  emotions.ts, sentences.ts,  fixed text and links
  site.ts
```

## Changes outside the frontend

| Change | Needed for | Note |
|---|---|---|
| Optional manifest fields: `training` (`scratch` or `transfer`), `accuracy`, `macro_f1`, `confusion` (counts, true × predicted, in label order), `evaluation` (text), `test_speakers` | Details, Evaluation page | Done: documented in `docs/pipeline.md` §5 and checked by `check_manifest`; at startup, a malformed one is left out with a warning. `GET /models` passes them through. |
| Each prediction gives `window_s: [start, end]`, where its input sits in the take, in seconds | `[ ]` on the tape | Done: `input_window` in `core.features` shares its cut points with `trim_silence` and `fix_length`, so the model input is unchanged. A test checks the window makes exactly the model input. |

## Nice-to-haves

- **Example files:** one per emotion, from held-out speakers; the results show the true emotion too. Check each corpus's licence.
- **Compare takes:** say the same sentence two ways, and see the verdicts and pitch contours side by side.
- **Target emotion:** choose the emotion to act before recording; the results mark which models got it.
- **Stop on silence:** recording stops by itself after about 1.5 s of quiet following speech.
- **Estimated laryngogram:** only if time allows.

## Steps

All on `feature/web-app`, one commit per step, one pull request. Every step is built.

1. Routes and layout: header, footer, three pages, shared `GET /models`, server status line.
2. The app's skeleton: before, recording and after a take, with every message; today's components inside.
3. Model settings: summary line and panel; default language from the browser.
4. Record button: level ring, Space key, timer; suggested sentences.
5. `analysis/` and the tape: the live, growing spectrogram.
6. Upload a file: picker and drag-and-drop, decoded in the browser for the tape.
7. Verdict and dot plot; Analyse again.
8. Look closer: the tabs, and the spectrogram with axes, colour bar and hover readout.
9. Look closer: pitch and loudness.
10. Manifest metrics (pipeline rules, `check_manifest`, dummy model), then the Models tab.
11. Evaluation page.
12. How it works page.
13. `window_s` in predictions, shown on the tape.
14. Styling.
15. Review: settings always shown, stacked bars, a face by the verdict; About replaces How it works; "Details" sections replace the Look closer tabs; a sentence per emotion; a second dummy model, in German and English; a fixed header, a logo, a GitHub mark, Back to top, and a link to a team member's website; checked on phones down to 320 px; a winking logo and the name Moodwave; the Evaluation page leads with its table; all Details sections start open; short About headings.

Nice-to-haves after that, if time allows.
