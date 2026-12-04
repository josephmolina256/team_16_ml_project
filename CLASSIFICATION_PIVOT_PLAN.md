# Genre Classification Pivot Plan

**Status:** Approved, implemented, and executed top-to-bottom in
`spotify_genre_classification_deprecated.ipynb`. The track-disjoint and
artist-component results below answer different generalization questions.

## Goal

Rework the deprecated 114-class genre experiment into a defensible, modular
five-class classification study. The aim is to improve substantially on the
previous 11.1% accuracy / 0.112 macro-F1 KNN result, which used all 114 genres.
That result is not directly comparable to a five-class task. No accuracy
improvement is guaranteed; report both the new majority baseline and the
audio-only baseline before claiming progress.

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

These are exploratory candidate classes only. The final five must be selected
from the training partition, not ranked using the locked test partition.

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

1. Split the raw rows into development and locked test partitions by
   `track_id` group, using a fixed seed and a stratified grouped split where
   feasible. Assert that no ID occurs in both partitions.
2. On development data only, calculate mean popularity per genre and freeze
   the top five class names. Record their means and counts.
3. Filter both partitions to those five labels. Within each partition, remove
   IDs assigned to more than one selected label, then collapse duplicate
   same-ID/same-label rows. Record removed counts and resulting class balance.
   Never resolve a conflict by arbitrarily choosing one genre.
4. Use five-fold `StratifiedGroupKFold` on development data for comparisons
   and tuning, grouping on `track_id`. Keep all vectorizers, imputers, scalers,
   and feature selection inside scikit-learn pipelines so each fold fits
   preprocessing on its training rows only.
5. Choose the model and settings using development CV only. Evaluate the
   locked test partition once at the end. Include assertions for ID disjointness
   and for the test data never being passed to `.fit()` or search procedures.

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

- Primary selection metric: macro-F1, because ambiguity removal leaves class
  counts between 725 and 999. Also report accuracy, balanced accuracy,
  weighted-F1, and per-class precision/recall/F1.
- Report a confusion matrix for every finalist. For this five-class task,
  describe ROC-AUC as multiclass one-vs-rest macro AUC (and state how scores
  were obtained); do not label it binary ROC-AUC.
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

Retain the old notebook as reference and make the revised classification
notebook's sections independent: configuration/data audit; target and
duplicate policy; grouped split; feature-set builders; model registry;
baseline/CV comparison; tuning; single final evaluation; error analysis and
conclusions. Put shared preprocessing and scoring in small reusable functions.
Each model should have an isolated specification so teammates can add or tune
one estimator without editing unrelated model code.

The notebook should be runnable top-to-bottom from a clean kernel. Keep results
in named tables keyed by model and feature set; use explicit statuses for
planned/unsupported models, and fail loudly for unexpected fit or evaluation
errors.

## Initial implementation results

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

The notebook's artist-component diagnostic used the selected primary pipeline
without retuning on artist folds. It found 566 connected artist groups, with
the largest containing 1,538 tracks. Fold sizes ranged from 386 to 1,708;
pooled out-of-fold accuracy was 41.6% and macro-F1 was 0.409. Fold accuracy
ranged from 27.8% to 61.1%. The large collaboration component makes these
folds highly uneven, so this is a stress test rather than a directly
comparable headline score. Still, the sharp drop indicates that the 91.9%
track-disjoint result should not be claimed for unseen artists.

## Decisions to confirm before notebook edits

Approved design choices:

1. Select the five labels by training-partition mean popularity; use the full
   dataset ranking above only as an exploratory candidate list.
2. Drop tracks with conflicting labels among the selected classes, then
   deduplicate same-label repeats by `track_id`.
3. Test `track_name`, `artists`, and `album_name` separately and combined.
4. Use a track-ID-grouped locked test split and grouped CV; add an
   artist-disjoint check as a secondary analysis if feasible.
5. Keep popularity-assisted runs separate from the primary audio/text
   comparisons. Use 70% test accuracy as a stretch target, with macro-F1 as
   the model-selection metric.

## Research references

- [scikit-learn cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html) — held-out test sets, cross-validation, and grouped splitters.
- [scikit-learn pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html) — `Pipeline` / `ColumnTransformer` and leakage-safe preprocessing.
- [scikit-learn text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction) — sparse text representations and TF-IDF.
- [scikit-learn classification metrics](https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics) — multiclass metrics and score-based evaluation.
