from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from build_presentation import (
    HEIGHT,
    INK,
    MUTED,
    PALE_BLUE,
    PALE_ORANGE,
    PALE_TEAL,
    TEAL,
    WIDTH,
    add_card,
    add_table,
    add_text,
    new_slide,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "MODEL_RESULTS.pptx"

MODELS = [
    {
        "name": "Mean Baseline",
        "family": "Reference baseline; not a learned algorithm",
        "config": "DummyRegressor(strategy='mean'); predicts the training-target mean and ignores feature values.",
        "tuning": "No hyperparameter tuning; the constant-mean prediction is the reference.",
        "fit": "Expected reference behavior: CV R-squared is approximately zero. Holdout MAE is the comparison floor.",
        "cv": {
            "train_r2": "0.0000",
            "mae": "17.241",
            "fold_sd": "0.088",
            "rmse": "20.580",
            "r2": "~0.0000",
            "within5": "14.3%",
            "within10": "31.5%",
            "within15": "50.9%",
        },
        "holdout": {
            "mae": "17.235",
            "rmse": "20.591",
            "r2": "~0.0000",
            "within5": "14.2%",
            "within10": "31.7%",
            "within15": "50.8%",
        },
    },
    {
        "name": "Ridge Regression",
        "family": "Regularized linear regression",
        "config": "StandardScaler -> Ridge(alpha=1.0); ten audio features.",
        "tuning": "No Phase 7 tuning; evaluated with the registered Phase 6 setting. Not advanced to the finalist search or final holdout.",
        "fit": "Train-fold R-squared 0.0312 and OOF R-squared 0.0287 are both low, with only a small gap; limited linear signal.",
        "cv": {
            "train_r2": "0.0312",
            "mae": "16.722",
            "fold_sd": "0.135",
            "rmse": "20.282",
            "r2": "0.0287",
            "within5": "16.6%",
            "within10": "34.9%",
            "within15": "52.8%",
        },
    },
    {
        "name": "KNN Regressor",
        "family": "Distance-based regression",
        "config": "15 neighbors; distance weighting; standardized features.",
        "tuning": "Phase 7 compared k=15/distance with k=30/uniform on raw and log duration. Selected log duration, k=15/distance; CV MAE was 15.652 raw vs. 15.651 log.",
        "fit": "Train-fold R-squared 0.9906 vs. OOF R-squared 0.0641 shows a very large generalization gap and strong overfitting.",
        "cv": {
            "train_r2": "0.9906",
            "mae": "15.652",
            "fold_sd": "0.289",
            "rmse": "19.909",
            "r2": "0.0641",
            "within5": "22.1%",
            "within10": "40.4%",
            "within15": "56.1%",
        },
        "phase7_cv": "15.651",
        "holdout": {
            "mae": "15.354",
            "rmse": "19.636",
            "r2": "0.0906",
            "within5": "23.2%",
            "within10": "41.6%",
            "within15": "57.1%",
        },
    },
    {
        "name": "Decision Tree Regressor",
        "family": "Single decision tree",
        "config": "DecisionTreeRegressor defaults; random_state=42; shared pipeline standardizes inputs, though tree splits are scale-insensitive.",
        "tuning": "No Phase 7 tuning; evaluated with the registered Phase 6 setting. Not advanced to the finalist search or final holdout.",
        "fit": "Train-fold R-squared 0.9906 vs. OOF R-squared -0.7285 indicates severe overfitting; OOF MAE 20.884 is worse than the mean baseline.",
        "cv": {
            "train_r2": "0.9906",
            "mae": "20.884",
            "fold_sd": "0.215",
            "rmse": "27.057",
            "r2": "-0.7285",
            "within5": "21.8%",
            "within10": "35.0%",
            "within15": "46.3%",
        },
    },
    {
        "name": "Random Forest Regressor",
        "family": "Ensemble of decision trees",
        "config": "100 trees; max_depth=None; min_samples_leaf=2; random_state=42; shared pipeline standardizes inputs, though tree splits are scale-insensitive.",
        "tuning": "Phase 7 compared (depth=None, leaf=2) with (depth=20, leaf=5), on raw and log duration. Selected raw duration; CV MAE 15.347 raw vs. 15.348 log.",
        "fit": "Train-fold R-squared 0.8255 vs. OOF R-squared 0.1228 is a substantial gap; the model generalizes better than the single tree but still overfits.",
        "cv": {
            "train_r2": "0.8255",
            "mae": "15.347",
            "fold_sd": "0.235",
            "rmse": "19.275",
            "r2": "0.1228",
            "within5": "20.8%",
            "within10": "40.4%",
            "within15": "57.5%",
        },
        "phase7_cv": "15.347",
        "holdout": {
            "mae": "15.302",
            "rmse": "19.202",
            "r2": "0.1303",
            "within5": "20.9%",
            "within10": "41.0%",
            "within15": "57.4%",
        },
    },
    {
        "name": "Polynomial Ridge Regression",
        "family": "Degree-2 polynomial features with Ridge",
        "config": "StandardScaler -> PolynomialFeatures(degree=2) -> Ridge(alpha=10).",
        "tuning": "No Phase 7 tuning; evaluated with the registered Phase 6 setting. Not advanced to the finalist search or final holdout.",
        "fit": "Train-fold R-squared 0.0765 vs. OOF R-squared 0.0598; both are low with a modest gap, suggesting limited signal captured.",
        "cv": {
            "train_r2": "0.0765",
            "mae": "16.163",
            "fold_sd": "0.231",
            "rmse": "19.955",
            "r2": "0.0598",
            "within5": "19.2%",
            "within10": "37.9%",
            "within15": "54.1%",
        },
    },
    {
        "name": "RBF Support Vector Regressor",
        "family": "Kernel regression",
        "config": "RBF kernel; C=10; epsilon=2; gamma='scale'; max_iter=20,000; standardized features.",
        "tuning": "Phase 7 compared (C=10, gamma=scale) with (C=30, gamma=0.02), on raw and log duration. Selected log duration; CV MAE 15.621 raw vs. 15.577 log.",
        "fit": "Train-fold R-squared 0.1228 vs. OOF R-squared 0.0709 indicates a moderate gap and modest predictive signal.",
        "cv": {
            "train_r2": "0.1228",
            "mae": "15.621",
            "fold_sd": "0.367",
            "rmse": "19.837",
            "r2": "0.0709",
            "within5": "23.0%",
            "within10": "42.1%",
            "within15": "57.0%",
        },
        "phase7_cv": "15.577",
        "holdout": {
            "mae": "15.537",
            "rmse": "19.741",
            "r2": "0.0809",
            "within5": "23.3%",
            "within10": "42.5%",
            "within15": "56.8%",
        },
    },
    {
        "name": "MLP Regressor — ReLU",
        "family": "Neural network / deep learning model",
        "config": "Hidden layers (64, 32); ReLU; Adam; alpha=1e-4; batch=128; early stopping; max_iter=300; seed=42.",
        "tuning": "No Phase 7 tuning; evaluated with the registered Phase 6 architecture and settings. Not advanced to finalist tuning or the final holdout.",
        "fit": "Train-fold R-squared 0.1189 vs. OOF R-squared 0.0739; both are low with a modest gap, indicating limited fit rather than severe overfitting.",
        "cv": {
            "train_r2": "0.1189",
            "mae": "15.957",
            "fold_sd": "0.271",
            "rmse": "19.805",
            "r2": "0.0739",
            "within5": "19.9%",
            "within10": "38.8%",
            "within15": "55.1%",
        },
    },
    {
        "name": "MLP Regressor — tanh",
        "family": "Neural network / deep learning model",
        "config": "Hidden layers (64, 32); tanh; Adam; alpha=1e-4; batch=128; early stopping; max_iter=300; seed=42.",
        "tuning": "No Phase 7 tuning; evaluated with the registered Phase 6 architecture and settings. Not advanced to finalist tuning or the final holdout.",
        "fit": "Train-fold R-squared 0.1033 vs. OOF R-squared 0.0808; both are low with a small gap, indicating limited fit rather than severe overfitting.",
        "cv": {
            "train_r2": "0.1033",
            "mae": "15.936",
            "fold_sd": "0.297",
            "rmse": "19.731",
            "r2": "0.0808",
            "within5": "19.7%",
            "within10": "38.3%",
            "within15": "54.7%",
        },
    },
]


def metrics_table_rows(model):
    cv = model["cv"]
    phase7_cv = model.get("phase7_cv", "Not tuned")
    holdout = model.get("holdout", {})
    return [
        ["Train-fold R-squared", cv["train_r2"], "—", "—"],
        ["OOF MAE", cv["mae"], "—", "—"],
        ["Fold MAE SD", cv["fold_sd"], "—", "—"],
        ["OOF RMSE", cv["rmse"], "—", "—"],
        ["OOF R-squared", cv["r2"], "—", "—"],
        ["Within 5 points", cv["within5"], "—", holdout.get("within5", "Not evaluated")],
        ["Within 10 points", cv["within10"], "—", holdout.get("within10", "Not evaluated")],
        ["Within 15 points", cv["within15"], "—", holdout.get("within15", "Not evaluated")],
        ["Selected mean-fold CV MAE", "—", phase7_cv, "—"],
        ["Holdout MAE", "—", "—", holdout.get("mae", "Not evaluated")],
        ["Holdout RMSE", "—", "—", holdout.get("rmse", "Not evaluated")],
        ["Holdout R-squared", "—", "—", holdout.get("r2", "Not evaluated")],
    ]


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(WIDTH)
    prs.slide_height = Inches(HEIGHT)
    prs.core_properties.title = "Spotify Popularity Regression: Model-by-Model Results"
    prs.core_properties.subject = "Per-model cross-validation, tuning, holdout, and generalization evidence"
    prs.core_properties.author = "Group 16"

    for number, model in enumerate(MODELS, start=1):
        slide = new_slide(
            prs,
            f"{number:02d}. {model['name']}",
            number,
            "Model results supplement",
            "Reference",
            "spotify_model_training.ipynb, Sections 7, 10, and 11",
        )
        add_text(
            slide,
            0.63,
            0.95,
            12.0,
            0.24,
            model["family"]
            + " | Same ten audio inputs; scaling fitted in each pipeline | Phase 6 OOF CV; Phase 7 results where available",
            size=11,
            color=MUTED,
        )

        add_table(
            slide,
            0.55,
            1.35,
            6.55,
            5.18,
            ["Metric", "Phase 6 CV", "Phase 7 CV", "Final holdout"],
            metrics_table_rows(model),
            widths=[2.15, 1.25, 1.45, 1.7],
            font_size=9.5,
        )
        add_card(
            slide,
            7.35,
            1.35,
            5.4,
            1.35,
            "Model configuration",
            model["config"],
            fill=PALE_BLUE,
            accent=TEAL,
            heading_size=15,
            body_size=11,
        )
        add_card(
            slide,
            7.35,
            2.85,
            5.4,
            1.55,
            "Hyperparameter tuning",
            model["tuning"],
            fill=PALE_TEAL,
            accent=TEAL,
            heading_size=15,
            body_size=11,
        )
        add_card(
            slide,
            7.35,
            4.55,
            5.4,
            1.45,
            "Fit and generalization",
            model["fit"],
            fill=PALE_ORANGE,
            accent=INK,
            heading_size=15,
            body_size=11,
        )
        add_text(
            slide,
            7.4,
            6.12,
            5.3,
            0.4,
            "Confusion matrix / ROC-AUC: not applicable to this continuous regression target.",
            size=10,
            color=MUTED,
            bold=True,
        )

    prs.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH}")
    print(f"Slides: {len(prs.slides)} (one per model or baseline)")


if __name__ == "__main__":
    build_deck()
