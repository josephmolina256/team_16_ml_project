# Spotify Genre Classification Across Top-K Popularity-Ranked Genres

## Project status

The active task is **multiclass genre classification**. For each requested K, the workflow selects the K genres with the highest mean popularity in a discovery fold, then predicts `track_genre` using audio, structured, and text features. Popularity helps choose the label set; it is excluded from the primary model inputs and appears only in a clearly separated diagnostic.

The active notebook is `spotify_genre_classification_deprecated.ipynb` (legacy filename). It exposes `TOP_K` and the full workflow is repeated by `scripts/run_genre_topk_sweep.py`.

## Results so far

The complete notebook workflow has finished for K=5, 10, 25, and 50. The best development-CV primary result at each K was LinearSVC with combined structured and character-TF-IDF features. Test scores are exploratory and should not be used to select K; each K has a different cleaned, stratified test split.

**Recalculation pending:** the notebook now treats an all-zero `danceability`/`speechiness`/`tempo`/`valence` signature and zero duration as missing, then imputes within training folds. The table below reflects the previous preprocessing version until K=5/10/25/50 are rerun.

| K genres | Clean tracks | Test tracks | Majority baseline | Best CV macro-F1 | Test accuracy | Test macro-F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 3,397 | 680 | 23.519% | 0.923 | 93.5% | 0.930 |
| 10 | 6,594 | 1,319 | 12.133% | 0.876 | 90.8% | 0.899 |
| 25 | 16,929 | 3,386 | 4.726% | 0.852 | 89.0% | 0.889 |
| 50 | 26,625 | 5,325 | 3.005% | 0.789 | 83.2% | 0.814 |

These are not results for the full 114-genre task. K=112 grouped-CV is paused at 25 of 28 tasks; it has no completed final test comparison. K=114 is unsupported by the current strict ambiguity-removal protocol because two genres have no clean model-pool examples. Check progress with `python scripts/run_genre_topk_sweep.py --status`.

## Data and evaluation

The [Kaggle Spotify Tracks Dataset](https://www.kaggle.com/datasets/yashdev01/spotify-tracks-dataset/data) contains 114,000 rows, 22 columns, and 114 source genre labels. The class ranking is calculated on a separate track-ID-grouped discovery fold. In the model pool, tracks with conflicting selected-genre labels are removed and repeated same-label track IDs are collapsed to one example. A stratified 80/20 split follows cleaning, and five-fold `StratifiedGroupKFold` is used for model comparisons.

Text nulls become empty strings. Rows with the four-feature all-zero audio signature and zero-duration values are marked missing; numeric median imputation is fitted inside each CV pipeline. IQR screening is used to investigate possible outliers, not to automatically clip valid audio-feature extremes.

Macro-F1 is the primary comparison metric; accuracy, balanced accuracy, weighted F1, and per-class results provide additional context. The same dataset has been examined in earlier iterations, so results are exploratory rather than an untouched external benchmark. A track-disjoint split can include familiar artists: for K=5, the artist-disjoint diagnostic was substantially lower and had uneven folds. Do not claim generalization to unseen artists from the main test score.

## Features and models

The notebook compares an audio-only baseline; structured inputs (audio plus `explicit`, `key`, `mode`, and `time_signature`); separate and combined text features (`track_name`, `artists`, `album_name`) using word and character TF-IDF; and combined structured/text features. Popularity-only and popularity-augmented models are diagnostics, not the primary result.

The model registry includes Dummy majority, KNN, Decision Tree, Logistic Regression, Random Forest, Extra Trees, RBF SVC, LinearSVC, MLP, and HistGradientBoosting. KNN, Decision Tree, Logistic Regression, and Random Forest are included as the required core classifiers.

## Setup and run

Create the Conda environment and install the minimal requirements:

```bash
conda create -n spotify-ml python=3.11
conda activate spotify-ml
pip install -r requirements.txt
```

In VS Code, open `spotify_genre_classification_deprecated.ipynb`, choose the `spotify-ml` kernel, set `TOP_K`, and run all cells. For the repeatable sweep and saved progress:

```bash
python scripts/run_genre_topk_sweep.py --status
python scripts/run_genre_topk_sweep.py --resume
```

The runner defaults to K=5, 10, 25, 50, and 112. It saves results and per-cell progress under `results/genre_topk_sweep/`; K=114 cannot complete unless every selected genre has clean support.

Rebuild the PowerPoint from its Markdown source:

```bash
python scripts/build_presentation.py
```

## Repository guide

| Path | Purpose |
| --- | --- |
| `spotify_genre_classification_deprecated.ipynb` | Active, parameterized classification notebook |
| `scripts/run_genre_topk_sweep.py` | Full-notebook K sweep, progress, and resumability |
| `results/genre_topk_sweep/` | Per-K CV, tuning, test, artist diagnostic, and progress tables |
| `FINAL_PRESENTATION.md` | Classification slide outline and visible-text source |
| `FINAL_PRESENTATION.pptx` | Generated classification presentation |
| `PRESENTATION_SPEAKER_NOTES.md` | Speaker notes and study guide |
| `FINAL_PROJECT_PLAN.md` | Active classification plan and rubric evidence |
| `CLASSIFICATION_PIVOT_PLAN.md` | Design rationale and detailed classification findings |
| `spotify_model_training.ipynb` | Earlier popularity-regression experiment, not the active task |
| `scripts/build_presentation.py` | Builds the PowerPoint from Markdown and notebook figures |

## Rubric and proposal handoff

The active notebook documents the data matrix, target and task definition, EDA, label and duplicate policy, feature engineering, grouped evaluation, model comparison, tuning, results, and limitations. The project is classification, so explain class-selection and class-balance choices rather than regression error metrics. The locally available course rubric and proposal instructions should be checked against the submission requirements; the submitted proposal remains authoritative.

## Presentation handoff

The 20-minute outline allocates 18 minutes to the talk and 2 minutes to Q&A. All five group members have speaking roles, and the deck includes one untimed model reference slide for each of the ten registered classifiers. Confirm the team's final submission/presentation status before reusing the dated material.
