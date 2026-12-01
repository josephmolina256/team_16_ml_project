# Predicting Spotify Track Popularity from Audio Features

## Team Handoff and Presentation Roles

**Current status:** Joseph has been the only member to work through the project analysis and notebook so far. The roles below are for the team to study the completed work and prepare the presentation; they do not imply that members independently implemented or evaluated their assigned models.

### Everyone: shared preparation

- [ ] Read `FINAL_PRESENTATION.md` from beginning to end and review `FINAL_PROJECT_PLAN.md` Phases 4-10.
- [ ] Verify slide statistics against the cited sections of `spotify_model_training.ipynb`.
- [ ] Be ready to explain the research question, the unique-track split, why the holdout was kept out of tuning, and the limits of audio-only prediction.

### Speaking roles and study assignments

- [ ] **Joseph Molina (team lead): Slides 1-2 and 11; moderator for Slide 12.** Study the research question, genre-classification-to-regression pivot, conclusion, and overall project story. Sources: slides 1-3 and 11; notebook Sections 2-3 and 12.
- [ ] **Adrian Pelaez: Slides 3 and 6.** Study the data matrix, repeated-track aggregation, holdout/development split, and leakage-safe protocol; be ready to explain the Decision Tree's poor cross-validation result. Sources: slides 3 and 6-7; notebook Sections 2 and 5-8, plus the Decision Tree row in Section 10.
- [ ] **Dale Bittner: Slides 4-5.** Study the popularity/audio-feature EDA, duration outliers, feature relationships, Random Forest and MLP comparisons, and raw-versus-log-duration decision. Sources: slides 4-6 and Backup Slide A; notebook Sections 4, 6-7, and 10-11.
- [ ] **Vivian Rincon Dib: Slides 8 and 10.** Study the mean baseline, MAE/RMSE/R-squared, finalist holdout comparison, overfitting, and errors across popularity ranges. Sources: slides 8 and 10-11; notebook Sections 8-11.
- [ ] **Hector Borjas: Slides 7 and 9.** Study KNN and RBF SVR, selected settings, five-fold CV, and why tuning/log-duration changes were small. Sources: slides 7 and 9, Backup Slide A; notebook Sections 7 and 10-11.

The timings are 18 minutes for the talk plus 2 minutes for Q&A. Model settings, results, and takeaways are centralized in `FINAL_PRESENTATION.md` (including Backup Slide A) and the notebook; no separate `MODEL_takeaways.md` files are needed.

Joseph Molina is the team leader. He coordinates task assignments, monitors progress, organizes meetings and communication, and serves as the group's contact with the instructor and teaching assistants.

The current model lineup has been confirmed with the instructor as covering the course requirements. It includes Random Forest for ensemble learning and MLP variants for deep learning.

The presentation is scheduled for December 2, 2026 at 9:45 a.m.

## Development Setup

Create and activate a Conda environment, then install the project dependencies:

```bash
conda create -n spotify-ml python=3.11
conda activate spotify-ml
pip install -r requirements.txt
python -m ipykernel install --user --name spotify-ml --display-name "Python (spotify-ml)"
```

In VS Code, open the notebook, select **Select Kernel** in the top-right, and choose **Python (spotify-ml)**.

## Project Proposal

**Project title:** Predicting Spotify Track Popularity from Audio Features

**Group members:** Joseph Molina (Team Leader), Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, and Hector Borjas. The group has five members.

**Dataset:** We use Kaggle's [Spotify Tracks Dataset](https://www.kaggle.com/datasets/yashdev01/spotify-tracks-dataset/data). The project CSV contains 114,000 tracks, popularity scores from 0 to 100, genre labels, and audio features such as danceability, energy, loudness, acousticness, instrumentalness, tempo, and valence. It lets us test whether audio features relate to popularity. Audio-only experiments exclude track metadata and popularity-derived inputs.

**Current methodology:** The ten audio features are used to predict track popularity. Repeated `track_id` values are collapsed to 89,741 unique tracks, averaging popularity for the 720 IDs with conflicting scores. A stratified 20% holdout (17,949 tracks) was reserved first; model development used a reproducible 10,000-track sample from the remaining data, five-fold stratified cross-validation by popularity deciles, and seed 42. The comparison includes a mean baseline, Ridge, KNN, Decision Tree, Random Forest, degree-2 Polynomial Ridge, RBF SVR, and ReLU/tanh MLP variants. Phase 7 tuned the three CV finalists and compared raw duration with `log1p(duration_ms)`; selected settings were then evaluated once on the locked holdout.

**Why regression:** In the initial 10,000-track, 114-genre experiment, KNN reached 11.1% accuracy and 0.112 macro F1, compared with 0.9% for uniform guessing. Fine-grained classification remained difficult. Popularity's strongest audio-feature Pearson correlation was only 0.095, so popularity regression is also challenging. The initial Random Forest result (MAE 15.91 vs. 18.85 for the mean baseline) was a preliminary single-split result; it is not the final unique-track evaluation. Classification and regression metrics answer different questions and should not be compared numerically.

**Final Phase 7 results:** Random Forest had the lowest holdout MAE at 15.302 popularity points (RMSE 19.202, R-squared 0.1303), compared with 17.235 (RMSE 20.591, R-squared approximately 0) for the mean baseline. The selected RBF SVR and KNN holdout MAEs were 15.537 and 15.354. The improvement is useful but modest; high errors at popularity extremes and low R-squared limit what audio-only features can predict. The complete model comparison, settings, and findings are tracked in `FINAL_PRESENTATION.md` and the cited notebook sections, not separate model-takeaway files.

The course proposal requirement is a brief, half-page PDF submitted on Canvas by the team leader.

## Final Project Deliverables

The primary modeling notebook is `spotify_model_training.ipynb`. The original genre-classification notebook is preserved as `spotify_genre_classification_deprecated.ipynb` for reference.

The group will submit a documented Jupyter notebook with data exploration, preprocessing, feature selection and engineering, model implementations, evaluation, visualizations, and conclusions. The generated 20-minute presentation covers the problem, dataset, project plan, exploratory findings, preprocessing, model results, and conclusions. The course instructions list Zoom presentations from November 30 to December 2, 2026, with final materials due before the assigned presentation.

Generate or refresh the editable PowerPoint companion with:

```bash
python scripts/build_presentation.py
```

The script writes `FINAL_PRESENTATION.pptx`; its slide text mirrors `FINAL_PRESENTATION.md`, each slide's full Markdown section is copied into its speaker notes, and figures are extracted from the saved notebook outputs. Keep the outline and script synchronized when making presentation edits. `python-pptx` is included in `requirements.txt`.
