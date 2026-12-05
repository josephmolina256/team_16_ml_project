# Presentation Speaker Notes and Team Study Guide

This is the living guide for the presentation. Slide sections contain concise speaking bullets, useful specifics, and notebook references. The PowerPoint build script copies each slide section into that slide's speaker notes.

When changing a slide or adding a statistic, update this guide and `FINAL_PRESENTATION.md`, verify the claim against `spotify_model_training.ipynb`, then rebuild the deck with `python scripts/build_presentation.py`.

## Slide 1: Title — Joseph

- Introduce the project as predicting Spotify track popularity from audio features.
- Introduce all five team members.
- Preview the presentation: the research question, data and evaluation design, model results, and limitations.
- Keep the focus on predictive signal rather than claiming that audio causes popularity.

**Notebook check:** Project framing is in `spotify_model_training.ipynb`, cells `f1a2b3c4` and `b2c3d4e5`.

**Slide-specific study questions:**

- State the research question in one sentence. What is the project trying to predict?
  - **Answer:** We test how well ten selected Spotify audio features predict a continuous popularity score from 0 to 100.
- What should the audience remember from the presentation?
  - **Answer:** Audio features offer modest predictive signal, but most popularity variation remains unexplained.

## Slide 2: Research Question and Task Choice — Joseph

- Research question: how well can ten selected audio features predict a track's Spotify popularity score from 0 to 100?
- The current task is supervised regression because the target is numeric and continuous.
- The project began with 114-genre classification. KNN reached 11.1% accuracy and 0.112 macro F1; uniform guessing among 114 equally represented genres is about 0.9% accuracy.
- The classification result motivated reconsidering the project question; it does not prove that regression is universally better.
- Regression predicts popularity, not musical quality, and the analysis tests prediction rather than causation.
- Classification accuracy/F1 and regression MAE/R-squared answer different questions and must not be compared numerically.

**Notebook check:** Original task and KNN results are in `spotify_genre_classification_deprecated.ipynb`, cells `72f4986f` and `9c6f7fc1`; current task framing is in `spotify_model_training.ipynb`, cell `f1a2b3c4`.

**Slide-specific study questions:**

- Why is predicting popularity a regression task, and why is Logistic Regression not the current model?
  - **Answer:** Popularity is numeric and continuous, while Logistic Regression predicts categories.
- What does the old 11.1% KNN classification accuracy measure? Why can it not be compared directly with MAE?
  - **Answer:** It measures correct genre labels among 114 classes; MAE measures popularity-point error on a different target.
- What does the original classification experiment tell us—and what does it not prove?
  - **Answer:** It shows fine-grained genre classification was difficult, but does not prove regression is universally better.

## Slide 3: Dataset and Data Matrix — Adrian

- The Kaggle source file contains 114,000 rows and 22 columns.
- The target is `popularity`; the baseline uses these ten features:
  - `danceability`: rhythmic suitability for dancing.
  - `energy`: perceived intensity or activity.
  - `loudness`: track loudness, represented in decibels.
  - `speechiness`: presence of spoken-word content.
  - `acousticness`: degree of acoustic character.
  - `instrumentalness`: likelihood that a track contains no vocals.
  - `liveness`: indication of a live performance or audience presence.
  - `valence`: musical positivity conveyed by the track.
  - `tempo`: estimated beats per minute.
  - `duration_ms`: track length in milliseconds.
- The three missing values are in text metadata (`artists`, `album_name`, and `track_name`); none are in the target or audio inputs.
- There are no exact duplicate rows, but 16,641 IDs repeat, affecting 40,900 source rows.
- Repeated IDs have matching audio features. The code collapses them to 89,741 unique tracks and averages popularity for the 720 IDs with conflicting scores.
- Genre, text metadata, identifiers, explicitness, and popularity-derived fields are excluded from the agreed audio-only input set.

**Notebook check:** Schema, missing values, features, and repeated-ID counts are in cell `0ef04eba`; feature consistency and aggregation are in cell `8bbf93bd`.

**Slide-specific study questions:**

- Name all ten input features. Which one is measured in milliseconds?
  - **Answer:** Danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, tempo, and duration_ms; duration_ms is milliseconds.
- Why is genre shown descriptively but excluded from the audio-only inputs?
  - **Answer:** Genre is contextual metadata, not one of the agreed audio inputs, and using it would change the audio-only question.
- Why were repeated IDs aggregated, and why was popularity averaged for 720 of them?
  - **Answer:** Aggregation gives each track ID one example; the 720 IDs had differing popularity values, so their values were averaged.
- Where were the three missing values, and why did they not require model-feature imputation?
  - **Answer:** They were in artist, album, and track-name metadata, while the selected features and target had no missing values.

## Slide 4: Popularity Distribution — Dale

- Popularity ranges from 0 to 100; mean 33.24, median 35, standard deviation 22.31, and skew 0.046.
- About 14.1% of source rows have popularity 0, while about 0.002% have popularity 100.
- The continuous target is concentrated at the low boundary, so report how errors behave across popularity ranges rather than treating popularity as a classification label.
- Genre medians in the displayed lowest/highest groups range from 0 to 66.
- Genre is descriptive context only; it is not included in the model inputs.

**Notebook check:** Target statistics and boundary percentages are in cells `a1b2c3d6` and `a1b2c3d7`; genre medians are in cell `a1b2c3e3`.

**Slide-specific study questions:**

- What do the mean, median, standard deviation, and skew tell us about the target?
  - **Answer:** The center is around 33–35, spread is about 22 points, and skew near zero indicates little overall asymmetry.
- How should we explain the large share of zero scores without treating a continuous target as classification classes?
  - **Answer:** Zero is a boundary pileup in a continuous score, so we stratify by score deciles and examine errors by score range rather than rebalance classes.
- Why are the genre medians descriptive context rather than evidence of model performance?
  - **Answer:** Genre medians summarize groups but genre is excluded from the model, so they say nothing about its predictive performance.

## Slide 5: Audio Feature Relationships — Dale

- The EDA compares feature distributions with Pearson correlation, Spearman correlation, and mutual information.
- Instrumentalness has the largest absolute Pearson correlation with popularity, at -0.0951; this is a weak linear association.
- Duration and tempo have the highest mutual-information scores, 0.4464 and 0.4439. These are rankings within this analysis, not effect sizes comparable to correlation coefficients.
- Duration, speechiness, and instrumentalness have long right tails; loudness is left-skewed.
- The duration histogram uses a log-scaled display axis for readability; that is separate from changing the modeling feature.
- Association is not causation or proof of held-out predictive performance. Predictive utility is evaluated later on development folds.

**Notebook check:** Feature distributions are in cell `a1b2c3d7`; associations and plotted rankings are in cell `a1b2c3d9`.

**Slide-specific study questions:**

- How do Pearson correlation, Spearman correlation, and mutual information differ?
  - **Answer:** Pearson measures linear association, Spearman measures rank-monotonic association, and mutual information captures broader dependence.
- What were the strongest Pearson and mutual-information findings?
  - **Answer:** Instrumentalness had the largest absolute Pearson correlation (-0.0951); duration and tempo had the highest mutual information (0.4464 and 0.4439).
- Why do these associations not establish causation or guarantee predictive performance?
  - **Answer:** They are descriptive relationships in this dataset; prediction must be judged on held-out data and association alone is not causal evidence.
- Why is the duration histogram's log display different from the model's log-duration feature variant?
  - **Answer:** The histogram uses a log axis only for readability, while the model variant transforms the input using log1p(duration_ms).

## Slide 6: Data Preparation and Evaluation Design — Adrian

- Project sequence: aggregate repeated track IDs, reserve the final holdout, develop and select models using training data, then evaluate selected models on the holdout once.
- Deduplication yields 89,741 unique tracks. The 17,949-track holdout is reserved first, leaving 71,792 tracks in the development pool.
- A reproducible 10,000-track development sample is drawn from that pool with seed 42. The rest of the development pool is not used in the sampled comparison.
- Five-fold cross-validation is stratified by popularity deciles; the deciles are used for splitting only, never as model features.
- Preprocessing is inside each model pipeline and is fitted within each training fold. The code asserts that track IDs do not overlap between development and holdout.
- An earlier 8,000/2,000 development split is preliminary; the final model comparison uses five-fold CV on the 10,000-track development sample.
- The 1.5-IQR duration rule flagged 5,344 values above 392,666 ms and 273 below 42,906 ms. These are review flags, not automatic deletion criteria; all records were retained.
- Raw `duration_ms` was compared with `log1p(duration_ms)` during tuning.
- A fresh-kernel run completed all 15 code cells and rendered eight figures.

**Notebook check:** The plan is in cell `b2c3d4e5`; aggregation, sampling, split sizes, and overlap check are in `8bbf93bd`; duration flags are in `a1b2c3e1`; cross-validation is in `c3d4e5f7`.

**Slide-specific study questions:**

- What happened in what order: deduplication, holdout reservation, development sampling, cross-validation, tuning, and final evaluation?
  - **Answer:** We deduplicated first, reserved the holdout, sampled development data, used CV to select settings, and scored the holdout once at the end.
- Why reserve the holdout before drawing the development sample, and how did the code check for ID overlap?
  - **Answer:** Reserving it first protects final evaluation from selection; the code asserts zero track-ID overlap.
- What are the counts for unique tracks, holdout, development pool, and sampled development set?
  - **Answer:** 89,741 unique tracks; 17,949 holdout; 71,792 development pool; 10,000 sampled development tracks.
- What does popularity-decile stratification do, and are those deciles model inputs?
  - **Answer:** It preserves score-range representation across splits and folds; decile labels are used only for stratification, not as predictors.
- Why flag but retain duration extremes?
  - **Answer:** The IQR rule flags unusual values but does not prove errors, so we retained records and compared a log-duration alternative.

## Slide 7: Models and Metrics — Hector

- Nine comparison entries: mean baseline, Ridge, KNN Regressor, Decision Tree Regressor, Random Forest Regressor, degree-2 Polynomial Ridge, RBF SVR, and small MLPs with ReLU and tanh.
- The mean baseline is a reference prediction, not a learned model.
- The models span linear, neighbor-based, tree-based, kernel, polynomial, and neural approaches.
- Standard scaling is in the shared pipeline and is especially important for Ridge, KNN, SVR, and MLP. Tree models do not rely on feature scaling in the same way.
- MAE is the primary metric and expresses average absolute error in popularity points.
- RMSE uses the same units but penalizes larger errors more; R-squared summarizes variance explained. A negative R-squared can indicate worse performance than predicting the mean.
- Within-five/ten/fifteen-point rates are supplemental tolerance rates, not classification accuracy.
- Logistic Regression is not in this regression lineup because it is a classification method; Ridge is the linear regression comparison.

**Notebook check:** Model factories and pipelines are in cell `7436aa00`; metric helpers are in `545aa0e7`; CV runner is in `c3d4e5f7`.

**Slide-specific study questions:**

- Which models were compared, and why include a mean baseline?
  - **Answer:** Ridge, KNN, Decision Tree, Random Forest, Polynomial Ridge, RBF SVR, two MLP variants, and a mean baseline; the baseline is a simple reference.
- What makes MAE the primary metric here? What extra information do RMSE and R-squared provide?
  - **Answer:** MAE is interpretable in popularity points; RMSE emphasizes larger misses, while R-squared summarizes variance explained.
- Why are within-five/ten/fifteen-point rates not classification accuracy?
  - **Answer:** They count predictions within a numeric error tolerance, not correct assignments to discrete classes.
- Why does feature scaling matter more for KNN, Ridge, SVR, and MLP than for tree models?
  - **Answer:** Distance-, regularization-, and optimization-based methods are scale-sensitive, while tree splits depend mainly on feature ordering.

## Slide 8: Model Results — Vivian

- Distinguish development CV from the final holdout. In this workflow, selected configurations were scored after CV; the same split was reported in earlier iterations, so do not describe it as untouched.
- Mean-baseline holdout results: MAE 17.235, RMSE 20.591, R-squared approximately zero.
- Random Forest holdout results: MAE 15.302, RMSE 19.202, R-squared 0.1303.
- Random Forest lowers MAE by 1.933 popularity points, about 11.2%, relative to the mean baseline.
- KNN holdout MAE is 15.354; RBF SVR holdout MAE is 15.537. All three finalists improve on the baseline's overall holdout MAE.
- Selected-configuration CV MAEs: Random Forest 15.347, SVR 15.577, KNN 15.651.
- Random Forest selected `k=10`, retaining all ten input features; testing smaller subsets did not improve development CV MAE.
- Raw-duration CV MAE was 16.087 for k=5, 15.531 for k=8, and 15.347 for k=10.
- An MAE near 15 means average absolute prediction error of about 15 popularity points, not 15% error.
- R-squared 0.1303 is not 13% accuracy; it represents modest explained variance in this evaluation.

**Notebook check:** CV results are in `c3d4e5f7`; selected settings and CV scores are in `d7a8b9c1`; the one-time holdout table is in `d7a8b9c3`.

**Slide-specific study questions:**

- Which number is CV performance and which numbers are final holdout performance?
  - **Answer:** CV MAEs come from development folds; the holdout MAE, RMSE, and R-squared are the final evaluation results for the selected configurations.
- How much did Random Forest reduce holdout MAE versus the mean baseline, in points and approximately as a percentage?
  - **Answer:** It reduced MAE by 1.933 points, about 11.2%, from 17.235 to 15.302.
- Why does R-squared 0.1303 not mean 13% accuracy?
  - **Answer:** R-squared summarizes variance explained; it is not the fraction of predictions that are correct.
- Were the holdout scores used to pick or retune the finalist models?
  - **Answer:** No; settings were chosen using development cross-validation before the holdout was scored once.

## Slide 9: Optimization and Iteration — Hector

- The hypothesis was that audio features could outperform a constant mean prediction. Five-fold CV identified Random Forest, RBF SVR, and KNN as the three finalists.
- Each finalist was tested under two parameter settings and two feature sets: raw duration and log-transformed duration. Random Forest also compares SelectKBest mutual-information selection at k=5, 8, and 10, with the selector fit inside each training fold. This is 100 cross-validation fits across the three models and five folds; `GridSearchCV(refit=True)` also refits the selected configuration for each of the six model/feature-set searches on all 10,000 development rows.
- Random Forest selected raw duration, `max_depth=None`, `min_samples_leaf=2`, and k=10; all ten input features were retained.
- SVR selected log duration, `C=10`, `gamma="scale"`, and retained `epsilon=2`.
- KNN selected log duration, 15 neighbors, and distance weighting.
- Duration-feature differences were small: Random Forest 15.347 raw versus 15.348 log; SVR 15.621 raw versus 15.577 log; KNN 15.652 raw versus 15.651 log.
- The search retained Phase 6 hyperparameter settings. The evidence supports the chosen comparison but not a claim of a major tuning gain.
- The locked holdout was not used during this search.

**Notebook check:** Grid definitions, fit count, and selected configurations are in cell `d7a8b9c1`; experiment decisions are summarized in cell `d7a8b9c5`.

**Slide-specific study questions:**

- How many cross-validation fits did the tuning search run, and what varied across the candidates?
  - **Answer:** 100 fold fits: Random Forest has two tree settings × three feature counts × two duration variants × five folds; SVR and KNN each have two settings × two duration variants × five folds. `refit=True` then fits the winner for each of the six model/feature-set searches on the full development sample.
- Which duration representation and settings were selected for each finalist?
  - **Answer:** Random Forest used raw duration, depth=None, leaf=2, and all ten features; SVR used log duration with C=10/gamma=scale; KNN used log duration with k=15/distance weights.
- Were the tuning gains large enough to claim a major improvement? What was the decision?
  - **Answer:** No; duration changes were small and the search retained the Phase 6 hyperparameter settings.
- Why was the final holdout excluded from tuning?
  - **Answer:** Keeping it untouched prevents test information from influencing model or feature selection.

## Slide 10: Error Analysis and Limitations — Vivian

- Overall MAE hides differences across popularity levels. Random Forest holdout MAE is 24.063 in the lowest quintile and 26.515 in the highest.
- For tracks with scores from 26 to 40, Random Forest MAE is 5.308; the mean baseline is better in that range at 3.657.
- Training fit overstates generalization: Random Forest mean training-fold R-squared is 0.8255 versus out-of-fold 0.1228; KNN is 0.9906 versus 0.0641.
- Decision Tree out-of-fold R-squared is -0.7285, despite very high training fit.
- Popularity can reflect exposure, promotion, playlist placement, artist recognition, and time-dependent listening; those factors are not represented by the ten audio inputs.
- The same holdout split was reported in earlier project iterations, so it is not an untouched independent benchmark or a guarantee of performance on future tracks.
- Averaging popularity for conflicting repeated IDs combines different observed scores; acknowledge this as a preparation limitation.
- The analysis examines errors by score range, not demographic or protected-group fairness. Do not claim a demographic fairness audit.

**Notebook check:** Fold and out-of-fold metrics are in `c3d4e5f7`; holdout errors by score range are in `d7a8b9c3`; interpretations and limitations are in `d7a8b9c5`.

**Slide-specific study questions:**

- Where does Random Forest make its largest holdout errors, and where does the mean baseline do better?
  - **Answer:** Random Forest errors are largest at the low and high extremes; the mean baseline is better for scores 26–40.
- What do the Random Forest and KNN training-to-CV R-squared gaps suggest?
  - **Answer:** Their much higher training scores indicate overfitting and weaker generalization to held-out folds.
- Why does a negative Decision Tree out-of-fold R-squared matter?
  - **Answer:** It means the Decision Tree performed worse than a mean prediction on the out-of-fold examples.
- Which important causes of popularity are missing from the audio-only features?
  - **Answer:** Exposure, promotion, playlists, artist recognition, and time-dependent listening are not represented.
- What fairness analysis did we perform, and what did we not evaluate?
  - **Answer:** We stratified and analyzed errors by popularity range, but did not conduct a demographic or protected-group fairness audit.

## Slide 11: Conclusion — Joseph

- The selected Random Forest has holdout MAE 15.302 versus 17.235 for the mean baseline, an approximately 11.2% reduction.
- The holdout R-squared of 0.1303 indicates modest predictive signal; most popularity variation remains unexplained.
- Errors remain high at the popularity extremes, and audio-only inputs omit important platform and exposure factors.
- Regression is appropriate for this project's continuous popularity question; the original genre-classification metrics are from a different task.
- The model does not measure musical quality or establish causation.

**Notebook check:** Holdout metrics are in `d7a8b9c3`; the project conclusion is in cells `d7a8b9c4` and `d7a8b9c5`.

**Slide-specific study questions:**

- What is the strongest defensible conclusion from the holdout results?
  - **Answer:** Random Forest improves on the mean baseline, but the result supports only modest predictive signal from these audio features.
- What is the most important limitation to state alongside the MAE improvement?
  - **Answer:** R-squared is only 0.1303 and errors remain high at popularity extremes.
- How should we explain the relationship between the regression result and the earlier classification experiment?
  - **Answer:** They address different targets and use different metrics, so the classification result is context for the task choice, not a direct benchmark.

## Slide 12: Questions — Joseph, moderator

- Invite questions and identify the topic before directing the response to the teammate best prepared to answer.
- Adrian can take dataset, repeated-track, and split questions; Dale can take EDA and feature relationship questions.
- Hector can take model and tuning questions; Vivian can take holdout, metrics, and error-analysis questions; Joseph can take task-choice and overall-conclusion questions.
- Use Backup Slide A for the Phase 6 cross-validation comparison. Do not present its OOF CV metrics as holdout results.
- If no question starts, invite a question about the split design, model selection, or the largest limitation.

**Notebook check:** Question references are summarized in the slide-specific sections and Backup Slide A below.

**Slide-specific study questions:**

- Which teammate should take a question about the split, EDA, models/tuning, or final results?
  - **Answer:** Adrian covers data/splits, Dale EDA, Hector models/tuning, Vivian results/errors, and Joseph overall framing.
- How can we answer clearly without mixing cross-validation and holdout numbers?
  - **Answer:** Label CV as development model-selection evidence and holdout as the one-time final evaluation.
- Which backup table or notebook section supports the answer?
  - **Answer:** Use Backup Slide A for Phase 6 CV comparisons and the cited notebook section for the relevant method or final result.

## Backup Slide A: Full Model Comparison — Untimed

- These are Phase 6 pooled out-of-fold MAEs from five-fold stratified CV on the 10,000-track development sample, using the same ten raw-duration features.
- Random Forest: MAE 15.347; RBF SVR: 15.621; KNN: 15.652. These three advanced to tuning.
- Remaining CV MAEs: MLP tanh 15.936; MLP ReLU 15.957; Polynomial Ridge 16.163; Ridge 16.722; mean baseline 17.241; Decision Tree 20.884.
- Random Forest ranked first by OOF MAE. Decision Tree was worse than the mean baseline and had negative OOF R-squared.
- The table is a development CV comparison, not a set of final holdout results. Only the selected finalists and mean baseline were evaluated once on the locked holdout.

**Notebook check:** Model factories are in `7436aa00`; pooled CV metrics and ranking are in `c3d4e5f7`.

**Slide-specific study questions:**

- Which three models advanced from Phase 6 to tuning, and by what criterion?
  - **Answer:** Random Forest, RBF SVR, and KNN had the three lowest non-baseline pooled out-of-fold MAEs.
- Which models beat the mean baseline on pooled OOF MAE? Which did not?
  - **Answer:** Every model except the Decision Tree beat the baseline; the Decision Tree's MAE was 20.884 versus 17.241.
- Why are these values not the same as the final holdout results?
  - **Answer:** They are Phase 6 cross-validation scores on development folds, while holdout results come from a separate final set scored once after selection.

## Backup Slide B: Mean Baseline — Joseph (Q&A reference)

- Predicts the mean popularity from the training portion of each fold; it uses no learned relationship between audio features and popularity.
- Phase 6 pooled OOF CV MAE is 17.241 with R-squared approximately zero. The holdout result is MAE 17.235, RMSE 20.591, and R-squared approximately zero.
- Compare every model to this reference. Random Forest reduces holdout MAE by 1.933 popularity points, about 11.2%.
- This is a simple baseline, not the claim that popularity is constant across the whole population.

**Notebook check:** The mean-regressor factory is in `7436aa00`; pooled CV metrics are in `c3d4e5f7`; the holdout table is in `d7a8b9c3`.

**Slide-specific study questions:**

- Why include a mean baseline if it does not use the audio features?
  - **Answer:** It shows whether the candidate models add predictive value beyond a constant estimate.
- What does the Random Forest improvement over baseline mean?
  - **Answer:** Its holdout absolute error is 1.933 popularity points lower on average, about an 11.2% reduction; it does not mean 11.2% accuracy.

## Backup Slide C: Ridge Regression — Hector (Q&A reference)

- Ridge is linear regression with L2 regularization; the Phase 6 pipeline standardizes features and uses `alpha=1`.
- Its pooled OOF CV MAE is 16.722 and R-squared is 0.0287. It was not selected for holdout evaluation.
- The result is better than the baseline MAE of 17.241, but much weaker than the three tuned finalists.
- A linear relationship among these ten inputs provides only limited predictive improvement in this comparison.

**Notebook check:** Ridge pipeline is in `7436aa00`; pooled CV metrics are in `c3d4e5f7`.

**Slide-specific study questions:**

- What does Ridge's alpha parameter control?
  - **Answer:** It controls the strength of the L2 penalty on coefficient size; larger alpha means stronger regularization.
- Did Ridge receive a final holdout score?
  - **Answer:** No. Holdout evaluation was limited to the selected finalists and mean baseline.

## Backup Slide D: KNN Regressor — Hector (Q&A reference)

- KNN averages nearby training examples, using standardized features, 15 neighbors, and distance weighting.
- Phase 6 pooled OOF CV MAE/R-squared are 15.652/0.0641. Tuning selected log duration and retained the 15-neighbor distance-weighted settings; its tuned CV MAE is 15.651.
- Holdout results are MAE 15.354, RMSE 19.636, and R-squared 0.0906.
- The mean fold training R-squared of 0.9906 versus OOF R-squared of 0.0641 shows that very close training predictions did not generalize well.

**Notebook check:** KNN factory is in `7436aa00`; CV results in `c3d4e5f7`; tuning in `d7a8b9c1`; holdout in `d7a8b9c3`.

**Slide-specific study questions:**

- What does distance weighting do in this KNN model?
  - **Answer:** Nearby neighbors contribute more to a prediction than farther neighbors.
- Why not describe the training R-squared as the model's expected performance?
  - **Answer:** It is an in-fold training fit; OOF CV and holdout scores better indicate performance on examples not used to fit that fold's model.

## Backup Slide E: Decision Tree Regressor — Hector (Q&A reference)

- A single decision tree with default depth and leaf-size settings and `random_state=42`.
- Phase 6 pooled OOF CV MAE is 20.884 and R-squared is -0.7285, worse than the mean baseline; no holdout score was reported.
- Its mean fold training R-squared is 0.9906, which contrasts sharply with the poor OOF result and indicates overfitting.
- A negative R-squared means its OOF predictions were worse than the mean-prediction reference for this evaluation.

**Notebook check:** Decision Tree factory is in `7436aa00`; pooled CV and training metrics are in `c3d4e5f7`.

**Slide-specific study questions:**

- What does a negative OOF R-squared tell us here?
  - **Answer:** The tree performed worse than a mean-based prediction on the held-out folds.
- Why can a tree fit training examples closely yet predict poorly on new examples?
  - **Answer:** An unrestricted tree can memorize patterns and noise that do not repeat in validation data.

## Backup Slide F: Random Forest Regressor — Vivian (Q&A reference)

- The ensemble uses 100 trees, `max_depth=None`, and `min_samples_leaf=2`; fold-local mutual-information selection chose all ten features.
- Phase 6 pooled OOF CV MAE/R-squared are 15.347/0.1228. Tuning selected the same tree parameters, all ten features, and raw duration.
- Holdout results are MAE 15.302, RMSE 19.202, and R-squared 0.1303, the best reported holdout MAE.
- Compared with the baseline, holdout MAE is lower by 1.933 points (about 11.2%), but R-squared still reflects modest signal.

**Notebook check:** Random Forest factory is in `7436aa00`; CV results in `c3d4e5f7`; tuning in `d7a8b9c1`; holdout in `d7a8b9c3`.

**Slide-specific study questions:**

- Why did the Random Forest feature-selection experiment keep all ten features?
  - **Answer:** Its development-CV MAE was best with k=10; k=5 and k=8 did not improve it.
- What is the correct takeaway from its holdout R-squared of 0.1303?
  - **Answer:** The model has some predictive signal, but most popularity variation remains unexplained.

## Backup Slide G: Polynomial Ridge — Hector (Q&A reference)

- The model expands standardized inputs into degree-2 polynomial terms, then applies Ridge with `alpha=10`.
- Phase 6 pooled OOF CV MAE is 16.163 and R-squared is 0.0598; it was not evaluated on the holdout.
- The added squared and pairwise terms improved over the mean baseline but did not beat the tuned finalists.
- The score is development CV evidence only, not a final generalization result.

**Notebook check:** Polynomial Ridge factory is in `7436aa00`; pooled CV metrics are in `c3d4e5f7`.

**Slide-specific study questions:**

- What extra relationships can degree-2 polynomial features represent?
  - **Answer:** They add squared terms and pairwise interactions, allowing a linear model to fit some nonlinear patterns.
- Why is there no holdout metric on this slide?
  - **Answer:** Only the three CV finalists and baseline were evaluated on the locked holdout.

## Backup Slide H: RBF Support Vector Regression — Hector (Q&A reference)

- The RBF SVR uses `C=10`, `epsilon=2`, `gamma="scale"`, and `max_iter=20,000`; selected tuning used log duration.
- Phase 6 pooled OOF CV MAE/R-squared are 15.621/0.0709. Tuned development CV MAE is 15.577.
- Holdout results are MAE 15.537, RMSE 19.741, and R-squared 0.0809.
- The log-duration/tuning gain was small; SVR beat the baseline on holdout MAE but did not beat Random Forest or KNN there.

**Notebook check:** SVR factory is in `7436aa00`; CV results in `c3d4e5f7`; tuning in `d7a8b9c1`; holdout in `d7a8b9c3`.

**Slide-specific study questions:**

- What does epsilon represent in SVR?
  - **Answer:** It sets the width of the tolerance tube around the regression function where errors incur no loss.
- How should we compare its Phase 6 MAE with its tuned CV MAE?
  - **Answer:** Both are development CV results, but the tuned result uses the selected feature representation and tuning setup; label the phase and setup when citing it.

## Backup Slide I: Small MLP (ReLU) — Hector (Q&A reference)

- This feed-forward network has hidden layers `(64, 32)`, ReLU activation, `alpha=0.0001`, and early stopping.
- Phase 6 pooled OOF CV MAE is 15.957 and R-squared is 0.0739; no holdout result was reported.
- It improves on baseline CV MAE but does not outperform the three models selected for tuning.
- Avoid treating the network's training score as its expected performance; cross-validation is the relevant comparison here.

**Notebook check:** MLP factory and activation setting are in `7436aa00`; pooled CV metrics are in `c3d4e5f7`.

**Slide-specific study questions:**

- What does ReLU do at a hidden unit?
  - **Answer:** It outputs zero for negative inputs and passes positive inputs through, enabling nonlinear representations.
- Was the ReLU MLP evaluated on the final holdout?
  - **Answer:** No. It was not among the three finalists selected for holdout evaluation.

## Backup Slide J: Small MLP (tanh) — Hector (Q&A reference)

- This feed-forward network has hidden layers `(64, 32)`, tanh activation, `alpha=0.0001`, and early stopping.
- Phase 6 pooled OOF CV MAE is 15.936 and R-squared is 0.0808; no holdout result was reported.
- It slightly outperforms the ReLU MLP on CV MAE, but both remain behind the tuned finalists.
- Its score is development CV evidence only; do not infer a holdout ranking from this comparison.

**Notebook check:** MLP factory and activation setting are in `7436aa00`; pooled CV metrics are in `c3d4e5f7`.

**Slide-specific study questions:**

- What distinguishes tanh from ReLU in this comparison?
  - **Answer:** Tanh maps activations to a bounded range from -1 to 1; ReLU outputs zero for negative inputs and is unbounded for positive inputs.
- Why does the slightly better CV MAE not establish better holdout performance?
  - **Answer:** Neither MLP was included in the final holdout evaluation.

## Professor Q&A Preparation

### General questions every teammate should prepare for

- What is the research question, and why does regression match it?
- What are the ten inputs, and which categories of columns were excluded?
- How were duplicate track IDs handled, and what are the final split sizes?
- How did the evaluation protect the holdout from model selection?
- What is the main result compared with the mean baseline, and what is the main limitation?
- What would be a useful next experiment, and what additional data might improve predictions?

### What exactly are the ten inputs?

- Danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, tempo, and duration in milliseconds.
- The alternative duration set substitutes `duration_log1p` for `duration_ms`; all other nine inputs remain the same.

### Why not use genre, key, mode, explicitness, or artist/track text?

- The agreed question is audio-only popularity prediction, so identifiers and text metadata are excluded.
- Genre is not an audio feature and would change the intended question. Key, mode, and explicitness are also outside the fixed ten-feature baseline; they could be tested later as a separate feature-set experiment.
- The ten-feature list was fixed before using associations as evidence. EDA describes relationships; it was not used to cherry-pick features.

### Why regression instead of Logistic Regression?

- Popularity is a numeric score from 0 to 100, so the current task is regression.
- Logistic Regression is a classifier. Turning popularity into categories would create a different task and discard score information.
- Ridge is the linear regression model in this comparison. The earlier Logistic/KNN classification work predicts genre and is retained only as historical context.

### How was leakage prevented?

- Repeated IDs were collapsed before any split, so one track cannot appear as separate rows in development and holdout.
- The final holdout was reserved before the development sample was drawn; code asserts zero track-ID overlap.
- Popularity deciles are used only to stratify sampling/folds, never as model features.
- Scaling and preprocessing are fitted inside each pipeline and each CV training fold.
- Random Forest's SelectKBest mutual-information selector is also fit inside each CV training fold; feature rankings do not see validation-fold targets.
- Hyperparameters were selected using development CV; the holdout was scored once afterward and not used to tune.

### Why aggregate repeated IDs by mean popularity?

- Repeated IDs have consistent audio features, but 720 IDs have conflicting popularity scores.
- Averaging gives each unique track ID one row and avoids allowing repeated rows to over-weight a track.
- The average can combine distinct observed popularity values, so it is a limitation rather than a claim that the values are identical.

### Why use a 10,000-track sample rather than all available tracks?

- The locked holdout contains 17,949 unique tracks. The development pool contains 71,792; a reproducible 10,000-track sample was used for manageable iteration and model comparison.
- This means the reported CV and tuning results describe that development sample, not every available development track.

### What does the MAE mean, and is R-squared an accuracy percentage?

- MAE 15.302 means predictions differed from actual popularity by an average of about 15.3 points in absolute value on this holdout.
- R-squared 0.1303 is not 13.03% accuracy. It indicates modest variance explained relative to the target variation in this evaluation.
- Regression tolerance rates count predictions within a chosen number of popularity points; they are not classification accuracy.

### Why tune only three models?

- Random Forest, SVR, and KNN were the three best non-baseline models by five-fold OOF MAE.
- A compact, pre-defined grid compared two settings per finalist on raw and log duration, all on the same folds.
- Random Forest also compares 5, 8, and 10 selected features; selected feature names are reported after its winning pipeline is refit on the development sample.
- The raw-duration comparison selected all ten features: CV MAE 16.087 (k=5), 15.531 (k=8), and 15.347 (k=10).
- Random Forest selected all ten features (`k=10`) and retained its Phase 6 tree parameters. Duration transformation changed CV MAE only slightly; the holdout did not determine selection.

### Why retain duration outliers?

- The 1.5-IQR rule flags values for inspection, not proof of data error.
- The analysis flagged 5,344 durations above 392,666 ms and 273 below 42,906 ms; all records were retained.
- Raw duration and `log1p(duration_ms)` were compared instead of removing or capping records without a data-based reason.

### Did the project assess fairness?

- Popularity is continuous, so classification-style class balancing does not apply.
- Popularity deciles were used to preserve target-range representation in splits and CV; model error was also examined by popularity range.
- The project did not conduct a demographic or protected-group fairness audit, so do not claim that it did.

### What is the main limitation?

- Audio features alone do not include exposure, promotion, playlist placement, artist recognition, or time-dependent listening.
- Holdout R-squared is 0.1303 and errors are high at popularity extremes; conclusions should remain limited to modest signal in this dataset and split.

## Teammate Study Guide

### Shared concepts everyone should be able to explain

- The project predicts a numeric popularity score; it does not classify genres in the final model comparison.
- The ten inputs are audio features; IDs, text, genre, explicitness, and popularity-derived fields are excluded from the fixed baseline.
- Aggregation happens before splitting: 114,000 rows become 89,741 unique track IDs.
- The holdout is reserved before the 10,000-track development sample; CV and tuning use development data only.
- MAE is in popularity points. RMSE weights larger misses more; R-squared is not accuracy.
- Random Forest improves on the mean baseline, but the improvement and explained variance are modest.
- CV and holdout values have different roles; the backup table contains CV results, while Slide 8 contains one-time holdout results.

### Joseph — project framing, opening, and close

- Review the classification-to-regression pivot and why Logistic Regression is not the final model for a continuous target.
- Know the final Random Forest and mean-baseline holdout comparison and the modest-signal conclusion.
- Moderate Q&A without comparing classification and regression metrics directly.

### Adrian — data matrix and evaluation protocol

- Review the schema, three metadata missing values, duplicate-row versus repeated-ID distinction, and popularity aggregation for 720 conflicting IDs.
- Be ready to explain the 89,741 unique tracks, 17,949 holdout tracks, 71,792 development-pool tracks, and 10,000 sampled development tracks.
- Explain decile stratification, five-fold CV, pipeline preprocessing, and the zero track-ID overlap check.

### Dale — EDA and feature relationships

- Know the target summary: mean 33.24, median 35, standard deviation 22.31, 14.1% at zero, and near-zero skew.
- Know the ten feature names, the strongest Pearson association, the leading MI rankings, and what those statistics do and do not mean.
- Explain the duration IQR flags, why no values were removed, and why genre is descriptive rather than an input.

### Vivian — final results and error analysis

- Know holdout MAE/RMSE/R-squared for Random Forest, SVR, KNN, and the mean baseline.
- Explain the 1.933-point / approximately 11.2% Random Forest MAE reduction without overstating the result.
- Know the range-level errors, training-to-CV gaps, and limitations from omitted popularity drivers.

### Hector — model families and optimization

- Be able to identify all nine comparison entries and explain why the mean baseline is included.
- Know the selected settings for Random Forest, SVR, and KNN and that the search compared two parameter settings and two duration variants on five folds.
- Explain why the selected settings were retained and why small log-duration differences are not a major performance gain.

## Keeping This Guide Current

- Update the relevant slide section when slide content, results, or speaker assignments change.
- Verify new numbers against the executed notebook before adding them.
- Keep the professor Q&A answers consistent with the slide claims and notebook.
- Rebuild `FINAL_PRESENTATION.pptx` after note edits so the speaker notes stay synchronized.

## Update Log

- 2026-12-02: Created slide-by-slide speaking bullets, notebook cross-checks, professor Q&A preparation, and teammate study assignments.
