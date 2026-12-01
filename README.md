# Predicting Spotify Track Popularity from Audio Features

## Current Project Tasks

Each model owner should record the model settings, performance, and findings in a `MODEL_takeaways.md` file.

- KNN Regressor: Hector
- Decision Tree Regressor: Adrian
- Linear or Ridge Regression: Vivian
- Random Forest Regressor: Dale
- Polynomial Ridge: Joseph
- RBF SVR: Hector
- MLP activation comparison (ReLU vs. tanh, same hidden-layer sizes): Dale
- Feature selection and engineering: Dale
- Baseline comparison and model evaluation: Vivian
- Repository, README, and project coordination: Joseph
- Presentation and report: Joseph leads; Adrian and Vivian contribute

Joseph Molina is the team leader. He will coordinate task assignments, monitor progress, organize meetings and communication, prepare the presentation, and serve as the group's contact with the instructor and teaching assistants.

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

**Initial plan:** Predict popularity from the same ten audio features used in the initial genre experiment. After exploration and data-quality checks, we will use a reproducible 10,000-track sample stratified by popularity ranges and an 80/20 train/test split. Factory-based pipelines in `spotify_model_training.ipynb` will compare a mean baseline, Ridge, KNN, Decision Tree, Random Forest, degree-2 Polynomial Ridge, RBF SVR, and MLP variants using ReLU and tanh activations with the same hidden-layer sizes. We will report MAE, RMSE, R-squared, and the percentage of predictions within 5, 10, and 15 popularity points. Feature selection, engineering, and full-data runs will follow.

**Reason for selecting regression:** In our 10,000-track, 114-genre experiment, KNN reached 11.1% accuracy and 0.112 macro F1, compared with 0.9% for uniform guessing. Strong genre-related features had eta-squared values of 0.415 to 0.488, but fine-grained classification remained difficult. Popularity's strongest audio-feature Pearson correlation was 0.095. A preliminary Random Forest lowered test MAE from 18.85 for the mean baseline to 15.91 points, with RMSE 20.12 and R-squared 0.184. These single-split results motivate regression comparisons but do not guarantee easy prediction.

The course proposal requirement is a brief, half-page PDF submitted on Canvas by the team leader.

## Final Project Deliverables

The primary modeling notebook is `spotify_model_training.ipynb`. The original genre-classification notebook is preserved as `spotify_genre_classification_deprecated.ipynb` for reference.

The group will submit a documented Jupyter notebook with data exploration, preprocessing, feature selection and engineering, model implementations, evaluation, visualizations, and conclusions. The group will also prepare a 20-minute presentation covering the problem, dataset, project plan, exploratory findings, preprocessing, model results, and conclusions. The course instructions list Zoom presentations from November 30 to December 2, 2026, with final materials due before the assigned presentation.
