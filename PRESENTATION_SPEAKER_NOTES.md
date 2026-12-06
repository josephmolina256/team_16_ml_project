# Presentation Speaker Notes and Team Study Guide

This guide follows the revised presentation order. Slides 2-13 alternate short explanations with dedicated visual slides; model results and the final scores use saved results that predate current missing-value preprocessing.

## Slide 1: Title - Joseph

- Introduce the project and all five members.
- State that the target is a Spotify genre label.

## Slide 2: Introduction - Joseph

- Frame the practical use: organizing and discovering music by genre across a large catalog.
- Genre labels are subjective, while audio, metadata, and text offer measurable signals that can help estimate a label.
- State plainly that this is supervised multiclass classification. The output is a genre category, not a popularity estimate.

## Slide 3: How the Classification Task Works - Joseph

- Walk left to right through the graphic: audio, metadata, and text enter a classifier; it predicts one label from the selected genres.
- Machine learning combines many signals across thousands of tracks consistently, while learning from human-provided labels.

## Slide 4: Dataset Overview - Adrian

- Describe the 114,000-row, 22-column Kaggle source, its 114 labels, and one thousand raw rows per source genre.
- Inputs include ten audio measurements, four structured metadata fields, popularity, and track/artist/album text. `track_id` is for grouping and duplicate handling.
- The target is `track_genre`. Top-K labels are selected using mean popularity on a separate track-ID-grouped discovery fold.
- Emphasize that popularity is excluded from primary predictors.

## Slide 5: Discovery-Fold Label Selection - Adrian

- K=5 selected `pop-film`, `k-pop`, `sad`, `chill`, and `grunge`.
- The bars show mean popularity in the discovery fold. They rank candidate labels; they are not classifier scores.
- Explain the separate fold prevents label ranking from using the model test partition.

## Slide 6: EDA Findings - Dale

- EDA is computed on the cleaned training data.
- K=5 training counts: 464 `sad`, 464 `chill`, 575 `pop-film`, 575 `k-pop`, and 639 `grunge`. Majority baseline is 23.5%; uniform guessing is 20%.
- Audio-feature medians include about 213,264 ms for duration and 119.9 BPM for tempo; the features span different scales. Duration reaches about 3.34 million ms in this training split.
- Text fields each have one null. Zero duration and a four-feature all-zero audio signature are also treated as missing.
- IQR flags are most frequent for instrumentalness (20.8%) and speechiness (10.8%). These can be valid zero-heavy or stylized-track distributions, so flags prompt review rather than automatic clipping or deletion.

## Slide 7: EDA Visuals - Dale

- Point out that the histograms show audio-feature distributions and scales; the standardized heatmap compares relative class means.
- These class patterns motivate comparing feature sets, but do not prove audio alone will classify genre accurately.

## Slide 8: Audio-Feature Relationships - Dale

- Explain that the Spearman correlation plot uses only cleaned training rows.
- Energy and loudness are positively associated (rho=0.78); energy and acousticness are negatively associated (rho=-0.69).
- These associations are not causal. They prompt feature-set comparisons; they do not justify dropping features by themselves.

**Notebook check:** EDA code cell `eda-rubric-code`, fourth saved figure.

## Slide 9: Project Plan - Adrian

- Outline the plan: isolate track IDs, clean ambiguous labels, stratify, compare feature/model families with grouped CV, tune finalists, then evaluate the test split.
- Name the model families and explain their roles: neighbor/tree baselines, linear and kernel methods, ensembles, MLP, and a majority baseline.
- Macro-F1 is the selection metric because each genre should contribute equally.

## Slide 10: Project Workflow - Adrian

- Read the sequence: discover labels; clean and split; compare using grouped CV; tune finalists; evaluate and analyze the test set.
- Stress that model selection uses development folds, not test scores.

## Slide 11: Data Preprocessing and Features - Dale

- Text nulls become empty strings; sentinel audio patterns and zero duration become missing; numeric medians are learned inside each training fold.
- Numeric features are scaled. Explicitness, key, mode, and time signature are one-hot encoded. Track, artist, and album text receive word or character TF-IDF.
- Index artifacts and `track_id` are excluded from predictors. Popularity-only and popularity-augmented runs remain separate diagnostics.
- Compare audio, structured, text, and combined feature sets.

## Slide 12: Feature Pipeline - Dale

- Explain the graphic: each feature block gets the appropriate transformation, then the processed blocks feed the classifier.
- Every learned transform is fitted inside the CV training fold to prevent validation leakage.
- The strongest saved family combines structured features and character-level text, subject to the score recalculation caveat.

## Slide 13: Evaluation Plan - Adrian

- Explain five-fold `StratifiedGroupKFold` and why repeat track IDs must remain together.
- Saved summaries include accuracy, balanced accuracy (equal to macro recall here), macro/weighted F1, fold variation, and train-versus-validation macro-F1. Macro precision is not retained consistently across K.
- Binary ROC/AUC does not apply to this multiclass task; consistent per-class probability outputs were not saved across all CV runs.
- Per-K test splits differ and are not used to choose K.

## Slide 14: Evaluation Flow - Adrian

- Walk through discovery, grouped CV comparison, finalist tuning, and final test evaluation.
- Keep test results separate from model selection. Artist-disjoint evaluation is a further robustness check, not the same split design.

## Slide 15: Dummy Majority Classifier - Joseph

- This is the minimum baseline: it always predicts the most frequent training label.
- Its high training score is not meaningful evidence of learning. Compare validation metrics and the confusion matrix to see that it ignores other classes.

## Slide 16: K-Nearest Neighbors - Hector

- KNN assigns a label from nearby scaled examples; distance depends on scaling and the chosen metric.
- The notebook defines neighbor count, weighting, and distance-power search options, but no randomized tuning result is saved for KNN.
- Point to the full metric table across K, then use the K=5 out-of-fold matrix to discuss class-specific errors.

## Slide 17: Decision Tree - Hector

- A single tree can learn nonlinear splits but may fit training-specific details.
- Depth, leaf size, and class weighting are defined search settings; no randomized search result is saved for this model.
- Compare train and validation macro-F1 as evidence about overfit, then scan the confusion matrix for errors between genres.

## Slide 18: Logistic Regression - Hector

- Logistic Regression is a categorical classification model. It is evaluated across audio, structured, text, and combined features.
- The registry defines regularization settings. The saved randomized searches include LinearSVC primary finalists and a popularity-assisted diagnostic, not the primary Logistic Regression rows shown here.
- Treat popularity-assisted results as diagnostics, never as primary audio/text performance.

## Slide 19: Random Forest - Vivian

- Random Forest averages randomized trees and is the strongest of the four required structured-only models in the saved comparison.
- Tree count, depth, leaf size, and feature sampling are registry search parameters, but no randomized search outcome is saved for this model.
- The train/validation gap and confusion matrix qualify its generalization.

## Slide 20: Extra Trees - Hector

- Extra Trees adds randomization to split thresholds as well as tree construction.
- The registry varies tree count, depth, and leaf size; no randomized search outcome is saved for this model.
- Compare its macro-F1 and class errors with the Random Forest slide.

## Slide 21: Histogram Gradient Boosting - Hector

- Boosting builds trees sequentially to correct earlier mistakes; this experiment uses structured inputs.
- Iterations, learning rate, and leaf count are registered search settings, but no randomized tuning results are saved for this model.
- Compare training and validation scores and use the matrix to identify class-specific weaknesses.

## Slide 22: RBF Support Vector Classifier - Hector

- RBF SVC uses a nonlinear similarity boundary on structured features.
- C and gamma are registered search settings; no randomized search result is saved for this model.
- The model slide reports hard-label metrics. The saved CV records do not include consistent probability outputs for an OvR ROC/AUC comparison.

## Slide 23: Linear Support Vector Classifier - Vivian

- LinearSVC handles sparse high-dimensional text well. Character n-grams can capture spelling, punctuation, and stylized track names.
- It leads the saved primary comparisons and is included in the recorded randomized searches over C, class weight, and TF-IDF settings.
- The train/validation gap and artist-disjoint results are important qualifications: text may encode artist or naming identity.

## Slide 24: Multilayer Perceptron - Hector

- This is the deep-learning classifier in the registry, using structured features, hidden layers `(64, 32)`, and early stopping.
- Hidden-layer shape and regularization are defined search options, but no randomized search outcome is saved for MLP.
- Compare train/validation macro-F1 and inspect class-specific errors in its out-of-fold matrix.

## Slide 25: Finalist Test Results - Vivian

- These test rows are LinearSVC with combined structured and character-TF-IDF features.
- Explain accuracy alongside balanced accuracy, macro precision/recall/F1, and weighted F1.
- The score tables predate the current missing-value policy and require updated sweeps before final submission.
- Different K values use different labels and test sets; do not choose K by comparing these test rows.

## Slide 26: Model Comparison and Discussion - Vivian

- This table compares each model's best primary feature set by grouped-CV macro-F1 across K.
- LinearSVC with structured and character text leads the saved primary results; Random Forest leads the required structured-only subset.
- Training scores are often higher than validation scores. Discuss the gap as evidence of possible overfitting, especially where text can identify artists/albums.
- All displayed results are provisional because the saved tables predate current missing-value preprocessing.

## Slide 27: Conclusion and Next Steps - Joseph

- Recommend LinearSVC with combined structured and character text as the candidate for further validation, based on saved grouped-CV macro-F1.
- Main lesson: text helps, but can encode identity conventions and weaken generalization to unseen artists.
- Next: rerun K=5/10/25/50 with current missing-value handling, refresh every score, and report new class-level errors.
- Longer term, test on external data and refine artist-disjoint grouping. K=112 remains incomplete and K=114 lacks clean support for two genres.

## Slide 28: Questions - Joseph

- Invite questions about the task definition, label selection, preprocessing, model comparisons, tuning, class-level errors, or generalization.

## Backup Slide A: Top-K Results Summary - Q&A reference

- The saved metrics summarize earlier runs and predate the current missing-value policy.
- Do not reuse them as final scores until the top-K sweeps have been rerun.
