# Spotify Track Genre Classification (WIP)

## Current Project State: Pivot Back to Classification

**Status:** The team has pivoted from popularity regression back to a focused
genre-classification task. The current working notebook is
`spotify_genre_classification_deprecated.ipynb`; its legacy filename is being
retained, but it now contains the active classification work. The previous
regression analysis remains useful project history, not the current research
direction.

### Why the project pivoted

The regression model predicted track popularity from audio features, but its
final holdout R-squared was only 0.1303 and its MAE improvement over the mean
baseline was modest. The instructor asked the team to return to classification
and focus on a smaller set of popular genres. The new task is a closed-set
five-class classification experiment; its scores must not be compared directly
with the old 114-class result or regression metrics.

### Current classification design

- **Class selection:** rank genres by mean popularity using development data
  only, then freeze the top five before touching the locked test set. The
  exploratory full-dataset ranking listed `pop-film`, `k-pop`, `chill`, `sad`,
  and `grunge`; the current training-only ranking instead selected
  `pop-film`, `k-pop`, `chill`, `sad`, and `indian`. The fifth-place change
  shows that the cutoff is close and should be treated as a sensitivity to
  investigate.
- **Duplicate and split policy:** split by `track_id` before modeling so the
  same track cannot appear in both development and test data. Remove tracks
  with conflicting labels among the selected classes, then collapse repeated
  same-label IDs. Popularity values for repeated IDs are averaged.
- **Features:** compare all ten audio features; `explicit`, `key`, `mode`, and
  `time_signature`; raw versus `log1p(duration_ms)`; and separate/combined
  TF-IDF features from `track_name`, `artists`, and `album_name`. Track IDs and
  index artifacts are never predictors.
- **Models:** KNN, Decision Tree, Logistic Regression, and Random Forest, plus
  Extra Trees, RBF SVC, LinearSVC, MLP, and HistGradientBoosting. The notebook
  uses a modular registry and explicitly reports pending or unsupported
  experiments rather than hiding fitting errors.
- **Evaluation:** five-fold grouped cross-validation on development data;
  select/tune using macro-F1; evaluate the locked track-grouped test split only
  after choices are made. Report accuracy, balanced accuracy, macro/weighted
  F1, per-class results, confusion matrices, and multiclass one-vs-rest ROC/AUC
  when the estimator provides suitable scores.

### First results and how to interpret them

The current training-only class set retained 3,315 development tracks and 838
locked-test tracks after cleaning. The training majority-class baseline is
22.9%. The best primary text-plus-structured model (LinearSVC with combined
character TF-IDF) scored **91.9% accuracy and 0.917 macro-F1** on the
track-grouped test set. The separate popularity-assisted diagnostic scored
91.4% accuracy and 0.910 macro-F1; it is not part of the primary audio/text
claim.

The high track-grouped score does **not** establish performance on unseen
artists. Artist-component cross-validation produced 41.6% pooled accuracy and
0.409 macro-F1, with very uneven folds because one connected artist component
contains 1,538 tracks. This gap suggests artist/title/album identity carries
strong genre clues. Be explicit about whether the intended use is classifying
new tracks by familiar artists or generalizing to artists absent from training.
The 70% accuracy goal is a stretch target for the primary split, not a promise
of real-world or unseen-artist performance.

### Expansion options for the team

1. **Test class-selection stability:** repeat grouped development splits and
   track whether `grunge` or `indian` occupies the fifth position. Alternatively,
   freeze a pre-agreed class list from a discovery partition and keep it fixed
   for all comparisons.
2. **Choose the generalization claim:** keep the current track-disjoint split
   for new tracks by familiar artists, or design a stricter artist-disjoint
   evaluation. The collaboration graph creates a very large component, so
   artist-level fold results need careful interpretation.
3. **Separate content from identity:** compare audio/structured-only,
   title-only, artist-only, album-only, and combined text results. Consider
   excluding artist identity from the primary model if the project claim is
   about musical rather than catalog metadata.
4. **Expand feature engineering:** tune word/character n-gram ranges and
   vocabulary limits; test title normalization, artist-name parsing,
   audio-feature interactions, and duration transforms inside the CV pipeline.
5. **Expand models after the current baselines:** consider CatBoost/XGBoost or
   a stacking ensemble if dependencies and runtime are approved. Keep these
   comparisons on the same splits and tune only on development folds.

The saved notebook is the source of truth for the implementation and current
outputs. Rerun it from a clean kernel after changing the class policy, feature
sets, or model registry.

## Team Handoff and Presentation Roles

**Historical presentation handoff:** The roles below refer to the earlier
popularity-regression presentation, not the current classification pivot.
Joseph has been the only member to work through the analysis and notebooks so
far; the roles below are study assignments and do not imply that members
independently implemented or evaluated the assigned models.

### Everyone: shared preparation

- [ ] Read `FINAL_PRESENTATION.md`; review `FINAL_PROJECT_PLAN.md` Phases 4-10.
- [ ] Verify slide statistics against the cited sections of `spotify_model_training.ipynb`.
- [ ] Be ready to explain the research question, the unique-track split, why the holdout was kept out of tuning, and the limits of audio-only prediction.

### Speaking roles and study assignments

- [ ] **Joseph Molina (team lead): Slides 1-2 and 11; moderator for Slide 12.** Study the research question, genre-classification-to-regression pivot, conclusion, and overall project story. Sources: slides 1-3 and 11; notebook Sections 2-3 and 12.
- [ ] **Adrian Pelaez: Slides 3 and 6.** Study the data matrix, repeated-track aggregation, holdout/development split, and leakage-safe protocol; be ready to explain the Decision Tree's poor cross-validation result. Sources: slides 3 and 6-7; notebook Sections 2 and 5-8, plus the Decision Tree row in Section 10.
- [ ] **Dale Bittner: Slides 4-5.** Study the popularity/audio-feature EDA, duration outliers, feature relationships, Random Forest and MLP comparisons, and raw-versus-log-duration decision. Sources: slides 4-6 and Backup Slide A; notebook Sections 4, 6-7, and 10-11.
- [ ] **Vivian Rincon Dib: Slides 8 and 10.** Study the mean baseline, MAE/RMSE/R-squared, finalist holdout comparison, overfitting, and errors across popularity ranges. Sources: slides 8 and 10-11; notebook Sections 8-11.
- [ ] **Hector Borjas: Slides 7 and 9.** Study KNN and RBF SVR, selected settings, five-fold CV, and why tuning/log-duration changes were small. Sources: slides 7 and 9, Backup Slide A; notebook Sections 7 and 10-11.

The timings are 18 minutes for the talk plus 2 minutes for Q&A. Model settings and results are in `FINAL_PRESENTATION.md` and the notebook.

Joseph Molina is the team leader. He coordinates task assignments, monitors progress, organizes meetings and communication, and serves as the group's contact with the instructor and teaching assistants.

The earlier regression lineup was confirmed with the instructor as covering
the course requirements, including Random Forest for ensemble learning and MLP
variants for deep learning. The active classification notebook retains those
families and adds text-oriented and tree-ensemble candidates.

The earlier presentation slot was December 2, 2026 at 9:45 a.m.

## Development Setup

Create and activate a Conda environment, then install the project dependencies:

```bash
conda create -n spotify-ml python=3.11
conda activate spotify-ml
pip install -r requirements.txt
python -m ipykernel install --user --name spotify-ml --display-name "Python (spotify-ml)"
```

In VS Code, open the notebook, select **Select Kernel** in the top-right, and choose **Python (spotify-ml)**.

## Original Project Proposal and Regression Work (Historical)

**Original project title:** Predicting Spotify Track Popularity from Audio Features

**Group members:** Joseph Molina (Team Leader), Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas. The group has five members.

**Dataset:** We use Kaggle's [Spotify Tracks Dataset](https://www.kaggle.com/datasets/yashdev01/spotify-tracks-dataset/data). The project CSV contains 114,000 tracks, popularity scores from 0 to 100, genre labels, and audio features such as danceability, energy, loudness, acousticness, instrumentalness, tempo, and valence. It lets us test whether audio features relate to popularity. Audio-only experiments exclude track metadata and popularity-derived inputs.

**Completed regression methodology (historical):** The ten audio features were
used to predict track popularity. Repeated `track_id` values were collapsed to
89,741 unique tracks, averaging popularity for the 720 IDs with conflicting
scores. A stratified 20% holdout (17,949 tracks) was reserved first; model
development used a reproducible 10,000-track sample from the remaining data,
five-fold stratified cross-validation by popularity deciles, and seed 42. The
comparison included a mean baseline, Ridge, KNN, Decision Tree, Random Forest,
degree-2 Polynomial Ridge, RBF SVR, and ReLU/tanh MLP variants. Phase 7 tuned
the three CV finalists and compared raw duration with `log1p(duration_ms)`.

**Reason for returning to classification:** The initial 114-genre classifier was
too fine-grained, while popularity regression also generalized only modestly.
The current experiment narrows classification to five high-mean-popularity
genres and adds text/metadata features. The two tasks answer different
questions; their metrics are not numerically comparable.

**Final regression results (historical):** Random Forest had the lowest holdout
MAE at 15.302 popularity points (RMSE 19.202, R-squared 0.1303), compared with
17.235 (RMSE 20.591, R-squared approximately 0) for the mean baseline. The
selected RBF SVR and KNN holdout MAEs were 15.537 and 15.354. The improvement
was modest and helped motivate the current pivot.

The course proposal requirement is a brief, half-page PDF submitted on Canvas by the team leader.

## Final Project Deliverables

The active classification WIP is in `spotify_genre_classification_deprecated.ipynb`
(legacy filename). `spotify_model_training.ipynb` contains the completed
popularity-regression work for historical reference.

The group will submit a documented Jupyter notebook with data exploration, preprocessing, feature selection and engineering, model implementations, evaluation, visualizations, and conclusions. The generated 20-minute presentation covers the problem, dataset, project plan, exploratory findings, preprocessing, model results, and conclusions. The course instructions list Zoom presentations from November 30 to December 2, 2026, with final materials due before the assigned presentation.

Generate or refresh the editable PowerPoint companion with:

```bash
python scripts/build_presentation.py
```

The script writes `FINAL_PRESENTATION.pptx`; its slide text mirrors
`FINAL_PRESENTATION.md`, each slide's full Markdown section is copied into its
speaker notes, and figures are extracted from the saved notebook outputs. Keep
the outline and script synchronized when making presentation edits.
`python-pptx` is included in `requirements.txt`.
