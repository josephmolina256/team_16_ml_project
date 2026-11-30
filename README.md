# Tasks! Claim 1 from each group:
## Train a model (tune parameters, observe performance, write down your findings/experience with your model.) Takeaways should be committed as a MODEL_takeaways.md:
- KNN (kinda done so easy) : ASSIGNEE
- Decision Tree : Adrian
- Logistic Regression : Vivian
- Random Forest : ASSIGNEE
## Misc. Tasks:
- Feature Engineering : Dale
- Make powerpoint/report : Joseph + Adrian + Vivian
- Improve model comparisons/evals : Vivian
- Clean up repo, README, etc. : ASSIGNEE


### **0. Development Setup**

Create and activate a Conda environment, then install the project dependencies:

```bash
conda create -n spotify-ml python=3.11
conda activate spotify-ml
pip install -r requirements.txt
python -m ipykernel install --user --name spotify-ml --display-name "Python (spotify-ml)"
```

In VS Code, open the notebook, select **Select Kernel** in the top-right, and choose **Python (spotify-ml)**.

### **1\. Project Title**

Spotify Genre Classification Using Machine Learning

### **2\. Group Members**

Joseph Molina (Team Leader), Dale Bittner, Adrian Pelaez, Vivian Rincon Dib, Hector Borjas

### **3\. Dataset**

We will use the [Spotify Tracks Dataset](https://www.kaggle.com/datasets/yashdev01/spotify-tracks-dataset/data) from Kaggle. The project CSV contains 114,000 tracks across 114 genre labels, with numerical features such as danceability, energy, loudness, acousticness, instrumentalness, tempo, and valence. These features describe musical characteristics and can serve as inputs for genre classification or popularity regression.

### **4\. Initial Plan**

**The problem you are addressing:** Predict a song's genre based on its audio features and determine which classification algorithm performs best.

**Potential Stretch & Scalability:** As opposed to purely classification, we could provide each song with a composite of genres as a sum of percentages to account for songs which might be included in multiple categories

**The methods and techniques you intend to use:** We will implement and compare three supervised machine learning algorithms: K-Nearest Neighbors (KNN), Decision Tree, Logistic Regression, and Random Forest. Model performance will be evaluated using accuracy, precision, recall, and F1-score.

**Any preliminary steps you will take to begin your project:**

**General:**  
We will explore and visualize the dataset, examine genre classifications, handle missing values, encode categorical variables, and scale features where necessary. The data set already seems to be cleaned pretty well so there shouldn’t be too much work to do cleaning it. However, we plan on doing some feature selection or feature engineering to narrow down to the most impactful features. Looking at the data right now, the artist, album, and track name don't seem to be as useful as other features because you can have artists who create multiple genres or artists with a few or even one song. We will then split the data into training and testing sets, train each model, compare their results, and visualize performance differences to identify the most effective approach.

**Workflow:**  
We will determine a good and equitable split of tasks which allows us to all work on concurrent parts of the project with minimal overlap while maintaining group understanding and unified direction. A git repository will be used to collaboratively train the model. A timeline of deliverables will also be created, distributing and tracking tasks using a Gantt Chart for simultaneous tasks. 

### **5. Updated Direction: Popularity Regression**

Our original project plan focused on predicting one of 114 track genres. Initial model testing showed that this is a difficult prediction task using only ten numerical audio features. On a stratified sample of 10,000 tracks, the K-Nearest Neighbors baseline achieved 11.1% test accuracy and a macro F1-score of 0.112. With 114 genre labels, uniform random guessing would achieve about 0.9% accuracy. The result is above that baseline, but the absolute performance is still limited.

Feature analysis helps explain the challenge. The audio features differ across genres, but none identifies a genre reliably on its own. The strongest feature-level genre separation scores were acousticness (eta-squared 0.488), energy (0.455), instrumentalness (0.452), loudness (0.451), speechiness (0.442), and danceability (0.415). These values show that genre is associated with measurable audio characteristics, while also leaving substantial variation within genres. This makes fine-grained genre prediction difficult even when useful signals are present.

We therefore plan to make predicting track popularity the primary modeling task, while retaining genre classification as an exploratory comparison. Popularity is a scalar score from 0 to 100, which gives us clear regression measures such as mean absolute error, root mean squared error, and R-squared. Initial analysis found weak direct linear relationships between popularity and individual audio features. The largest absolute Pearson correlation among the ten audio features was about 0.095, for instrumentalness. This suggests that popularity is not easy to predict from audio alone, but it provides a clear question to test with regression models.

In an initial 10,000-row regression experiment, the mean-prediction baseline had a test MAE of about 18.85 popularity points. A Random Forest reduced test MAE to about 15.91 points, with an RMSE of about 20.12 and an R-squared of 0.184. These are preliminary results from one train/test split, not final tuned or cross-validated performance. They show a measurable improvement over the mean baseline and give us a practical way to study feature engineering, model comparison, and prediction error.

This change is based on the usefulness of the regression results for demonstrating and evaluating machine learning concepts. It does not mean popularity is an intrinsic property of a song. Popularity can reflect factors not represented by audio features, such as artist recognition, marketing, and playlist exposure. We will avoid using artist, album, track name, track ID, or popularity-derived information as input features in the audio-only regression comparison. We will compare results against a simple baseline and clearly report limitations.
