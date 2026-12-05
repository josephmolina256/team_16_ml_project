# Final Project Plan: Top-K Spotify Genre Classification

## Project scope

Predict `track_genre` among the K genres with the highest mean popularity, for K=5, 10, 25, and 50. The popularity ranking is computed in a discovery fold; popularity is not a primary predictor. The full 114-class task is a separate, harder task and must not be conflated with these top-K results.

**Research question:** How accurately can Spotify genre be classified among the K most popular genres using audio, structured metadata, and track/artist/album text?

## Current evidence

The complete notebook workflow is saved for K=5, 10, 25, and 50 in `results/genre_topk_sweep/`. The best CV primary model at each K is LinearSVC with combined structured and character-TF-IDF features.

The saved result tables predate the current missing-feature policy and need to be recalculated before being presented as current. The notebook now marks the four-feature all-zero signature and zero duration as missing, then imputes within each training fold.

| K | Clean tracks | Test tracks | Majority baseline | CV macro-F1 | Test accuracy | Test macro-F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 3,397 | 680 | 23.519% | 0.923 | 93.5% | 0.930 |
| 10 | 6,594 | 1,319 | 12.133% | 0.876 | 90.8% | 0.899 |
| 25 | 16,929 | 3,386 | 4.726% | 0.852 | 89.0% | 0.889 |
| 50 | 26,625 | 5,325 | 3.005% | 0.789 | 83.2% | 0.814 |

K=112 grouped CV is paused at 25/28 experiments. K=114 has no valid run under the current strict clean-support rule: `singer-songwriter` and `songwriter` have no unambiguous model-pool examples. Neither is represented as a completed result.

## Workflow and rubric alignment

### Data matrix and problem definition

- Load the local 114,000-row, 22-column Spotify dataset and audit schema, missing values, track IDs, repeated IDs, and genre labels.
- Formulate a supervised multiclass classification task with `track_genre` as the target.
- For each K, select labels by mean popularity in the isolated discovery fold. Keep popularity out of the primary predictor set.

### Data preparation and feature engineering

- Remove model-pool tracks whose IDs have conflicting labels among selected classes; deduplicate same-ID/same-label rows.
- Preserve track-ID separation between discovery, training, and test; use stratification so all selected labels occur in the test set.
- Compare audio-only, structured, text-only, and combined features. TF-IDF uses separate track, artist, and album text fields, with word and character n-gram variants.
- Review missingness, class balance, feature distributions, class-level audio patterns, and IQR outlier flags in the notebook before modeling. Treat IQR flags as candidates for investigation, not automatic grounds for deleting or clipping valid tracks.
- Mark the four-feature all-zero audio signature and zero duration as missing; median-impute them inside each training fold. Keep IQR-flagged values unless evidence shows a data-quality error.
- Keep popularity-only and popularity-augmented models as separately labeled diagnostics.

### Model building, evaluation, and optimization

- Compare Dummy majority, KNN, Decision Tree, Logistic Regression, Random Forest, Extra Trees, RBF SVC, LinearSVC, MLP, and HistGradientBoosting.
- Run five-fold `StratifiedGroupKFold` on development data, grouped by track ID. Fit all preprocessing inside pipelines.
- Use macro-F1 as the primary model-selection metric; report accuracy, balanced accuracy, weighted F1, per-class results, and confusion matrices where available.
- Tune selected candidates on development folds. Treat each K's test result as exploratory; do not choose K by repeatedly comparing test scores.

### Critical thinking and limitations

- Compare against the majority baseline for every K. Explain that class count increases as K increases and that scores across different K answer different tasks.
- Text can encode artist, album, and naming patterns. Track-disjoint evaluation does not establish performance on unseen artists; the artist-disjoint diagnostic is separate and substantially harder.
- Report the current 112-class run as incomplete and the 114-class run as unsupported by clean class support, not as model failures.
- The dataset has been explored across prior iterations; avoid claims that the test results are untouched external validation.

### Reproducibility and presentation

- `spotify_genre_classification_deprecated.ipynb` is the active parameterized notebook despite its legacy filename.
- `scripts/run_genre_topk_sweep.py` runs the full notebook for K values and saves per-cell progress plus summary CSVs. Use `--status` and `--resume` for recovery.
- `FINAL_PRESENTATION.md` is the visible slide source, `PRESENTATION_SPEAKER_NOTES.md` is the matching study guide, and `FINAL_PRESENTATION.pptx` is generated from them.
- Presentation coverage: 12 timed slides, one top-K summary backup, and one model-specific backup for each of the ten registered classifiers.

## Remaining work

1. Decide whether to resume the paused K=112 run; preserve existing cache and progress.
2. Do not run K=114 as a success-shaped experiment unless every selected class has clean support or the label-cleaning policy is explicitly revised.
3. Keep the notebook, saved sweep tables, README, and slide claims synchronized after any further run.
4. Confirm the team's final course submission and presentation status.

## Proposal-instruction cross-check

| Requirement | Status | Evidence or remaining item |
| --- | --- | --- |
| Clear project title and exactly five members | Covered | The presentation names the classification task and lists all five group members. |
| Dataset source, data type, and relevance | Covered | The Kaggle Spotify dataset contains genre labels, audio features, popularity, and text metadata used in the task. |
| Problem, methods, and preliminary steps | Covered | The question is top-K multiclass genre prediction; the plan documents discovery-fold selection, cleaning, feature sets, and grouped evaluation. |
| Team leader and task coordination | Unverified | Speaking roles are assigned, but repository documents do not identify a team leader or record leader-assigned project ownership. |
| Notebook exploration, preprocessing, models, visualizations, and analysis | Covered | The active notebook now saves EDA outputs for missingness, post-cleaning class counts, audio-feature distributions, class-level feature patterns, and IQR screening, alongside its model/evaluation analysis. |
| 20-minute presentation: introduction, dataset, plan, EDA, preparation, experiments, conclusion | Covered after slide updates | The outline totals 18 minutes plus 2-minute Q&A and includes a discovery-fold popularity chart, preprocessing, ensemble/deep-learning models, results, and an explicit conclusion. |
| Original submitted proposal and Canvas submission | Unverified | The repository contains the instructions, not the team's submitted half-page proposal PDF or proof of Canvas submission. Confirm the classification pivot and original project title against that proposal and instructor guidance. |

The instructions allow any feasible machine-learning topic; the current genre-classification task fits that scope. This check verifies alignment with the instructions document only, not with the missing submitted proposal itself.
