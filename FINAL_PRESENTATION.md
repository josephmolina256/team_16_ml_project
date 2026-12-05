# Final Presentation: Top-K Spotify Genre Classification

**Project:** Classifying Spotify Tracks Across Popular Genres \
**Presentation:** 20 minutes; 18 minutes of talk plus 2 minutes for Q&A \
**Group:** Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas

This Markdown file is the source for visible PowerPoint slide text and tables. The builder reads speaker notes from `PRESENTATION_SPEAKER_NOTES.md`.

## Slide 1: Title (0:30)

- Classifying Spotify Tracks Across Popular Genres
- Top-K genre classification using audio, structured metadata, and text
- Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas

**Speaker:** Joseph Molina \
**Visual:** Project title and team names. \
**Source:** None required

## Slide 2: Research Question and Task (1:30)

- Research question: how accurately can we predict a track's genre among the K most popular genres?
- This is supervised multiclass classification with `track_genre` as the target.
- We evaluated K=5, 10, 25, and 50; each value defines a different classification task.
- Genre labels are ranked by mean popularity in a separate discovery fold. Popularity is excluded from the primary predictors.
- This is not the full 114-class task; do not compare these scores directly with the earlier all-genre KNN experiment.

**Speaker:** Joseph Molina \
**Visual:** Show K=5 → 10 → 25 → 50 as increasing task difficulty. \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Sections 1-3

## Slide 3: Dataset and Top-K Genre Exploration (1:30)

- Source: Kaggle Spotify Tracks Dataset; 114,000 tracks, 22 columns, and 114 source genre labels.
- Each source genre has 1,000 raw rows, and the dataset includes the genre, popularity, audio, metadata, and text used by this question.
- A track-ID-grouped discovery fold ranks genres by mean popularity; the top K supported labels are frozen for each run.
- For K=5, the selected labels were `pop-film`, `k-pop`, `sad`, `chill`, and `grunge`.
- The chart shows K=5 discovery-fold mean popularity; popularity determines label inclusion but is not a primary model input.

**Speaker:** Adrian Pelaez \
**Visual:** Discovery-fold mean popularity ranking for the five selected K=5 genres. \
**Statistics:** Means are from the discovery fold, not the full dataset. \
**Figure cell:** `f08a71c4` \
**Source:** `results/genre_topk_sweep/metadata.csv`

## Slide 4: Cleaning and Split Design (1:30)

| K | Clean unique tracks | Train | Test | Majority baseline |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 3,397 | 2,717 | 680 | 23.519% |
| 10 | 6,594 | 5,275 | 1,319 | 12.133% |
| 25 | 16,929 | 13,543 | 3,386 | 4.726% |
| 50 | 26,625 | 21,300 | 5,325 | 3.005% |

**Speaker:** Adrian Pelaez \
**Statistics:** Conflicting selected-genre labels are removed and same-label repeated track IDs are collapsed before the stratified 80/20 split. \
**Source:** `results/genre_topk_sweep/metadata.csv`

## Slide 5: Feature Engineering (1:30)

- Audio: the ten Spotify audio features, with raw and log-duration variants.
- Structured: audio plus `explicit`, `key`, `mode`, and `time_signature`.
- Text: separate and combined TF-IDF representations of track name, artists, and album name; both word and character n-grams are tested.
- Combined structured and character-TF-IDF features produced the strongest primary LinearSVC results.
- Popularity-only and popularity-augmented models are diagnostics, not primary audio/text results.

**Speaker:** Dale Bittner \
**Visual:** Feature blocks flowing into the classifiers; distinguish primary inputs from the popularity diagnostic. \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Sections 4-5

## Slide 6: Evaluation and Metrics (1:30)

- Five-fold `StratifiedGroupKFold` compares models on development data, grouping by track ID.
- Macro-F1 is the primary selection metric so each genre contributes to the score; accuracy, balanced accuracy, and weighted F1 add context.
- The reported test split is stratified after cleaning, and every selected class is represented.
- Each K has a different cleaned pool and test set. Repeated test comparisons are exploratory and must not be used to select K.
- Track-disjoint evaluation can still include artists seen in training; artist-disjoint results are a separate, harder diagnostic.

**Speaker:** Adrian Pelaez \
**Visual:** Discovery fold → grouped development CV → per-K stratified test evaluation. \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Sections 3, 6, and 7

## Slide 7: Classifier Lineup (1:30)

- Required core: KNN, Decision Tree, Logistic Regression, and Random Forest.
- Additional models: Dummy majority, Extra Trees, RBF SVC, LinearSVC, MLP, and HistGradientBoosting.
- The structured models provide broad comparisons; sparse text features are tested with Logistic Regression and LinearSVC.
- Model and feature-set results are reported separately so a strong text model is not mistaken for an audio-only result.

**Speaker:** Hector Borjas \
**Visual:** Classifier families grouped by baseline, linear, neighbor/tree, kernel, and neural methods. \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Slide 8: Best Primary Cross-Validation Results (2:30)

| K | Majority baseline | Best CV model and features | CV accuracy | CV macro-F1 |
| ---: | ---: | --- | ---: | ---: |
| 5 | 23.519% | LinearSVC, combined character TF-IDF | 92.9% | 0.923 |
| 10 | 12.133% | LinearSVC, combined character TF-IDF | 88.6% | 0.876 |
| 25 | 4.726% | LinearSVC, combined character TF-IDF | 85.5% | 0.852 |
| 50 | 3.005% | LinearSVC, combined character TF-IDF | 80.8% | 0.789 |

- These are development CV results; macro-F1 is the selection metric.
- Across K, more labels make the task harder, though the tasks and label sets differ.

**Speaker:** Vivian Rincon Dib \
**Statistics:** Five grouped folds; the table reports mean CV values. \
**Source:** `results/genre_topk_sweep/cv.csv`

## Slide 9: Test Results Across K (2:00)

| K | Test tracks | Accuracy | Balanced accuracy | Macro-F1 |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 680 | 93.5% | 92.9% | 0.930 |
| 10 | 1,319 | 90.8% | 89.9% | 0.899 |
| 25 | 3,386 | 89.0% | 88.8% | 0.889 |
| 50 | 5,325 | 83.2% | 80.6% | 0.814 |

- The rows are LinearSVC with combined structured and character-TF-IDF features.
- These per-K test scores are descriptive. The test partitions differ and have been compared during exploration.
- The K=5 test score is not a result for all 114 genres.
- The K=5 confusion matrix at right shows class-level errors for the combined character-text model.

**Speaker:** Vivian Rincon Dib \
**Statistics:** One stratified test split per K, evaluated after model selection. \
**Figure cell:** `cd706ab8#1` \
**Source:** `results/genre_topk_sweep/test.csv`

## Slide 10: Required Classifiers on Structured Features (2:00)

| Model | K=5 macro-F1 | K=10 | K=25 | K=50 |
| --- | ---: | ---: | ---: | ---: |
| KNN | 0.603 | 0.380 | 0.290 | 0.199 |
| Decision Tree | 0.594 | 0.407 | 0.310 | 0.211 |
| Logistic Regression | 0.616 | 0.375 | 0.291 | 0.176 |
| Random Forest | 0.702 | 0.515 | 0.442 | 0.321 |

- These are structured-feature CV results, not the stronger text-plus-structured result on Slides 8-9.
- Random Forest leads this required-model subset for each K in this comparison.

**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv`

## Slide 11: Conclusion, Limits, and Run Status (2:00)

- Conclusion: combined structured and character-TF-IDF LinearSVC leads the completed K runs, with CV macro-F1 from 0.923 (K=5) to 0.789 (K=50).
- Character-TF-IDF features can learn artist, album, and naming conventions as well as genre clues.
- For K=5, artist-disjoint folds scored substantially below the track-disjoint test; the fold sizes were uneven. Do not claim unseen-artist generalization.
- The K=5, 10, 25, and 50 notebook workflows are complete. K=112 is paused at 25/28 CV tasks.
- K=114 is unsupported under the current strict cleanup because `singer-songwriter` and `songwriter` have no clean model-pool support.
- These results are exploratory on a repeatedly examined dataset, not an untouched external benchmark.

**Speaker:** Vivian Rincon Dib \
**Visual:** Contrast track-disjoint and artist-disjoint evaluation; show K=112 as incomplete. \
**Source:** `results/genre_topk_sweep/artist_cv.csv`, `progress.json`, and `metadata.csv`

## Slide 12: Questions (2:00)

- Questions and discussion.
- Use Backup Slide A for the top-K result summary and Backup Slides B-K for individual classifiers.
- Keep CV, test, and artist-disjoint results clearly distinguished.

**Speaker:** Joseph Molina (moderator) \
**Visual:** Q&A; invite questions about label selection, feature engineering, model comparison, or generalization.

## Backup Slide A: Top-K Results Summary (not timed)

| K | Clean tracks | Majority baseline | Best CV macro-F1 | Test accuracy | Test macro-F1 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 3,397 | 23.519% | 0.923 | 93.5% | 0.930 |
| 10 | 6,594 | 12.133% | 0.876 | 90.8% | 0.899 |
| 25 | 16,929 | 4.726% | 0.852 | 89.0% | 0.889 |
| 50 | 26,625 | 3.005% | 0.789 | 83.2% | 0.814 |

**Speaker:** Q&A reference \
**Source:** `results/genre_topk_sweep/metadata.csv`, `cv.csv`, and `test.csv`

## Backup Slide B: Dummy Majority Classifier (not timed)

- Predicts the most frequent training genre for every example; the majority baseline falls as K increases.
- Majority baseline accuracy: 23.519% (K=5), 12.133% (K=10), 4.726% (K=25), and 3.005% (K=50).
- Structured-feature CV macro-F1: 0.076, 0.022, 0.004, and 0.001 for K=5, 10, 25, and 50.
- Use it as the minimum reference, not as a meaningful genre-recognition model.

**Speaker:** Joseph Molina (Q&A reference) \
**Source:** `results/genre_topk_sweep/cv.csv` and `metadata.csv`

## Backup Slide C: K-Nearest Neighbors (not timed)

- KNN predicts from nearby examples using scaled audio/structured features; the registry exposes neighbor count, distance weighting, and distance metric for tuning.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.603 / 0.380 / 0.290 / 0.199.
- It is stronger than the majority baseline, but underperforms the text-enabled LinearSVC and Random Forest on structured inputs.
- No KNN row appears among the selected test finalists; do not present a KNN test score.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Backup Slide D: Decision Tree (not timed)

- A single interpretable tree; the registry searches depth, minimum leaf size, and class weighting.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.594 / 0.407 / 0.310 / 0.211.
- Results decrease as the number of labels grows; the tree is not a selected test finalist.
- Avoid implying that a KNN or tree test result was measured when it is absent from the saved test table.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Backup Slide E: Logistic Regression (not timed)

- Multinomial Logistic Regression is compared across audio, structured, text, and combined feature sets.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.616 / 0.375 / 0.291 / 0.176.
- The separate popularity-assisted diagnostic has test accuracy 90.6%, 87.7%, 85.1%, and 78.9% across K; it is not a primary audio/text result.
- The primary LinearSVC feature set outperforms structured Logistic Regression in the saved CV comparison.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv` and `test.csv`

## Backup Slide F: Random Forest (not timed)

- An ensemble of 300 decision trees; the registry searches tree depth, leaf size, feature sampling, and tree count.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.702 / 0.515 / 0.442 / 0.321.
- It is the strongest of the four required structured-feature classifiers at each tested K.
- The selected test rows focus on LinearSVC finalists; no Random Forest test score is reported here.

**Speaker:** Vivian Rincon Dib (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Backup Slide G: Extra Trees (not timed)

- Randomized tree ensemble with randomized split thresholds; the registry varies tree count, depth, and minimum leaf size.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.681 / 0.485 / 0.401 / 0.291.
- It trails Random Forest on the saved structured-feature CV results and is not a selected test finalist.
- Treat these values as development comparisons, not test performance.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Backup Slide H: Histogram Gradient Boosting (not timed)

- Histogram-based gradient-boosted decision trees, using structured features; the registry searches iterations, learning rate, and leaf count.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.692 / 0.514 / 0.416 / 0.291.
- It performs competitively with Random Forest, but has lower macro-F1 in the recorded structured-feature comparison.
- This model does not use sparse TF-IDF text in this workflow.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Backup Slide I: RBF Support Vector Classifier (not timed)

- RBF-kernel SVC is evaluated on structured features; the search varies C and gamma.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.669 / 0.460 / 0.364 / 0.228.
- It is stronger than the simple majority baseline, but weaker than the character-text LinearSVC.
- No RBF SVC test score is included in the saved finalist table.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Backup Slide J: Linear Support Vector Classifier (not timed)

- LinearSVC with combined structured and character-TF-IDF features is the strongest saved primary candidate at every completed K.
- CV macro-F1 for K=5/10/25/50: 0.923 / 0.876 / 0.852 / 0.789.
- Test accuracy/macro-F1: K=5 93.5%/0.930; K=10 90.8%/0.899; K=25 89.0%/0.889; K=50 83.2%/0.814.
- Its high performance may reflect learnable text and identity conventions; artist-disjoint evaluation is substantially harder.

**Speaker:** Vivian Rincon Dib (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Sections 5-7; `results/genre_topk_sweep/cv.csv` and `test.csv`

## Backup Slide K: Multilayer Perceptron (not timed)

- MLP classifier with hidden layers `(64, 32)` and early stopping; the search varies architecture and regularization.
- Structured-feature CV macro-F1 by K=5/10/25/50: 0.650 / 0.434 / 0.353 / 0.213.
- It beats the majority baseline but does not match the leading tree ensemble or text-enabled LinearSVC results.
- The recorded MLP results use structured features, not the sparse character-TF-IDF representation.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_genre_classification_deprecated.ipynb`, Section 5; `results/genre_topk_sweep/cv.csv`

## Update Log

- Re-centered the final deck on top-K genre classification after the project's return from popularity regression.
- Added one untimed model slide for each of the ten registered classifiers; all performance statements distinguish grouped CV, per-K test, and artist-disjoint diagnostics.
