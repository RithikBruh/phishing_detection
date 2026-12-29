# Results summary

All numbers below are copied from the saved outputs of the two notebooks. The full outputs can be
viewed without running anything in [`phiusill.html`](phiusill.html) and [`kaggle.html`](kaggle.html).

Notes on the setup:
- Splits are grouped by registered domain (`GroupShuffleSplit`), so no site appears in both train and test.
- LR = logistic regression, NB = Gaussian Naive Bayes, GB = histogram gradient boosting.
- AUC = ROC-AUC. A value of 0.5 means random guessing.

## Contents of this folder

| File | What it is |
|---|---|
| `phiusill.html`, `kaggle.html` | Both notebooks exported with all outputs (tables, plots, reports) |
| `figures/format_profile.png` | URL format profile of each class, PhiUSIIL vs Kaggle |
| `figures/generalisation.png` | AUC of full-URL LR, hostname LR and hostname GB on Kaggle vs PhiUSIIL |
| `figures/kaggle_lr_coefficients.png` | Absolute LR coefficients on Kaggle (top 20 features) |
| `mendeley_test_sample.csv` | 1,000-URL external test sample built by `kaggle.ipynb` |
| `report.pdf`, `slides.pdf` | Final report and presentation |

## 1. PhiUSIIL: the 99% and why it is a shortcut (`phiusill.ipynb`)

The dataset has 235,370 URLs: 134,850 legitimate and 100,520 phishing.

| Model / check | Test accuracy | Test AUC |
|---|---|---|
| LR, 24 features | 0.987 | 0.994 |
| LR, 2 features (`url_length`, `hostname_length`) | 0.997 | 0.997 |
| One-line rule: legitimate if the URL starts with `https://www.` (no learning) | 0.997 | — |
| LR on one yes/no feature: `url_length − hostname_length == 8` | 0.968 | — |

URL format of each class:

| Pattern | Legitimate | Phishing |
|---|---|---|
| Starts with `https://www.` | 100% | 2.4% |
| Nothing after the host | 100% | 40.3% |
| `url_length − hostname_length == 8` | 100% | 7.7% |

Other checks:
- **Drop-one-feature test:** dropping `hostname_length` cuts the AUC from 0.994 to 0.882. Every other
  feature costs at most 0.011.
- **Coefficients:** the largest weight goes to `count_plus` (+72). A `+` appears in only 0.17% of
  phishing URLs and never in legitimate ones. The coefficient size is not importance.
- **Testing on Kaggle:** the PhiUSIIL model scores AUC 0.341 on a 50,000-URL Kaggle sample. That is
  worse than random.

## 2. Kaggle and the cross-dataset test (`kaggle.ipynb`)

The dataset has 808,039 URLs after deduplication: 427,028 legitimate and 381,011 phishing.

| Model / check | Test accuracy | Test AUC |
|---|---|---|
| LR, 24 features | 0.787 | 0.869 |
| Gaussian NB | 0.62 | 0.812 |
| LR, 2 features | 0.690 | 0.688 |
| One-line `https://www.` rule | 0.486 | — |
| Best single feature (`path_length`) | — | 0.763 |

The PhiUSIIL shortcut does not work here, so the Kaggle score is not explained by that format pattern.

Format profile, PhiUSIIL vs Kaggle (% of each class):

| Pattern | PhiUSIIL legit | PhiUSIIL phish | Kaggle legit | Kaggle phish |
|---|---|---|---|---|
| Starts with `https://www.` | 100.0 | 2.4 | 1.9 | 5.5 |
| Has a scheme (`http`/`https`) | 100.0 | 100.0 | 8.0 | 43.8 |
| Nothing after the host | 100.0 | 40.3 | 0.1 | 34.5 |
| `url_length − hostname_length == 8` | 100.0 | 7.7 | 1.3 | 10.9 |

Cross-dataset AUC, full-URL LR:

| | Test on PhiUSIIL | Test on Kaggle |
|---|---|---|
| **Train on PhiUSIIL** | 0.994 | 0.399 |
| **Train on Kaggle** | 0.405 | 0.869 |

Further tests:
- **Path rule** ("phishing if the URL has no path"):
  - Kaggle test split: accuracy 0.709
  - PhiUSIIL: accuracy 0.311, with all 134,850 legitimate URLs wrong
- **Mendeley external test of the full-URL Kaggle model** (1,000 URLs): AUC 0.840, but legitimate
  recall is only 0.01 (3 of 382 correct).

## 3. Hostname-only models (`kaggle.ipynb`)

Only the hostname is used: scheme, `www.`, port, path and query are removed. Training is on Kaggle,
with 430,576 unique hosts (143,280 legitimate and 287,296 phishing). Hosts already in Kaggle were
removed from the external test sets.

| Test set | Hosts | LR AUC | LR bal. acc | LR legit recall | GB AUC | GB bal. acc | GB legit recall |
|---|---|---|---|---|---|---|---|
| Kaggle (same dataset) | 94,871 | 0.728 | 0.576 | 0.249 | 0.731 | 0.660 | 0.783 |
| PhiUSIIL | 208,967 | 0.789 | 0.592 | 0.281 | 0.768 | 0.711 | 0.820 |
| Mendeley | 60,847 | 0.988 | 0.637 | 0.279 | 0.985 | 0.897 | 0.820 |

Compared with the full-URL model:
- On PhiUSIIL the AUC rises from 0.405 to 0.789: the hostname-only model transfers.
- On Kaggle the AUC drops from 0.869 to 0.728: part of the original score came from the path.

### Balancing experiment

Both models are tested on the same 50/50 test set of 58,536 hosts.

| Training data | Legit recall | Phish recall | Balanced acc | AUC |
|---|---|---|---|---|
| A: imbalanced (67% phishing) | 0.249 | 0.905 | 0.577 | 0.727 |
| B: balanced 50/50 | 0.777 | 0.502 | 0.639 | 0.727 |

Balancing moves the decision threshold, so the recalls swap, but the ranking quality (AUC) does not change.
