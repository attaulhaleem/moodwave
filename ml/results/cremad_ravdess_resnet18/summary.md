# ResNet-18 on CREMA-D and RAVDESS: results

Made by `ml/cremad_ravdess_resnet18_report.py` from the run files in this folder. Test speakers are never used for training or choosing the epoch.
6 labels, so chance is 16.7% UAR.

## Main variant (seed 0)

| Test set | UAR | Accuracy | Macro-F1 |
| --- | --- | --- | --- |
| CREMA-D, mean ± sd of 6 runs | 66.8 ± 0.8 | 66.6 ± 0.7 | 66.5 ± 0.6 |
| Both corpora, mean ± sd of 6 runs | 66.8 ± 1.2 | 66.5 ± 1.1 | 66.5 ± 1.0 |
| RAVDESS, 6 folds pooled (24 actors) | 65.6 | 66.4 | 65.3 |

Fold 1 trained with 2 seeds (test UAR, both corpora): seed 0 65.5, seed 1 67.5; 66.5 ± 1.4.

## Confusion matrices of the main variant (% of each true label)

CREMA-D, 6 runs added up:

| True \ predicted | neutral | happiness | sadness | anger | fear | disgust |
| --- | --- | --- | --- | --- | --- | --- |
| neutral | 77.5 | 5.2 | 6.2 | 4.4 | 3.9 | 2.8 |
| happiness | 6.9 | 58.1 | 3.0 | 16.3 | 10.7 | 4.9 |
| sadness | 8.0 | 3.0 | 62.3 | 2.4 | 13.4 | 10.9 |
| anger | 2.2 | 5.9 | 0.3 | 81.0 | 3.2 | 7.4 |
| fear | 2.4 | 9.8 | 13.2 | 7.2 | 62.6 | 4.8 |
| disgust | 4.8 | 3.8 | 9.3 | 13.4 | 9.3 | 59.5 |

RAVDESS, folds pooled:

| True \ predicted | neutral | happiness | sadness | anger | fear | disgust |
| --- | --- | --- | --- | --- | --- | --- |
| neutral | 57.3 | 10.4 | 21.9 | 3.1 | 3.1 | 4.2 |
| happiness | 9.4 | 61.8 | 5.2 | 9.4 | 8.4 | 5.8 |
| sadness | 10.9 | 10.4 | 55.2 | 4.2 | 14.1 | 5.2 |
| anger | 3.1 | 6.8 | 3.1 | 76.0 | 4.2 | 6.8 |
| fear | 3.1 | 7.8 | 15.6 | 2.6 | 67.2 | 3.6 |
| disgust | 1.6 | 1.6 | 7.8 | 9.4 | 3.6 | 76.0 |
