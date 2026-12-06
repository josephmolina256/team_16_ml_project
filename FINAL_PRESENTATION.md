# Final Presentation: Top-K Spotify Genre Classification

**Project:** Classifying Spotify Tracks Across Popular Genres \
**Presentation:** 20 minutes; 18 minutes of talk plus 2 minutes for Q&A \
**Group:** Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas

This Markdown file is the visible slide source. The builder reads speaker notes from `PRESENTATION_SPEAKER_NOTES.md` and model metrics from the saved CV results and cache.

## Slide 1: Title (0:30)

- Classifying Spotify Tracks Across Popular Genres
- Top-K genre classification using audio, structured metadata, and text
- Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas

**Speaker:** Joseph Molina \
**Visual:** Project title and team names.

## Slide 2: Introduction (0:30)

- Spotify listeners use genres to browse and discover music in a large catalog.
- Genre is subjective, but tracks have audio, metadata, and text signals that can help estimate a label.
- We train a supervised multiclass classifier to predict `track_genre`, not popularity.

**Speaker:** Joseph Molina \

## Slide 3: How the Classification Task Works (0:25)

- The model combines track information and returns one genre from the selected label set.

**Speaker:** Joseph Molina \
**Visual:** Three input groups lead to a classifier, which predicts one of the selected genre labels.

## Slide 4: Dataset Overview (0:30)

- Kaggle Spotify Tracks Dataset: 114,000 rows, 22 source columns, 114 genre labels, and 1,000 raw rows per genre.
- Features include ten audio measurements, explicitness/key/mode/time-signature metadata, popularity, and track/artist/album text; `track_id` is for grouping, not prediction.
- The target is `track_genre`. A separate track-ID-grouped discovery fold ranks labels by mean popularity; popularity is excluded from primary predictors.

**Speaker:** Adrian Pelaez \
**Source:** `spotify_genre_classification.ipynb`, Sections 2-3

## Slide 5: Discovery-Fold Label Selection (0:25)

- For K=5, the selected genres are `pop-film`, `k-pop`, `sad`, `chill`, and `grunge`.

**Speaker:** Adrian Pelaez \
**Visual:** Discovery-fold mean popularity ranks candidate labels; these bars are not classifier performance.
**Figure cell:** `f08a71c4` \
**Source:** `spotify_genre_classification.ipynb`, Section 3

## Slide 6: EDA Findings (0:30)

- K=5 training counts range from 464 to 639 per genre; the majority baseline is 23.5% versus 20% for uniform guessing.
- Training audio medians include 213,264 ms duration and 119.9 BPM; feature ranges and scales vary widely.
- IQR flags are highest for instrumentalness (20.8%) and speechiness (10.8%), which can reflect valid zero-heavy or stylized tracks; extremes are reviewed, not automatically clipped.
- Text fields each have one missing value; zero duration and the four-feature all-zero signature are also treated as missing.

**Speaker:** Dale Bittner \
**Source:** `spotify_genre_classification.ipynb`, Section 4 EDA

## Slide 7: EDA Visuals (0:30)

- Audio distributions and standardized genre profiles motivate comparing audio, metadata, and text as distinct feature groups.

**Speaker:** Dale Bittner \
**Visual:** Training audio-feature histograms and standardized feature profiles by genre. The class patterns are exploratory, not proof that audio alone identifies genre. \
**Figure cell:** `eda-rubric-code#3` \
**Source:** `spotify_genre_classification.ipynb`, Section 4 EDA

## Slide 8: Audio-Feature Relationships (0:30)

- Spearman correlations show energy and loudness move together (rho=0.78); energy and acousticness are inversely associated (rho=-0.69).
- These are training-only associations, not causal effects. We compare feature sets rather than dropping features from correlation alone.

**Speaker:** Dale Bittner \
**Visual:** Pairwise Spearman correlation heatmap for the ten audio features. \
**Figure cell:** `eda-rubric-code#4` \
**Source:** `spotify_genre_classification.ipynb`, Section 4 EDA

## Slide 9: Project Plan (0:25)

- Clean ambiguous/repeated track IDs, then make a stratified train/test split.
- Compare KNN and Decision Tree (neighbors and interpretable splits), Logistic Regression and SVMs (linear boundaries), Random Forest/Extra Trees/boosting (ensembles), MLP (deep learning), and a majority baseline.
- Use track-grouped CV, tune finalists, evaluate class-level errors, and check artist-disjoint generalization separately.

**Speaker:** Adrian Pelaez \

## Slide 10: Project Workflow (0:25)

- Follow the planned sequence from label selection through final evaluation.

**Speaker:** Adrian Pelaez \
**Visual:** Discovery fold -> clean and split -> compare models -> tune finalists -> test and analyze.

## Slide 11: Data Preprocessing and Features (0:40)

- Text nulls become empty strings; sentinel all-zero audio patterns and zero duration become missing, then numeric medians are learned inside each CV training fold.
- Numeric features are scaled; explicitness, key, mode, and time signature are imputed and one-hot encoded; track, artist, and album text use word or character TF-IDF.
- Drop index artifacts and exclude `track_id` from predictors. Popularity-only and popularity-augmented experiments remain separate diagnostics.
- Compare audio, structured, text, and combined features; the leading saved feature family combines structured data and character n-grams.

**Speaker:** Dale Bittner \
**Source:** `spotify_genre_classification.ipynb`, Sections 3-5

## Slide 12: Feature Pipeline (0:40)

- Each transformation is fitted inside the training fold; primary predictors combine audio, structured metadata, and text.

**Speaker:** Dale Bittner \
**Visual:** Separate input blocks flow through imputation, scaling, one-hot encoding, and TF-IDF before reaching the classifier.

## Slide 13: Evaluation Plan (0:25)

- Five-fold `StratifiedGroupKFold` groups by track ID; macro-F1 is the selection metric because every genre should contribute equally.
- Saved summaries report accuracy, balanced accuracy (equal to macro recall in this single-label task), macro/weighted F1, fold variation, and train-versus-validation macro-F1. Macro precision is not retained consistently across K.
- This is multiclass classification, so binary ROC/AUC is not applicable; class-score probabilities were not saved consistently for all CV runs.

**Speaker:** Adrian Pelaez \

## Slide 14: Evaluation Flow (0:25)

- Keep discovery, grouped model comparison, tuning, and test evaluation distinct.

**Speaker:** Adrian Pelaez \
**Visual:** Discovery fold -> five-fold grouped CV -> finalist tuning -> per-K test evaluation.

## Slide 15: Dummy Majority Classifier (0:40)

- Baseline: always predict the most common training genre.
- Read the table as grouped-CV metrics by K; the K=5 confusion matrix is pooled out-of-fold prediction evidence.
- Compare training and validation macro-F1 to check whether a model is learning beyond the baseline.

**Model:** Dummy majority \
**Speaker:** Joseph Molina \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 16: K-Nearest Neighbors (0:40)

- KNN assigns the label of nearby examples using scaled audio or structured features.
- Neighbor count, distance weighting, and Minkowski distance power are defined as search parameters; no randomized tuning result is saved for KNN.
- Compare training and validation scores in the table and inspect the K=5 out-of-fold confusion matrix for class-specific errors.

**Model:** KNN \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 17: Decision Tree (0:40)

- A single tree provides a nonlinear structured-feature comparison.
- The registry defines depth, minimum leaf size, and class-weight settings; no randomized tuning result is saved for this model.
- The training-to-validation macro-F1 gap and K=5 out-of-fold confusion matrix show where fit and class errors differ.

**Model:** Decision Tree \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 18: Logistic Regression (0:40)

- Multinomial Logistic Regression is evaluated on audio, structured, text, and combined features.
- The registry defines regularization settings; saved randomized tuning was for LinearSVC primary finalists and the popularity-assisted diagnostic, not the primary Logistic Regression rows shown here.
- Compare training/validation scores and K=5 out-of-fold class errors.

**Model:** Logistic Regression \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 19: Random Forest (0:40)

- Random Forest combines many randomized decision trees on structured inputs.
- Tree count, depth, leaf size, and feature sampling are defined in the registry; no randomized tuning result is saved for this model.
- Use training-versus-validation macro-F1 and the K=5 out-of-fold confusion matrix to discuss fit and class-level mistakes.

**Model:** Random Forest \
**Speaker:** Vivian Rincon Dib \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 20: Extra Trees (0:40)

- Extra Trees adds randomized split thresholds across an ensemble of structured-feature trees.
- Tree count, depth, and minimum leaf size are defined as search settings; no randomized tuning result is saved for this model.
- Compare the K-by-K metrics and K=5 out-of-fold confusion matrix with the Random Forest slide.

**Model:** Extra Trees \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 21: Histogram Gradient Boosting (0:40)

- Histogram Gradient Boosting builds trees sequentially to correct earlier errors; this workflow uses structured features.
- Iterations, learning rate, and leaf count are defined as search settings; no randomized tuning result is saved for this model.
- The train/validation metrics and K=5 out-of-fold confusion matrix show the model's fit and class-level errors.

**Model:** HistGradientBoosting \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 22: RBF Support Vector Classifier (0:40)

- RBF SVC models nonlinear boundaries over scaled structured features.
- C and gamma are defined as search settings; no randomized tuning result is saved for this model.
- The table reports hard-label metrics; no consistent probability scores or ROC/AUC values are saved for CV comparison.

**Model:** RBF SVC \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 23: Linear Support Vector Classifier (0:40)

- LinearSVC is evaluated on text-only and combined structured/text features; character n-grams can capture stylized names.
- The registry tunes C, class weighting, and TF-IDF settings; this model appears among the saved randomized-search finalists.
- Its train/validation gap and K=5 out-of-fold confusion matrix help qualify strong scores, especially given artist identity in text.

**Model:** LinearSVC \
**Speaker:** Vivian Rincon Dib \
**Source:** `results/genre_topk_sweep/cv.csv`, `tuning.csv`, and `cv_cache_v1/k_5`

## Slide 24: Multilayer Perceptron (0:40)

- MLP is the deep-learning classifier in this comparison, using structured inputs and early stopping.
- Hidden-layer shape and regularization are defined as search settings; no randomized search result is saved for this model.
- Compare training and validation macro-F1 and inspect its K=5 out-of-fold confusion matrix for fit and class-specific errors.

**Model:** MLP \
**Speaker:** Hector Borjas \
**Source:** `results/genre_topk_sweep/cv.csv` and `cv_cache_v1/k_5`

## Slide 25: Finalist Test Results (1:20)

| K | Test accuracy | Balanced accuracy | Macro precision | Macro recall | Macro-F1 | Weighted F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 93.5% | 92.9% | 93.2% | 92.9% | 0.930 | 93.4% |
| 10 | 90.8% | 89.9% | 90.1% | 89.9% | 0.899 | 90.7% |
| 25 | 89.0% | 88.8% | 89.2% | 88.8% | 0.889 | 89.0% |
| 50 | 83.2% | 80.6% | 83.0% | 80.6% | 0.814 | 83.0% |

- Each row is the selected LinearSVC with combined structured and character-TF-IDF features; test sets differ by K.
- Per-K test comparisons are exploratory and are not used to choose K.
- Saved test scores predate the current missing-value policy and require sweep recalculation before final submission.

**Speaker:** Vivian Rincon Dib \
**Source:** `results/genre_topk_sweep/test.csv`

## Slide 26: Model Comparison and Discussion (1:40)

- The table compares each model's best primary feature set by grouped-CV macro-F1 across K.
- LinearSVC with combined structured and character text leads the saved primary comparisons; Random Forest is strongest among the required structured-only classifiers.
- Text can encode artist, album, and naming conventions; track-disjoint results do not establish unseen-artist performance.
- Saved CV tables predate the current missing-value policy; all displayed scores are provisional pending reruns.

**Speaker:** Vivian Rincon Dib \
**Visual:** Full model-by-K comparison table generated from saved grouped-CV results. \
**Source:** `results/genre_topk_sweep/cv.csv`

## Slide 27: Conclusion and Next Steps (1:30)

- Recommended candidate for further validation: LinearSVC with combined structured and character-TF-IDF features, selected by grouped-CV macro-F1.
- Main lesson: text features improve genre prediction, while increasing the risk that the model learns artist or naming identity.
- Challenges include ambiguous repeated-track labels, incomplete K=112 CV, and lack of clean support for two classes at K=114.
- Re-run K=5/10/25/50 with the current missing-value policy, then report updated metrics and class-level errors; investigate artist-disjoint performance and external data next.

**Speaker:** Joseph Molina \
**Source:** `spotify_genre_classification.ipynb`, `results/genre_topk_sweep/`

## Slide 28: Questions (2:00)

- Questions and discussion.
- Invite questions about label selection, EDA, preprocessing, model fit, class-level errors, or generalization.

**Speaker:** Joseph Molina (moderator)

## Backup Slide A: Top-K Results Summary (not timed)

| K | Clean tracks | Majority baseline | Best CV macro-F1 | Test accuracy | Test macro-F1 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 3,397 | 23.519% | 0.923 | 93.5% | 0.930 |
| 10 | 6,594 | 12.133% | 0.876 | 90.8% | 0.899 |
| 25 | 16,929 | 4.726% | 0.852 | 89.0% | 0.889 |
| 50 | 26,625 | 3.005% | 0.789 | 83.2% | 0.814 |

- These saved score tables predate the current missing-value policy and should be recalculated before final submission.

**Speaker:** Q&A reference \
**Source:** `results/genre_topk_sweep/metadata.csv`, `cv.csv`, and `test.csv`
