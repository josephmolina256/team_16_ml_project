# Spotify Track Popularity Regression

## Project status

The primary project is supervised regression: predict a Spotify track's popularity score (0-100) from ten audio features. The regression notebook, `spotify_model_training.ipynb`, is the implementation source of truth. The earlier genre-classification work is retained as context, not as the current modeling objective.

**Research question:** How well can ten selected audio features predict a track's Spotify popularity?

This is a prediction study, not a causal analysis or a measure of musical quality. Popularity also depends on exposure, promotion, playlists, artist recognition, and time-dependent listening, none of which are represented by the audio-only inputs.

## Current results

The notebook uses a locked track-level holdout and a reproducible 10,000-track development sample. The current saved run reports:

| Model | Development CV MAE | Holdout MAE | Holdout RMSE | Holdout R-squared |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | 15.347 | 15.302 | 19.202 | 0.1303 |
| RBF SVR | 15.577 | 15.537 | 19.741 | 0.0809 |
| KNN Regressor | 15.651 | 15.354 | 19.636 | 0.0906 |
| Mean baseline | 17.241 | 17.235 | 20.591 | approximately 0 |

MAE is measured in popularity points. Random Forest reduced holdout MAE by 1.933 points (about 11.2%) relative to the mean baseline, but its R-squared shows that most popularity variation remains unexplained. The holdout was reserved before model selection and evaluated after development CV; it must not be used to retune.

The same holdout has been reported in earlier project iterations. The current model and feature choices are made from development CV, but the holdout should be described as a reused final split, not as an untouched preregistered benchmark.

## Data and evaluation

The project uses the [Kaggle Spotify Tracks Dataset](https://www.kaggle.com/datasets/yashdev01/spotify-tracks-dataset/data), stored locally at `data/spotify-tracks-dataset.csv`. Its source matrix has 114,000 rows and 22 columns.

The fixed audio-only input set is `danceability`, `energy`, `loudness`, `speechiness`, `acousticness`, `instrumentalness`, `liveness`, `valence`, `tempo`, and `duration_ms`. The target is `popularity`. Identifiers, text metadata, genre, explicitness, and popularity-derived fields are excluded.

Preparation and evaluation follow this sequence:

1. Check required input/target columns, missingness, exact duplicate rows, and repeated track IDs. The three missing values are in excluded metadata; there are no exact duplicate rows.
2. Verify repeated IDs have matching audio features, then aggregate to 89,741 unique tracks. Popularity is averaged for the 720 IDs with conflicting observed scores.
3. Reserve a stratified 20% holdout (17,949 tracks) before sampling the 71,792-track development pool. Use a seed-42 sample of 10,000 unique tracks for the reported development comparisons.
4. Compare models with five-fold `StratifiedKFold` on popularity deciles. Deciles are used only for stratification, not as model inputs. Scaling and feature selection are fitted within each training fold.
5. Select model settings with development CV MAE, then evaluate the selected finalists and mean baseline on the locked holdout.

Duration extremes are flagged with the IQR rule but retained; raw duration is compared with `log1p(duration_ms)`. This is a deliberate decision, not an assumption that every extreme value is valid.

## Models and optimization

The notebook compares a mean baseline, Ridge, KNN, Decision Tree, Random Forest, degree-2 Polynomial Ridge, RBF SVR, and small MLP regressors with ReLU and tanh activations. It reports MAE, RMSE, R-squared, tolerance rates, training-versus-CV gaps, residual plots, and error by popularity range.

The three best non-baseline CV models advance to tuning. Random Forest tuning includes training-fold `SelectKBest` selection using mutual information, comparing 5, 8, or all 10 features alongside the existing parameter and raw/log-duration choices. Raw-duration CV MAE was 16.087 for k=5, 15.531 for k=8, and 15.347 for k=10; CV selected all ten features, so the tested feature reduction did not improve the result. The selector is part of the pipeline, so its feature ranking is refit inside every CV training fold.

## Setup and run

Create the Conda environment, install the minimal project requirements, and register the notebook kernel:

```bash
conda create -n spotify-ml python=3.11
conda activate spotify-ml
pip install -r requirements.txt
python -m ipykernel install --user --name spotify-ml --display-name "Python (spotify-ml)"
```

In VS Code, open `spotify_model_training.ipynb`, choose **Select Kernel**, and select **Python (spotify-ml)**. Run all cells from a clean kernel. The notebook expects the dataset at `data/spotify-tracks-dataset.csv`.

Rebuild the editable PowerPoint after updating the Markdown slide outline:

```bash
python scripts/build_presentation.py
```

`FINAL_PRESENTATION.md` is the source of all visible slide text and tables. The deck contains 12 timed slides and 10 untimed backup slides: one full-model comparison plus one slide for each of the nine model entries. The builder parses its slide sections, embeds notebook figures identified by their cell IDs, and loads the longer presenter notes from `PRESENTATION_SPEAKER_NOTES.md`.

## Repository guide

| Path | Purpose |
| --- | --- |
| `spotify_model_training.ipynb` | Primary regression workflow, results, figures, and experiment log |
| `FINAL_PRESENTATION.md` | Markdown-first slide outline and presentation source of truth |
| `FINAL_PRESENTATION.pptx` | Editable PowerPoint generated from the Markdown outline |
| `PRESENTATION_SPEAKER_NOTES.md` | Speaker notes, study guide, and Q&A preparation |
| `FINAL_PROJECT_PLAN.md` | Phase-by-phase implementation plan and rubric evidence |
| `spotify_genre_classification_deprecated.ipynb` | Earlier exploratory classification work; not the active model |
| `CLASSIFICATION_PIVOT_PLAN.md` | Historical classification experiment plan |
| `scripts/run_genre_topk_sweep.py` and `results/genre_topk_sweep/` | Resumable exploratory genre-sweep code and saved progress |
| `scripts/build_presentation.py` | Parses Markdown slide content and generates the PowerPoint |

## Rubric and proposal check

| Rubric area | Evidence in this project |
| --- | --- |
| Functionality (8) | Reproducible notebook, fixed seeds, explicit model registry, and clean-kernel execution |
| Data matrix (3) | Schema, types, missing values, target/features, exact duplicates, repeated IDs |
| Problem definition (5) | Numeric popularity target, supervised regression framing, scope and limitations |
| EDA (18) | Target and feature distributions, correlations, mutual information, genre context, and duration outlier flags |
| Project plan (5) | Explicit train/development/holdout sequence and metric choices in `FINAL_PROJECT_PLAN.md` |
| Data preparation (15) | Repeated-track aggregation, missingness policy, outlier decision, fixed audio inputs, and raw/log duration variants |
| Model building/evaluation (20) | Baseline plus eight regressors, track-disjoint holdout, stratified CV, and error analysis |
| Optimization (10) | CV model selection, compact hyperparameter tuning, raw/log duration comparison, and fold-local feature selection |
| Critical thinking (8) | Baseline comparison, overfitting and range-level errors, limitations, and experiment decisions |
| Presentation (8) | 20-minute outline, figures and results, five speaking roles, presenter notes, generated PPTX |

The project uses a continuous target, so classification-style class balancing is not applicable; popularity-decile stratification and error-by-range analysis are used instead. The project does not claim a demographic or protected-group fairness audit.

The course rubric and proposal instructions were reviewed as local references; the original documents are not included here. The repository does not contain a copy of the team's submitted half-page proposal PDF. The original project title was **Predicting Spotify Track Popularity from Audio Features**; the submitted Canvas document remains the authoritative proposal.

## Historical classification context

The original 114-genre KNN experiment reached 11.1% accuracy and 0.112 macro-F1, which motivated reconsidering the target. Those classification metrics answer a different question and are not directly comparable with regression MAE or R-squared. Additional top-K genre experiments are exploratory and do not replace the regression workflow or its evaluation protocol.

The K=5, 10, 25, and 50 classification runs completed. The clean-supported K=112 grouped-CV run is paused at 25 of 28 tasks; its task caches and progress record are retained under `results/genre_topk_sweep/`. Check or resume it with `python scripts/run_genre_topk_sweep.py --status` or `--resume`. K=114 was not feasible under the strict single-label cleanup because `singer-songwriter` and `songwriter` had no clean model-pool examples.

## Team presentation handoff

The presentation assigns all five group members a speaking role: Joseph covers framing and conclusion; Adrian covers data and evaluation design; Dale covers EDA; Hector covers model families and optimization; Vivian covers final results and error analysis. `PRESENTATION_SPEAKER_NOTES.md` contains the study questions and supporting notebook references.

The course schedule listed presentations from November 30 through December 2, 2026. Confirm actual submission/presentation status before reusing the dated deck.
