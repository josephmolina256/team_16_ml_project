# Final Project Plan

## Project Scope

The primary task is supervised regression: predict a Spotify track's popularity score from 0 to 100 using audio features. Genre classification is retained as background evidence for the decision to change the target, not as the primary model comparison.

The confirmed plan uses the ten audio features in `spotify_model_training.ipynb` and compares a mean baseline, Ridge Regression, KNN Regressor, Decision Tree Regressor, Random Forest Regressor, degree-2 Polynomial Ridge, RBF SVR, and ReLU/tanh small MLP variants.

## Current Assessment

- The README defines the regression target, dataset, initial approach, and preliminary reason for changing from classification.
- The primary regression notebook has been freshly executed through Phase 6; all 13 code cells completed without errors, with cross-validation tables and diagnostic plots saved.
- The primary notebook contains the project EDA. `popularity_feature_analysis.ipynb` remains available as supporting detail.
- The current worktree reports `initial_exploration.ipynb` as deleted, and `genre_feature_analysis.ipynb` is not present. Confirm whether these were intentionally removed. Recreate or restore the needed EDA evidence if it is not available elsewhere.
- Model and task owners are assigned in the README, and the current model lineup has been confirmed with the instructor.
- `FINAL_PRESENTATION.md` is the working text outline for the slide deck. The finished slide file and final results are still to be prepared.

## Phases

### Phase 0: Confirm Scope, Requirements, and Owners

**Rubric connection:** Supports the full project. This phase is not separately scored.

1. Confirm popularity regression as the primary task and keep the original classification metrics as supporting context.
2. Confirm with the instructor which models taught in class must be included. **Confirmed:** the current lineup covers the course requirements, including Random Forest for ensemble learning and MLP variants for deep learning. The registry compares ReLU and tanh activations with the same hidden-layer sizes.
3. Assign a specific owner to every model and project task. The README now assigns each current model, evaluation, feature work, repository coordination, and presentation/report responsibilities.
4. Confirm the presentation slot and work backward from the requirement to submit materials before the presentation. The slot is December 2, 2026 at 9:45 a.m.

**Completion evidence:** Complete. The README lists the confirmed model lineup, assigns owners to models and project tasks, and records the presentation slot.

### Phase 1: Data Matrix (3 points)

**Goal:** Demonstrate that the data can be loaded and represented as a model-ready matrix.

1. Load `data/spotify-tracks-dataset.csv` with a repository-relative path.
2. Report row and column counts, column names, data types, and missing-value counts.
3. Identify the target column, `popularity`, and define `X` from the agreed audio feature list.
4. Check for duplicate rows and repeated track IDs. Duplicate rows and repeated tracks are different checks.

**Completion evidence:** Complete. The notebook loads the dataset, validates required numeric columns, reports the schema and missingness, shows the shapes of `X` and `y`, and distinguishes exact duplicate rows from repeated track IDs. The audit found 114,000 rows and 22 columns, no exact duplicate rows, and 16,641 repeated track IDs affecting 40,900 rows. The three missing values are in metadata columns (`artists`, `album_name`, and `track_name`); no rows were removed.

### Phase 2: Define the Machine Learning Problem (5 points)

**Goal:** Explain why the target and learning approach match the project question.

1. State the question: how well can the selected audio descriptors predict a track's Spotify popularity score?
2. Define this as supervised regression with a continuous target from 0 to 100.
3. Explain that popularity also reflects exposure, promotion, and artist recognition, which are not represented by the audio-only inputs.
4. Exclude identifiers, artist and track text, and popularity-derived information from the audio-only model.
5. Explain why MAE, RMSE, and R-squared are appropriate. Use percentage within a point tolerance only as an additional intuitive measure, not as classification accuracy.

**Progress:** Complete for the notebook and the `FINAL_PRESENTATION.md` working slide outline. Both state the research question, regression target, audio-only feature policy, limitations, and metric interpretation. The finished slide deck and final results remain part of Phase 10.

**Completion evidence:** Complete for the current notebook and presentation outline; use the same framing in the finished slide deck.

### Phase 3: Exploratory Data Analysis (18 points)

**Goal:** Use statistics and visualizations to understand the target, predictors, and potential modeling risks.

1. Show popularity distribution and summary statistics, including minimum, maximum, median, spread, and any skew or concentration at score boundaries.
2. Visualize distributions of the ten audio features and inspect their scales and skew.
3. Show feature relationships with popularity using Pearson and Spearman correlations, mutual information, and a small number of readable plots.
4. Inspect potentially influential outliers, especially extreme track durations. Do not remove or cap values without documenting a data-based reason.
5. Examine popularity ranges and, where useful, genre-level error or distribution differences. Popularity is the regression target, so discuss its distribution rather than applying classification-only class-balancing language.
6. Interpret effect sizes and predictive usefulness. Small p-values alone do not show that a feature will improve held-out predictions.

**Progress:** Complete. The main notebook now reports target and feature distributions, Pearson/Spearman/MI associations, duration IQR flags, and descriptive genre medians. Slides 4-6 in `FINAL_PRESENTATION.md` now reference the verified findings and notebook sections. All 114,000 rows were retained. Main findings: popularity mean 33.24, median 35, skew 0.046; strongest absolute Pearson association is instrumentalness (-0.0951); duration and tempo rank highest by mutual information (0.4464 and 0.4439); 5,344 durations exceed the 1.5-IQR upper bound. These are descriptive signals only.

**Completion evidence:** The final notebook contains labeled, explained plots and concise findings that inform feature selection and preparation decisions. Outlier flags are not treated as automatic removals.

### Phase 4: Define the Project Plan (5 points)

**Goal:** Make the modeling sequence and evaluation choices explicit.

1. Use a reproducible 10,000-row sample for development, stratified by popularity ranges.
2. After Phase 5 resolves repeated-track handling, reserve a final holdout before drawing the 10,000-row development sample. Keep the final holdout out of feature, model, and hyperparameter selection.
3. Compare a mean-prediction baseline with the agreed regression models.
4. Use a pipeline for model-specific preprocessing and explain why scaling is needed for distance-based and gradient-based models.
5. Define MAE as the primary comparison metric, with RMSE, R-squared, tolerance rates, and residual analysis as supporting evidence.
6. Use the full dataset only for the selected final experiments if runtime permits.

**Progress:** Complete. The protocol is documented. Phase 5 builds the unique-track holdout before sampling development data; the old random-row results remain historical preliminary results. Phase 6 compares models with training-only cross-validation, and Phase 7 evaluates the selected models once on the locked holdout.

**Completion evidence:** The protocol is documented before final results are interpreted. Phase 5 implements the final holdout; Phase 6 implements comparable development cross-validation, and Phase 7 evaluates the selected finalists on the holdout once after tuning.

### Phase 5: Data Preparation (15 points)

**Goal:** Produce clean, leakage-safe examples and document every transformation.

1. Check missingness in `track_id`, the target, and selected features. Keep rows complete on those required columns; current data has no such missing values. Missing metadata is irrelevant to the audio-only matrix.
2. Report exact duplicate rows, then collapse repeated `track_id`s to one example. The ten audio features are identical within repeated IDs; aggregate popularity by the approved arithmetic mean.
3. Investigate extreme values and document whether to retain, transform, or remove them. Retain duration extremes; use `log1p(duration_ms)` as a separate feature-set candidate rather than silently dropping or capping records.
4. Exclude IDs and text metadata from the audio-only feature matrix.
5. Keep scaling inside each model pipeline so it is fit only on training data.
6. Preserve the ten-feature baseline and prepare the approved log-duration alternative. Do not add discrete fields such as key, mode, or explicitness to the baseline; test any later expansion as a separate feature set.
7. Perform feature selection only within training data, using a documented method such as permutation importance or a feature-set ablation.

**Progress:** Complete. The notebook applies the approved per-track aggregation, reserves the stratified holdout before sampling the 10,000-row development set, retains duration extremes, and prepares the alternate log-duration features. All 114,000 rows have no missing values in the required model columns; aggregation produces 89,741 unique tracks, averaging popularity for 720 conflicting IDs. Current development validation is separate from the locked holdout.

**Completion evidence:** A table or notebook section lists each cleaning, exclusion, encoding, scaling, and feature-engineering decision and its reason. The holdout is not passed to the model runner.

### Phase 6: Model Building and Evaluation (20 points)

**Goal:** Fit the required regression models and compare them fairly.

1. Implement or verify factories for the mean baseline, Ridge, KNN, Decision Tree, Random Forest, Polynomial Ridge, RBF SVR, and ReLU/tanh MLP variants, plus any required course models identified in Phase 0.
2. Use the same input features and training data for the baseline comparison.
3. Compare models using MAE, RMSE, and R-squared. Also report train-versus-test performance and the percentages within 5, 10, and 15 popularity points.
4. Compare models on the full 10,000-track development sample using five-fold `StratifiedKFold`, stratified by popularity deciles with shuffle and seed 42. Fit preprocessing separately inside every fold, and keep the final holdout untouched.
5. Report pooled out-of-fold MAE, RMSE, R-squared, tolerance rates within 5/10/15 points, and mean fold training R-squared. Select the top three non-baseline models by out-of-fold MAE.
6. Save out-of-fold predictions and residuals for the selected candidates. Plot residuals against predictions and summarize MAE by popularity quintile.
7. Explain what each result means in popularity points. Do not describe regression error as accuracy.

**Completion evidence:** Complete. The notebook contains the cross-validation comparison, out-of-fold diagnostics, and a short interpretation. Five-fold stratified CV on the full 10,000-track development sample ranks Random Forest first (pooled OOF MAE 15.347, RMSE 19.275, R-squared 0.1228), followed by RBF SVR (MAE 15.621) and KNN (MAE 15.652). The mean-baseline MAE is 17.241. The final holdout remained unused during Phase 6 and was evaluated once in Phase 7.

**Progress:** Complete. The notebook ran cleanly with all 13 code cells executed. It reports pooled out-of-fold MAE, RMSE, R-squared, tolerance rates, mean fold training R-squared, model ranking, residual plots, and MAE by popularity quintile. The selected candidates and verified findings are recorded in `FINAL_PRESENTATION.md`. The holdout was not accessed until Phase 7.

### Phase 7: Model Optimization (10 points)

**Goal:** Show whether careful feature or parameter choices improve results.

1. Tune only the three Phase 6 finalists (Random Forest, RBF SVR, KNN) with the same five stratified folds on the 10,000-track development sample.
2. Use a compact two-setting grid per model and feature set: Random Forest `(max_depth=None, min_samples_leaf=2)` versus `(20, 5)`; SVR `(C=10, gamma="scale")` versus `(30, 0.02)`; KNN `(n_neighbors=15, weights="distance")` versus `(30, "uniform")`. Other parameters remain at their Phase 6 values. This is 60 total fits across both feature sets and five folds.
3. Compare raw duration with the prepared `log1p(duration_ms)` feature set. Select the best configuration per model using mean five-fold MAE, with preprocessing fit inside each fold.
4. After settings are fixed, refit each selected finalist on the same 10,000 development examples and evaluate it once on the locked holdout, alongside the mean baseline. Do not use holdout results to retune or select settings.
5. Report CV and holdout MAE, RMSE, R-squared, tolerance rates, and holdout error by popularity range. State whether tuning or the duration transformation meaningfully improves on the baseline.

**Completion evidence:** Complete. The notebook compares two settings per finalist on raw and log-duration features using five-fold development CV, then evaluates the selected configuration for each finalist and the mean baseline once on the holdout. Random Forest is selected with raw duration and its existing settings (`max_depth=None`, `min_samples_leaf=2`); its CV MAE is 15.347 and holdout MAE/RMSE/R-squared are 15.302/19.202/0.1303. The mean-baseline holdout MAE is 17.235. The log-duration alternative changes CV MAE only slightly (SVR 15.621 to 15.577; KNN 15.652 to 15.651), so it offers no meaningful improvement.

**Progress:** Complete. The notebook ran successfully with all 15 code cells executed. Grid-search results, selected settings, holdout metrics, and holdout MAE by popularity quintile are saved. The locked holdout was used only after settings were selected and was not used for retuning.

### Phase 8: Critical Thinking and Iteration (8 points)

**Goal:** Demonstrate that model outcomes inform the next experiment and the final conclusion.

1. Keep a brief experiment log with the hypothesis, change, observed results, and decision.
2. Compare models against the mean baseline, not just against one another.
3. Discuss overfitting through training and validation performance, and explain large residuals or weak score ranges.
4. Explain the limitations of popularity as a target and the limits of audio-only data.
5. State whether the regression task is more useful for this project than the original 114-genre classification task, using evidence rather than claiming that a lower numerical error is directly comparable to classification accuracy.

**Progress:** Complete. The training notebook now has an experiment log linking hypotheses, comparisons, results, and decisions across Phases 6-7. It interprets model performance against the mean baseline, documents training-to-CV generalization gaps and holdout errors by popularity range, states dataset/audio-only limitations, and explains why regression fits the project's chosen question without comparing unlike classification and regression metrics. Presentation Slides 9-11 now reflect those findings.

**Completion evidence:** The notebook and presentation outline conclude that the CV-selected Random Forest lowers holdout MAE by about 11.2% versus the mean baseline, while its R-squared of 0.1303 and high errors at popularity extremes limit the claim to modest predictive signal. They distinguish evidence from causation and note the single-source holdout and repeated-track aggregation limitations.

### Phase 9: Functionality and Reproducibility (8 points)

**Goal:** Ensure the delivered notebook runs reliably from a clean kernel.

1. Confirm the documented Conda environment has the required packages.
2. Restart the kernel and run the primary notebook from top to bottom.
3. Check that the dataset path resolves, every model cell completes or is explicitly skipped, plots render, and no cell depends on hidden prior state.
4. Use fixed random seeds and save fresh outputs only after the final run.
5. If a slow model exceeds the available time, provide a documented switch or sample-size setting and clearly label which models were run.

**Progress:** Complete. Verified the documented Python 3.11 Conda environment (`spotify-ml`; pandas 3.1.1, matplotlib 3.11.2, scikit-learn 1.9.1, nbclient 0.11.0); all `requirements.txt` dependencies are installed and `pip check` found no broken requirements. Corrected the notebook kernel metadata to match the README's `Python (spotify-ml)` kernel. A fresh-kernel run completed all 15 code cells with no errors or warning outputs and rendered eight figures. The default 10,000-track development sample and seed 42 were used; the holdout contains 17,949 tracks with no ID overlap.

**Completion evidence:** The notebook is saved with current outputs from the clean run, a matching kernel specification, and no cell depending on hidden prior state. The repository-relative dataset path resolves and the reproducible sample/split configuration is explicit.

### Phase 10: Final Presentation (8 points)

**Goal:** Present the project clearly and share participation across the group.

1. Maintain `FINAL_PRESENTATION.md` as the slide source, using verified notebook outputs and citing the source section for every figure and statistic.
2. Prepare a 20-minute presentation covering the problem, dataset, plan, EDA, preparation, models, experiments, results, limitations, and conclusion. This outline allocates 18 minutes to the talk and 2 minutes to Q&A.
3. Use readable plots and explain MAE, RMSE, and R-squared in context. Show the mean baseline and the improvement from tuned models without comparing regression and classification metrics directly.
4. Assign speaking sections to all group members and rehearse timing and transitions.
5. Submit the notebook and presentation before the assigned presentation time, December 2, 2026 at 9:45 a.m.

**Progress:** The approved Markdown outline is finalized with verified results, timing, and notebook figure/statistic references. Per the user's decision, speaker placeholders remain and no PowerPoint file was created. Assigning speakers, transferring visuals into the group's presentation platform, rehearsing, and submitting remain team actions; the full Phase 10 rubric is not yet complete.

**Completion evidence:** The Markdown outline provides a time-coded 12-slide script and source callouts for all visuals/results. Final completion additionally requires the team to assign all five presenters, rehearse, and submit the presentation and notebook.

## Remaining Presentation Actions

1. Assign speakers so all five group members present.
2. Transfer the referenced notebook visuals into the group's chosen presentation platform.
3. Rehearse the 18-minute talk, transitions, and 2-minute Q&A.
4. Submit the notebook and presentation before the scheduled presentation.
