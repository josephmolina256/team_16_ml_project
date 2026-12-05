# Presentation Speaker Notes and Team Study Guide

This guide matches the top-K genre-classification slides. Each slide section contains speaker prompts, notebook/result references, and study questions. Rebuild the deck after changing this file or `FINAL_PRESENTATION.md`.

## Slide 1: Title — Joseph

- Introduce the project as multiclass Spotify genre prediction for the top K popularity-ranked genres.
- Introduce all five teammates and preview the data, feature experiments, model results, and limitations.
- Make clear that the target is genre, not popularity.

**Notebook check:** Active workflow: `spotify_genre_classification_deprecated.ipynb`.

**Slide-specific study questions:**

- What is the final prediction target?
  - **Answer:** The track's `track_genre` among a selected set of K genres.

## Slide 2: Research Question and Task — Joseph

- Explain that each K is a distinct multiclass task: K=5, 10, 25, or 50.
- The K labels are ranked by mean popularity in an isolated discovery fold; popularity is not in the primary input features.
- Avoid calling the top-K scores results for the full 114-genre task.

**Notebook check:** Label selection and task setup are in notebook Sections 1-3.

**Slide-specific study questions:**

- Why do we call this classification?
  - **Answer:** The model predicts one discrete genre label from the selected classes.
- Is popularity a primary feature?
  - **Answer:** No. It is used to rank candidate labels and is tested only in a separate diagnostic.

## Slide 3: Dataset and Top-K Genre Exploration — Adrian

- The source has 114,000 rows and 114 genres, with 1,000 source rows per genre.
- The Kaggle data is relevant because each example pairs a genre label with track audio features and text metadata.
- A track-ID-grouped discovery fold ranks the classes; K=5 selected `pop-film`, `k-pop`, `sad`, `chill`, and `grunge`.
- Discovery-fold mean popularity for those labels is about 58.99, 56.99, 52.34, 51.57, and 50.16, respectively.
- The discovery fold is separated from the model pool by track ID.
- Each higher K includes more genres and changes the classification task.

**Notebook check:** Data audit and discovery-fold class selection are in Sections 1-3, cell `f08a71c4`; run metadata is in `results/genre_topk_sweep/metadata.csv`.

**Slide-specific study questions:**

- How were the candidate classes chosen without using the test fold?
  - **Answer:** Their average popularity was ranked within a separate discovery fold, then the selected labels were frozen for modeling.
- Which five genres were selected for K=5?
  - **Answer:** `pop-film`, `k-pop`, `sad`, `chill`, and `grunge`.
- Why is the popularity chart not a model-performance chart?
  - **Answer:** It is exploratory evidence used for label selection; popularity is excluded from primary model inputs.

## Slide 4: Cleaning and Split Design — Adrian

- Remove track IDs with conflicting selected-genre labels; do not arbitrarily select one label.
- Collapse repeated IDs with the same label, then make an 80/20 stratified train/test split.
- Five-fold `StratifiedGroupKFold` keeps track IDs grouped during development CV.
- The majority baseline declines as K increases because the label set and cleaned class balance change.

**Notebook check:** Label cleanup and split are in Sections 3 and 6; counts/baselines are in `metadata.csv`.

**Slide-specific study questions:**

- Why remove conflicting IDs?
  - **Answer:** The same track ID has contradictory labels, so retaining it would make the classification target ambiguous.
- Does the test split stay identical across K?
  - **Answer:** No. Each K has a different cleaned model pool and stratified test split; the scores are exploratory.

## Slide 5: Feature Engineering — Dale

- Compare the audio-only baseline with structured features that add explicitness, key, mode, and time signature.
- Treat track, artist, and album text as separate sources and compare word and character n-gram TF-IDF.
- Combined structured and character-text features performed best for the primary LinearSVC comparisons.
- The popularity-assisted result is a separate diagnostic and must not be presented as an audio/text model.

**Notebook check:** Feature-set builders and TF-IDF pipelines are in Sections 4-5.

**Slide-specific study questions:**

- What does character n-gram TF-IDF capture?
  - **Answer:** Short character sequences that can represent spelling, punctuation, and stylized genre-related words in text.
- Why separate the popularity diagnostic?
  - **Answer:** Popularity helped define which genres were selected, so adding it as a predictor could blur label selection and genre recognition.

## Slide 6: Evaluation and Metrics — Adrian

- Development comparisons use five-fold track-grouped CV; preprocessing is fitted within each pipeline.
- Macro-F1 is primary because it gives each genre equal importance; accuracy, balanced accuracy, and weighted F1 add context.
- Test split is evaluated after CV selection, but repeated comparisons across K make it exploratory.
- Track-disjoint testing does not guarantee artist-disjoint evaluation.

**Notebook check:** CV and metrics are in Sections 6-7; saved summaries are in `cv.csv` and `test.csv`.

**Slide-specific study questions:**

- Why use macro-F1?
  - **Answer:** It averages class-specific F1 equally, so large classes do not dominate the summary.
- What does track-disjoint mean here?
  - **Answer:** A track ID cannot occur in both training and test; artists may still be shared.

## Slide 7: Classifier Lineup — Hector

- Required core classifiers are KNN, Decision Tree, Logistic Regression, and Random Forest.
- The extra models are Dummy majority, Extra Trees, RBF SVC, LinearSVC, MLP, and HistGradientBoosting.
- LinearSVC and Logistic Regression evaluate sparse text and combined features; other comparisons focus on structured inputs.
- Always identify the model and feature set together when discussing a score.

**Notebook check:** The ten-model registry and experiment list are in Section 5.

**Slide-specific study questions:**

- Why show feature set with each model?
  - **Answer:** The same estimator can perform very differently on audio, structured, text, or combined features.
- Which model-feature combination leads the recorded primary CV results?
  - **Answer:** LinearSVC with combined structured and character-TF-IDF features.

## Slide 8: Best Primary Cross-Validation Results — Vivian

- LinearSVC with combined character-TF-IDF features leads for all completed K values.
- CV accuracy/macro-F1 are 92.9%/0.923 at K=5, 88.6%/0.876 at K=10, 85.5%/0.852 at K=25, and 80.8%/0.789 at K=50.
- These are grouped development-CV means; macro-F1 is the primary selection metric.
- More classes make prediction harder, but K values define different label sets and are not identical tasks.

**Notebook check:** `results/genre_topk_sweep/cv.csv`.

**Slide-specific study questions:**

- Which score is used primarily to compare models?
  - **Answer:** Macro-F1, which treats each genre equally.
- Is the table a test-set comparison?
  - **Answer:** No. It summarizes grouped cross-validation on development data.

## Slide 9: Test Results Across K — Vivian

- The shown scores belong to LinearSVC with combined structured and character-TF-IDF features.
- Test accuracy/macro-F1: 93.5%/0.930 (K=5), 90.8%/0.899 (K=10), 89.0%/0.889 (K=25), and 83.2%/0.814 (K=50).
- Each K uses its own cleaned and stratified test set; do not treat these as a fair contest for choosing K.
- These are top-K task results, not 114-class accuracy.

**Notebook check:** `results/genre_topk_sweep/test.csv`.

**Slide-specific study questions:**

- Why is test accuracy not enough by itself?
  - **Answer:** It can hide poor performance on less frequent classes; macro-F1 and balanced accuracy provide class-sensitive context.
- Can we select the best K by whichever test score is highest?
  - **Answer:** No. The label sets and test partitions differ, and these test comparisons are exploratory.

## Slide 10: Required Classifiers on Structured Features — Hector

- Compare the four required classifiers on the same structured feature family.
- Random Forest has the strongest structured-feature CV macro-F1 for each K in the recorded comparison.
- Do not confuse these values with the best overall text-enabled LinearSVC result.
- The K=50 task remains harder than K=5 even though its majority baseline is much lower.

**Notebook check:** Required-model scores are in `results/genre_topk_sweep/cv.csv`.

**Slide-specific study questions:**

- Which of the four required models performed best on the structured feature set?
  - **Answer:** Random Forest for each completed K in the saved CV table.
- Why does this not contradict the best overall LinearSVC result?
  - **Answer:** LinearSVC uses combined text and structured features; this slide restricts the comparison to structured features.

## Slide 11: Conclusion, Limits, and Run Status — Vivian

- The main conclusion is that combined structured and character-TF-IDF LinearSVC leads the completed K runs, while more classes reduce CV macro-F1.
- Text can encode artist, album, and naming conventions; strong track-disjoint scores do not establish unseen-artist generalization.
- K=5 artist-disjoint folds are substantially lower and uneven in size; present that as a separate stress test.
- K=5/10/25/50 full notebook runs are complete. K=112 is paused at 25/28 CV tasks; K=114 lacks clean support for two labels.
- Describe the work as exploratory on a repeatedly examined dataset, not as external validation.

**Notebook check:** Artist diagnostic and sweep status are in `artist_cv.csv` and `progress.json`.

**Slide-specific study questions:**

- What does the artist-disjoint diagnostic test?
  - **Answer:** A harder question: whether the model predicts genres for artists absent from its training folds.
- Is K=112 complete?
  - **Answer:** No. Its grouped-CV sweep is paused at 25 of 28 experiments.

## Slide 12: Questions — Joseph

- Invite questions and route them to the teammate best prepared to answer.
- Use Backup Slide A for all-K results and Backup Slides B-K for model-specific details.
- Clearly label CV, per-K test, and artist-disjoint results.

**Notebook check:** Supporting references are listed in the corresponding slide notes and backup sections.

**Slide-specific study questions:**

- Where can the audience find the per-model results?
  - **Answer:** Backup Slides B-K, with grouped-CV values and test results only where reported.

## Backup Slide A: Top-K Results Summary — Q&A reference

- Completed K values: 5, 10, 25, and 50.
- Best primary model/feature set: LinearSVC with combined structured and character TF-IDF.
- CV macro-F1: 0.923, 0.876, 0.852, and 0.789 by increasing K; test macro-F1: 0.930, 0.899, 0.889, and 0.814.
- Test values are exploratory and each K has a different test split.

**Notebook check:** `results/genre_topk_sweep/metadata.csv`, `cv.csv`, and `test.csv`.

**Slide-specific study questions:**

- What is the most defensible summary of the top-K trend?
  - **Answer:** The best primary CV and test scores decline as more labels are added, but each K is a different classification task and the test comparisons are exploratory.

## Backup Slide B: Dummy Majority Classifier — Joseph

- It always predicts the most common training label.
- Accuracy baseline by K=5/10/25/50: 23.519% / 12.133% / 4.726% / 3.005%.
- Macro-F1 is near zero for larger K because the model ignores all minority classes.

**Notebook check:** Majority baseline and CV rows are in `metadata.csv` and `cv.csv`.

**Slide-specific study questions:**

- Why include a majority classifier?
  - **Answer:** It establishes a simple baseline that a useful classifier should beat.

## Backup Slide C: K-Nearest Neighbors — Hector

- Uses nearest training examples on scaled audio/structured features; the registry supports varying neighbors, weights, and distance metric.
- Structured CV macro-F1 by K=5/10/25/50: 0.603 / 0.380 / 0.290 / 0.199.
- No selected KNN test result is reported in the saved finalist table.

**Notebook check:** KNN registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- Why does KNN need feature scaling?
  - **Answer:** Its distance calculations can be dominated by large-scale features if inputs are not standardized.

## Backup Slide D: Decision Tree — Hector

- Single tree; the registry searches maximum depth, minimum leaf size, and class weighting.
- Structured CV macro-F1 by K=5/10/25/50: 0.594 / 0.407 / 0.310 / 0.211.
- The model is not among the selected test finalists.

**Notebook check:** Decision Tree registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- What makes a deeper tree risky?
  - **Answer:** It can fit training-specific detail and fail to generalize to held-out tracks.

## Backup Slide E: Logistic Regression — Hector

- Multinomial Logistic Regression is compared across audio, structured, text, and combined features.
- Structured CV macro-F1 by K=5/10/25/50: 0.616 / 0.375 / 0.291 / 0.176.
- Popularity-augmented test scores are a separate diagnostic and are not a primary audio/text result.

**Notebook check:** Logistic Regression registry in Section 5; metrics in `cv.csv` and diagnostic rows in `test.csv`.

**Slide-specific study questions:**

- Why is Logistic Regression appropriate here?
  - **Answer:** It is a classification model for categorical genre labels; it is distinct from linear regression.

## Backup Slide F: Random Forest — Vivian

- Ensemble of 300 trees; the registry searches tree count, depth, leaf size, and feature sampling.
- Structured CV macro-F1 by K=5/10/25/50: 0.702 / 0.515 / 0.442 / 0.321.
- Best of the four required structured-feature classifiers in each recorded K comparison.

**Notebook check:** Random Forest registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- Why might a Random Forest outperform one Decision Tree?
  - **Answer:** It combines many trees trained with randomized samples/features, reducing dependence on one tree's decisions.

## Backup Slide G: Extra Trees — Hector

- Randomized tree ensemble; the registry varies tree count, depth, and leaf size.
- Structured CV macro-F1 by K=5/10/25/50: 0.681 / 0.485 / 0.401 / 0.291.
- It trails Random Forest in the saved structured-feature CV comparison.

**Notebook check:** Extra Trees registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- What is randomized in Extra Trees?
  - **Answer:** It randomizes split thresholds in addition to the ensemble's tree construction.

## Backup Slide H: Histogram Gradient Boosting — Hector

- Boosted tree model with a histogram-based split strategy; its registry searches iterations, learning rate, and leaf count.
- Structured CV macro-F1 by K=5/10/25/50: 0.692 / 0.514 / 0.416 / 0.291.
- It is competitive with Random Forest but below it in each recorded structured comparison.

**Notebook check:** HistGradientBoosting registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- How does boosting differ from a Random Forest?
  - **Answer:** Boosting builds trees sequentially to correct prior errors; a Random Forest averages trees built more independently.

## Backup Slide I: RBF Support Vector Classifier — Hector

- RBF-kernel SVC on structured inputs; the registry searches C and gamma.
- Structured CV macro-F1 by K=5/10/25/50: 0.669 / 0.460 / 0.364 / 0.228.
- No RBF SVC test result is reported in the selected finalist table.

**Notebook check:** RBF SVC registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- What does the RBF kernel provide?
  - **Answer:** A nonlinear decision boundary based on similarity in the input space.

## Backup Slide J: Linear Support Vector Classifier — Vivian

- LinearSVC with combined structured and character-TF-IDF features leads the primary results.
- CV macro-F1 by K=5/10/25/50: 0.923 / 0.876 / 0.852 / 0.789.
- Test accuracy/macro-F1: 93.5%/0.930, 90.8%/0.899, 89.0%/0.889, and 83.2%/0.814.
- These results do not establish unseen-artist performance.

**Notebook check:** LinearSVC registry in Section 5; metrics in `cv.csv` and `test.csv`.

**Slide-specific study questions:**

- What feature source is especially important to this result?
  - **Answer:** Character-level TF-IDF text features combined with structured metadata.

## Backup Slide K: Multilayer Perceptron — Hector

- MLP with hidden layers `(64, 32)` and early stopping; tuning varies architecture and regularization.
- Structured CV macro-F1 by K=5/10/25/50: 0.650 / 0.434 / 0.353 / 0.213.
- These results are from structured features, not sparse character-text inputs.

**Notebook check:** MLP registry in Section 5; metrics in `cv.csv`.

**Slide-specific study questions:**

- What does early stopping do?
  - **Answer:** It stops training when validation performance stops improving, helping limit overfitting.

## General Q&A preparation

- K is the number of selected genre labels, not the number of neighbors in KNN.
- The classification target is `track_genre`; popularity ranks candidate classes but is excluded from primary predictors.
- Macro-F1 is primary; accuracy alone can conceal poor minority-class results.
- The strongest recorded model uses text, so discuss identity and artist generalization limitations.
- K=112 is incomplete and K=114 is unsupported by the current cleaned pool.

## Team study assignments

- **Joseph:** framing, task definition, and moderation.
- **Adrian:** data, label selection, cleaning, and split design.
- **Dale:** feature engineering and EDA.
- **Hector:** classifier families and model comparison.
- **Vivian:** CV/test results, generalization, and limitations.
