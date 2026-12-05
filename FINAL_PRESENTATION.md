# Final Presentation: Slide Outline

**Project:** Predicting Spotify Track Popularity from Audio Features \
**Presentation:** 20 minutes, December 2, 2026 at 9:45 a.m. \
**Group:** Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas

This is the finalized Markdown slide outline and the source of all visible PowerPoint slide text and tables. `scripts/build_presentation.py` parses these slide sections and embeds any notebook figure named by a `Figure cell` field. `PRESENTATION_SPEAKER_NOTES.md` supplies the longer speaker notes.

**Timing plan:** 18 minutes for the talk and 2 minutes for questions (20 minutes total). All five group members have assigned speaking roles below.

## Slide 1: Title (0:30)

- Predicting Spotify Track Popularity from Audio Features
- Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas
- December 2, 2026 at 9:45 a.m.

**Speaker:** Joseph Molina \
**Visual:** Title and group names; no external image is required. \
**Source:** None required

## Slide 2: Research Question and Task Choice (1:30)

- Research question: How well can ten selected audio features predict a track's Spotify popularity?
- This is supervised regression on a numeric popularity score from 0 to 100. We are testing prediction, not causation.
- The project shifted from 114-genre classification after the initial KNN result: 11.1% accuracy and 0.112 macro F1, compared with about 0.9% uniform guessing.
- Individual audio features have weak direct linear relationships with popularity. The largest absolute Pearson correlation in the initial analysis was about 0.095.
- For the project's chosen question, predicting popularity, regression is the more relevant formulation. Do not compare its MAE/R-squared numerically with classification accuracy/F1; these metrics answer different questions.

**Speaker:** Joseph Molina \
**Visual:** Two-column task comparison with separate targets and metrics; do not put classification and regression scores on a shared scale. \
**Statistics:** Classification results are preliminary. Popularity correlation is from the initial feature analysis. \
**Sources:** `spotify_genre_classification_deprecated.ipynb`, comparison/results sections; `popularity_feature_analysis.ipynb`, Sections 2 and 5; `README.md`, regression rationale

## Slide 3: Dataset and Data Matrix (1:30)

- Kaggle Spotify Tracks Dataset, 114,000 rows and 22 columns.
- The target is `popularity`; the model input is the agreed set of ten audio features.
- The audit found three missing values, all in metadata columns, and no exact duplicate rows.
- There are 16,641 track IDs appearing more than once, affecting 40,900 rows. The model data collapses these to 89,741 unique tracks and averages popularity for the 720 IDs with conflicting scores.

**Speaker:** Adrian Pelaez \
**Visual:** Compact diagram: 114,000 source rows → 89,741 unique tracks → ten audio features and popularity target. \
**Statistics:** Three missing values occur in excluded metadata columns; no exact duplicate rows. \
**Source:** `spotify_model_training.ipynb`, Section 2, “Load and inspect the data matrix”

## Slide 4: Popularity Distribution (1:30)

- Popularity ranges from 0 to 100, with mean 33.24, median 35, standard deviation 22.31, and skew 0.046.
- About 14.1% of tracks have popularity 0; about 0.002% have popularity 100.
- Median popularity across genres ranges from 0 to 66. Genre is descriptive context only, not a model input.

**Speaker:** Dale Bittner \
**Graphic:** Popularity histogram and top/bottom genre-median bar chart from Section 4, “Exploratory Data Analysis.” \
**Figure cell:** `0ef04eba` \
**Sources:** `spotify_model_training.ipynb`, Sections 2 and 4; `popularity_feature_analysis.ipynb`, Section 1

## Slide 5: Audio Feature Relationships (2:00)

- Linear associations with popularity are weak; mutual information ranks duration and tempo highest. The ten-feature chart summarizes Pearson, Spearman, and mutual-information results.
- Explain that association is not the same as reliable held-out prediction.
- The largest absolute Pearson correlation is instrumentalness at -0.0951. Duration and tempo have the highest mutual-information scores, about 0.446 and 0.444.
- Duration, speechiness, and instrumentalness have long right tails; loudness is left-skewed.

**Speaker:** Dale Bittner \
**Graphic:** Ten-feature distribution grid and Pearson/Spearman plus mutual-information comparison from Section 4, “Audio feature relationships with popularity.” \
**Figure cell:** `a1b2c3d9` \
**Statistics:** Interpret correlation magnitude, not p-values. Mutual-information scores are rankings for this analysis, not a directly comparable effect-size scale. \
**Sources:** `spotify_model_training.ipynb`, Section 4; `popularity_feature_analysis.ipynb`, Sections 2, 3, and 5

## Slide 6: Data Preparation and Evaluation Design (1:30)

- Use only the ten audio features; exclude IDs, text metadata, genre, explicitness, and popularity-derived inputs.
- Collapse 114,000 source rows to 89,741 unique tracks, averaging popularity for 720 IDs with conflicting scores.
- Reserve a stratified 20% holdout (17,949 tracks) first. Use a seed-42 sample of 10,000 tracks from the remaining 71,792 for development; the older 8,000/2,000 validation split is preliminary.
- Phase 6 compared models with five-fold stratified CV; Phase 7 selected settings using development data and evaluated the holdout once. No track IDs overlap.
- Keep preprocessing inside model pipelines. Retain duration extremes; raw vs. `log1p(duration_ms)` CV differences were small.
- The duration diagnostic flagged 5,344 tracks above the 392,666 ms IQR bound; the maximum was 5,237,295 ms. No duration records were removed.
- A fresh-kernel run in the documented Python 3.11 `spotify-ml` environment completed all 15 code cells and rendered eight figures.

**Speaker:** Adrian Pelaez \
**Graphic:** Draw the unique-track → holdout/development workflow from Section 6; use the duration diagnostic in Section 4 as the optional secondary visual. \
**Statistics:** Five folds, stratified by popularity deciles, shuffled with seed 42; eight figures rendered on the clean run. \
**Sources:** `spotify_model_training.ipynb`, Sections 5 through 7 and 10-11; Phase 5 preparation findings

## Slide 7: Models and Metrics (1:30)

- The comparison includes a mean baseline, Ridge, KNN, Decision Tree, Random Forest, degree-2 Polynomial Ridge, RBF SVR, and MLP variants.
- The MLP comparison uses ReLU and tanh activations with the same hidden-layer sizes.
- MAE is the primary metric and is read as typical error in popularity points. RMSE gives larger misses more weight. R-squared summarizes variance explained.
- Within-5/10/15-point rates are supplemental tolerance rates, not classification accuracy.

**Speaker:** Hector Borjas \
**Graphic:** Compact model-family table from the registry in Section 7; use final finalist metrics from Section 11 rather than preliminary Section 9 results. \
**Source:** `spotify_model_training.ipynb`, Sections 3, 5, 7, 8, and 10

## Slide 8: Model Results (3:00)

| Model | Development CV MAE | Holdout MAE | Holdout RMSE | Holdout R-squared |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | 15.347 | 15.302 | 19.202 | 0.1303 |
| RBF SVR | 15.577 | 15.537 | 19.741 | 0.0809 |
| KNN | 15.651 | 15.354 | 19.636 | 0.0906 |
| Mean baseline | 17.241 | 17.235 | 20.591 | approximately 0 |

- The holdout contains 17,949 tracks; candidates and settings were chosen using development folds.
- Random Forest reduces holdout MAE by 1.933 points (about 11.2%) versus the mean baseline, but R-squared indicates modest signal.
- All three finalists beat the baseline on overall holdout MAE; range-level errors still vary substantially.

**Speaker:** Vivian Rincon Dib \
**Graphic:** Final holdout comparison chart and results table in Section 11; pair with the CV ranking in Section 10. \
**Figure cell:** `d7a8b9c3` \
**Statistics:** Holdout contains 17,949 unique tracks; each selected configuration was evaluated once after CV selection. \
**Source:** `spotify_model_training.ipynb`, Sections 8 through 11. `README.md` contains earlier raw-row exploratory figures; do not present those as results from this unique-track split.

## Slide 9: Optimization and Iteration (2:00)

- Hypothesis: audio features can outperform a constant mean prediction. Five-fold CV found Random Forest MAE 15.347 versus 17.241 for the mean baseline, so it advanced with SVR and KNN.
- Each finalist was compared on raw/log-duration features using development CV. Random Forest also compared feature counts of 5, 8, and 10 using mutual-information selection fitted within each training fold.
- Selected settings: Random Forest `max_depth=None`, `min_samples_leaf=2`, all ten features (`k=10`), raw duration; SVR `C=10`, `gamma="scale"` (log duration); KNN `n_neighbors=15`, `weights="distance"` (log duration).
- Hypothesis: tuning, log duration, or a smaller Random Forest feature set would meaningfully improve the finalists. The search retained the Phase 6 tree parameters and selected all ten features; raw-duration CV MAE was 16.087 (k=5), 15.531 (k=8), and 15.347 (k=10). Log-duration changes were small (SVR 15.621 to 15.577, KNN 15.652 to 15.651; Random Forest raw duration was 15.347 vs. 15.348 log). Decision: keep the CV-selected variants, but do not claim a meaningful feature-engineering gain.
- On the final holdout evaluation, tuned finalists' MAEs are 15.302 (Random Forest), 15.537 (SVR), and 15.354 (KNN), versus 17.235 for the mean baseline.

**Speaker:** Hector Borjas \
**Graphic:** Tuning comparison by feature set and selected-configuration table in Section 11; final holdout comparison is immediately below it. \
**Figure cell:** `c3d4e5f7` \
**Statistics:** The random forest feature selector is trained only on each CV training fold; selected feature names are reported after refitting on all development rows. \
**Sources:** `spotify_model_training.ipynb`, Sections 10-11; experiment log from Phase 8

## Slide 10: Error Analysis and Limitations (2:00)

- Holdout errors are largest at the popularity extremes. For Random Forest, MAE is 24.063 in the lowest quintile and 26.515 in the highest, versus 5.308 for scores from 26 to 40.
- The finalists reduce error versus the mean baseline in the low and high quintiles; the mean baseline remains better in the 26-40 range (MAE 3.657 versus 5.308 for Random Forest).
- Training fit overstates generalization: Random Forest mean fold training R-squared 0.8255 vs. OOF 0.1228; KNN 0.9906 vs. 0.0641. The Decision Tree's OOF R-squared was -0.7285.
- Popularity reflects exposure, promotion, playlists, artist recognition, and time-dependent listening as well as audio. These audio-only models do not observe those factors; the best holdout R-squared is 0.1303.
- The holdout is one split from this dataset and has been reported in earlier project iterations; it is not an untouched external benchmark. Averaging popularity for 720 conflicting repeated IDs also combines different observed scores.

**Speaker:** Vivian Rincon Dib \
**Graphic:** Holdout MAE-by-popularity-quintile table in Section 11; residual-versus-prediction plots for the top three CV models in Section 10. \
**Figure cell:** `c3d4e5f9` \
**Statistics:** Holdout error ranges are descriptive only; they were not used to select or tune models. \
**Sources:** `spotify_model_training.ipynb`, Sections 10-11; experiment log

## Slide 11: Conclusion (1:00)

- The selected Random Forest predicts popularity with holdout MAE 15.302, about 11.2% lower than the mean baseline's 17.235.
- Its holdout R-squared is 0.1303: audio features provide modest predictive signal, but most popularity variation remains unexplained.
- Errors remain high at low and high popularity; the score may reflect exposure and artist/platform factors beyond audio.
- Regression is the better fit for this project's popularity-prediction question. The earlier 114-genre classification metrics are not directly comparable.
- Conclusion: popularity is partly predictable from audio, but this model is not a measure of musical quality and does not establish causation.

**Speaker:** Joseph Molina \
**Visual:** One-number callout: Random Forest holdout MAE 15.302 vs. mean baseline 17.235; add R-squared 0.1303 as the limitation. \
**Statistics:** Phase 7 holdout metrics for the selected configurations; R-squared and error range support the stated limitations. \
**Source:** `spotify_model_training.ipynb`, Sections 11-12

## Slide 12: Questions (2:00)

- Questions and discussion
- Backup visuals: feature associations in Section 4 and model/error tables in Sections 10-11.
- Use Backup Slide A for the all-model comparison and Backup Slides B-J for individual model settings and results.

**Speaker:** Joseph Molina (moderator) \

## Backup Slide A: Full Model Comparison (not timed)

All nine Phase 6 models used the same ten raw-duration features and five-fold stratified CV (seed 42). MAE is in popularity points. The full metric table and pipeline definitions are in `spotify_model_training.ipynb`, Sections 7 and 10.

**Speaker:** Q&A reference \
**Source:** `spotify_model_training.ipynb`, Sections 7 and 10

| Model | Main settings | Pooled OOF MAE | Takeaway |
|---|---|---:|---|
| Random Forest Regressor | 100 trees, `max_depth=None`, `min_samples_leaf=2` | 15.347 | Best CV MAE; train/CV gap indicates overfitting. |
| RBF SVR | `C=10`, `epsilon=2`, `gamma="scale"` | 15.621 | One of the three CV finalists. |
| KNN Regressor | `n_neighbors=15`, `weights="distance"` | 15.652 | One of the three CV finalists; very high training fit did not generalize. |
| Small MLP (tanh) | Hidden layers `(64, 32)`, `alpha=0.0001` | 15.936 | Slightly better than the mean baseline. |
| Small MLP (ReLU) | Hidden layers `(64, 32)`, `alpha=0.0001` | 15.957 | Similar to tanh; below the three finalists. |
| Polynomial Ridge | Degree 2, `alpha=10` | 16.163 | Better than baseline, but not a finalist. |
| Ridge | `alpha=1` | 16.722 | Modest improvement over baseline. |
| Mean Baseline | Predicts training-target mean | 17.241 | Reference point for all models. |
| Decision Tree Regressor | Default depth/leaf settings, seed 42 | 20.884 | Worse than baseline; negative CV R-squared. |

## Backup Slide B: Mean Baseline (not timed)

- Predicts the development-training target mean for every track; it is a reference baseline, not a learned audio-feature model.
- Phase 6 pooled out-of-fold CV: MAE 17.241 and R-squared approximately 0.
- Locked holdout: MAE 17.235, RMSE 20.591, and R-squared approximately 0.
- Random Forest lowers holdout MAE by 1.933 popularity points (about 11.2%) against this baseline.

**Speaker:** Joseph Molina (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7, 10, and 11

## Backup Slide C: Ridge Regression (not timed)

- Linear regression with L2 regularization (`alpha=1`); the shared pipeline standardizes the ten audio features.
- Phase 6 pooled out-of-fold CV: MAE 16.722 and R-squared 0.0287, a modest improvement over the mean baseline.
- Holdout results are not reported; Ridge was not among the three finalists evaluated in Phase 7.
- Its result suggests limited linear predictive signal from the fixed audio-only features.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7 and 10

## Backup Slide D: KNN Regressor (not timed)

- Uses standardized audio features and 15-neighbor distance weighting; tuning selected `log1p(duration_ms)` and retained all other features.
- Phase 6 pooled out-of-fold CV: MAE 15.652 and R-squared 0.0641; tuned development CV MAE: 15.651.
- Locked holdout: MAE 15.354, RMSE 19.636, and R-squared 0.0906.
- The near-perfect mean training-fold R-squared (0.9906) versus OOF R-squared (0.0641) shows a large generalization gap.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7, 10, and 11

## Backup Slide E: Decision Tree Regressor (not timed)

- A single tree with default depth and leaf-size settings (`random_state=42`); scaling is present in the shared pipeline but is not needed for tree splits.
- Phase 6 pooled out-of-fold CV: MAE 20.884 and R-squared -0.7285, worse than the mean baseline.
- Holdout results are not reported; this model did not advance to Phase 7.
- Training-fold R-squared was 0.9906, showing severe overfitting relative to its poor OOF performance.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7 and 10

## Backup Slide F: Random Forest Regressor (not timed)

- Ensemble of 100 trees with `max_depth=None` and `min_samples_leaf=2`; fold-local feature selection retained all ten features.
- Phase 6 pooled out-of-fold CV: MAE 15.347 and R-squared 0.1228; tuned CV kept the same tree settings and raw duration.
- Locked holdout: MAE 15.302, RMSE 19.202, and R-squared 0.1303, the best holdout MAE among the reported models.
- Holdout MAE is 1.933 points (about 11.2%) below the mean baseline, but the explained variance remains modest.

**Speaker:** Vivian Rincon Dib (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7, 10, and 11

## Backup Slide G: Polynomial Ridge (not timed)

- Degree-2 polynomial feature expansion followed by Ridge regression (`alpha=10`), with standardization in the shared pipeline.
- Phase 6 pooled out-of-fold CV: MAE 16.163 and R-squared 0.0598, better than the baseline but behind the three finalists.
- Holdout results are not reported; this model was not evaluated in the final holdout comparison.
- Adding pairwise and squared terms did not outperform the tuned Random Forest, SVR, or KNN candidates.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7 and 10

## Backup Slide H: RBF Support Vector Regression (not timed)

- RBF-kernel SVR with `C=10`, `epsilon=2`, `gamma="scale"`, and `max_iter=20,000`; tuning selected `log1p(duration_ms)`.
- Phase 6 pooled out-of-fold CV: MAE 15.621 and R-squared 0.0709; tuned development CV MAE: 15.577.
- Locked holdout: MAE 15.537, RMSE 19.741, and R-squared 0.0809.
- The small tuning gain kept SVR among the finalists, but its holdout MAE was higher than Random Forest and KNN.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7, 10, and 11

## Backup Slide I: Small MLP (ReLU) (not timed)

- Feed-forward neural regressor with hidden layers `(64, 32)`, ReLU activation, `alpha=0.0001`, and early stopping.
- Phase 6 pooled out-of-fold CV: MAE 15.957 and R-squared 0.0739.
- Holdout results are not reported; the MLP was not among the three models selected for Phase 7.
- It modestly beats the mean baseline on CV MAE but does not outperform the tuned finalists.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7 and 10

## Backup Slide J: Small MLP (tanh) (not timed)

- Feed-forward neural regressor with hidden layers `(64, 32)`, tanh activation, `alpha=0.0001`, and early stopping.
- Phase 6 pooled out-of-fold CV: MAE 15.936 and R-squared 0.0808.
- Holdout results are not reported; the MLP was not among the three models selected for Phase 7.
- It slightly outperforms the ReLU variant on CV MAE, but remains behind the tuned finalists.

**Speaker:** Hector Borjas (Q&A reference) \
**Source:** `spotify_model_training.ipynb`, Sections 7 and 10

## Update Log

- Phase 7 now compares fold-local mutual-information selection at k=5, 8, and 10; cross-validation retained all ten features.
- Phases 1-9 supplied the data audit, EDA, preparation protocol, cross-validation, tuning, holdout results, interpretation, and clean-run evidence now referenced by the slides.
- Phase 10 assigns all five speakers, finalizes the 18-minute talk plus 2-minute Q&A outline, and adds a full-model comparison plus one untimed slide per model.
- `PRESENTATION_SPEAKER_NOTES.md` is the running slide-by-slide speaker and study guide. The PowerPoint builder parses visible slide text and tables from this Markdown outline and adds the guide's slide notes.
- Remaining team actions: confirm submission/presentation status and verify the deck on the presentation machine before reusing it.
