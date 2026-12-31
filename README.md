# Phishing URL Detection using Lexical Features: Why a 99% Accuracy Was Not Real

FoML course project · M Sai Rithik (AI25BTECH11015) · Department of Artificial Intelligence, IIT Hyderabad

- **Report:** [`results/report.pdf`](results/report.pdf)
- **Slides:** [`results/slides.pdf`](results/slides.pdf) (PowerPoint: [`results/slides.pptx`](results/slides.pptx))

## Overview

The project trains simple classifiers to tell phishing URLs from legitimate ones, using only features
computed from the URL text: lengths, character counts and so on (24 features in total).

On the PhiUSIIL dataset, logistic regression reached **98.7% accuracy (AUC 0.994)**. Investigation showed
the score was a **dataset shortcut**:
- every legitimate URL in PhiUSIIL is a bare `https://www.` homepage
- so `url_length − hostname_length = 8` on its own separates the classes
- a one-line rule built on this scores 0.997

A second dataset (Kaggle) has the opposite format bias. Each model is good on its own dataset and
**worse than random on the other** (AUC 0.40).

To remove the format bias, a **hostname-only** model was trained: scheme, `www.`, port, path and query
are all stripped. It scores lower on its own data (AUC 0.73) but transfers to other datasets.

| Test set | Full-URL LR (AUC) | Hostname LR (AUC) | Hostname GB (AUC) |
|---|---|---|---|
| Kaggle (same dataset) | 0.869 | 0.728 | 0.731 |
| PhiUSIIL (other dataset) | 0.405 | 0.789 | 0.768 |
| Mendeley (other dataset) | — | 0.988 | 0.985 |

The full-URL row trains each model on its own dataset. The hostname rows are trained on Kaggle, with
splits grouped by registered domain so the same site never appears in both train and test.

## Folder structure

```
phishing-detection/
├── README.md
├── requirements.txt          # pinned Python packages
├── feature_ext.py            # extract_features(url): the 24 lexical features
├── helper.py                 # extract_hostname(url), registered_domain(host)
├── phiusill.ipynb            # Part 1: the PhiUSIIL 99% and why it is a shortcut
├── kaggle.ipynb              # Part 2: Kaggle model, cross-dataset tests, hostname-only models
├── datasets/
│   ├── phiusiiL_phishing_url_dataset.csv   # PhiUSIIL (UCI)
│   ├── kaggle.csv                          # Phishing and legitimate URLs (Kaggle)
│   ├── mendeley_deduplicated.csv           # Mendeley, duplicate rows removed (external test)
│   └── test.csv                            # 1,000-URL sample written by kaggle.ipynb
├── results/
│   ├── results_summary.md                  # all key result tables in one page
│   ├── figures/                            # plots (PNG)
│   ├── mendeley_test_sample.csv            # copy of the external test sample
│   ├── report.pdf                          # project report (IEEE format)
│   ├── slides.pdf                          # presentation slides
│   └── slides.pptx                         # same slides as PowerPoint, with speaker notes
└── literature/                             # background papers (see below)
```

All results can be viewed without running anything: see [`results/results_summary.md`](results/results_summary.md),
or open the notebooks on GitHub, where all outputs are saved.

## How to run

Requirements: Python 3.12 (tested on 3.12.3).

```bash
git clone https://github.com/RithikBruh/phishing_detection.git
cd phishing_detection

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

jupyter notebook
```

Open the notebooks from the project root, because all paths are relative (`datasets/...`).
In each notebook, choose **Kernel › Restart & Run All**. Run them in this order:

1. **`phiusill.ipynb`**: trains logistic regression on PhiUSIIL, then shows the shortcut:
   - the format profile of each class
   - the one-line rule
   - the two-feature model
   - the drop-one-feature test
   - the cross-dataset test
2. **`kaggle.ipynb`**, in this order:
   - logistic regression and Naive Bayes on Kaggle
   - coefficient plot and drop-one-feature test
   - PhiUSIIL vs Kaggle comparison and the 2×2 cross-dataset table
   - Mendeley external test
   - path rule
   - hostname-only logistic regression and the 50/50 balancing experiment
   - external hostname tests
   - gradient boosting and the final comparison table

`kaggle.ipynb` takes a few minutes, because features are computed for about 800k URLs.

## Datasets

All three are public. They are included in `datasets/` under the file names the notebooks expect.

| File | Source | Original file |
|---|---|---|
| `phiusiiL_phishing_url_dataset.csv` | [UCI: PhiUSIIL Phishing URL Dataset](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) | `PhiUSIIL_Phishing_URL_Dataset.csv` |
| `kaggle.csv` | [Kaggle: Phishing and Legitimate URLs](https://www.kaggle.com/datasets/harisudhan411/phishing-and-legitimate-urls) | `new_data_urls.csv` |
| `mendeley_deduplicated.csv` | [Mendeley Data](https://data.mendeley.com/datasets/hx4m73v2sf/1) | `url_features_extracted1.csv`, deduplicated |

The Mendeley file was deduplicated with:

```python
import pandas as pd
pd.read_csv("url_features_extracted1.csv").drop_duplicates().to_csv("datasets/mendeley_deduplicated.csv", index=False)
```

Label conventions (handled inside the notebooks):
- PhiUSIIL: `label`, where 1 = legitimate and 0 = phishing
- Kaggle: `status`, where 1 = legitimate and 0 = phishing
- Mendeley: `ClassLabel`, where 1 = legitimate and 0 = malicious

## Methods in short

- **Features:** 24 lexical features from `feature_ext.py`, standardised with `StandardScaler`.
- **Models:**
  - logistic regression (L2, C = 1)
  - Gaussian Naive Bayes
  - `HistGradientBoostingClassifier` with balanced class weights
- **Splits:** `GroupShuffleSplit` by registered domain, so the same site is never in both train and test.
- **Metrics:** ROC-AUC, balanced accuracy, and per-class recall. Plain accuracy is misleading when the
  classes are imbalanced.
- **Shortcut checks:**
  - one-line rules
  - drop-one-feature ablation
  - format profile of each class
  - training on one dataset and testing on another

## Literature

Background papers read for the project, in `literature/`:

| File | Paper | Why it is relevant |
|---|---|---|
| `beyond_blacklists_ma2009.pdf` | Beyond Blacklists: Learning to Detect Malicious Web Sites from Suspicious URLs (KDD 2009) | Classifying URLs from lexical and host features |
| `malicious_url_detection_survey_sahoo2017.pdf` | Malicious URL Detection using Machine Learning: A Survey (arXiv 1701.07179) | Overview of URL features and models |
| `shortcut_learning_geirhos2020.pdf` | Shortcut Learning in Deep Neural Networks (arXiv 2004.07780) | Models learning easy but meaningless patterns, as with PhiUSIIL |
| `dataset_bias_torralba2011.pdf` | Unbiased Look at Dataset Bias (CVPR 2011) | Cross-dataset testing to expose dataset bias |
