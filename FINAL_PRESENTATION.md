# Final Presentation: Slide Outline

**Project:** Predicting Spotify Track Popularity from Audio Features \
**Presentation:** 20 minutes, December 2, 2026 at 9:45 a.m. \
**Group:** Joseph Molina, Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas

This is the finalized Markdown slide outline. `scripts/build_presentation.py` builds the editable PowerPoint companion, mirrors the slide content here, embeds figures from the executed notebook outputs, and copies each slide's full Markdown section into its speaker notes.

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
**Sources:** `spotify_model_training.ipynb`, Sections 2 and 4; `popularity_feature_analysis.ipynb`, Section 1

## Slide 5: Audio Feature Relationships (2:00)

- Linear associations with popularity are weak; mutual information ranks duration and tempo highest. The ten-feature chart summarizes Pearson, Spearman, and mutual-information results.
- Explain that association is not the same as reliable held-out prediction.
- The largest absolute Pearson correlation is instrumentalness at -0.0951. Duration and tempo have the highest mutual-information scores, about 0.446 and 0.444.
- Duration, speechiness, and instrumentalness have long right tails; loudness is left-skewed.

**Speaker:** Dale Bittner \
**Graphic:** Ten-feature distribution grid and Pearson/Spearman plus mutual-information comparison from Section 4, “Audio feature relationships with popularity.” \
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

- The three Phase 6 finalists were tuned using five-fold CV, then each selected configuration and the mean baseline were scored once on the locked holdout.
- The selected Random Forest (raw duration) leads on holdout: MAE 15.302, RMSE 19.202, R-squared 0.1303. The baseline has MAE 17.235, RMSE 20.591, and R-squared approximately 0.
- RBF SVR (log duration) has holdout MAE 15.537; KNN (log duration) has 15.354. All three finalists outperform the baseline on overall holdout MAE.
- The selected configurations have mean CV MAE of 15.347 (Random Forest), 15.577 (SVR), and 15.651 (KNN). Random Forest's fold-training R-squared was 0.8255, far above its out-of-fold R-squared 0.1228.
- Holdout results are reported as a final evaluation, not used to retune or change the CV-based selections.

**Speaker:** Vivian Rincon Dib \
**Graphic:** Final holdout comparison chart and results table in Section 11; pair with the CV ranking in Section 10. \
**Statistics:** Holdout contains 17,949 unique tracks; each selected configuration was evaluated once after CV selection. \
**Source:** `spotify_model_training.ipynb`, Sections 8 through 11. `README.md` contains earlier raw-row exploratory figures; do not present those as results from this unique-track split.

## Slide 9: Optimization and Iteration (2:00)

- Hypothesis: audio features can outperform a constant mean prediction. Five-fold CV found Random Forest MAE 15.347 versus 17.241 for the mean baseline, so it advanced with SVR and KNN.
- Each finalist was compared under two parameter settings and both raw/log-duration feature sets; mean five-fold development MAE determined selection.
- Selected settings: Random Forest `max_depth=None`, `min_samples_leaf=2` (raw duration); SVR `C=10`, `gamma="scale"` (log duration); KNN `n_neighbors=15`, `weights="distance"` (log duration).
- Hypothesis: tuning and log duration would meaningfully improve the finalists. The search retained the Phase 6 hyperparameters; log-duration CV MAE changes were small (SVR 15.621 to 15.577, KNN 15.652 to 15.651; Random Forest raw duration was 15.347 vs. 15.348 log). Decision: keep the CV-selected variants, but do not claim a meaningful feature-engineering gain.
- On the one-time holdout, tuned finalists' MAEs are 15.302 (Random Forest), 15.537 (SVR), and 15.354 (KNN), versus 17.235 for the mean baseline.

**Speaker:** Hector Borjas \
**Graphic:** Tuning comparison by feature set and selected-configuration table in Section 11; final holdout comparison is immediately below it. \
**Statistics:** Selected configurations and metrics are from the saved Phase 7 notebook run. \
**Sources:** `spotify_model_training.ipynb`, Sections 10-11; experiment log from Phase 8

## Slide 10: Error Analysis and Limitations (2:00)

- Holdout errors are largest at the popularity extremes. For Random Forest, MAE is 24.063 in the lowest quintile and 26.515 in the highest, versus 5.308 for scores from 26 to 40.
- The finalists reduce error versus the mean baseline in the low and high quintiles; the mean baseline remains better in the 26-40 range (MAE 3.657 versus 5.308 for Random Forest).
- Training fit overstates generalization: Random Forest mean fold training R-squared 0.8255 vs. OOF 0.1228; KNN 0.9906 vs. 0.0641. The Decision Tree's OOF R-squared was -0.7285.
- Popularity reflects exposure, promotion, playlists, artist recognition, and time-dependent listening as well as audio. These audio-only models do not observe those factors; the best holdout R-squared is 0.1303.
- The holdout is one split from this dataset; averaging popularity for 720 conflicting repeated IDs combines different observed scores.

**Speaker:** Vivian Rincon Dib \
**Graphic:** Holdout MAE-by-popularity-quintile table in Section 11; residual-versus-prediction plots for the top three CV models in Section 10. \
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
**Statistics:** One-time holdout results from Phase 7; R-squared and error range support the stated limitations. \
**Source:** `spotify_model_training.ipynb`, Sections 11-12

## Slide 12: Questions (2:00)

- Questions and discussion
- Backup visuals: feature associations in Section 4 and model/error tables in Sections 10-11.
- Use Backup Slide A for all-model settings, cross-validation MAE, and model-specific takeaways.

**Speaker:** Joseph Molina (moderator) \

## Backup Slide A: Full Model Comparison (not timed)

All nine Phase 6 models used the same ten raw-duration features and five-fold stratified CV (seed 42). MAE is in popularity points. The full metric table and pipeline definitions are in `spotify_model_training.ipynb`, Sections 7 and 10.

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

## Update Log

- Phases 1-9 supplied the data audit, EDA, preparation protocol, cross-validation, tuning, one-time holdout results, interpretation, and clean-run evidence now referenced by the slides.
- Phase 10 assigns all five speakers, finalizes the 18-minute talk plus 2-minute Q&A outline, and adds a full-model backup comparison.
- `FINAL_PRESENTATION.pptx` is generated from this outline and the saved notebook figures by `scripts/build_presentation.py`.
- Remaining team actions: rehearse transitions and submit the materials before the scheduled presentation.
