# Genre Classification Pivot Plan

**Status:** The parameterized notebook and complete K=5, 10, 25, and 50
sweeps have run. K=112 is paused at 25/28 grouped-CV tasks; K=114 has no
clean-model-pool support for two labels and is not reported as completed.
`README.md` and `FINAL_PRESENTATION.md` contain the current result summary.

## Goal

Rework the deprecated 114-class genre experiment into a modular top-K
classification study for K=5, 10, 25, and 50. The aim is to predict `track_genre`
within the K labels ranked by mean popularity on a separate discovery fold.
The earlier 11.1% accuracy / 0.112 macro-F1 KNN result used all 114 genres and
is not directly comparable to these smaller tasks. No accuracy improvement is
guaranteed; report each K's majority baseline and feature/model combination.

Use a training-only model-selection process, keep an untouched grouped test
partition, and make each feature set and classifier independently runnable.
The notebook should report skipped/unimplemented models explicitly rather than
failing the full run, while real fitting errors should remain visible.

## Dataset exploration

The local `data/spotify-tracks-dataset.csv` has 114,000 rows, 22 columns, and
1,000 source rows for each of 114 `track_genre` labels. Preliminary ranking by
mean `popularity` over the full file gives:

| Candidate genre | Mean popularity |
|---|---:|
| pop-film | 59.283 |
| k-pop | 56.896 |
| chill | 53.651 |
| sad | 52.379 |
| grunge | 49.594 |

These are exploratory full-file candidate classes only. The current workflow
reselects labels on its separate discovery fold, not from these full-file
means. Counts below describe the candidate audit, not the current per-K split.

The five candidate classes contain 5,000 rows but only 4,625 unique
`track_id`s. Within those five labels, 371 IDs have conflicting genre labels
(742 rows). Removing those IDs and collapsing repeated rows with the same ID
and label leaves 4,254 unique examples:

| Genre | Clean candidate examples |
|---|---:|
| chill | 725 |
| grunge | 999 |
| k-pop | 902 |
| pop-film | 902 |
| sad | 726 |

This makes the majority-class accuracy baseline 23.5%; uniform guessing would
be 20%. Counts will change if the top five are recomputed from training data.
Across the full dataset, 16,299 IDs occur under multiple genres; 1,300 IDs in
the current five-class candidate set also appear under another genre in the
full 114-class data. Repeated IDs share identical values for the ten current
audio features, so a row-random split could leak the same track across train
and test.

Other useful columns are the ten audio features, `explicit`, `key`, `mode`,
`time_signature`, and the text fields `track_name`, `artists`, and
`album_name`. Each of the three text fields has one missing value; their
cardinalities are high (about 31k artists, 47k albums, and 74k track names).
Drop `Unnamed: 0`, `Unnamed: 0.1`, and `track_id` from predictors. Because popularity defines the candidate-class ranking, exclude row-level
`popularity` from the primary audio/text comparisons. Include it only as a
separately labeled popularity-assisted ablation, so its contribution is
transparent and is not mistaken for audio/text genre recognition.

## Recommended data and evaluation design

1. Make a track-ID-grouped discovery fold separate from the model pool. Rank
   genres by mean popularity on discovery data and select the top K classes
   with clean model-pool support.
2. In the model pool, remove IDs assigned to conflicting selected labels and
   collapse repeated same-ID/same-label rows. Never resolve a conflict by
   arbitrarily choosing one genre.
3. Make an 80/20 stratified train/test split after cleaning; each test split is
   specific to its K. Assert track-ID disjointness and that every selected
   class appears.
4. Use five-fold `StratifiedGroupKFold` on training data for comparisons and
   tuning, grouped on `track_id`. Keep vectorizers, imputers, scalers, and
   feature selection inside pipelines.
5. Select models and settings with development CV. Treat the repeated per-K
   test comparisons as exploratory, not as a way to select K.

Because text can identify artists or albums, the primary split estimates
performance on new tracks, including tracks by familiar artists. Add an
artist-disjoint robustness check if the intended claim is performance on
unseen artists; present it separately because it is a harder, different
generalization question.

## Feature engineering experiments

Keep the experiments staged so the team can identify what helps:

| Feature set | Contents |
|---|---|
| A. Audio baseline | The existing ten audio features. |
| B. Structured | Audio features plus `explicit`, `key`, `mode`, and `time_signature`; encode categorical fields with one-hot encoding and scale numeric fields when needed. |
| C. Text-only | Separate TF-IDF blocks for track name, artist string, and album name. |
| D. Combined | Structured features plus the text blocks. |
| E. Engineered ablations | Compare `log1p(duration_ms)` with raw duration; optionally add degree-2 audio-feature interactions for linear models. |
| F. Popularity-assisted diagnostic | Compare popularity-only and popularity-augmented predictors, clearly separated from the primary results. |

For text, start with word unigram/bigram TF-IDF, then compare character
n-grams for spelling, punctuation, and stylized titles. Tune vocabulary limits
and document-frequency thresholds using development CV only. Convert missing
text to an empty string in the pipeline. Compare track-name-only, artist-only,
album-only, and combined text before retaining all text sources; this will show
whether gains come from musical clues or identity memorization.

## Classifier lineup

Include the required KNN, Decision Tree, Logistic Regression, and Random
Forest models, plus stronger candidates in stages:

| Model | Initial feature compatibility / purpose |
|---|---|
| `DummyClassifier` | Majority and stratified baselines. |
| KNN | Scaled structured features; optional sparse-text experiment if runtime permits. |
| Decision Tree | Structured features; interpretable baseline. |
| Logistic Regression | Structured, text, and combined sparse features. |
| Random Forest / Extra Trees | Nonlinear ensemble on structured features. |
| RBF SVC / LinearSVC | RBF on structured features; linear SVM is a strong sparse-text candidate. |
| HistGradientBoostingClassifier | Structured numeric/categorical encoding only; not the sparse TF-IDF path. |
| MLPClassifier | Structured and, with a bounded vocabulary, combined features; monitor runtime and overfitting. |

Only add external boosting packages (such as XGBoost or CatBoost) or a stacking
ensemble after the scikit-learn comparisons establish a useful baseline; avoid
new dependencies unless justified. Maintain a small model registry that states
each model's supported feature sets and search space. A model marked pending or
unsupported should appear with that status in the results table; do not catch
and hide arbitrary estimator errors.

## Metrics, tuning, and reporting

- Primary selection metric: macro-F1. Also report accuracy, balanced accuracy,
  weighted-F1, and per-class precision/recall/F1.
- Report confusion matrices for selected models. For multiclass ROC-AUC,
  specify one-vs-rest macro AUC and how scores were obtained; do not label it
  binary ROC-AUC.
- Compare all feature sets on a consistent grouped CV split. Report fold
  variation alongside the mean; keep training-only preprocessing in pipelines.
- Tune a small set of meaningful parameters with randomized search first,
  then narrow the best candidates. Use macro-F1 for refitting, preserve the
  fold split seed, and save selected settings and per-fold scores.
- Report train-versus-CV performance and learning/validation curves where
  useful to identify overfitting or underfitting. Store out-of-fold predictions
  for error analysis and show per-class errors, not just aggregate accuracy.
- A provisional stretch goal is at least 70% locked-test accuracy while also
  improving macro-F1 over the majority baseline. Treat this as a target to
  investigate, not a promised result; report honestly if the data does not
  support it.

## Notebook structure and collaboration

Keep the legacy filename `spotify_genre_classification_deprecated.ipynb` as
the active parameterized classification notebook. Keep its sections
independent: configuration/data audit; target and
duplicate policy; grouped split; feature-set builders; model registry;
baseline/CV comparison; tuning; single final evaluation; error analysis and
conclusions. Put shared preprocessing and scoring in small reusable functions.
Each model should have an isolated specification so teammates can add or tune
one estimator without editing unrelated model code.

The notebook should be runnable top-to-bottom from a clean kernel. Keep results
in named tables keyed by model and feature set; use explicit statuses for
planned/unsupported models, and fail loudly for unexpected fit or evaluation
errors.

## Initial five-class implementation (historical snapshot)

The training-only ranking selected `pop-film`, `k-pop`, `chill`, `sad`, and
`indian`; this differs from the exploratory full-file top five, whose fifth
class was `grunge`. After grouped splitting and conflict removal, the first
run retained 3,315 development tracks and 838 locked-test tracks. The training
majority baseline was 22.9%.

The best primary text-plus-structured finalist (`LinearSVC` with combined
character TF-IDF and structured features) scored 91.9% test accuracy and
0.917 macro-F1. The separate popularity-assisted finalist scored 91.4%
accuracy and 0.910 macro-F1. These high scores are for new tracks that may
share artists with training tracks; they do not establish generalization to
unseen artists.

Those scores describe the first K=5 notebook version and are retained only as
historical context. The current top-K runner uses the later notebook split and
its saved CSVs are the authority for current metrics.

## Current full-notebook top-K sweep

The completed K=5, 10, 25, and 50 runs each execute the complete notebook.
LinearSVC with combined structured and character-TF-IDF features led the
primary results at each K:

| K | Clean tracks | Test tracks | Majority baseline | CV macro-F1 | Test accuracy | Test macro-F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 3,397 | 680 | 23.519% | 0.923 | 93.5% | 0.930 |
| 10 | 6,594 | 1,319 | 12.133% | 0.876 | 90.8% | 0.899 |
| 25 | 16,929 | 3,386 | 4.726% | 0.852 | 89.0% | 0.889 |
| 50 | 26,625 | 5,325 | 3.005% | 0.789 | 83.2% | 0.814 |

Test sets differ by K and have been compared during exploration; do not use
these scores to choose K. K=112 remains paused at 25/28 grouped-CV tasks. K=114
is unsupported because two genres have no clean model-pool support.

## Approved design choices

1. Select the top K labels by mean popularity on a discovery fold separate
   from the model pool.
2. Drop tracks with conflicting labels among the selected classes, then
   deduplicate same-label repeats by `track_id`.
3. Test `track_name`, `artists`, and `album_name` separately and combined.
4. Use a track-ID-grouped discovery fold and five-fold grouped CV; report the
   per-K stratified test split separately. Add artist-disjoint evaluation as a
   distinct generalization question.
5. Keep popularity-assisted runs separate from the primary audio/text
   comparisons. Use 70% test accuracy as a stretch target, with macro-F1 as
   the model-selection metric.

## Research references

- [scikit-learn cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html) — held-out test sets, cross-validation, and grouped splitters.
- [scikit-learn pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html) — `Pipeline` / `ColumnTransformer` and leakage-safe preprocessing.
- [scikit-learn text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction) — sparse text representations and TF-IDF.
- [scikit-learn classification metrics](https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics) — multiclass metrics and score-based evaluation.
